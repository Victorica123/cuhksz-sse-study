"""Author the six-slide SVG source for PPT Master's editable PowerPoint export."""
import argparse
from pathlib import Path
from xml.sax.saxutils import escape

from speech import SLIDES

INK = "#172B3D"
PAPER = "#FAF9F5"
WHITE = "#FFFFFF"
TEAL = "#096960"
MUTED = "#4C6173"
EDGE = "#C5D2DA"
TINT = "#E1EFEA"
GOLD = "#F4C071"


class Slide:
    def __init__(self, index, title=None, dark=False):
        self.index = index
        self.dark = dark
        self.parts = []
        self.rect(0, 0, 1280, 720, INK if dark else PAPER, role="background")
        if title:
            self.text(72, 100, title, 48, weight=700)
        self.line(72, 658, 1208, 658, "#537084" if dark else EDGE)
        self.text(72, 686, "CIE6053   三格零件检查", 18)
        self.text(1184, 686, f"{index:02d}", 18)

    def rect(self, x, y, w, h, color, stroke=None, role=None):
        border = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
        semantic = f' id="background" data-pptx-role="{role}"' if role else ""
        self.parts.append(f'<rect{semantic} x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"{border}/>')

    def text(self, x, y, value, size=29, color=None, weight=400):
        color = color or (WHITE if self.dark else INK)
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(value)}</text>')

    def line(self, x, y, x2, y2, color=EDGE, width=2):
        self.parts.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    def circle(self, x, y, radius, color, stroke=None):
        border = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"{border}/>')

    def parcel(self, x, y, label, part, empty=False, dark=False, size=176):
        self.rect(x, y, size, size, "#233E50" if dark else WHITE, GOLD if empty else EDGE)
        self.text(x+16, y+35, label, 24, GOLD if empty and dark else None, 700)
        cx, cy = x+size//2, y+size//2
        if part == "washer":
            self.circle(cx, cy, 31, "#85D2C0" if dark else TEAL)
            self.circle(cx, cy, 19, "#233E50" if dark else WHITE)
        elif part == "screw":
            self.rect(cx-6, cy-23, 12, 56, "#85D2C0" if dark else TEAL)
            self.rect(cx-22, cy-27, 44, 12, "#85D2C0" if dark else TEAL)
        elif part == "nut":
            self.rect(cx-27, cy-26, 54, 52, TEAL)
            self.circle(cx, cy, 13, WHITE)
        else:
            self.line(cx-25, cy, cx+25, cy, GOLD if dark else TEAL, 3)

    def save(self, path):
        role = "cover" if self.index == 1 else "content"
        source = f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720" font-family="Microsoft YaHei" lang="zh-CN" data-pptx-page-role="{role}">\n'
        path.write_text(source + "\n".join(self.parts) + "\n</svg>\n", encoding="utf-8")


