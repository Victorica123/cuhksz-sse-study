"""Train, test and time detectors for the MCE 5901 MIMO project."""
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key] = '1'
import argparse
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import time
import numpy as np
import torch
from torch import nn
from mimo_dataset import BASES, DATA_DIR, ROOT, SCENARIOS, SNRS, detector_data, read_manifest, test_path

A = np.float32(1 / np.sqrt(2))
IDENTITY = np.eye(4, dtype=np.complex64)
CANDIDATES = np.array(list(itertools.product([A+1j*A, A-1j*A, -A+1j*A, -A-1j*A], repeat=4)), dtype=np.complex64)
SEEDS = [2, 7, 19]
# Training schedule. An earlier version used a learning rate of 0.001 for at most 50 epochs and
# every model was still improving when it hit that cap, so the learned detectors were reported
# below what they can do. The rate now starts higher, halves every 20 epochs, and training stops
# once validation BER has gone 15 epochs without a new best.
LEARNING_RATE, HALVE_EVERY, PATIENCE, MAX_EPOCHS = .01, 20, 15, 120
# Shared step and slope values tried for the fixed-parameter control (63 pairs).
STEP_GRID = (.5, 1., 1.5, 2., 2.5, 3., 4., 6., 8.)
SLOPE_GRID = (.5, .75, 1., 1.5, 2., 3., 4.)


def cn(rng, shape):
    return ((rng.normal(size=shape) + 1j*rng.normal(size=shape))*A).astype(np.complex64)


def simulate(n, seed, snr=None, rho=0., nmse=0.):
    rng = np.random.default_rng(seed)
    eb = rng.uniform(0, 20, n) if snr is None else np.full(n, snr)
    n0 = (.5 * 10**(-eb/10)).astype(np.float32)
    bits = rng.integers(0, 2, (n, 4, 2), dtype=np.uint8)
    signs = 1-2*bits.astype(np.float32)
    x = (signs[..., 0]+1j*signs[..., 1])*A
    h = cn(rng, (n, 4, 4))
    if rho:
        factor = np.linalg.cholesky(rho**np.abs(np.arange(4)[:, None]-np.arange(4))).astype(np.float32)
        h = factor @ h @ factor.T
    variance = rng.choice([0., .01, .05, .10], size=n) if nmse == 'mixed' else np.full(n, nmse)
    error = cn(rng, h.shape)*np.sqrt(variance).astype(np.float32)[:, None, None]
    noise = cn(rng, x.shape)*np.sqrt(n0[:, None])
    y = (h @ x[..., None])[..., 0]+noise
    return h+error, y, n0, x


def bit_flags(x):
    return np.stack((x.real < 0, x.imag < 0), axis=-1)


def zf(h, y, n0):
    return np.linalg.solve(h, y[..., None])[..., 0]


def mmse(h, y, n0):
    adj = h.conj().swapaxes(-1, -2)
    return np.linalg.solve(adj @ h+n0[:, None, None]*IDENTITY, adj @ y[..., None])[..., 0]


def ml(h, y, n0):
    residual = h @ CANDIDATES.T-y[..., None]
    distances = (residual.real**2+residual.imag**2).sum(axis=1)
    return CANDIDATES[distances.argmin(axis=1)]


def unfolded(h, y, n0, steps, slopes):
    adj = h.conj().swapaxes(-1, -2)
    c = np.maximum((h.real**2+h.imag**2).sum(axis=(1,2)), 1e-8)[:, None, None]
    z = np.zeros_like(y[..., None])
    for step, slope in zip(steps, slopes):
        r = z+(step/c)*(adj @ (y[..., None]-h @ z))
        z = A*(np.tanh((slope/A)*r.real)+1j*np.tanh((slope/A)*r.imag))
    return z[..., 0]


