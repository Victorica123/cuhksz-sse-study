from __future__ import annotations

import csv
import math
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
OUTPUT = ROOT / "output" / "pdf" / "MCE5922_Project2_226010036_Luo_Xi_report.pdf"


def register_fonts() -> tuple[str, str, str]:
    regular = Path("C:/Windows/Fonts/cambria.ttc")
    bold = Path("C:/Windows/Fonts/cambriab.ttf")
    italic = Path("C:/Windows/Fonts/cambriai.ttf")
    if regular.exists() and bold.exists() and italic.exists():
        pdfmetrics.registerFont(TTFont("CambriaBody", str(regular), subfontIndex=0))
        pdfmetrics.registerFont(TTFont("CambriaBold", str(bold)))
        pdfmetrics.registerFont(TTFont("CambriaItalic", str(italic)))
        pdfmetrics.registerFontFamily(
            "CambriaBody", normal="CambriaBody", bold="CambriaBold",
            italic="CambriaItalic", boldItalic="CambriaBold",
        )
        return "CambriaBody", "CambriaBold", "CambriaItalic"
    return "Times-Roman", "Times-Bold", "Times-Italic"


BODY_FONT, BOLD_FONT, ITALIC_FONT = register_fonts()
NAVY = colors.HexColor("#17324D")
BLUE = colors.HexColor("#1769AA")
TEAL = colors.HexColor("#21865B")
RED = colors.HexColor("#D04A35")
MUTED = colors.HexColor("#586779")
PALE = colors.HexColor("#EEF4F8")
GOLD = colors.HexColor("#FFF5D9")
GRID = colors.HexColor("#D7E0E8")


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitle", fontName=BOLD_FONT, fontSize=23, leading=27,
    textColor=NAVY, alignment=TA_CENTER, spaceAfter=9,
))
styles.add(ParagraphStyle(
    name="CoverSub", fontName=BODY_FONT, fontSize=11, leading=15,
    textColor=MUTED, alignment=TA_CENTER, spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="SectionTitle", fontName=BOLD_FONT, fontSize=16, leading=19,
    textColor=NAVY, spaceBefore=2, spaceAfter=9,
))
styles.add(ParagraphStyle(
    name="SubTitle", fontName=BOLD_FONT, fontSize=11, leading=14,
    textColor=BLUE, spaceBefore=7, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="BodyText2", fontName=BODY_FONT, fontSize=9.0, leading=12.3,
    textColor=colors.HexColor("#202A35"), spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="SmallText", fontName=BODY_FONT, fontSize=7.7, leading=10,
    textColor=colors.HexColor("#263442"), spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="Caption", fontName=ITALIC_FONT, fontSize=7.8, leading=10,
    textColor=MUTED, spaceBefore=2, spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="Callout", fontName=BODY_FONT, fontSize=8.2, leading=11.2,
    textColor=colors.HexColor("#3B3525"), spaceAfter=0,
))
styles.add(ParagraphStyle(
    name="TableHead", fontName=BOLD_FONT, fontSize=7.3, leading=9,
    textColor=colors.white, alignment=TA_LEFT,
))
styles.add(ParagraphStyle(
    name="TableCell", fontName=BODY_FONT, fontSize=7.2, leading=9,
    textColor=colors.HexColor("#202A35"),
))
styles.add(ParagraphStyle(
    name="TableCellSmall", fontName=BODY_FONT, fontSize=6.7, leading=8.2,
    textColor=colors.HexColor("#202A35"),
))


def read_csv(name: str) -> list[dict[str, str]]:
    with (RESULTS / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def P(text: str, style: str = "BodyText2") -> Paragraph:
    return Paragraph(text, styles[style])


def make_table(rows: list[list[str]], widths: list[float], small: bool = False) -> Table:
    cell_style = "TableCellSmall" if small else "TableCell"
    data = []
    for ri, row in enumerate(rows):
        sty = "TableHead" if ri == 0 else cell_style
        data.append([Paragraph(str(v), styles[sty]) for v in row])
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
    ]))
    return t