def slides():
    s = Slide(1, dark=True)
    s.text(72, 132, "ESP32-S3 端侧视觉", 27, "#85D2C0", 700)
    s.text(72, 242, "三格零件", 72, weight=700)
    s.text(72, 330, "完整性检查", 72, weight=700)
    s.text(74, 430, "找出缺件和错放的格位", 32)
    for x, slot, part, text in [(650,"A","washer","垫片"), (835,"B","empty","缺螺母"), (1020,"C","screw","螺钉")]:
        s.parcel(x, 220, slot, part, part == "empty", True, 158)
        s.text(x+12, 428, text, 24, GOLD if part == "empty" else WHITE)
    yield s

    s = Slide(2, SLIDES[1][0])
    s.text(72, 182, "固定相机和托盘", 28, TEAL, 700)
    s.rect(72, 211, 470, 324, WHITE, EDGE)
    for x, slot, part in [(97,"A","washer"),(240,"B","empty"),(383,"C","screw")]:
        s.parcel(x, 302, slot, part, part == "empty", size=120)
    s.text(96, 492, "320 × 240 顶视画面示意", 23, MUTED)
    s.line(564, 372, 613, 372, TEAL, 4)
    s.line(599, 362, 613, 372, TEAL, 4)
    s.line(599, 382, 613, 372, TEAL, 4)
    for y, label, detail in [(198,"裁三张小图","每格 64 × 64 灰度"),
                              (337,"同一个小模型认四类","空位、螺母、垫片、螺钉"),
                              (476,"和清单逐格核对","B 格为空  ·  MISSING")]:
        s.line(652, y+17, 1200, y+17)
        s.text(652, y, label, 29, TEAL, 700)
        s.text(652, y+63, detail, 28)
    yield s

    s = Slide(3, SLIDES[2][0])
    s.text(72, 184, "同一小型卷积网络", 29, TEAL, 700)
    s.line(72, 212, 1208, 212)
    for x, name, precision, body in [(72,"FP32","32 位浮点","作为比较基线"),
                                    (675,"INT8","8 位整数","用训练组代表图校准")]:
        s.text(x, 324, name, 65, INK, 700)
        s.text(x+2, 383, precision, 31)
        s.text(x+2, 434, body, 26, MUTED)
    s.line(630, 246, 630, 452)
    s.rect(72, 490, 1136, 108, TINT)
    s.text(99, 533, "两版用同一份测试图", 30, TEAL, 700)
    s.text(99, 576, "比较认对多少、模型多大、同板跑多久", 28)
    yield s

    s = Slide(4, SLIDES[3][0])
    s.text(72, 170, "演示脚本   pc/demo.py", 26, TEAL, 700)
    for y, i, action, output in [(257,"01","摆齐三类零件","整盘 OK"),
                                  (361,"02","拿走 B 格螺母","B 格 MISSING"),
                                  (465,"03","将螺母放进 A 格","A 格 WRONG")]:
        s.text(75, y, i, 25, TEAL, 700)
        s.text(152, y, action, 31)
        s.text(758, y, output, 30, TEAL, 700)
        s.line(72, y+25, 1208, y+25)
    s.text(72, 575, "电脑输入为绘制测试图。现场演示换成相机画面与串口。", 25, MUTED)
    yield s

    s = Slide(5, SLIDES[4][0])
    s.text(72, 173, "到货后填写", 26, TEAL, 700)
    left, right, y0, step = 72, 750, 213, 56
    s.rect(left, y0, right-left, step, INK)
    s.text(88, y0+36, "同一块板与同一批图", 24, WHITE, 700)
    s.text(485, y0+36, "FP32", 23, WHITE, 700)
    s.text(618, y0+36, "INT8", 23, WHITE, 700)
    metrics = ["实拍识别准确率  %", "模型文件  KiB", "单格推理 P50 / P95  ms", "现场整盘 P95  ms", "异常误放行  / 70"]
    for i, label in enumerate(metrics, 1):
        y = y0+i*step
        s.rect(left, y, right-left, step, WHITE if i%2 else "#EDF2F6")
        s.text(88, y+37, label, 22)
        s.line(469, y, 469, y+step)
        s.line(602, y, 602, y+step)
    s.rect(794, y0, 414, 336, WHITE, EDGE)
    s.text(813, y0+44, "现场照片或失败样本", 25, MUTED)
    s.text(72, 600, "正式验收 100 次摆放，含 70 次异常。", 25, MUTED)
    yield s

    s = Slide(6, SLIDES[5][0])
    for i,(owner, task, handoff) in enumerate([("A","工位与数据","实拍图与标签"),
                                               ("B","模型与量化","两份模型与电脑评估"),
                                               ("C","固件与实测","串口日志与整盘记录")]):
        y = 218 + i * 112
        s.text(72, y, owner, 38, TEAL, 700)
        s.text(161, y, task, 31, INK, 700)
        s.text(620, y, handoff, 29, MUTED)
        s.line(72, y+27, 1208, y+27)
    s.text(72, 594, "现场第一关  卡里存出一张整图和三张格位图", 30, TEAL, 700)
    yield s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    args = parser.parse_args()
    svg = args.workspace / "svg_output"
    notes = args.workspace / "notes"
    svg.mkdir(parents=True, exist_ok=True)
    notes.mkdir(parents=True, exist_ok=True)
    for slide, (title, time, who, script) in zip(slides(), SLIDES, strict=True):
        stem = f"{slide.index:02d}_tray"
        slide.save(svg / (stem + ".svg"))
        (notes / (stem + ".md")).write_text(f"{time}  {who}\n\n{script}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
