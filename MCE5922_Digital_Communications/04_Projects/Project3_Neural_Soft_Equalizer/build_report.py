"""Render the report and all of its figures from the experiment CSV files."""

import argparse
import csv
from html import escape
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from experiment import CLAIMS, GRID


INK = "#172c3c"
ACCENT = "#125e68"
MUTED = "#475b68"
FIG_WIDTH = 500
FILENAME = "MCE5922_Project3_226010036_Luo_Xi_report.pdf"

fonts = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
for name, fname in [("Body", "DejaVuSans.ttf"), ("Bold", "DejaVuSans-Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(fonts / fname)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Bold")

STYLES = {
    "title": ParagraphStyle("title", fontName="Bold", fontSize=24, leading=29, textColor=INK, spaceAfter=9),
    "subtitle": ParagraphStyle("subtitle", fontName="Body", fontSize=11, leading=16, textColor=MUTED, spaceAfter=10),
    "section": ParagraphStyle("section", fontName="Bold", fontSize=17, leading=22, textColor=INK, spaceAfter=9),
    "sub": ParagraphStyle("sub", fontName="Bold", fontSize=10.6, leading=15, textColor=ACCENT, spaceBefore=7, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Body", fontSize=9.35, leading=14, textColor=INK, spaceAfter=7),
    "caption": ParagraphStyle("caption", fontName="Body", fontSize=8.1, leading=11.4, textColor=MUTED, spaceAfter=7),
    "table": ParagraphStyle("table", fontName="Body", fontSize=8.25, leading=11.4, textColor=INK),
    "th": ParagraphStyle("th", fontName="Bold", fontSize=8.25, leading=11.4, textColor=colors.white),
    "eq": ParagraphStyle("eq", fontName="Body", fontSize=9.5, leading=15, textColor=INK, leftIndent=11, spaceAfter=7),
}


def P(s, style="body"):
    return Paragraph(s, STYLES[style])


def sub(s):
    return P(s, "sub")


def tab(rows, widths):
    flow = Table([[P(str(v), "th" if i == 0 else "table") for v in row]
                  for i, row in enumerate(rows)], colWidths=widths, repeatRows=1, hAlign="LEFT")
    flow.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(INK)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef4f4")]),
        ("LINEBELOW", (0, -1), (-1, -1), .5, colors.HexColor("#c9d7da")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return flow


def read(out, filename):
    with (out / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def get(rows, key, value, method):
    return next(r for r in rows if str(r[key]) == str(value) and r["method"] == method)


def ber(r):
    return f"{float(r['ber']):.3g}"


def percent(r):
    return f"{100 * float(r['ber']):.2f}%"


def nll(r):
    return f"{float(r['nll']):.5f}"


def counts(r):
    return f"{int(r['errors']):,} / {int(r['symbols']):,}"


AB = ("MMSE", "Viterbi", "BCJR", "MLP", "MLP + taps/noise")
C = ("C1 LS+BCJR", "C2 marginal", "Known-tap BCJR")


def make_plot(out, name, rows, methods, *, field="ber", key="snr_db", xvals=GRID):
    fig, ax = plt.subplots(figsize=(7, 2.6), layout="constrained")
    styles = [
        ("#a74517", "^", "-"), ("#3b5998", "s", "--"), ("#087b77", "o", "-."),
        ("#806300", "D", ":"), ("#713f8a", "x", "--"),
    ]
    for method, (color, mark, line) in zip(methods, styles):
        series = [float(get(rows, key, x, method)[field]) for x in xvals]
        if field == "ber" and min(series) <= 0:
            raise ValueError("A zero-error point needs an explicit marker and limit policy")
        ax.plot(xvals, series, color=color, marker=mark, linestyle=line, label=method,
                linewidth=1.65, markersize=4.8, markerfacecolor="white")
    ax.set(xlabel="Pilot symbols per block" if key == "pilots" else r"$E_b/N_0$ (dB)",
           ylabel="BER (log scale)" if field == "ber" else "NLL (nats / symbol)")
    if field == "ber":
        ax.set_yscale("log")
    ax.set_xticks(xvals)
    ax.grid(lw=0.55, color="#d4e1e4")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
    ax.legend(fontsize=7.9, ncols=2 if len(methods) > 3 else 1,
              framealpha=.98, loc="lower left" if name == "ab_ber" else "upper right")
    fig.savefig(out / f"{name}.png", dpi=240, facecolor="white")
    plt.close(fig)
    return Image(str(out / f"{name}.png"), width=FIG_WIDTH, height=FIG_WIDTH*2.6/7)


def footer(c, doc):
    page_w, page_h = A4
    c.setFont("Body", 7.5)
    c.setFillColor(MUTED)
    c.drawString(46, page_h-26, "MCE5922   /   DIGITAL COMMUNICATIONS")
    c.drawString(46, 24, "Luo Xi  /  226010036")
    c.drawRightString(page_w-46, 24, f"Project 3   /   {doc.page}")
    c.setStrokeColor(colors.HexColor("#c9d7da"))
    c.line(46, page_h-32, page_w-46, page_h-32)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results"))
    parser.add_argument("--pdf-dir", type=Path, default=Path("output/pdf"))
    args = parser.parse_args()
    out = args.out
    args.pdf_dir.mkdir(parents=True, exist_ok=True)
    ab = read(out, "ab.csv")
    c = read(out, "c.csv")
    paired = read(out, "paired.csv")
    pilots = read(out, "pilot_ablation.csv")
    audit = read(out, "quadrature_audit.csv")
    d = read(out, "d.csv")
    checks = read(out, "verification.csv")
    train = read(out, "training.csv")
    mini = json.loads((out / "mini_example.json").read_text(encoding="utf-8"))
    fig_ab = make_plot(out, "ab_ber", ab, AB)
    fig_c = make_plot(out, "c_ber", c, C)
    fig_p = make_plot(out, "pilots_nll", pilots, C, field="nll", key="pilots", xvals=(4, 8, 32))
    dc = SimpleDocTemplate(str(args.pdf_dir / FILENAME), pagesize=A4,
                           leftMargin=45, rightMargin=45, topMargin=44, bottomMargin=38,
                           title="Project 3 | Pilot-aided soft equalization for ISI", author="Luo Xi",
                           invariant=True)

    s = [
        Spacer(1, 6),
        P("Pilot-aided soft<br/>equalization for ISI", "title"),
        P("Project 3  •  MCE5922 Digital Communications<br/><b>Luo Xi</b>  •  Student ID <b>226010036</b>", "subtitle"),
        P("1. Implementation", "section"),
        sub("Signal model and channel use"),
        P("The simulator generates 128 equiprobable independent symbols I ∈ {−1,+1} per test block. "
          "The first two symbols before each data block are known +1 guards (excluded from scoring). With x₀=1, "
          "the noiseless output is Iₖ+x₁Iₖ₋₁+x₂Iₖ₋₂. Add independent real Gaussian noise of variance "
          "σ²=0.5 × 10<super>−(E_b/N₀)_dB/10</super>, since E_b=1. The receiver sees exactly 128 data samples. "
          "No postamble samples are observed and the final trellis state is unconstrained."),
        sub("Part A • Classical receivers"),
        P("<b>Linear MMSE.</b> For symbol k, use up to nine samples from k−4 through k+4. "
          "Subtract the deterministic contribution of the two known guards. Let H be the convolution matrix "
          "restricted to the selected observation rows, with columns for the random data symbols. "
          "The covariance is HHᵀ+σ²I and the cross-covariance hₖ is column k of H. Solve "
          "(HHᵀ+σ²I)w=hₖ and slice the sign of wᵀ(y−offset). Trim the window at both edges."),
        P("<b>Viterbi and BCJR.</b> A state stores the preceding two signs. Each branch inserts a candidate sign "
          "and predicts a sample μ. Viterbi minimizes the sum of (y−μ)² and returns the best sequence. "
          "BCJR uses log branch weight −(y−μ)²/(2σ²)−log 2. Its forward pass starts at the known guard state "
          "and its backward pass starts with zero log weight for each possible final state. The symbol LLR is the log-sum "
          "for +1 branches minus the log-sum for −1 branches, including the forward and backward weights."),
        sub("Part B • Sliding-window MLP"),
        P("Zero-pad observations at both edges. The main MLP reads 15 samples (k−7 through k+7). "
          "A second MLP reads the same window plus x₁, x₂ and σ for a known-tap comparison. "
          "Both use hidden widths 64 and 48 with SiLU activations and a scalar logit z. "
          "The PMF in [−1,+1] order is [sigmoid(−z), sigmoid(z)] and the hard decision is the sign of z. "
          "The MLP is small enough to evaluate on a CPU and exposes the same PMF interface as BCJR."),
        P("Train by binary cross-entropy on simulated signs for 1,500 AdamW steps (learning rate 0.001, "
          "weight decay 0.0001). Each update draws 64 independent 64-symbol blocks, taking 16 randomly chosen "
          "windows per block. Draw echoes independently around (0.65, −0.45) with standard deviations "
          "(0.13, 0.12), and select the SNR uniformly from 0, 2, 4, 6, 8 dB for each block. "
          "Training, validation and test use separate random streams."),
        PageBreak(),
        P("1. Implementation (continued)", "section"),
        sub("Part C • Two receivers with the same pilots"),
        P("Each channel draws a new pair of independent echoes x₁ ∼ N(0,0.45²), x₂ ∼ N(0,0.32²). "
          "The pilot waveform repeats [−1,−1,+1,+1] after two +1 guards. The data segment has its own known "
          "2-symbol guard with observations excluded. Both receivers use the same pilot prefix and the same received data. "
          "For the pilot ablation, varying the prefix length leaves the data observations and the shared pilot samples unchanged."),
        P("<b>C1, LS plus BCJR.</b> Subtract the known leading tap contribution from pilot observations to form r. "
          "Each row of A holds the two previous pilot or guard signs. Solve min<sub>x</sub> ‖Ax−r‖² over the echoes, "
          "then run the Part A trellis with x̂=(1,x̂₁,x̂₂). The conditional PMF treats this estimate as fixed."),
        P("<b>C2, marginal BCJR.</b> Use the same r and A. Under the independent Gaussian echo prior with "
          "covariance D=diag(0.45²,0.32²), the pilot posterior is Gaussian with covariance "
          "Σ=(AᵀA/σ²+D<super>−1</super>)<super>−1</super> and mean m=ΣAᵀr/σ². "
          "Use a 5×5 Gauss-Hermite rule centered at m and scaled by the Cholesky factor of Σ. "
          "Run BCJR at each of the 25 candidate channels to obtain the symbol PMFs and the block likelihood."),
        P("ωⱼ ∝ qⱼ p(y<sub>d</sub> | xⱼ), &nbsp; &nbsp; p(Iₖ | y<sub>d</sub>, y<sub>p</sub>) ≈ Σⱼ ωⱼ p(Iₖ | y<sub>d</sub>, xⱼ)", "eq"),
        P("Here qⱼ is the quadrature weight under the pilot posterior and the ωⱼ sum to one. "
          "The data likelihood updates the weights using the same data supplied to C1. "
          "The receiver never sees the actual echo pair. Known-tap BCJR uses that pair as a reference. "
          "C2 costs 25 BCJR passes per block, compared with one BCJR pass and a small LS solve for C1. "
          "The finite grid approximates the integral, so results can depend on its resolution."),
        sub("Part D • Sensitivity to a mismatched echo prior"),
        P("At 4 dB with four pilots, evaluate both the nominal ensemble and a shifted ensemble with independent "
          "echo means (1.15, −0.82) and standard deviations (0.10, 0.08). Compare C1, nominal C2, "
          "and C2 with prior standard deviations multiplied by 2.5. The receivers still assume a zero prior mean. "
          "The known-tap reference tracks each ensemble's detection difficulty. The within-ensemble "
          "comparisons share all blocks. Changing the echo distribution also changes the ISI itself."),
        sub("Reproduction and AI disclosure"),
        P("The README specifies the CPU command, package versions, full seed schedule, tap laws and training settings. "
          "The command runs the actual receivers and generates all tables and plots from their outputs. "
          "ChatGPT/Codex was used for implementation, debugging, drafting the experiment design and claims, "
          "checking the verification calculations, analyzing results and producing the report."),
        PageBreak(),
        P("2. Verification", "section"),
        sub("Hand calculation • One BCJR symbol"),
        P("Take x=(1, 0.5, 0.25), the known state (+1,+1), y=1, σ²=1, and equal priors. "
          "There are two branches. With no future observation, both final states have the same backward weight. "
          "The common prior and Gaussian constants cancel in the log likelihood ratio."),
        tab([
            ["Input sign", "Predicted sample μ", "(y−μ)²", "−(y−μ)² / 2"],
            ["+1", "+1+0.5+0.25 = 1.75", "0.56250", "−0.28125"],
            ["−1", "−1+0.5+0.25 = −0.25", "1.56250", "−0.78125"],
        ], [85, 181, 105, 129]),
        Spacer(1, 7),
        P("Subtract the second log weight from the first: L=0.5. "
          "Normalize to obtain P(+1)=1/(1+exp(−0.5))=0.62245933 and P(−1)=0.37754067. "
          "The one-sample MMSE estimate also follows by hand: after subtracting offset 0.75, "
          "the residual is 0.25, and w=1/(1+1)=0.5 gives 0.125."),
        P(f"<b>Actual receiver output</b> &nbsp; L={mini['llr']:.8f}, "
          f"P(+1)={mini['p_plus']:.8f}, P(−1)={mini['p_minus']:.8f}. The first two rows of "
          "<i>verification.csv</i> compare these numbers with the calculation, and the same run checks the MMSE estimate."),
        tab([
            ["Failure to catch", "Executable check"],
            ["Reversed delay or wrong boundary", "Four noiseless samples with a nonzero prefix match [−.25, .75, −.75, .75]."],
            ["Wrong metric, APP sign or tap weights", "Enumerate all 16 paths for each of two channels. Compare Viterbi, BCJR probabilities and evidence. Compare the tap mixture with 32 joint hypotheses."],
            ["Wrong pilot indexing or LS", "Recover (1, .5, .25) from four clean pilots using the actual estimator. Vary only the transmitted pilot prefix supplied to it in the ablation."],
            ["Wrong training target or PMF", "Check [−1,+1] order in the hand example, normalize both neural PMFs at test time, and check cross-entropy on separate simulated validation blocks."],
        ], [145, 355]),
        Spacer(1, 7),
        P(f"All {len(checks)} numerical comparisons passed. The largest absolute discrepancy from the "
          f"hand or enumerated references was {max(float(x['max_abs_error']) for x in checks):.2e}. "
          f"The observation-only MLP validation NLL moved from {nll_from_trace(train, 'MLP', 0)} "
          f"to {nll_from_trace(train, 'MLP', 1500)} nats per symbol."),
        P("3. Claims", "section"),
    ]
    s.extend(P(f"<b>{i}.</b> {escape(claim)}") for i, claim in enumerate(CLAIMS, 1))
    s.extend([
        PageBreak(), P("4. Results", "section"),
        sub("E1 and E2 • Known taps (1, 0.65, −0.45)"),
        fig_ab,
        P("Figure 1. All methods use the identical 1,800 blocks per SNR. "
          "BER is also the symbol error rate for binary PAM. Positive points are plotted on a log scale.", "caption"),
        tab([["E_b/N₀ (dB)", "MMSE", "Viterbi", "BCJR", "MLP", "MLP + context"]]
            + [[str(db)] + [ber(get(ab, "snr_db", db, m)) for m in AB] for db in GRID],
            [85, 83, 83, 83, 83, 83]),
        Spacer(1, 5),
        tab([["NLL (nats/symbol)", "BCJR", "MLP", "MLP + taps/noise"]]
            + [[f"{db} dB"] + [nll(get(ab, "snr_db", db, m)) for m in ("BCJR", "MLP", "MLP + taps/noise")]
               for db in (2, 6)], [155, 100, 100, 145]),
        Spacer(1, 7),
        P(f"At 4 dB, MMSE gives {percent(get(ab,'snr_db',4,'MMSE'))} BER and BCJR gives "
          f"{percent(get(ab,'snr_db',4,'BCJR'))}. The sequence and symbol decisions are very close "
          "on this channel. The remaining MMSE errors are consistent with residual ISI and noise after a linear filter."),
        P("Both neural models improve only modestly on the MMSE BER. Their NLL stays well above BCJR's. "
          "The tap/noise inputs make little difference at 2 dB and give a small improvement at 6 dB. "
          "Adding those inputs alone does not account for the large remaining gap. One possibility is that "
          "this compact MLP and its cross-entropy training do not learn the trellis's sequence constraints."),
        P(f"At 8 dB, each trellis receiver sees {counts(get(ab,'snr_db',8,'BCJR'))} errors. "
          f"At 6 dB, BCJR sees {counts(get(ab,'snr_db',6,'BCJR'))}. "
          "The high-SNR endpoint is too sparse to resolve a difference between them.", "caption"),
        PageBreak(), P("4. Results (continued)", "section"),
        sub("E3 • Unknown taps with eight shared pilot symbols"),
        fig_c,
        P("Figure 2. Each method decodes the same 840 data blocks (107,520 data symbols) at each SNR. "
          "The known-tap reference has extra channel information. All BER points are positive.", "caption"),
        tab([["E_b/N₀ (dB)", "C1 BER (errors)", "C2 BER (errors)", "Known-tap BER (errors)"]]
            + [[str(db)] + [f"{ber(r)} ({int(r['errors']):,})" for r in [get(c,"snr_db",db,m) for m in C]]
               for db in GRID], [85, 133, 133, 149]),
        Spacer(1, 5),
        tab([["NLL (nats/symbol)", "C1", "C2", "Known-tap BCJR"]]
            + [[f"{db} dB"] + [nll(get(c,"snr_db",db,m)) for m in C] for db in (2, 6)], [155, 100, 100, 145]),
        Spacer(1, 7),
    ])
    diff = next(r for r in paired if r["snr_db"] == "4")
    s.extend([
        P(f"At 4 dB, C2 removes {100*abs(float(diff['ber_delta'])):.2f} percentage points of BER relative to C1. "
          f"The 95% paired block bootstrap interval for C2−C1 is "
          f"[{100*float(diff['ber_low']):.2f}, {100*float(diff['ber_high']):.2f}] percentage points. "
          f"The NLL change is {float(diff['nll_delta']):.4f} nats/symbol "
          f"(interval [{float(diff['nll_low']):.4f}, {float(diff['nll_high']):.4f}]). "
          "These intervals resample 840 entire blocks with replacement 1,200 times."),
        P(f"At 6 dB the reference records {int(get(c,'snr_db',6,C[2])['errors'])} errors and C2 records "
          f"{int(get(c,'snr_db',6,C[1])['errors'])}. All 8 dB rows have small error counts. "
          "Treat their separation as descriptive, especially against the known-tap reference.", "caption"),
        PageBreak(), P("4. Results (continued)", "section"),
        sub("E3 • Pilot-length ablation at 4 dB"),
        fig_p,
        P("Figure 3. Lower NLL means greater probability assigned to the true signs on average. "
          "The data block and noise remain fixed across pilot lengths. The known-tap curve is flat by construction.", "caption"),
        tab([["Pilot symbols", "C1 BER / NLL", "C2 BER / NLL", "Known-tap BER / NLL"]]
            + [[str(k)] + [f"{percent(r)} / {nll(r)}" for r in [get(pilots,"pilots",k,m) for m in C]]
               for k in (4, 8, 32)], [90, 130, 130, 150]),
        Spacer(1, 7),
        P("With four pilots, C1 assigns considerably less probability to the correct data signs. "
          "As the pilot length increases, its NLL falls and the gap to C2 contracts. "
          f"On a deterministic 160-block subset at eight pilots, refining C2 from 25 to 81 "
          f"nodes changes the errors from {audit[0]['errors']} to {audit[1]['errors']} and the NLL "
          f"from {nll(audit[0])} to {nll(audit[1])}. This quantifies one limit of the finite grid."),
        sub("E4 • How good is the plug-in receiver?"),
        P(f"At 4 dB and eight pilots, C1 achieves {percent(get(c,'snr_db',4,C[0]))} BER, versus "
          f"{percent(get(c,'snr_db',4,C[2]))} for the known-tap reference. C2 reaches "
          f"{percent(get(c,'snr_db',4,C[1]))} and improves NLL at both reported SNRs. "
          "C1 is more competitive with 32 pilots. The alternative improves both measured metrics "
          "with short pilots, at the cost of evaluating 25 trellises. "
          "E1 shows why the known-tap trellis is a strong reference for this type of ISI, "
          "and E2 shows the observed soft-output gap that remains with a small learned window."),
        PageBreak(), P("4. Results (continued)", "section"),
        sub("E5 • Part D, prior mismatch"),
        P("The pre-stated hypothesis was that the marginal receiver could lose its edge under a substantial prior shift "
          "and that widening the prior could recover soft accuracy. Each ensemble uses 640 shared blocks, 128 data "
          "symbols per block, four pilots and 4 dB."),
        tab([["Echo law", "Method", "Errors / 81,920", "BER", "NLL (nats/symbol)"]]
            + [[law, m, f"{int(get(d,'experiment',law,m)['errors']):,}", ber(get(d,'experiment',law,m)),
                nll(get(d,'experiment',law,m))]
               for law in ("Nominal","Shifted") for m in (*C, "C2 wide prior")],
            [74, 144, 96, 78, 108]),
        Spacer(1, 8),
        P("In this shift, the nominal C2 keeps its advantage over C1. Widening its assumed prior "
          "slightly worsens NLL in both ensembles. Thus the proposed NLL recovery is unsupported here. "
          "The shifted channels also yield fewer errors under known-tap BCJR. Absolute BER differences across "
          "the two ensembles therefore combine a change in the channel with a change in how well the prior fits. "
          "Within the shifted ensemble the 21 versus 24 C2 error counts are too small to establish a hard-decision benefit "
          "from the wider prior, and the wide-prior and reference values are similarly close."),
        P("5. Conclusion", "section"),
        P("With a short pilot, the LS estimate can give a poor channel model for the entire frame. "
          "Accounting for tap uncertainty improves the soft probabilities and hard decisions on the nominal ensemble "
          "and remains helpful on the tested shift. Longer pilots substantially improve C1 and reduce the difference. "
          "The small MLP's BER improves on the linear equalizer, but its NLL remains far from the matched BCJR."),
        P("For a modem, the next step is to estimate the distribution of tap errors on real packets and evaluate whether "
          "the NLL improvement reduces decoded frame errors with a fixed outer FEC code. A practical version of C2 "
          "could adapt the number of candidates to pilot uncertainty and stop spending work on blocks whose "
          "posterior is already concentrated. These runs use binary PAM, known guards, white noise and two echoes, "
          "so they leave performance under longer delay spreads and synchronization errors open."),
        P("Source: MCE5922 Project 3 brief, <i>Pilot-aided soft equalization for ISI</i>. "
          "The experiment driver and README accompany this report.", "caption"),
    ])
    dc.build(s, onFirstPage=footer, onLaterPages=footer)
    print(args.pdf_dir / FILENAME)


def nll_from_trace(rows, method, step):
    return f"{float(get(rows,'step',step,method)['validation_nll']):.5f}"


if __name__ == "__main__":
    main()
