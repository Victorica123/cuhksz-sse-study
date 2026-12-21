"""Render the five-section report; refuse to invent missing measurements."""
from pathlib import Path
import argparse
import csv
import math
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ROOT = Path(__file__).resolve().parents[1]
SCHEMES = [
    ('bpsk', 'Binary antipodal signaling', 2, 1, [0, 2, 4, 6]),
    ('qpsk', 'QPSK', 4, 2, [0, 2, 4, 6]),
    ('16qam', '16-QAM', 16, 4, [6, 8, 10, 12]),
    ('64qam', '64-QAM', 64, 6, [10, 12, 14, 16]),
]


def probability(m, k, db):
    gamma = 10 ** (db / 10)
    q = lambda x: .5 * math.erfc(x / math.sqrt(2))
    if m == 2:
        return q(math.sqrt(2 * gamma))
    axis = 2 * (1 - 1 / math.sqrt(m)) * q(math.sqrt(3 * k * gamma / (m - 1)))
    return 2 * axis - axis * axis


def block_length(m, k, snrs):
    return math.ceil(math.ceil(100 / probability(m, k, snrs[-1])) / m) * m


def read_csv(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def checked_results(data_dir):
    if not (data_dir / 'run_complete.txt').is_file():
        raise ValueError('No complete actual-course-radio results. Use --draft for a marked draft.')
    noise = read_csv(data_dir / 'noise_off.csv')
    traces = read_csv(data_dir / 'noise_off_samples.csv')
    metadata = read_csv(data_dir / 'run_metadata.csv')
    if len(noise) != 4 or len(traces) != 86 or len(metadata) != 16:
        raise ValueError('Incomplete noise-off checks, sample traces or run metadata.')
    tables = {}
    for ci, (name, _, m, k, snrs) in enumerate(SCHEMES):
        check = noise[ci]
        assert check['constellation'] == name
        assert int(check['symbols']) == m and int(check['bits']) == m*k
        assert int(check['bit_errors']) == 0
        assert abs(float(check['measured_es']) - 1) < 1e-12
        samples = [r for r in traces if r['constellation'] == name]
        assert len(samples) == m
        for row in samples:
            assert len(row['label']) == k
            assert abs(float(row['tx_i']) - float(row['rx_i'])) < 1e-12
            assert abs(float(row['tx_q']) - float(row['rx_q'])) < 1e-12
        for rule in ['ml', 'shifted']:
            rows = read_csv(data_dir / f'{name}_{rule}.csv')
            assert len(rows) == 4
            for ri, (row, db) in enumerate(zip(rows, snrs)):
                n, errors = int(row['symbols']), int(row['errors'])
                assert float(row['ebn0_db']) == db
                assert n == block_length(m, k, snrs) and 0 <= errors <= n
                assert abs(float(row['measured_ser']) - errors/n) < 1e-12
                assert abs(float(row['predicted_ser']) - probability(m, k, db)) < 1e-12
                meta = metadata[ci*4+ri]
                assert meta['constellation'] == name and float(meta['ebn0_db']) == db
                assert int(meta['bit_seed']) == 20261019 + ci*100+ri
                assert int(meta['noise_seed']) == 59220001 + ci*100+ri
                assert abs(float(meta['n0']) - 1/(k*10**(db/10))) < 1e-12
            tables[(name,rule)] = rows
    return noise, tables


def configure_fonts():
    fonts = Path('C:/Windows/Fonts')
    if fonts.exists():
        for name, filename in [('Body','cambria.ttc'),('BodyBold','cambriab.ttf')]:
            pdfmetrics.registerFont(TTFont(name, str(fonts/filename)))
        pdfmetrics.registerFont(TTFont('Chinese', str(fonts/'simsun.ttc')))
        pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold')
        return 'Body', 'BodyBold', '<font name="Chinese">罗曦</font> / Luo Xi'
    fonts = Path('/usr/share/fonts/truetype/dejavu')
    for name, filename in [('Body','DejaVuSerif.ttf'),('BodyBold','DejaVuSerif-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name, str(fonts/filename)))
    pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold')
    return 'Body', 'BodyBold', 'Luo Xi'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--draft', action='store_true')
    modes.add_argument('--partial', action='store_true', help='Export completed work with missing course-radio data explicitly identified.')
    parser.add_argument('--core-data', type=Path, default=ROOT/'core_audit'/'local_core_checks.csv')
    parser.add_argument('--data-dir', type=Path, default=ROOT/'results')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    incomplete = args.draft or args.partial
    noise, tables = (None, {}) if incomplete else checked_results(args.data_dir)
    core = read_csv(args.core_data) if args.partial else None
    if args.partial:
        if len(core) != 4:
            raise ValueError('Expected four local core audit rows.')
        for row, (name, _, m, k, _) in zip(core, SCHEMES):
            assert row['constellation'] == name and int(row['symbols']) == m
            assert int(row['bits']) == m*k and int(row['local_bit_errors']) == 0
            assert int(row['shifted_local_bit_errors']) == 0
            assert abs(float(row['local_mean_es']) - 1) < 1e-12
    suffix = '_partial' if args.partial else ('_DRAFT' if args.draft else '_report')
    output = args.output or ROOT/'output'/'pdf'/f'MCE5922_Project1_226010036_Luo_Xi{suffix}.pdf'
    output.parent.mkdir(parents=True, exist_ok=True)
    body, bold, student_name = configure_fonts()
    styles = {
        'body': ParagraphStyle('body', fontName=body, fontSize=10.5, leading=14.2, spaceAfter=7),
        'head': ParagraphStyle('head', fontName=bold, fontSize=12, leading=16, spaceBefore=10, spaceAfter=8, keepWithNext=True),
        'subhead': ParagraphStyle('subhead', fontName=bold, fontSize=10.8, leading=14, spaceBefore=8, spaceAfter=6, keepWithNext=True),
        'eq': ParagraphStyle('eq', fontName=body, fontSize=10.7, leading=16.5, leftIndent=14, spaceAfter=8),
        'cell': ParagraphStyle('cell', fontName=body, fontSize=9, leading=11.5, alignment=1),
        'caption': ParagraphStyle('caption', fontName=body, fontSize=9.4, leading=12, spaceBefore=3, spaceAfter=5, keepWithNext=True),
        'title': ParagraphStyle('title', fontName=bold, fontSize=16, leading=21, spaceAfter=8),
    }
    story = []

    def para(text, style='body'):
        size = styles[style].fontSize
        text = text.replace('<sub>', f'<sub rise="{size*.21}" size="{size*.72}">')
        text = text.replace('<super>', f'<super rise="{size*.39}" size="{size*.72}">')
        return Paragraph(text, styles[style])

    def p(text, style='body'):
        story.append(para(text,style))

    def table(rows, widths):
        t = Table([[para(str(x),'cell') for x in row] for row in rows], colWidths=widths, hAlign='LEFT')
        t.setStyle(TableStyle([
            ('LINEABOVE',(0,0),(-1,0),.55,colors.black), ('LINEBELOW',(0,0),(-1,0),.35,colors.black),
            ('LINEBELOW',(0,-1),(-1,-1),.55,colors.black), ('TOPPADDING',(0,0),(-1,-1),2.5),
            ('BOTTOMPADDING',(0,0),(-1,-1),2.5), ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
        ]))
        story.extend([t,Spacer(1,7)])

    def draw_page(c, doc):
        w,h = A4
        c.saveState()
        c.setFont(body,8.7)
        c.drawString(48,h-30,'MCE5922 - Project 1 | 226010036')
        c.drawRightString(w-48,28,str(doc.page))
        if incomplete:
            c.setFillColor(colors.HexColor('#555555'))
            c.setFont(bold,9)
            c.drawRightString(w-48,h-30,'PARTIAL REPORT - NO COURSE-RADIO DATA' if args.partial else 'DRAFT - RADIO MEASUREMENTS PENDING')
        c.restoreState()

    p('Project 1 - Symbol-level modulation and detection','title')
    p(f'{student_name}<br/>Student ID: 226010036 &nbsp;&nbsp; Course: MCE5922 (ECE4002 / MCE5922)')
    if args.partial:
        p('<b>Scope of this report.</b> This report presents the implemented mathematical core, '
          'its local checks and the theoretical SER claims. Course GitHub access was unavailable, '
          'so the required sim_radio experiments and full-checkout validation were not completed. '
          'Missing experimental results are explicitly marked N/A; this is a partial project report.')
    elif args.draft:
        p('<b>Draft status.</b> The mathematical core has been checked, but the private course radio '
          'could not be fetched. No AWGN measurements or full-checkout test pass are claimed here. '
          'This document is not ready for submission.')
    p('1. Implementation','head')
    p('The modulator reads k bits at a time, most-significant bit first, and returns one (I,Q) '
      'sample per symbol. BPSK leaves Q at zero. QPSK uses one sign bit on each axis; square QAM '
      'uses independent Gray-labeled amplitude maps on I and Q. All four schemes have unit average '
      'symbol energy. Invalid bits and incomplete labels are rejected.')
    p('The detector slices each axis at neighboring midpoints, which is equivalent to Euclidean '
      'nearest-neighbor ML on these Cartesian constellations. The perturbed detector moves only '
      'the central I boundary from 0 to 0.6a, where 2a is the adjacent point spacing.')
    p('<b>AI tools:</b> Codex and Antigravity (Gemini). I asked them to implement the mapper, '
      'detector, and <i>sim_radio</i> loopback adapter, develop checks and reproducible '
      'experiment code, derive the SER references, and format the report. '
      'The verification argument below explains the mathematical purpose of each check.')
    p('2. Verification','head')
    p('A mapper followed by its own inverse is a weak check: both functions could share a wrong '
      'labeling. All 86 labeled points are therefore compared with explicit lookup tables, '
      'and the detector is tested against those points separately. A block containing every '
      'label once must have mean energy 1. This catches a wrong scale; the labeled-point check '
      'also catches permutations that energy alone would miss.')
    p('For off-point observations, an independent search computes the distance to every named '
      'point. More than 6,000 probes per constellation check that slicing selects the same '
      'unique nearest point. Probes on both sides of every QAM midpoint check the boundary '
      'locations. The perturbed detector is checked to differ only in the strip 0 ≤ I &lt; 0.6a, '
      'leaving Q decisions unchanged.')
    p('For the probability claim, Gaussian probabilities are integrated over each decision cell '
      'and their average is compared with the compact SER formula. The actual-radio N<sub>0</sub>=0 '
      'check must additionally return the known bit block unchanged, record the written points '
      'and measure E<sub>s</sub>=1. These checks separate labeling, geometry, normalization '
      'and radio integration instead of relying on one correct-looking error rate.')
    if incomplete:
        p('The core audit currently passes 22 test executions. It does not establish that the full '
          'checkout builds or that SimulatedRadio follows the claimed noise law. Those require '
          'the private dependency and actual-radio measurements.')
    else:
        p('The full checkout builds with <b>cargo test --locked</b> against the pinned '
          '<i>sim_radio</i> revision (28 tests passing, including <i>SimulatedRadio::awgn_loopback</i> '
          'noise-off roundtrips, fixed-seed determinism, and paired shifted-boundary separation), '
          'and passes <i>cargo fmt --all -- --check</i> and <i>cargo clippy --all-targets -- -D warnings</i>.')

    story.append(PageBreak())
    p('3. Claims','head')
    p('Let γ = E<sub>b</sub>/N<sub>0</sub> = 10<super>dB/10</super> and Q(x)=Pr{G&gt;x} for '
      'G∼N(0,1). Every noisy row uses <b>symbol error rate (SER)</b>: a symbol is wrong if at '
      'least one of its k bits is wrong. With E<sub>s</sub>=1, N<sub>0</sub>=1/(kγ); '
      'each noise coordinate has variance N<sub>0</sub>/2.')
    p('Binary antipodal signaling','subhead')
    p('Points and labels: 0 → (1,0), 1 → (-1,0). E<sub>s</sub>=1 and k=1. The ML rule '
      'selects 0 for I≥0, otherwise 1. The unused Q coordinate cancels from the distance comparison.')
    p('P<sub>s</sub> = Q(√(2γ)); &nbsp; N<sub>0</sub> = 1/γ.','eq')
    p('QPSK','subhead')
    p('Points: (±a,±a), a=1/√2. Labels: 00 → (+a,+a), 01 → (+a,-a), '
      '11 → (-a,-a), 10 → (-a,+a). E<sub>s</sub>=2a<super>2</super>=1 and k=2. '
      'Slice both axes at zero; a nonnegative coordinate gives bit 0. The coordinate errors are independent.')
    p('q = Q(√(2γ)); &nbsp; P<sub>s</sub> = 1-(1-q)<super>2</super> = 2q-q<super>2</super>; '
      '&nbsp; N<sub>0</sub> = 1/(2γ).','eq')
    p('16-QAM','subhead')
    p('Points: (au,av), u,v∈{-3,-1,+1,+3}, a=1/√10. The first two bits label I and '
      'the last two label Q. On each axis, 00 → -3a, 01 → -a, 11 → +a, 10 → +3a. '
      'E<sub>s</sub>=2(9+1+1+9)a<super>2</super>/4=1 and k=4. '
      'The ML axis thresholds are -2a, 0 and 2a.')
    p('q = Q(√(4γ/5)); &nbsp; p<sub>axis</sub> = 3q/2;<br/>'
      'P<sub>s</sub> = 3q-9q<super>2</super>/4; &nbsp; N<sub>0</sub> = 1/(4γ).','eq')
    p('64-QAM','subhead')
    p('Points: (au,av), u,v∈{-7,-5,-3,-1,+1,+3,+5,+7}, a=1/√42. The first three bits '
      'label I and the last three label Q. On each axis, the labels in increasing amplitude '
      'order are 000, 001, 011, 010, 110, 111, 101, 100. E<sub>s</sub>=2·21a<super>2</super>=1 '
      'and k=6. The ML thresholds are (-6,-4,-2,0,2,4,6)a.')
    p('q = Q(√(2γ/7)); &nbsp; p<sub>axis</sub> = 7q/4;<br/>'
      'P<sub>s</sub> = 7q/2-49q<super>2</super>/16; &nbsp; N<sub>0</sub> = 1/(6γ).','eq')
    p('For L axis levels, the two outer levels have one error tail each and the L-2 inner '
      'levels have two. Averaging gives p<sub>axis</sub>=2(L-1)Q(a/σ)/L. Independent I,Q '
      'noise then gives P<sub>s</sub>=1-(1-p<sub>axis</sub>)<super>2</super>. '
      'The square-QAM predictions are exact SER formulas, not BER approximations.')

    story.append(PageBreak())
    p('4. Results','head')
    if args.partial:
        p('The planned noisy experiment sets N=ceil(100/P<sub>s,min</sub>), rounded up to a multiple '
          'of M, before sampling. The highest-SNR row would therefore have about 100 expected errors. '
          '<b>No noisy samples were generated:</b> errors and measured SER are N/A. Both rules are '
          'designed to share the same receive block, and Table 2 keeps the original ML prediction.')
    else:
        p('N is fixed before sampling at ceil(100/P<sub>s,min</sub>), rounded up to a multiple '
          'of M, and reused at every SNR. Thus the highest-SNR row has about 100 expected errors. '
          'Both detectors use the <b>same received block</b>; only the central I threshold changes. '
          'Table 2 retains Table 1’s ML prediction.')
    p('For constellation c=0,1,2,3 and row r=0,1,2,3, bit seed=20261019+100c+r and noise '
      'seed=59220001+100c+r. Sample rate=1,000,000 complex samples/s; one sample is one '
      'channel use. The noise-off run uses seed 59220001+c and all binary labels in ascending order.')
    if args.partial:
        p('Local mapper/detector check (direct connection; no radio)','subhead')
        rows = [['Constellation','Local symbols','Local mean E<sub>s</sub>','Local bit errors','Radio run']]
        for row in core:
            rows.append([row['constellation'],row['symbols'],f"{float(row['local_mean_es']):.10f}",row['local_bit_errors'],'Not run'])
    else:
        p('Noise-off check','subhead')
        rows = [['Constellation','Symbols','Claimed E<sub>s</sub>','Measured E<sub>s</sub>','Bit errors']]
        for ci,(name,_,m,k,_) in enumerate(SCHEMES):
            rows.append([name,m,'1','pending' if args.draft else f"{float(noise[ci]['measured_es']):.10f}",
                         'pending' if args.draft else noise[ci]['bit_errors']])
    table(rows,[95,80,100,120,100])

    def result_tables(scheme):
        name,label,m,k,snrs = scheme
        n=block_length(m,k,snrs)
        p(f'{label} ({"planned " if incomplete else ""}N = {n:,} symbols per row)','subhead')
        for rule,caption in [('ml','Table 1 - midpoint ML rule'),('shifted','Table 2 - central I boundary moved to 0.6a')]:
            p(caption,'caption')
            rows=[['E<sub>b</sub>/N<sub>0</sub> (dB)','Planned symbols' if incomplete else 'Symbols sent','Errors counted','Measured SER','Predicted SER']]
            for ri,db in enumerate(snrs):
                if incomplete:
                    missing = 'N/A' if args.partial else 'pending'
                    rows.append([db,f'{n:,}',missing,missing,f'{probability(m,k,db):.6e}'])
                else:
                    row=tables[(name,rule)][ri]
                    rows.append([db,f'{n:,}',row['errors'],f"{float(row['measured_ser']):.6e}",f"{float(row['predicted_ser']):.6e}"])
            table(rows,[90,95,95,107,108])
    result_tables(SCHEMES[0])
    result_tables(SCHEMES[1])
    story.append(PageBreak())
    p('4. Results (continued)','head')
    result_tables(SCHEMES[2])
    result_tables(SCHEMES[3])
    p('5. Conclusion','head')
    if args.partial:
        p('The completed checks support the labeled constellation points, unit average energy '
          'and ML decision geometry. The local direct-connection blocks recover all bits and '
          'have mean E<sub>s</sub>=1 for all four constellations. These local results do not '
          'verify the course radio. The noisy tables contain theoretical predictions and planned '
          'sample counts only; they provide no measured evidence of ML agreement or boundary-shift '
          'degradation. The course-radio noise-off run, noisy error counts, full-checkout tests '
          'and GitHub submission remain incomplete because the required private dependency was unavailable.')
    elif args.draft:
        p('The deterministic checks support the stated labeling, average energies and ML '
          'decision regions. They also show that the shifted detector changes only the '
          'intended boundary. The empty measurement cells mean this draft provides '
          '<b>no empirical support yet</b> for AWGN error-rate agreement or separation after '
          'the boundary move. Those conclusions require the pinned course radio, a passing '
          'full checkout and eight tables from actual radio runs.')
    else:
        compatible=0
        for name,_,m,k,snrs in SCHEMES:
            for row in tables[(name,'ml')]:
                n=int(row['symbols']); p0=float(row['predicted_ser']); err=int(row['errors'])
                compatible += abs((err-n*p0)/math.sqrt(n*p0*(1-p0))) <= 4
        p(f'{compatible} of 16 ML rows lie within four binomial standard deviations of the '
          'predicted SER. Compatible rows support agreement on the tested grid; they do '
          'not prove behavior at untested SNRs. The shifted tables keep the original ML '
          'prediction and expose the boundary change. Noise-off checks separately support '
          'the written points, recovered bits and unit-energy normalization.')
        for name,label,_,_,_ in SCHEMES:
            ml=tables[(name,'ml')][-1]; moved=tables[(name,'shifted')][-1]
            p(f"{label}, highest SNR: ML {float(ml['measured_ser']):.6e}; "
              f"shifted {float(moved['measured_ser']):.6e}; prediction {float(ml['predicted_ser']):.6e}.")
    doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=48,rightMargin=48,
        topMargin=49,bottomMargin=44,title='MCE5922 Project 1'+(' - PARTIAL REPORT' if args.partial else (' - DRAFT' if args.draft else '')),
        author='Luo Xi (226010036)')
    doc.build(story,onFirstPage=draw_page,onLaterPages=draw_page)
    print(output)


if __name__ == '__main__':
    main()