class Unfolded(nn.Module):
    def __init__(self, layers):
        super().__init__()
        self.log_steps = nn.Parameter(torch.full((layers,), math.log(math.expm1(1.))))
        self.log_slopes = nn.Parameter(torch.full((layers,), math.log(math.expm1(1.))))

    def coefficients(self):
        return nn.functional.softplus(self.log_steps), nn.functional.softplus(self.log_slopes)

    def forward(self, h, y):
        adj = h.mH
        c = (h.real.square()+h.imag.square()).sum((1,2)).clamp_min(1e-8)[:, None, None]
        z = torch.zeros_like(y[..., None])
        steps, slopes = self.coefficients()
        for step, slope in zip(steps.unbind(), slopes.unbind()):
            r = z+(step/c)*(adj @ (y[..., None]-h @ z))
            z = float(A)*torch.complex(torch.tanh((slope/float(A))*r.real),torch.tanh((slope/float(A))*r.imag))
        return z[..., 0]


def rate(z, x):
    return float((bit_flags(z) != bit_flags(x)).mean())


def tune_fixed(data, layers):
    options = []
    for a, b in itertools.product(STEP_GRID, SLOPE_GRID):
        z = unfolded(*data[:3], [a]*layers, [b]*layers)
        options.append(dict(alpha=a, beta=b, ber=rate(z, data[3])))
    best = min(options, key=lambda row: row['ber'])
    return ([best['alpha']]*layers, [best['beta']]*layers), options


def train(data, val, layers, seed, max_epochs):
    h, y, _, x = [torch.from_numpy(a) for a in data]
    vh, vy, _, vx = val
    model = Unfolded(layers)
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    schedule = torch.optim.lr_scheduler.StepLR(optimizer, HALVE_EVERY, .5)
    generator = torch.Generator().manual_seed(seed)
    best_ber = float('inf')
    history = []
    start = time.perf_counter()
    for epoch in range(1, max_epochs+1):
        total = 0.
        for idx in torch.randperm(len(x), generator=generator).split(256):
            model.train()
            optimizer.zero_grad()
            diff = model(h[idx], y[idx])-x[idx]
            loss = (diff.real.square()+diff.imag.square()).mean()
            loss.backward()
            optimizer.step()
            total += loss.item()*len(idx)
        schedule.step()
        model.eval()
        with torch.no_grad():
            coeff = tuple(v.numpy().tolist() for v in model.coefficients())
            pred = unfolded(vh, vy, val[2], *coeff)
        ber = rate(pred, vx)
        history.append(dict(epoch=epoch, mse=total/len(x), val_ber=ber))
        if ber < best_ber:
            best_epoch, best_ber, best_coeff = epoch, ber, coeff
        if epoch-best_epoch >= PATIENCE:
            break
    return best_coeff, dict(seed=seed, best_epoch=best_epoch, best_ber=best_ber, epochs_run=epoch,
                            stopped='no new best for %d epochs' % PATIENCE if epoch < max_epochs else 'epoch limit',
                            seconds=time.perf_counter()-start, history=history, coefficients=best_coeff)


def verify_model():
    h = np.broadcast_to(IDENTITY, (256,4,4))
    n0 = np.full(256, .01, np.float32)
    for fn in (zf, mmse, ml):
        assert rate(fn(h, CANDIDATES.copy(), n0), CANDIDATES) == 0
    h, y, n0, x = simulate(24, 92, 10, nmse=.05)
    brute = [min(CANDIDATES, key=lambda c: np.linalg.norm(hi.astype(np.complex128) @ c-yi)) for hi, yi in zip(h,y)]
    assert np.array_equal(ml(h,y,n0), brute)
    model = Unfolded(5)
    with torch.no_grad():
        coeffs = [p.numpy() for p in model.coefficients()]
        z = model(torch.from_numpy(h),torch.from_numpy(y)).numpy()
    np.testing.assert_allclose(z,unfolded(h,y,n0,*coeffs),rtol=2e-5,atol=2e-6)


def get_fn(coeffs):
    return lambda h,y,n0: unfolded(h,y,n0,*coeffs)


