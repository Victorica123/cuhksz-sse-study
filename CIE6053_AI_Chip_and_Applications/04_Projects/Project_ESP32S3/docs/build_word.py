"""Build two Word deliverables using editable paragraphs, headings and tables."""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from speech import QA, SLIDES

HERE = Path(__file__).resolve().parent
FONT = "Microsoft YaHei"


def xml(parent, tag, **attributes):
    element = OxmlElement("w:" + tag)
    for name, value in attributes.items():
        element.set(qn("w:" + name), str(value))
    parent.append(element)
    return element


def document(title, subtitle):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.1)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.65)
    for name, size in (("Normal", 11), ("Title", 24), ("Subtitle", 10),
                       ("Heading 1", 16), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.name, style.font.size = FONT, Pt(size)
        style.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT)
        style.font.color.rgb = RGBColor.from_string("000000")
        style.font.bold = name in {"Title", "Heading 1", "Heading 2"}
        style.font.italic = False
        props = style.element.pPr
        if props is not None:
            for border in list(props.findall(qn("w:pBdr"))):
                props.remove(border)
        f = style.paragraph_format
        f.line_spacing = 1.26
        f.space_after = Pt(8 if name == "Normal" else 6)
        f.space_before = Pt(9 if name.startswith("Heading") else 0)
        f.keep_with_next = name != "Normal"
    doc.core_properties.title = title
    doc.add_paragraph(title, "Title")
    doc.add_paragraph(subtitle, "Subtitle")
    foot = sec.footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    foot.add_run("CIE6053   ").font.size = Pt(8)
    xml(foot._p, "fldSimple", instr="PAGE")
    return doc


def table(doc, widths, rows):
    t = doc.add_table(rows=0, cols=len(widths))
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, width in enumerate(widths):
        t.columns[i].width = Cm(width)
    borders = xml(t._tbl.tblPr, "tblBorders")
    for name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        xml(borders, name, val="single", sz=5, color="D9D9D9")
    margins = xml(t._tbl.tblPr, "tblCellMar")
    for name in ("top", "start", "bottom", "end"):
        xml(margins, name, w=105, type="dxa")
    for j, row in enumerate(rows):
        item = t.add_row()
        tr_pr = item._tr.get_or_add_trPr()
        xml(tr_pr, "cantSplit")
        if j == 0:
            xml(tr_pr, "tblHeader")
        for i, value in enumerate(row):
            cell = item.cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            xml(cell._tc.get_or_add_tcPr(), "shd", fill="24394F" if j == 0 else "FFFFFF" if j % 2 else "F3F6FA")
            p = cell.paragraphs[0]
            if i > 0 and widths[i] <= 4:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(value)
            run.font.size = Pt(10)
            run.bold = j == 0
            if j == 0:
                run.font.color.rgb = RGBColor.from_string("FFFFFF")
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def section(doc, title, *paragraphs):
    doc.add_heading(title, 1)
    for text in paragraphs:
        doc.add_paragraph(text)


