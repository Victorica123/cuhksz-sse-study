# MCE5922 Project 3 | Pilot-aided soft equalization for ISI

Luo Xi · 226010036 · MCE5922 Digital Communications

## Reproduce the entire report on CPU

Use Python 3.12 on x86-64 Windows or Linux. In this directory, with your Python
environment active, run:

```sh
python -m pip install -r requirements.txt
python run_project.py
```

The second command runs the verification calculations, trains both networks
from scratch, runs all E1–E5 trials, generates the CSV data and figures in
`results/`, and builds
`output/pdf/MCE5922_Project3_226010036_Luo_Xi_report.pdf`. No external
datasets, pretrained models, GPU, or course radio library are required.
The published command uses deterministic PyTorch CPU operations, two
intra-op threads, one inter-op thread, and single-thread BLAS. Numeric
roundoff can vary between CPU platforms.

## Receiver and validation map

- `receivers.py`: causal convolution, nine-sample linear MMSE (shorter at
  the edges), Viterbi, log-domain BCJR, least-squares pilot estimator,
  Gaussian pilot posterior, and likelihood-weighted tap integration.
- `experiment.py`: fixed simulation plan, executable reference checks,
  PyTorch window MLPs, paired experimental evaluation and CSV export.
- `build_report.py`: reads the measured outputs and regenerates each table
  and figure in the PDF. `run_project.py` is the single entry point.

The one-symbol hand table checks the actual BCJR and linear MMSE
functions. Other checks use independent exhaustive enumeration to verify
Viterbi's sequence, BCJR's bit posterior and the marginal data likelihood,
then compare the mixture with a 32-hypothesis joint enumeration. The
pilot estimator is checked on a noiseless, full-rank four-pilot example.

## Link and comparison settings

The received data use real binary PAM with IID equiprobable signs. Each
128-symbol test block has two known prior signs (+1,+1) and a free final
state. There is no observed postamble. E_b=1 with discrete noise variance
`0.5*10**(-db/10)`. x0=1 and the channel has two echoes. Metrics count
only data symbols. BER is errors / data symbols. NLL is the natural-log
loss per true sign, computed stably from the APP log odds in [+1] over
[−1] convention. Negative signs map to label 0.

E3 and E5 use a separate pilot segment with its own (+1,+1) prefix. That
segment and the data segment share a channel realization and have
independent noise. The pilot sequence repeats `[-1,-1,+1,+1]` eight times.
All receivers in a row share the same data and pilot observations.
Ablation uses prefixes of this single realization, leaving the data
segment and both known guards fixed. C1 estimates only x1 and x2 from the
retained pilots. C2 uses a zero-mean Gaussian prior, a 5×5
Gauss-Hermite rule over the posterior given pilots, and updates the
quadrature weights with the data-block likelihood. The known-tap
reference uses the simulated x and shares the data observations.

| Trial | SNR / pilots | Blocks per point | Tap law |
|---|---|---:|---|
| E1–E2 | 0, 2, 4, 6, 8 dB | 1,800 | fixed (1, 0.65, −0.45) |
| E3 curve | same SNR grid, 8 pilots | 840 | x1 ~ N(0,0.45²), x2 ~ N(0,0.32²), independent |
| E3 ablation | 4 dB, 4 / 8 / 32 pilots | 840 (same blocks as E3 at 4 dB) | same as E3 |
| E3 quadrature audit | 4 dB, 8 pilots, 5×5 vs 9×9 nodes | first 160 at 4 dB | same as E3 |
| E5 Part D | 4 dB, 4 pilots | 640 per law | nominal E3 law, or independent N(1.15,0.10²) and N(−0.82,0.08²) |

Part D also evaluates an assumed prior with standard deviations multiplied
by 2.5 under each echo law. Both assumed prior means stay zero. The paired
bootstrap uses 1,200 resamples of entire blocks at each E3 SNR.

## Seeds and training

All simulation streams use NumPy `default_rng` (PCG64). The index i follows
the SNR grid in table order, starting at zero.

| Operation | Seed |
|---|---|
| E1/E2 data and AWGN | 592310 + 2i, 592311 + 2i |
| E3 taps, data, data AWGN, pilot AWGN | 592330 + 4i and the following three integers |
| E5 taps, data, data AWGN, pilot AWGN | 592380 through 592383; reused under both laws |
| Paired block bootstrap | 592396 |
| Observation MLP / context MLP initialization | PyTorch 592301 / 592302 |
| Training blocks / validation blocks | NumPy 592302 / 592303 |

Each AdamW update draws 64 blocks of 64 symbols. Draw echoes independently
from N(0.65,0.13²) and N(−0.45,0.12²), and draw one SNR per block
uniformly from the grid. Randomly select 16 centers per block with
replacement (1,024 windows per update). Zero-pad each window at its edges,
with W=7 on each side. An auxiliary model adds the true echoes and σ as
inputs. Both models have hidden widths 64 and 48, SiLU activations, one
logit, and sigmoid probability output. Train 1,500 steps with binary
cross-entropy, AdamW learning rate 0.001 and weight decay 0.0001. Evaluate
training progress on the same independently drawn 8,192-window
validation set for each model, without using it to select a checkpoint.
Use the final weights at test time.

## Outputs

`ab.csv` contains E1/E2. `c.csv`, `paired.csv`,
`pilot_ablation.csv`, and `quadrature_audit.csv` contain E3 and the
evidence discussed in E4. `d.csv` contains E5. `verification.csv`,
`mini_example.json`, and `training.csv` record the verification and
validation checks. The three PNG figures and two optional weight files
are saved beside the data. The experiment recreates all of these from
the fixed configuration above.

AI use is disclosed in the report, including ChatGPT/Codex assistance
with experiment design, code, verification, analysis, and drafting.