class LogChart(Flowable):
    def __init__(self, title: str, xlabel: str, series: list[tuple[str, list[tuple[float, float]]]],
                 xmin: float, xmax: float, width: float = 500, height: float = 152,
                 denom_floor: float = 400_000):
        super().__init__()
        self.width = width
        self.height = height
        self.title = title
        self.xlabel = xlabel
        self.series = series
        self.xmin = xmin
        self.xmax = xmax
        self.floor = 0.5 / denom_floor

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        left, right, top_margin, bottom = 46, 12, 25, 28
        plot_top = h-top_margin
        pw, ph = w-left-right, plot_top-bottom
        ymin, ymax = 1e-5, 1.0
        sx = lambda x: left + (x-self.xmin)/(self.xmax-self.xmin)*pw
        sy = lambda y: bottom + (math.log10(max(ymin, min(ymax, y)))-math.log10(ymin))/(math.log10(ymax)-math.log10(ymin))*ph
        c.setFont(BOLD_FONT, 9.1)
        c.setFillColor(NAVY)
        c.drawCentredString(w/2, h-11, self.title)
        for i in range(6):
            val = 10**(-i)
            yy = sy(val)
            c.setStrokeColor(GRID)
            c.setLineWidth(0.45)
            c.line(left, yy, w-right, yy)
            c.setFont(BODY_FONT, 6.8)
            c.setFillColor(MUTED)
            c.drawRightString(left-5, yy-2.2, f"1e-{i}" if i else "1")
        for i in range(7):
            x = self.xmin + (self.xmax-self.xmin)*i/6
            xx = sx(x)
            c.setStrokeColor(GRID)
            c.line(xx, bottom, xx, plot_top)
            c.setFont(BODY_FONT, 6.6)
            c.setFillColor(MUTED)
            digits = 2 if self.xmax-self.xmin < 0.5 else 1
            c.drawCentredString(xx, bottom-10, f"{x:.{digits}f}")
        c.setStrokeColor(NAVY)
        c.setLineWidth(0.8)
        c.line(left, bottom, left, plot_top)
        c.line(left, bottom, w-right, bottom)
        c.saveState()
        c.translate(9, bottom+ph/2)
        c.rotate(90)
        c.setFont(BODY_FONT, 7.3)
        c.setFillColor(NAVY)
        c.drawCentredString(0, 0, "BER (log scale)")
        c.restoreState()
        c.setFont(BODY_FONT, 7.2)
        c.setFillColor(NAVY)
        c.drawCentredString(left+pw/2, 4, self.xlabel)
        palette = [BLUE, RED, TEAL, colors.HexColor("#8054A6")]
        legend_x = left + 3
        for si, (name, values) in enumerate(self.series):
            color = palette[si % len(palette)]
            pts = [(sx(x), sy(max(self.floor, y))) for x, y in values]
            c.setStrokeColor(color)
            c.setFillColor(color)
            c.setLineWidth(1.45)
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                c.line(x0, y0, x1, y1)
            for x, y in pts:
                c.circle(x, y, 2.1, stroke=0, fill=1)
            c.line(legend_x, h-22, legend_x+14, h-22)
            c.setFont(BODY_FONT, 6.7)
            c.drawString(legend_x+17, h-24.5, name)
            legend_x += 17 + pdfmetrics.stringWidth(name, BODY_FONT, 6.7) + 18


def chart_series(rows: list[dict[str, str]], xcol: str, ycol: str) -> list[tuple[float, float]]:
    return [(float(r[xcol]), float(r[ycol])) for r in rows]


def on_page(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.5)
    canvas.line(42, height-29, width-42, height-29)
    canvas.setFont(BODY_FONT, 7.4)
    canvas.setFillColor(MUTED)
    canvas.drawString(42, height-23, "MCE5922 Digital Communications | Project 2")
    canvas.drawRightString(width-42, 20, f"Luo Xi | 226010036     {doc.page}")
    canvas.restoreState()