def guide():
    doc = document("三格零件检查实施说明", "CIE6053 课程项目   ESP32-S3   2026年11月24日")
    section(doc, "任务与可行性",
            "用一张顶视图找出缺件和错放。先裁出托盘的三个固定格位，再把三个小图逐个交给同一套四分类模型。模型只认空位、螺母、垫片、螺钉。",
            "这个范围适合课程项目。相机一固定，就省掉了寻找格位的工作。难点是让螺母与垫片在照片里始终分得清。先调高度与光线，再拍正式数据。")
    table(doc, (2.6, 4.2, 9.9), [
        ("格位", "应放零件", "程序如何判断"),
        ("A", "垫片", "预期类为 washer（2）"),
        ("B", "螺母", "预期类为 nut（1）"),
        ("C", "螺钉", "预期类为 screw（3）"),
        ("任一格", "空位", "稳定识别为 empty（0）时显示 MISSING"),
    ])
    section(doc, "材料与首轮验收",
            "准备微雪 ESP32-S3-CAM-GC0308（SKU 33701）、USB 数据线、FAT32 microSD 卡、固定支架、哑光底板、灯，以及三类零件。每类至少 6 个独立实物。配件细图见原手册第 4 至 7 页。",
            "固定镜头和桌面三个位置，先用预览核对三格，再用 roi_config.h 锁定坐标。按界面完成一组摆放，点采一组。板子把三张 64×64 格位图存到卡，经 USB 同步到电脑。当前固件及操作命令见 README.md。")
    section(doc, "课程中的三个主题",
            "小卷积网络负责认零件，对应神经网络。同一权重导出 FP32 和 INT8 后进行比较，对应量化。ESP32-S3 在现场取图并直接给出结论，对应边缘计算。")
    doc.add_page_break()
    section(doc, "从数据到可烧录程序",
            "先运行 pc/demo.py，在电脑用绘制图跑完训练、转换、评估和三种托盘案例。输出进入 work/demo。实拍模型使用 artifacts 目录，命令见 README.md。")
    table(doc, (2.5, 7.6, 6.6), [
        ("阶段", "要做什么", "完成标准"),
        ("采集", "按 collect_plan.csv 拍 10 场，每场 20 次。S01 和 S07 各已有 10 次，从第 11 组接着拍。", "得到 600 张小图与核对后的 manifest.csv。"),
        ("训练", "同一摆放和同一实物只进一个数据组。按验证损失选择模型。", "保存 Keras 模型、训练历史及验证记录。"),
        ("量化", "从训练组选代表图校准，导出同权重 FP32 和 INT8。用验证组选置信度阈值。", "两份 TFLite 文件、量化参数和 PC 对比表。"),
        ("烧录", "embed 后重新编译。用同一张实拍小图比较 PC 与板端分数，再运行现场 inspect。", "串口输出能对应到实物所在的格。"),
    ])
    section(doc, "板端的四种判断",
            "两帧结果相同且均达到阈值时，按清单判为 OK、MISSING 或 WRONG。两帧不一致或分数不足时，格位标成 UNKNOWN。整盘有 UNKNOWN 就提示 RECHECK。有明确缺件或错放时显示 NG。三格均正确时显示 OK。")
    section(doc, "成员分工与交接",
            "A 搭工位并交实拍图和标签。B 交两个模型、阈值和电脑端结果。C 交固件、串口日志和板端测量。四人组可由 D 组织整盘验收与汇报。每人保留自己负责环节的证据，用于个人报告。")
    doc.add_page_break()
    section(doc, "实机记录",
            "实际板型和相机 ____________________   固件提交或哈希 ____________________",
            "工位照片和录像 ____________________   原始数据及日志目录 ____________________")
    table(doc, (8.5, 4.1, 4.1), [
        ("相同数据与相同板卡条件", "FP32", "INT8"),
        ("实拍测试集准确率 %", "", ""),
        ("模型大小 KiB", "", ""),
        ("模型使用工作区 KiB", "", ""),
        ("单格推理 P50 / P95 ms", "", ""),
        ("三格处理 P50 / P95 ms", "", ""),
        ("现场整盘 P50 / P95 ms", "", ""),
    ])
    table(doc, (11.1, 5.6), [
        ("整盘正式验收", "实测记录"),
        ("三格状态全部正确 / 100", ""),
        ("异常托盘误放行 / 70", ""),
        ("要求复检 / 100", ""),
        ("一个失败样本及照片编号", ""),
    ])
    doc.add_paragraph("P50 是中位数。P95 表示约 95% 的记录不超过该时间。单格时间只计模型调用。整盘时间包括相机取图、前处理和第二帧等待。")
    doc.add_paragraph("将每版 bench 的 100 轮串口日志及正式测试 CSV 交给 pc/summarize.py 汇总。100 次正式摆放含 30 次齐全、30 次缺件、30 次错放及 10 次混合。遮挡与异物测试另记。")
    doc.save(HERE / "实施说明.docx")


def speech():
    doc = document("三格零件检查五分钟讲稿", "CIE6053 小组展示   五分钟讲解   三分钟问答")
    for i, (title, timing, speaker, words) in enumerate(SLIDES, 1):
        if i == 4:
            doc.add_page_break()
        doc.add_heading(f"{i:02d} {title}", 1)
        doc.add_paragraph(f"{timing}    {speaker}", "Subtitle")
        doc.add_paragraph(words)
    doc.add_paragraph("实测补词  INT8 文件大小 ______  单格 P95 ______  异常误放行 ______  失败案例 ______")
    doc.add_page_break()
    doc.add_heading("三分钟问答备忘", 1)
    for question, answer in QA:
        doc.add_heading(question, 2)
        doc.add_paragraph(answer)
    doc.save(HERE / "五分钟讲稿.docx")


if __name__ == "__main__":
    guide()
    speech()