def test_condition(methods, data, rho, nmse, snr, seed):
    h,y,n0,x = data
    true = bit_flags(x)
    hist = {m: np.zeros(9, dtype=np.int64) for m in methods}
    sym = dict.fromkeys(methods, 0)
    pairs = {('M1-5/2', 'Fixed-5'): np.zeros(17, dtype=np.int64),
             ('M1-5/2', 'MMSE'): np.zeros(17, dtype=np.int64),
             ('M1-mixed/2','M1-5/2'): np.zeros(17, dtype=np.int64)}
    for i in range(0,len(x),512):
        sl = slice(i,i+512)
        errors = {}
        for name, fn in methods.items():
            bad = bit_flags(fn(h[sl],y[sl],n0[sl])) != true[sl]
            errors[name] = bad.sum((1,2))
            hist[name] += np.bincount(errors[name],minlength=9)
            sym[name] += int(bad.any(-1).sum())
        for a,b in pairs:
            pairs[a,b] += np.bincount(errors[a]-errors[b]+8,minlength=17)
    n = len(x)
    rows = []
    for name, counts in hist.items():
        k = int(counts @ np.arange(9))
        ber = k/(8*n)
        if k:
            rng = np.random.default_rng(60000+seed)
            dist = rng.multinomial(n,counts/n,size=2000) @ np.arange(9)/(8*n)
            lo,hi = map(float,np.quantile(dist,[.025,.975]))
        else:
            lo,hi = 0.,-math.expm1(math.log(.05)/n)
        rows.append(dict(rho=rho,nmse=nmse,ebn0_db=snr,seed=seed,method=name,n=n,
                         bit_errors=k,ber=ber,ser=sym[name]/(4*n),lo=lo,hi=hi,
                         error_hist=' '.join(map(str,counts))))
    comparisons=[]
    for (a,b),counts in pairs.items():
        values=np.arange(-8,9)/8
        rng=np.random.default_rng(70000+seed)
        dist=rng.multinomial(n,counts/n,size=2000) @ values/n
        lo,hi=map(float,np.quantile(dist,[.025,.975]))
        comparisons.append(dict(rho=rho,nmse=nmse,ebn0_db=snr,a=a,b=b,
                                delta=float(counts@values/n),lo=lo,hi=hi))
    return rows,comparisons