def main():
    e1 = read_csv("e1_bsc.csv")
    e2 = read_csv("e2_awgn.csv")
    e3 = read_csv("e3_rsc.csv")
    e3c = read_csv("e3c_prior.csv")
    e4a = read_csv("e4a_iterations.csv")
    e4b = read_csv("e4b_turbo.csv")
    e5 = read_csv("e5_logmap.csv")
    gain_values = dict(line.strip().split("=", 1) for line in (RESULTS / "coding_gain.txt").read_text(encoding="utf-8").splitlines())
    ga_db = 10 * math.log10(0.5 * 5)
    gain_gap_db = ga_db - float(gain_values["coding_gain_dB"])

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4,
        rightMargin=42, leftMargin=42, topMargin=40, bottomMargin=37,
        title="MCE5922 Project 2 - Verification Report",
        author="Luo Xi, 226010036",
    )
    story: list[Flowable] = []

    # Title and required first-page identity.
    story += [Spacer(1, 7), P("Project 2", "CoverTitle"),
              P("Convolutional Codes, BCJR, and Parallel Turbo Decoding", "CoverSub"),
              P("Luo Xi &nbsp;&nbsp;|&nbsp;&nbsp; Student ID 226010036 &nbsp;&nbsp;|&nbsp;&nbsp; Course MCE5922", "CoverSub"),
              Spacer(1, 8), P("1. Implementation", "SectionTitle")]
    story += [P("Part A - feedforward (5,7) encoder and Viterbi", "SubTitle"),
              P("The register state is s=(s1,s2)=(u[t-1],u[t-2]), with four states. For input u, the output pair is v1=u XOR s2 and v2=u XOR s1 XOR s2; the next state is (u,s1). A block contains k information bits followed by two zero input tails, so the trellis starts and ends in state 00. The hard decoder uses Hamming branch distance. The soft decoder uses the squared Euclidean distance from each real sample to its BPSK branch symbol. At each time and next state, add-compare-select retains the lower-metric survivor and stores its predecessor.") ,
              P("Part B - RSC (1,5/7) and BCJR SISO", "SubTitle"),
              P("The recursive bit is r=u XOR s1 XOR s2, the systematic output is u, the parity output is p=r XOR s2, and the next state is (r,s1). Eliminating the register gives p(D)/u(D)=(1+D^2)/(1+D+D^2), matching the specified RSC. For each branch, gamma=0.5[(1-2u)(Lsys+La)+(1-2p)Lpar]. Alpha sums paths forward; beta sums paths backward. Log-MAP uses log-sum-exp, while max-log replaces each log-sum with a maximum. The APP LLR is log P(u=0|y)/P(u=1|y), so positive favors zero. The extrinsic output is Le=Lapp-La-Lsys; it removes the input prior and systematic channel evidence before the next decoder uses it.") ,
              P("The first page identifies the student, student number, and course. The next implementation page explains the turbo data flow and termination decision.", "Caption"), PageBreak()]

    story += [P("1. Implementation (continued)", "SectionTitle"),
              P("Part C - parallel turbo system", "SubTitle"),
              P("Two copies of the Part B RSC encoder transmit the common systematic information stream and two parity streams. A fixed length-400 permutation is generated with seed 59224015. The convention is pi[j]=original index, so encoder 2 receives u2[j]=u[pi[j]]. The data portion sends one systematic copy only. Decoder 1 and decoder 2 reuse the Part B BCJR module. Decoder 1 starts with La1=0. Its Le is interleaved into decoder 2; decoder 2's Le is deinterleaved for the next pass. The final decision uses the decoder-2 APP, mapped back to original order.") ,
              P("Encoder 2 termination policy and BCJR boundary", "SubTitle"),
              P("Both constituent encoders are terminated to state 00 with two state-dependent tail inputs. At each tail step, feed u=s1 XOR s2; this makes r=0. Recompute that rule using the updated state for the second tail. Encoder 1 and encoder 2 follow different states after interleaving, so their two tail inputs and transmitted systematic/parity tail symbols are formed separately. This costs four extra channel symbols per encoder, eight per turbo block; at k=400 the transmitted block has 3k+8=1208 symbols. The BCJR trellis for each component includes its own two received tail pairs and ends with beta_T(00)=0 and beta_T(s)=-infinity for s!=00. This known end state matches the encoder and the transmitted tail observations. It also avoids an approximate open-end beta. The small rate penalty is negligible for k=400 and gives an exact finite-block boundary.") ,
              P("Channel and reproducibility", "SubTitle"),
              P("All real-AWGN channels use the pinned course simulator <i>sim-radio</i> (revision 1e037e64ea21835b6b1030dee749327b12564271) via <i>SimulatedRadio::awgn_loopback(RateConfig::symbol_spaced(1_000_000.0), N0, seed)</i> with equal-length <i>write</i> and <i>read</i> blocks. With Eb=1, gamma=10^(Eb/N0_dB/10), and N0=1/gamma, each coded BPSK bit has energy Ec=R Eb and amplitude sqrt(R) on I (Q=0), while <i>sim-radio</i> adds i.i.d. N(0, N0/2) noise per coordinate; the exact channel LLR is 4 sqrt(R) gamma y. Capacity is checked at every point with C=0.5 log2(1+2R gamma); E1 uses Bernoulli flips on the BSC with C=1-H2(p). All operating points, block counts, and fixed seeds are documented in README.md and results/run_metadata.csv.") ,
              P("AI disclosure", "SubTitle"),
              P("Codex and Antigravity (Gemini) were used to translate the brief into an implementation plan, derive and code the encoders/decoders and <i>sim-radio</i> loopback harness, compare hand calculations with executable outputs, run the fixed-seed experiments, and format this report. Every numerical value below is generated directly by the Rust program.") , PageBreak()]

    # Verification section with all three required hand-worked examples.
    story += [P("2. Verification", "SectionTitle"),
              P("Part A hand example - terminated (5,7)", "SubTitle"),
              P("Use information input 10. The state path is 00 --1/11--> 10 --0/01--> 01 --0/11--> 00 --0/00--> 00, giving codeword 11 01 11 00. Flip one coded bit in the second pair, so the hard observation is 11 11 11 00. The true path has Hamming metric 1; its signed BPSK samples have squared Euclidean metric 4. Both decoders return information 10. The Rust output is in results/verification_examples.csv.") ,
              make_table([
                  ["Check", "Hand calculation", "Program output"],
                  ["Hard VA", "Hamming distance 1; final state 00", "decoded 10; metric 1"],
                  ["Soft VA", "one sign error at +/-1: squared distance 4", "decoded 10; metric 4.0000"],
              ], [90, 245, 175]),
              P("Part B hand example - RSC and BCJR", "SubTitle"),
              P("Use the single information bit 1 with its two tails 11. The state/output path is 00 --1/(sys 1,par 1)--> 10 --1/(1,0)--> 01 --1/(1,1)--> 00, so sys=111 and parity=101. Set Lsys=(-2,-2,-2), Lpar=(-2,+2,-2), and La=0; positive LLR favors zero. The two valid complete paths have branch log weights: input 0 with tails 00 gives -2+0-2=-4, while input 1 with tails 11 gives 2+2+2=6. Thus Lapp=log P(0)/P(1)=-4-6=-10, and Le=-10-0-(-2)=-8. The implementation returns the same values and decides bit 1.") ,
              make_table([
                  ["Complete input", "Tail bits", "Path log weight"],
                  ["0", "00", "-4"], ["1", "11", "6"],
                  ["Lapp = -4 - 6", "La = 0; Lsys = -2", "-10"],
                  ["Le = Lapp - La - Lsys", "decision from APP sign", "-8; bit 1"],
              ], [155, 200, 155]),
              P("Part C hand example - one turbo iteration", "SubTitle"),
              P("Use input 10 and pi=[1,0], hence encoder-2 input 01. With state-dependent tails, encoder 1 sends sys=1001, parity=1111 (tails 01); encoder 2 sends sys=0111, parity=0101 (tails 11). Set each transmitted bit's channel LLR to +8 for zero or -8 for one. Enumerating the four terminated paths of encoder 1 gives log scores for inputs 00, 01, 10, 11 of -16, -8, 32, -8. Log-MAP gives Lapp1 approximately (-40.000, 39.307) and Le1 approximately (-32.000, 31.307). Interleaving gives La2 approximately (31.307, -32.000). Decoder 2's four terminated path scores are -8.346, 63.653, -39.653, -15.654. Its APP in interleaved order is (79.307, -72.000), or (-72.000,79.307) in original order, so the final hard decision is 10.") ,
              make_table([
                  ["Mini-block item", "Paper result", "Code result"],
                  ["pi and encoder inputs", "pi=[1,0]; u1=10, u2=01", "same"],
                  ["Encoder 1 output", "sys 1001; parity 1111", "same"],
                  ["Encoder 2 output", "sys 0111; parity 0101", "same"],
                  ["One-pass APP / decision", "original-order APP (-72.000,79.307); 10", "(-71.9997,79.3069); 10"],
        ], [155, 185, 170]),
              P("Additional checks", "SubTitle"),
              P("The full checkout builds and passes <b>cargo test --locked</b> against the pinned <i>sim-radio</i> crate, along with <i>cargo fmt --all -- --check</i> and <i>cargo clippy --all-targets -- -D warnings</i>. Unit and integration tests verify the (5,7) output order and hard/soft Viterbi metrics, RSC state-dependent tails returning to state 00, BCJR APP/extrinsic arithmetic, turbo decoding with a nontrivial interleaver, and deterministic <i>SimulatedRadio::awgn_loopback</i> roundtrips.") ]

    story += [P("3. Claims", "SectionTitle"),
              P("Before looking at the BER results, the implementation predicts:") ,
              P("1. With the same (5,7) code and AWGN observations, soft Viterbi should outperform hard Viterbi because it keeps sample reliability. Every simulated channel point should satisfy C>R.") ,
              P("2. BCJR should return both APP and extrinsic LLRs; the extrinsic value should change when a nonzero prior is supplied. A hard/soft Viterbi output alone does not provide this SISO interface.") ,
              P("3. Iterating the two RSC decoders should lower turbo BER at a fixed operating point. Log-MAP and max-log should be close at higher SNR, with Log-MAP retaining the correction terms.") ,
              PageBreak(), P("4. Results", "SectionTitle"),
              P("E1 - hard Viterbi on BSC", "SubTitle"),
              P("Every selected crossover probability has BSC capacity above rate 1/2. The information-bit denominator is fixed at 200,000 per point; the two zero tails are not counted.") ,
              LogChart("E1 | (5,7) hard Viterbi on BSC", "BSC crossover probability p",
                       [("hard Viterbi", chart_series(e1, "p", "BER"))], 0.0, 0.11, denom_floor=200_000),
              P("Figure 1. Measured BER against BSC crossover probability.", "Caption"),
              make_table([["p", "C_BSC", "errors / info bits", "BER"]] + [
                  [f"{float(r['p']):.2f}", f"{float(r['C']):.4f}", f"{int(r['errors']):,} / {int(r['info_bits']):,}", f"{float(r['BER']):.6g}"] for r in e1
              ], [60, 80, 180, 190]),
              P("E2 - hard and soft Viterbi on real AWGN", "SubTitle"),
              P("The same Eb/N0 points and 1,200,000 information bits per point are used for all three curves. Uncoded BPSK is plotted from Q(sqrt(2 gamma)); the table also gives an independent uncoded simulation count. All AWGN capacities exceed R=1/2.") ,
              LogChart("E2 | (5,7) Viterbi on real AWGN", "Eb/N0 (dB)", [
                  ("uncoded theory", [(float(r["EbN0_dB"]),0.5*math.erfc(math.sqrt(10**(float(r["EbN0_dB"])/10)))) for r in e2]),
                  ("hard Viterbi", chart_series(e2,"EbN0_dB","hard_BER")),
                  ("soft Viterbi", chart_series(e2,"EbN0_dB","soft_BER")),
              ], 0.5, 5.5, denom_floor=400_000),
              P("Figure 2. The hard and soft decoders use the same noisy coded blocks.", "Caption"),
              make_table([["Eb/N0", "C", "uncoded theory", "uncoded MC", "hard VA", "soft VA"]] + [
                  [f"{float(r['EbN0_dB']):.1f}", f"{float(r['C']):.3f}",
                   f"{0.5*math.erfc(math.sqrt(10**(float(r['EbN0_dB'])/10))):.4g}", f"{float(r['uncoded_BER']):.4g}",
                   f"{float(r['hard_BER']):.4g}", f"{float(r['soft_BER']):.4g}"] for r in e2
              ], [48, 54, 90, 85, 80, 80]),
              P(f"At 1 dB, soft Viterbi BER is {float(e2[0]['soft_BER']):.4g} versus {float(e2[0]['hard_BER']):.4g} for hard Viterbi; at 5 dB the values are {float(e2[-1]['soft_BER']):.4g} and {float(e2[-1]['hard_BER']):.4g}. The soft curve reaches 1e-4 at {float(gain_values['soft_Viterbi_EbN0_dB']):.3f} dB by log-BER interpolation. Uncoded BPSK reaches 1e-4 at {float(gain_values['uncoded_EbN0_dB']):.3f} dB, giving a measured finite-target gain of {float(gain_values['coding_gain_dB']):.3f} dB. For the (5,7) code, d_free=5 and R=1/2, so the nominal soft asymptotic gain is 10log10(R d_free)={ga_db:.3f} dB; the measured target gain is about {gain_gap_db:.2f} dB lower. The nominal formula and this code's free distance are given in the convolutional-code chapter of <link href='https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/43162a4e10d73639903282f4dd58001b_chap9.pdf' color='#1769AA'>MIT 6.451 course notes, section 9.5</link>.", "SmallText"),
              PageBreak()]

    story += [P("4. Results (continued)", "SectionTitle"),
              P("E3 - BCJR on the RSC", "SubTitle"),
              P("E3a uses zero a priori LLR. E3b uses the same information frames and the (5,7) soft Viterbi output for comparison. Each point uses 600,000 information bits. Both code rates are 1/2 and every displayed point has capacity above 1/2.") ,
              LogChart("E3 | RSC BCJR and (5,7) soft Viterbi", "Eb/N0 (dB)", [
                  ("RSC BCJR", chart_series(e3,"EbN0_dB","bcjr_BER")),
                  ("(5,7) soft VA", chart_series(e3,"EbN0_dB","soft_viterbi_BER")),
              ], 0.5, 5.5, denom_floor=400_000),
              P("Figure 3. These are different codes, so the curves are a performance comparison rather than a decoder-only ablation.", "Caption"),
              make_table([["Eb/N0", "C", "BCJR errors / 600k", "BCJR BER", "soft VA BER"]] + [
                  [f"{float(r['EbN0_dB']):.1f}", f"{float(r['C']):.3f}", f"{int(r['bcjr_errors'])}", f"{float(r['bcjr_BER']):.4g}", f"{float(r['soft_viterbi_BER']):.4g}"] for r in e3
              ], [53, 55, 125, 90, 90]),
              P("On this run, the (5,7) code has lower BER than the single RSC at the measured points. That difference cannot be attributed to the decoder alone because the codes differ. The BCJR's main additional value here is its soft APP and extrinsic output, which supplies the interface that iterative decoding needs; Viterbi returns a best sequence only.") ,
              P("E3c - nonzero-prior interface check", "SubTitle"),
              P("For input 1011, finite channel LLR magnitude 2.6 and synthetic prior La=[1.4,-1.1,0.8,1.7] change the APP at every information position. This is a direct interface check, not a BER trial.") ,
              make_table([["t", "input", "La", "Lapp (La=0)", "Lapp (nonzero La)", "Le (nonzero La)"]] + [
                  [r["t"], r["input"], f"{float(r['La_nonzero']):.1f}", f"{float(r['Lapp_zero']):.4f}", f"{float(r['Lapp_nonzero']):.4f}", f"{float(r['Le_nonzero']):.4f}"] for r in e3c
              ], [40, 55, 55, 115, 125, 120]),
              PageBreak()]

    story += [P("4. Results (continued)", "SectionTitle"),
              P("E4a - turbo BER versus iteration", "SubTitle"),
              P("At 1 dB, C=0.4396 exceeds the turbo rate 1/3. The exact same 300 blocks and channel samples are decoded with iteration budgets 1, 2, 4, and 8.") ,
              LogChart("E4a | Turbo BER at 1 dB", "full turbo iterations", [("turbo", chart_series(e4a,"iterations","BER"))], 0, 9, denom_floor=120_000),
              P("Figure 4. BER falls at each measured iteration budget.", "Caption"),
              make_table([["iterations", "errors / 120,000", "BER"]] + [
                  [r["iterations"], f"{int(r['errors']):,} / {int(r['info_bits']):,}", f"{float(r['BER']):.5g}"] for r in e4a
              ], [100, 200, 210]),
              P(f"The BER falls from {float(e4a[0]['BER']):.3g} after one iteration to {float(e4a[-1]['BER']):.3g} after eight iterations, while the underlying <i>sim-radio</i> observations remain fixed.") ,
              P("E4b - turbo BER versus Eb/N0", "SubTitle"),
              P("The rate-1/3 turbo curve uses eight iterations and 640,000 information bits per point. Capacity remains above 1/3 from 0.5 dB (C=0.4029) through 1.5 dB (C=0.4787).") ,
              LogChart("E4b | Rate-1/3 turbo, 8 iterations", "Eb/N0 (dB)", [("turbo, 8 iterations", chart_series(e4b,"EbN0_dB","BER"))], 0.4, 1.6, denom_floor=640_000),
              P("Figure 5. The measured transition is concentrated around 0.9-1.5 dB.", "Caption"),
              make_table([["Eb/N0", "C", "errors / 640,000", "BER"]] + [
                  [f"{float(r['EbN0_dB']):.1f}", f"{float(r['C']):.4f}", f"{int(r['errors']):,} / {int(r['info_bits']):,}", f"{float(r['BER']):.5g}"] for r in e4b
              ], [65, 80, 190, 175]),
              P(f"The BER drops sharply from {float(e4b[0]['BER']):.3g} at 0.5 dB to {float(e4b[-1]['BER']):.3g} at 1.5 dB, showing a clear waterfall over this short range. The 1.5 dB endpoint has {int(e4b[-1]['errors']):,} information-bit errors, on the requested order of 100. No high-SNR error floor is established by this sweep; more blocks and higher SNR points would be needed to measure one. Compared verbally with E3, the turbo code has a lower rate (1/3 versus 1/2) and uses two constituent encoders plus iterative decoding, so the curves should not be read as a decoder-only comparison.") ,
              PageBreak()]

    story += [P("4. Results (continued)", "SectionTitle"),
              P("E5 - Log-MAP versus max-log BCJR (selected option 3)", "SubTitle"),
              P("Both algorithms decode the same terminated RSC frames and the same channel observations at each SNR. The only change is log-sum-exp versus maximum in the forward, backward, and APP recursions.") ,
              LogChart("E5 | Log-MAP versus max-log BCJR", "Eb/N0 (dB)", [
                  ("Log-MAP", [(float(r["EbN0_dB"]),float(r["BER"])) for r in e5 if r["algorithm"]=="Log-MAP"]),
                  ("max-log", [(float(r["EbN0_dB"]),float(r["BER"])) for r in e5 if r["algorithm"]=="max-log"]),
              ], 1.0, 3.5, denom_floor=200_000),
              P("Figure 6. Log-MAP and max-log remain close; Log-MAP is slightly lower in this sample.", "Caption"),
              make_table([["Eb/N0", "C", "method", "errors / 200,000", "BER"]] + [
                  [f"{float(r['EbN0_dB']):.1f}", f"{float(r['C']):.3f}", r["algorithm"], f"{int(r['errors']):,} / {int(r['info_bits']):,}", f"{float(r['BER']):.5g}"] for r in e5
              ], [55, 60, 100, 160, 135]),
              P(f"At 1.5 dB, Log-MAP gives {float(e5[0]['BER']):.5g} versus {float(e5[1]['BER']):.5g} for max-log. At 3 dB the values are {float(e5[2]['BER']):.5g} and {float(e5[3]['BER']):.5g}. The Jacobian correction term gives a small advantage at lower SNR while both methods converge closely at higher SNR.") ,
              P("5. Conclusion", "SectionTitle"),
              P("The measurements support the soft-information and iteration claims. For the same (5,7) <i>sim-radio</i> observations, soft Viterbi is clearly better than hard Viterbi. The BCJR mini-example confirms the APP sign convention and exact extrinsic subtraction; the nonzero-prior trial shows the APP changing as expected. On the turbo blocks, BER improves monotonically with each tested iteration budget, and the fixed permutation produces a visible waterfall over 0.5-1.5 dB.") ,
              P("The separate-code comparison in E3 favors the (5,7) soft Viterbi on these points, but it does not replace BCJR's role: iterative turbo decoding requires soft APP and extrinsic messages. Terminating Encoder 2 adds four tail channel symbols per frame and gives Decoder 2 an exact known zero-state beta boundary. All tests, fixed-seed <i>sim-radio</i> tables, figures, and this PDF are reproducibly generated from the command documented in README.md on branch project2.") ,
              P("AI tools used: Codex and Antigravity (Gemini). Asked to implement and check the encoders/decoders and sim-radio harness, construct hand-worked verification examples, run reproducible experiments, and format this report.", "SmallText"),
              ]

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(OUTPUT)


if __name__ == "__main__":
    main()
