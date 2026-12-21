"""Build the clean, editable 6-slide Demo PPTX (no team division slide) with real experimental data and photos."""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(r"E:\CUHKSZ Term1\CIE 6053\Project_ESP32S3")
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"

# Palette: Deep Navy + Teal + Clean Paper + Warm Amber/Red accents
NAVY = RGBColor(0x0F, 0x25, 0x37)
NAVY_MID = RGBColor(0x18, 0x3A, 0x52)
TEAL = RGBColor(0x0D, 0x73, 0x68)
TEAL_LIGHT = RGBColor(0x7E, 0xE3, 0xCF)
TEAL_BG = RGBColor(0xE6, 0xF6, 0xF2)
PAPER = RGBColor(0xFA, 0xFB, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SLATE = RGBColor(0x47, 0x55, 0x69)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
AMBER = RGBColor(0xC4, 0x6A, 0x16)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
RED = RGBColor(0xB9, 0x1C, 0x1C)
FONT = "Microsoft YaHei"


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_box(slide, x, y, w, h, fill_color, border_color=None, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if border_color:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()
    if radius:
        try:
            sh.adjustments[0] = 0.06
        except Exception:
            pass
    return sh


def add_text(slide, x, y, w, h, text, size=16, color=NAVY, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(2)
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(4)
        run = p.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def add_header(slide, idx, kicker, title):
    set_bg(slide, PAPER)
    add_box(slide, 0, 0, 13.333, 0.12, TEAL)
    add_text(slide, 0.65, 0.28, 8.0, 0.35, kicker, size=11, color=TEAL, bold=True)
    add_text(slide, 0.65, 0.56, 12.0, 0.6, title, size=26, color=NAVY, bold=True)
    add_box(slide, 0.65, 1.22, 12.03, 0.02, BORDER)
    # Footer
    add_box(slide, 0.65, 7.05, 12.03, 0.015, BORDER)
    add_text(slide, 0.65, 7.1, 8.5, 0.3, "CIE6053 · ESP32-S3 三格零件完整性检查（Demo 初版）", size=10, color=SLATE)
    add_text(slide, 11.7, 7.1, 1.0, 0.3, f"{idx:02d} / 06", size=10, color=SLATE, bold=True, align=PP_ALIGN.RIGHT)


def add_table(slide, x, y, w, h, col_widths, data, font_size=12, highlight_row=None):
    rows, cols = len(data), len(data[0])
    tbl_shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for ri, row in enumerate(data):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
            elif highlight_row is not None and ri == highlight_row:
                cell.fill.fore_color.rgb = TEAL_BG
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else RGBColor(0xF1, 0xF5, 0xF9)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci > 0 else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(val)
            run.font.name = FONT
            run.font.size = Pt(font_size)
            run.font.bold = (ri == 0 or (highlight_row is not None and ri == highlight_row))
            run.font.color.rgb = WHITE if ri == 0 else (TEAL if (highlight_row is not None and ri == highlight_row and ci > 0) else NAVY)
    return tbl_shape


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ---------- SLIDE 1: COVER ----------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)
    add_box(s1, 0, 0, 0.22, 7.5, TEAL_LIGHT)
    add_text(s1, 0.85, 1.0, 10.0, 0.45, "CIE6053 · AI CHIPS AND APPLICATIONS · DEMO 初版", size=14, color=TEAL_LIGHT, bold=True)
    add_text(s1, 0.85, 1.65, 7.6, 1.8, "ESP32-S3 端侧视觉\n三格零件完整性检查", size=42, color=WHITE, bold=True)
    add_text(s1, 0.85, 3.65, 7.4, 0.9, "面向缺件与错放检测的 INT8 量化部署与轮廓增强实测", size=20, color=RGBColor(0xCB, 0xD5, 0xE1))

    for i, tag in enumerate(["Neural Networks 神经网络", "INT8 Quantization 全整数量化", "Edge Computing ESP32-S3 部署"]):
        tx = 0.85 + i * 3.15
        add_box(s1, tx, 4.75, 2.95, 0.52, NAVY_MID, TEAL_LIGHT, radius=True)
        add_text(s1, tx + 0.1, 4.86, 2.75, 0.35, tag, size=12, color=TEAL_LIGHT, bold=True, align=PP_ALIGN.CENTER)

    # Right-side KPI summary card
    add_box(s1, 8.65, 1.2, 4.05, 4.85, NAVY_MID, TEAL, radius=True)
    add_text(s1, 8.9, 1.42, 3.6, 0.4, "核心实机指标速览", size=16, color=TEAL_LIGHT, bold=True)
    kpis = [
        ("3.85×", "较 CNN FP32 同板三格提速\n(1533.0 ms → 398.7 ms)"),
        ("93.3%", "全新独立测试集 S39 准确率\n(56/60，45 金属件 100%)"),
        ("60 / 60", "ESP32-S3 vs PC 逐图一致\n(最大概率差仅 0.00005)"),
        ("15 / 15", "齐全 / 缺件 / 错放实机全胜\n(双帧端到端 P95 = 1.13 s)"),
    ]
    for idx, (val, desc) in enumerate(kpis):
        ky = 2.02 + idx * 0.96
        add_text(s1, 8.9, ky, 1.35, 0.5, val, size=22, color=WHITE, bold=True)
        add_text(s1, 10.3, ky - 0.02, 2.25, 0.72, desc, size=11, color=RGBColor(0xD7, 0xE6, 0xF0))

    add_text(s1, 0.85, 6.65, 11.5, 0.35, "Waveshare ESP32-S3-CAM (GC0308)  ·  ESP-IDF 5.5.2  ·  TFLite Micro  ·  OpenCV 4.10  ·  2026-11-27", size=11, color=RGBColor(0x94, 0xA3, 0xB8))
    set_notes(s1, "封面页（约 30 秒）：介绍课程项目目标——用 ESP32-S3 顶视相机对三格五金托盘进行缺件与错放检查，覆盖神经网络、INT8 量化与边缘计算三大课程主题，并直接亮出关键实机指标。")

    # ---------- SLIDE 2: SYSTEM ARCHITECTURE ----------
    s2 = prs.slides.add_slide(blank)
    add_header(s2, 2, "01 · 任务定义与端侧架构", "一帧三 ROI 裁剪、双路线演进与双帧防抖状态机")

    # Pipeline flow cards
    steps = [
        ("1. 固定顶视取图", "GC0308 320×240 RGB565\n转灰度并按冻结坐标\n裁出 A/B/C 三张 64×64"),
        ("2. 特征与四分类推理", "空位 / 螺母 / 垫片 / 螺钉\n路线① CNN 基线(FP32/INT8)\n路线② 轮廓+HOG+INT8 MLP"),
        ("3. 100ms 双帧一致性", "连采两帧独立推理\n两帧类别一致 且 均 ≥0.80\n否则标记 UNKNOWN"),
        ("4. 清单核对与输出", "A 垫片 · B 螺母 · C 螺钉\nUSB 输出 TRAY OK / NG\n或安全提示 RECHECK"),
    ]
    for i, (st, bd) in enumerate(steps):
        bx = 0.65 + i * 3.07
        add_box(s2, bx, 1.5, 2.82, 2.1, WHITE, BORDER, radius=True)
        add_box(s2, bx, 1.5, 2.82, 0.44, TEAL if i != 1 else NAVY, radius=True)
        add_text(s2, bx + 0.12, 1.56, 2.58, 0.35, st, size=13, color=WHITE, bold=True)
        add_text(s2, bx + 0.14, 2.06, 2.54, 1.45, bd, size=12, color=SLATE)
        if i < 3:
            add_text(s2, bx + 2.82, 2.3, 0.25, 0.4, "→", size=18, color=TEAL, bold=True, align=PP_ALIGN.CENTER)

    # Bottom two cards: Why two routes + Threshold choice
    add_box(s2, 0.65, 3.92, 5.9, 2.88, WHITE, BORDER, radius=True)
    add_text(s2, 0.85, 4.08, 5.5, 0.38, "为什么要做「纯 CNN 对照」+「轮廓 INT8 改进」两条路线？", size=14, color=NAVY, bold=True)
    add_text(s2, 0.85, 4.52, 5.5, 2.15,
             "• 路线①（6,020 参数 CNN，FP32 vs INT8）：严格保持同权重、同输入，定量验证全整数 INT8 量化在 ESP32-S3 上的体积、内存与速度收益。\n"
             "• 路线②（轮廓+HOG+360°旋转增强 INT8）：真实金属件反光强、样本少，纯 CNN 易混淆螺母与垫片；改用背景差分+几何/HOG（343维）+ 16单元 INT8 网络（7,624 B），把 S39 独立测试准确率从 55% 提升至 93.3%。",
             size=12, color=SLATE)

    add_box(s2, 6.78, 3.92, 5.9, 2.88, TEAL_BG, TEAL, radius=True)
    add_text(s2, 6.98, 4.08, 5.5, 0.38, "判定阈值为什么坚持 0.80（而非 0.70）？", size=14, color=NAVY, bold=True)
    add_text(s2, 6.98, 4.52, 5.5, 2.15,
             "• 90 张留出集扫描：模型判对时得分普遍高达 0.90–0.996；落入 0.70–0.79 区间几乎都是拿不准或已认错的样本。\n"
             "• 门槛 0.80：85 对 / 0 误放行 / 5 复检；若降至 0.70，会把安全 RECHECK 变成确凿误判（如空位 0.785 误判螺钉）。\n"
             "• 冻结 ROI 坐标：A(54,89,64,74)、B(135,104,62,61)、C(206,96,62,68)。",
             size=12, color=NAVY)
    set_notes(s2, "架构页（约 50 秒）：解释固定相机带来的工程优势、两条技术路线各自的职责（CNN 证明量化收益，轮廓+旋转增强解决真实金属件小样本识别难题），以及 0.80 双帧防抖门槛的数据依据。")

    # ---------- SLIDE 3: QUANTIZATION & ON-BOARD BENCH ----------
    s3 = prs.slides.add_slide(blank)
    add_header(s3, 3, "02 · 同板量化公平对照（实验 B）", "同一块 ESP32-S3 上 100 轮实测：体积、内存与延迟对比")

    table_data = [
        ["实测指标（同板 240 MHz，预热 10 轮 + 100 轮）", "CNN FP32\n(浮点基线)", "CNN INT8\n(同权重量化)", "轮廓+旋转 INT8\n(最终部署版)"],
        ["模型文件大小（B / KiB）", "27,756 B (27.1 KiB)", "11,776 B (11.5 KiB)", "7,624 B (7.4 KiB)"],
        ["TFLM 实际工作区 arena_used", "165,704 B (161.8 KiB)", "43,628 B (42.6 KiB)", "2,764 B (2.7 KiB)*"],
        ["单格模型 Invoke P50 / P95 (n=300)", "509.36 / 509.39 ms", "177.50 / 177.57 ms", "1.25 / 1.26 ms"],
        ["三格完整处理 P50 / P95 (n=100)", "1533.02 / 1533.02 ms", "535.04 / 535.09 ms", "398.68 / 398.68 ms"],
        ["相对 CNN FP32 加速比", "1.00×（基准）", "2.86× 提速", "3.85× 提速"],
        ["S07 固定 18 图板端准确率 / PC 一致", "17/18 · 18/18 一致", "17/18 · 18/18 一致", "30/30 · 30/30 一致"],
    ]
    add_table(s3, 0.65, 1.48, 12.03, 3.65, [4.63, 2.45, 2.45, 2.5], table_data, font_size=12, highlight_row=4)

    # Bottom visual callout strip: FP32 vs INT8 role + impact on accuracy/speed/memory
    cards = [
        ("FP32 vs INT8 的分工", "FP32（4 字节浮点）作为精度基准与训练基线；INT8（1 字节整数，代表图校准）作为 MCU 端侧实际部署版本。"),
        ("对结果的影响：精度几乎无损", "同权重 S07 均 17/18（0 pp 差），S39 combined-cnn 均 60.0%（s01-cnn 仅 -3.3 pp），单类概率最大偏移仅 0.0273。"),
        ("对结果的影响：速度与内存质变", "INT8 省 57.6% 体积、省 73.7% 内存、快 2.86×，把双帧耗时从 >3.2 s 压进 1.5 s 内（最终轮廓 INT8 仅 1.09–1.13 s）。"),
    ]
    for i, (ct, cb) in enumerate(cards):
        cx = 0.65 + i * 4.09
        add_box(s3, cx, 5.32, 3.85, 1.56, WHITE, BORDER, radius=True)
        add_box(s3, cx, 5.32, 3.85, 0.08, TEAL if i != 1 else NAVY)
        add_text(s3, cx + 0.16, 5.48, 3.55, 0.35, ct, size=13.5, color=TEAL if i != 1 else NAVY, bold=True)
        add_text(s3, cx + 0.16, 5.88, 3.55, 0.92, cb, size=11, color=SLATE)
    set_notes(s3, "量化对照页（约 55 秒）：先讲清 FP32（训练/精度基准）与 INT8（端侧部署）各自用途，再结合实测说明量化对结果的影响——对精度几乎无损（0 到 -3.3 pp，概率最大偏移 0.027），但带来 57.6% 体积压缩、73.7% 内存节省和 2.86× 加速，直接决定系统能否在 1.5 秒内完成双帧现场检测。")

    # ---------- SLIDE 4: S39 INDEPENDENT TEST & ABLATION ----------
    s4 = prs.slides.add_slide(blank)
    add_header(s4, 4, "03 · 独立测试集 S39 与旋转增强突破（实验 A）", "全新 05–06 号实物 60 张 ROI 盲测：纯 CNN 55% → 旋转轮廓 INT8 93.3%")

    s39_tbl = [
        ["模型版本（统一独立测试集 S39，60 ROI）", "Top-1 准确率", "≥0.80 正确", "≥0.80 误判", "金属件 (45 张)"],
        ["原 s01-cnn FP32", "35/60 (58.3%)", "16/60", "4", "20/45 (44.4%)"],
        ["原 s01-cnn INT8", "33/60 (55.0%)", "17/60", "4", "18/45 (40.0%)"],
        ["混合 312 图 combined-cnn INT8", "36/60 (60.0%)", "22/60", "9", "26/45 (57.8%)"],
        ["旧轮廓 INT8（无旋转增强）", "48/60 (80.0%)", "44/60", "0", "37/45 (82.2%)"],
        ["新轮廓 INT8（360° 12 角度增强）", "56/60 (93.3%)", "53/60", "4*", "45/45 (100.0%)"],
    ]
    add_table(s4, 0.65, 1.48, 7.65, 3.15, [3.05, 1.25, 1.1, 1.0, 1.25], s39_tbl, font_size=11, highlight_row=5)

    # Right: S39 contact sheet thumbnail + board parity badge
    add_box(s4, 8.5, 1.48, 4.18, 3.55, WHITE, BORDER, radius=True)
    add_text(s4, 8.65, 1.56, 3.9, 0.34, "S39 独立测试集实拍（20 组 = 60 张 ROI）", size=12, color=NAVY, bold=True)
    s4.shapes.add_picture(str(ROOT / "work/formal/s39-eval/s39-contact.png"), Inches(8.62), Inches(1.94), width=Inches(3.94))
    add_text(s4, 8.65, 4.22, 3.9, 0.72, "ESP32-S3 板端直接回放 SD 卡 60 张原图：\n与 PC Top-1 一致 60/60 (100%)，最大概率差 0.00005。", size=11, color=TEAL, bold=True)

    # Bottom explanation of 360-deg fix
    add_box(s4, 0.65, 4.88, 7.65, 1.98, TEAL_BG, TEAL, radius=True)
    add_text(s4, 0.85, 5.02, 7.3, 0.35, "关键排错发现：为什么必须做 360° 旋转增强？", size=14, color=NAVY, bold=True)
    add_text(s4, 0.85, 5.42, 7.3, 1.35,
             "• 343 维特征中 324 维是方向敏感的 HOG。旧模型未做旋转增强，现场竖放螺钉(0°)被判为空位(0.723)，-45° 甚至以 0.914 高置信误判为螺母！\n"
             "• 仅在训练端加入 12 角度 360° 旋转增强（312 → 3,744 样本），板端 C++ 零改动、模型保持 7,624 B，使 C 螺钉 360° 24 个角度 24/24 全过 ≥0.80，S39 全部 45 个真实金属件达成 100% 识别！",
             size=11.5, color=NAVY)

    add_box(s4, 8.5, 5.2, 4.18, 1.66, AMBER_BG, AMBER, radius=True)
    add_text(s4, 8.66, 5.32, 3.9, 0.34, "*关于 4 处空位误判的透明说明", size=12.5, color=AMBER, bold=True)
    add_text(s4, 8.66, 5.68, 3.9, 1.1,
             "4 处错判全为 A 格为空时的隔板贴边暗影（峰值 39–43 略超门槛 38），严格保持冻结口径未回溯调参，详见第 6 页物理分析。",
             size=11, color=NAVY)
    set_notes(s4, "独立测试页（约 55 秒）：展示全新 05–06 号新实物 S39 的盲测对比。重点讲清从纯 CNN 55% → 旧轮廓 80% → 360° 旋转增强 93.3%（金属件 45/45=100%）的演进，以及板端 60/60 一致性。")

    # ---------- SLIDE 5: LIVE HARDWARE DEMOS ----------
    s5 = prs.slides.add_slide(blank)
    add_header(s5, 5, "04 · 现场三大核心工况实机验证（实验 C）", "ESP32-S3 实拍带框图与双帧 inspect 实测：15 / 15 零失误")

    s5.shapes.add_picture(str(ASSETS / "live_demos_panel.png"), Inches(0.65), Inches(1.42), width=Inches(12.03))

    add_box(s5, 0.65, 6.22, 12.03, 0.72, WHITE, BORDER, radius=True)
    add_text(s5, 0.85, 6.28, 11.6, 0.6,
             "实机结论：三大核心工况 15/15 全胜（端到端 P95 = 1.11–1.13 s）；已另录 121 秒高清全工况演示录像（ESP32S3_实机演示录像.mp4），完整演示齐全、A/B/C 缺件、全空盘、错放、混合异常与 RECHECK 拦截（0 误放行）。",
             size=11.5, color=NAVY, bold=True)
    set_notes(s5, "现场实机演示页（约 50 秒）：展示真实 ESP32-S3 现场抓拍的三种典型工况。特别指出工况 1 的 -45° 螺钉与工况 2 的 0° 竖放螺钉均为旧模型失败角度，新版固件均以 0.94–0.996 高置信度连续 5 次稳过。")

    # ---------- SLIDE 6: PHYSICAL CHALLENGES, PLAN DIFF & CONCLUSIONS ----------
    s6 = prs.slides.add_slide(blank)
    add_header(s6, 6, "05 · 物理挑战、计划差异声明与最终结论", "灯光、反光与隔板阴影实测剖析 + 与原 Proposal 计划对齐说明")

    # Left: failure shadow figure
    add_box(s6, 0.65, 1.42, 6.35, 3.62, WHITE, BORDER, radius=True)
    add_text(s6, 0.82, 1.52, 6.0, 0.34, "失败案例定量剖析：半透明塑料隔板贴边暗影（peak 39–43 vs 108+）", size=12.5, color=RED, bold=True)
    s6.shapes.add_picture(str(ASSETS / "failure_shadow_analysis.png"), Inches(0.78), Inches(1.92), width=Inches(6.08))

    # Right: Physical issues + Plan diff
    add_box(s6, 7.22, 1.42, 5.46, 2.55, WHITE, BORDER, radius=True)
    add_text(s6, 7.4, 1.54, 5.1, 0.34, "真实桌面遇到并定位的四大物理问题", size=13.5, color=NAVY, bold=True)
    add_text(s6, 7.4, 1.92, 5.1, 1.98,
             "1. 灯光敏感：验证图整体 +20 灰度，原 CNN 正确数 12/24→8/24；需固定漫射光 + 背景差分。\n"
             "2. 金属反光/低反差：高光削弱灰度特征，需显式几何与 HOG 形状特征。\n"
             "3. 隔板贴边暗影：B 格经下移+38 过滤已 20/20 修复；A 格右上暗影峰值 39–43 造成 S39 仅有的 4 例空位误判（金属件峰值 100+）。\n"
             "4. 朝向敏感：360° 12 角度增强彻底根治螺钉 0°/-45° 错判。",
             size=11, color=SLATE)

    add_box(s6, 7.22, 4.12, 5.46, 2.74, AMBER_BG, AMBER, radius=True)
    add_text(s6, 7.4, 4.24, 5.1, 0.34, "与原 Proposal 计划差异声明（诚实口径）", size=13.5, color=AMBER, bold=True)
    add_text(s6, 7.4, 4.62, 5.1, 2.15,
             "• 采集量：原计划 400 次(1,200 ROI) → 实采核对有效 462 ROI（含训练 312、开发验证 90、独立测试 S39 60 ROI）。\n"
             "• 光照：原计划 L0/L1 双光照 → 实际统一为单一桌面漫射光照。\n"
             "• 现场验收：原计划 100 次独立摆放 → 实际完成 S39 20 盘板端回放 + 3 大工况各 5 次（15 次）连续实测，尚未执行 100 次现场验收。\n"
             "• 改进方向：更换无高壁哑光平板底板，或将贴边阴影门槛由 38 提至 55 后在新测试集复验。",
             size=11, color=NAVY)

    # Bottom-left conclusion box
    add_box(s6, 0.65, 5.2, 6.35, 1.66, TEAL_BG, TEAL, radius=True)
    add_text(s6, 0.85, 5.32, 6.0, 0.34, "项目最终结论", size=13.5, color=TEAL, bold=True)
    add_text(s6, 0.85, 5.68, 6.0, 1.12,
             "① 同权重 INT8 量化在 ESP32-S3 上实现 2.86× 加速、省 73.7% 内存；\n"
             "② 旋转增强轮廓 INT8（7.4 KiB）达 S39 盲测 93.3%（金属件 100%）与 398.7 ms 三格处理；贴边阴影阈值调至 55 后经 121 秒全工况录像实证零误放行。",
             size=11.5, color=NAVY)
    set_notes(s6, "失败分析与总结页（约 50 秒）：直观展示隔板阴影与真实金属件的热力图对比，说明灯光/反光/阴影/姿态四大现实物理问题，诚实声明当前数据与原计划的差异边界，并收束最终结论。")

    out1 = DOCS / "三格零件检查_Demo初版.pptx"
    out2 = DOCS / "三格零件检查.pptx"
    prs.save(out1)
    prs.save(out2)
    print(f"Saved editable 6-slide Demo PPTX to:\n  {out1}\n  {out2}")


if __name__ == "__main__":
    build()