def benchmark(methods, data):
    rows=[]
    usable = min(len(data[0]) // 256 * 256, 8192)
    for size,reps in [(1,600),(256,120)]:
        batches=[tuple(x[i:i+size] for x in data[:3]) for i in range(0,usable,size)]
        for name,fn in methods.items():
            if '/' in name and not name.endswith('/2'):
                continue
            for i in range(30):
                fn(*batches[i%len(batches)])
            times=[]
            for i in range(reps):
                args=batches[i%len(batches)]
                start=time.perf_counter_ns()
                bit_flags(fn(*args))
                times.append((time.perf_counter_ns()-start)/1000)
            median=float(np.median(times))
            rows.append(dict(method=name,batch=size,repeats=reps,warmup=30,median_us=median,
                             p95_us=float(np.percentile(times,95)),vectors_per_s=size*1e6/median))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--quick',action='store_true',help='Small run written to results_quick')
    p.add_argument('--dataset',type=Path,default=DATA_DIR,help='Folder with Sionna PHY NPZ shards')
    p.add_argument('--out',type=Path,help='Directory for experiment results')
    p.add_argument('--timing-only',action='store_true',
                   help='Re-measure speed with the saved models and rewrite timing.csv only')
    args=p.parse_args()
    out=args.out or ROOT/('results_quick' if args.quick else 'results')
    manifest=read_manifest(args.dataset)
    files={f['path']:f for f in manifest['files']}
    out.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(2)
    torch.manual_seed(2)
    verify_model()
    ntrain,nval,ntest,epochs=(2000,500,1000,2) if args.quick else (
        files['train_clean.npz']['rows'],files['validation_clean.npz']['rows'],
        files[test_path(0.,0.,0)]['rows'],MAX_EPOCHS)
    if (files['train_mixed.npz']['rows'] < ntrain or files['validation_mixed.npz']['rows'] < nval or
        any(f['rows'] < ntest if args.quick else f['rows'] != ntest for f in files.values() if f['split']=='test')):
        p.error('The dataset shards have inconsistent sample counts.')
    clean,val,mixed,mixed_val=(tuple(v[:count] for v in detector_data(args.dataset/f'{name}.npz'))
                               for name,count in zip(BASES,(ntrain,nval,ntrain,nval)))
    methods={'ZF':zf,'MMSE':mmse,'Exhaustive':ml}
    if args.timing_only:
        saved=json.loads((out/'training.json').read_text(encoding='utf8'))
        for name,row in (saved['fixed']|saved['learned']).items():
            methods[name]=get_fn(row['coefficients'])
        timing=benchmark(methods,detector_data(args.dataset/test_path(0.,.05,10)))
        with (out/'timing.csv').open('w',encoding='utf8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(timing[0])); writer.writeheader(); writer.writerows(timing)
        print('Timing rewritten',[(r['method'],r['batch'],round(r['median_us'],1)) for r in timing],flush=True)
        return
    fit={'fixed':{},'learned':{}}
    for layers in (5,10):
        name=f'Fixed-{layers}'
        coeff, grid=tune_fixed(val,layers)
        fit['fixed'][name]=dict(coefficients=coeff,grid=grid)
        methods[name]=get_fn(coeff)
    for name,layers,train_set,val_set in [('M1-5',5,clean,val),('M1-10',10,clean,val),('M1-mixed',5,mixed,mixed_val)]:
        for seed in SEEDS:
            coeff,info=train(train_set,val_set,layers,seed,epochs)
            key=f'{name}/{seed}'
            fit['learned'][key]=info
            methods[key]=get_fn(coeff)
            print(key,'best epoch',info['best_epoch'],'of',info['epochs_run'],'validation BER',info['best_ber'],flush=True)
    (out/'training.json').write_text(json.dumps(fit,indent=2),encoding='utf8')
    rows=[]; comparisons=[]
    for i,(rho,nmse,snr) in enumerate((r,e,s) for r,e in SCENARIOS for s in SNRS):
        rel=test_path(rho,nmse,snr)
        seed=files[rel]['seed']
        batch=tuple(v[:ntest] for v in detector_data(args.dataset/rel))
        r,c=test_condition(methods,batch,rho,nmse,snr,seed)
        rows.extend(r); comparisons.extend(c)
        print(f'Test {i+1}/35 | rho={rho} NMSE={nmse} Eb/N0={snr}',flush=True)
    timing=benchmark(methods,detector_data(args.dataset/test_path(0.,.05,10)))
    for name,data in [('metrics',rows),('paired',comparisons),('timing',timing)]:
        with (out/f'{name}.csv').open('w',encoding='utf8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0])); writer.writeheader(); writer.writerows(data)
    summary=dict(train_each=ntrain,val_each=nval,test_per_condition=ntest,test_conditions=35,
                 test_total=35*ntest,max_epochs=epochs,seeds=SEEDS,
                 optimizer='Adam',learning_rate=LEARNING_RATE,halve_every_epochs=HALVE_EVERY,
                 patience_epochs=PATIENCE,batch_size=256,fixed_grid=dict(step=STEP_GRID,slope=SLOPE_GRID),
                 dataset_id=manifest['dataset_id'],simulator=manifest['simulator'],
                 manifest_sha256=hashlib.sha256((args.dataset/'manifest.json').read_bytes()).hexdigest(),
                 train_seed=files['train_clean.npz']['seed'],val_seed=files['validation_clean.npz']['seed'],
                 mixed_train_seed=files['train_mixed.npz']['seed'],mixed_val_seed=files['validation_mixed.npz']['seed'],
                 test_seed_start=files[test_path(0.,0.,0)]['seed'],timing_shard=test_path(0.,.05,10),
                 torch=torch.__version__,numpy=np.__version__,python=platform.python_version(),
                 processor=platform.processor(),timing_threads=1,training_threads=2,
                 verified=['identity channel all 256 vectors','independent float64 exhaustive search','Torch and NumPy unfolding agree'])
    (out/'protocol.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print('Finished',summary,flush=True)


if __name__=='__main__':
    main()
