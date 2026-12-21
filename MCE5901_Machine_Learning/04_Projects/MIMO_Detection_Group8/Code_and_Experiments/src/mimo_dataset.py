"""Read the MIMO dataset with NumPy only. Run as a script for a batch example."""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
DATASET_ID = 'MCE5901-SionnaPHY-MIMO4x4-QPSK-v1'
SNRS = (0, 5, 10, 15, 20)
SCENARIOS = ((0., 0.), (0., .01), (0., .05), (0., .10), (.3, 0.), (.6, 0.), (.9, 0.))
BASES = ('train_clean', 'validation_clean', 'train_mixed', 'validation_mixed')
INPUTS = ('H_hat', 'y', 'N0')
FIELDS = {
    'H_true': ('complex64', (4, 4)), 'H_hat': ('complex64', (4, 4)),
    'x': ('complex64', (4,)), 'y': ('complex64', (4,)), 'noise': ('complex64', (4,)),
    'bits': ('uint8', (4, 2)), 'N0': ('float32', ()), 'ebn0_db': ('float32', ()),
    'nmse': ('float32', ()), 'rho': ('float32', ()), 'sample_id': ('uint32', ()),
}


def test_path(rho, nmse, snr):
    return f'test/rho{round(rho * 100):02d}_nmse{round(nmse * 100):02d}_ebn0_{snr:02d}dB.npz'


def read_manifest(data_dir=DATA_DIR):
    file = Path(data_dir) / 'manifest.json'
    manifest = json.loads(file.read_text(encoding='utf-8'))
    if manifest['dataset_id'] != DATASET_ID:
        raise ValueError(f'Unexpected dataset in {file}')
    return manifest


def load_arrays(path, fields=(*INPUTS, 'bits'), limit=None):
    """Read selected numeric fields from one shard, optionally return a prefix."""
    with np.load(path, allow_pickle=False) as shard:
        return {name: shard[name][:limit] for name in fields}


def detector_data(path):
    a = load_arrays(path, (*INPUTS, 'x'))
    return a['H_hat'], a['y'], a['N0'], a['x']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA_DIR)
    parser.add_argument('--shard', default=test_path(0., .05, 10))
    args = parser.parse_args()
    manifest = read_manifest(args.data)
    if not any(f['path'] == args.shard for f in manifest['files']):
        parser.error('Choose a shard listed in manifest.json')
    batch = load_arrays(args.data / args.shard, limit=32)
    print(manifest['dataset_id'], args.shard)
    for name, array in batch.items():
        print(name, array.shape, array.dtype)
