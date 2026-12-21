# 三格零件完整性检查

CIE6053 课程项目。ESP32-S3 相机拍一张托盘图，裁出 A、B、C 三格，识别空位、螺母、垫片和螺钉。正确清单为 **A 垫片、B 螺母、C 螺钉**。原方案的卷积神经网络保留作 FP32／INT8 对照；当前实机采用轮廓特征加 INT8 小网络。

## 续接入口（2026-11-27 终版实测收口）

当前已完成 **360° 旋转增强轮廓 INT8 固件** 编译烧录、全新独立测试集 `S39`（20 组 = 60 张新实物 ROI）板端与电脑一致性核对、100 轮固定图计时、以及 **齐全 / B 缺件(+C 竖放) / A-B 错放** 三大核心现场工况实机验证（15/15 全胜）。项目全过程说明已整理为独立 PDF 报告，初版 Demo PPT（6 页，不含分工页）已生成。

### 最新最终结果汇总

| 内容 | 当前证据与含义 |
| --- | --- |
| 现行固件 | `firmware/parts_tray_shape_int8.bin`（轮廓特征 + 360° 12 角度旋转增强 + 贴边阴影峰值 `kWeakBorderPeak=55`）；SHA-256 为 `fdf7bea17a29f3294fa5127c4c6b1ab87df57bfd6e4a9691357745b3a56037fb`（已刷入 COM3）。`S39` 冻结盲测版（`peak=38`，SHA-256 `a425c16c...`）备份于 `work/hardware/fixed-roi/frozen-s39-shape-rot.bin`。 |
| 当前配置 | COM3；三框 A `(54,89,64,74)`、B `(135,104,62,61)`、C `(206,96,62,68)`；置信度门槛 0.80，两帧检查间隔约 100 ms。 |
| 训练与模型 | 312 张训练图经 `pc/shape_int8.py --augment-rotations 12` 扩增至 3,744 特征样本；模型在 `work/formal/available-data/combined-shape-rot/`（`7,624 B`，TFLM arena `2,764 B`）。 |
| 全新独立测试集 `S39` | 20 组 = 60 张 05–06 号新实物 ROI（冻结盲测）。板上直接回放 SD 卡原图，**与 PC 一致率 `60/60 (100%)`**（最大概率差 `0.00005`），Top-1 准确率 **`56/60 (93.3%)`**（45 个金属件 `45/45 = 100%`；对比同集 CNN FP32 `58.3%`、CNN INT8 `55.0%`、旧无旋转增强轮廓版 `80.0%`）。唯一 4 处错判全为 A 格为空时右上角隔板贴边暗影峰值 `39–43` 略高于门槛 `38`。见 [S39 评估](work/formal/s39-eval/metrics.json) · [S39 拼板](work/formal/s39-eval/s39-contact.png) · [板端实录](work/formal/shape-rot-device/metrics.json)。 |
| 同板 100 轮测速 | `bench S39P001`：单格 Invoke P50/P95 **`1.249 / 1.256 ms`**，三格完整处理（含 OpenCV）P50/P95 **`398.68 / 398.68 ms`**（较同板 CNN FP32 `1533.0 ms` 快 **3.85×**，较 CNN INT8 `535.1 ms` 快 25%）。CNN 同权重 FP32 vs INT8 量化对照独立保留于 [s01-device/metrics.json](work/formal/s01-device/metrics.json)。 |
| 三大现场实机工况 | 齐全（含 -45° 螺钉）：`5/5 TRAY OK`（P95 `1.131 s`）；B 缺件（含 0° 竖放螺钉）：`5/5 TRAY NG`（B `MISSING 0.992`，P95 `1.108 s`）；A/B 互换错放：`5/5 TRAY NG`（A `WRONG 0.94–0.98`，B `WRONG 0.996`，P95 `1.131 s`）。见 [齐全](work/hardware/fixed-roi/demo_correct.png) · [缺件](work/hardware/fixed-roi/demo_missing_b.png) · [错放](work/hardware/fixed-roi/demo_wrong_ab.png)。 |
| 计划差异声明 | 原 Proposal 计划 400 次采集（1,200 ROI）、L0/L1 双光照及 100 次现场独立摆放验收；实际在单一桌面漫射光照下核对有效 462 ROI（含 `S39` 独立测试 60 ROI），完成 `S39` 20 盘板端回放与三大工况 15 次现场实测，未执行 100 次现场独立摆放。所有报告均按实际分母如实陈述。 |

## 文件入口

- **Luo Xi 个人结题报告（2026-12-13，7 页论文版）**：[提交 PDF](docs/CIE6053_Individual_Report_Luo_Xi.pdf) · [可编辑 Word](docs/CIE6053_Individual_Report_Luo_Xi.docx)。内容依据同名 23 页项目技术报告与原始记录，版式沿用参考稿的 Latin Modern Roman 字体、摘要、编号章节和三线表。保留个人工位标定、数据核对、CNN 对照、故障诊断和团队衔接，附 4 图、5 表。冻结 S39 结果为 56/60。PDF SHA-256 为 `524ea7c3b25915ef4a0caca48416f7205ab275afbd679603ce4e7630ff84c319`，已在原路径替换旧版。

- [小组交付总包（含 PDF、Demo PPT、121 秒实机录像、全套素材与原始日志）](docs/CIE6053_ESP32S3_小组交付总包.zip)
- [项目全过程说明与实测报告（极简终版 PDF）](docs/ESP32S3_三格零件检查_项目全过程说明与实测报告.pdf)
- [实机全工况演示录像（121 秒 1280×720 H.264 MP4）](docs/ESP32S3_实机演示录像.mp4) · [同步串口原日志](docs/ESP32S3_实机演示录像.log)
- [可编辑演示 Demo PPT（6 页初版，不含分工）](docs/三格零件检查_Demo初版.pptx)（同步更新至 [三格零件检查.pptx](docs/三格零件检查.pptx)）
- [一键录制演示视频工具](Record_Demo_Video.cmd) · [项目全过程说明 HTML](docs/ESP32S3_三格零件检查_项目全过程说明与实测报告.html)

当前程序基于用户提供的 `ESP32S3_INT8(1).pdf` 内嵌工程。原 PDF 保留了器材、接线和工位细图。它的第 4 至 11 页适合对照搭工位。题目用到课程的神经网络、量化和边缘计算。

## 实机调试记录

以下记录对应各次测试时的固件和摆法。当前结论以顶部续接入口为准，其中“尚未通过”“板上继续使用旧版”等描述保留为当时状态。

2026-11-27 [当前轮廓 INT8 固件](firmware/parts_tray_shape_int8.bin) 已启用贴边弱轮廓筛选。同一 B 缺件摆法在板上复测 20 次，20 次均正确报告 B 缺件，A、C 通过，耗时 P95 为 1.097 s。SD 卡里 S07 的 30 张原图全部答对并达到 0.80 门槛。固件 SHA-256 为 `086780828447fd0aa7a5f249031878e9bad4f383cd98c2f39e8a62ef7872d5d5`。[实测汇总](work/hardware/fixed-roi/border-filter-test.json) · [串口日志](work/hardware/fixed-roi/border-filter-board.log)

320×240 画面中的三框为 A `(54,89,64,74)`、B `(135,104,62,61)`、C `(206,96,62,68)`，每项依次为左、上、宽、高。B 框上沿下移 7 像素时，B 缺件摆法复测三次均正确，实机三格裁图与电脑逐像素一致。[当前框预览](work/hardware/fixed-roi/roi-preview.png) · [B 框微调实测](work/hardware/fixed-roi/b-top-results.json)

随后在现有摆法重复检查 20 次。A、C 各通过 20 次，B 为空但 20 次均为 `UNKNOWN`，整盘全数复检。加拍的 B 图显示误识别轮廓接触上沿。电脑试验跳过接触上沿的轮廓后，4 张 B 空格图从答对 2 张变成 4 张，达到门槛的从 1 张变成 3 张，S07 仍为 30/30。这是电脑对照，稳定性以板端复测为准。[板端重复测试](work/hardware/fixed-roi/b-missing-repeat.json) · [轮廓对照](work/hardware/fixed-roi/b-missing-repeat-detail.png)

固定工位首次齐全摆放实测两次均为 `RECHECK`。第二次 A 垫片和 C 螺钉通过，B 螺母得分 0.527，低于 0.80 门槛。另采一帧的 B 小图在电脑回放最高分为螺母 0.668。B 中的零件完整，位置略偏左上，下一次先移到框中央复测。[齐全摆放串口日志](work/hardware/fixed-roi/live-correct.log) · [三格小图](work/hardware/fixed-roi/live-correct-rois.png)

将 B 螺母移近框中央后，三次复测 B 均通过。前两次整盘返回 `RECHECK`，第三次三格均通过并返回 `TRAY OK`，端到端耗时 1.095 s。该组为同一次摆放的复测。[齐全复测记录](work/hardware/fixed-roi/live-correct-retest.log)

固定工位 B 缺件测试拍到 A 垫片、B 空、C 螺钉。板端三次均报 `RECHECK`。随后用电脑逐帧回放三次取图，B 两张识别为空，一张将右侧隔板附近的轮廓判断为螺钉，得分 0.84；C 三张的最高分均为螺钉，其中一张低于 0.80。缺件案例尚未通过。[板上日志](work/hardware/fixed-roi/live-missing.log) · [逐帧回放](work/hardware/fixed-roi/live-missing-scores.csv)

拆掉挡板后复测同一 B 缺件摆法。A 和 C 三次均通过。B 两次把空位误判为螺钉，另一次提示复检。对 B 小图做轮廓检查，误识别区域接触框的上沿。电脑试裁掉上方 6 行再缩回 64×64，当前空位得分 0.957，之前抓取的 B 螺母得分 0.914。此项为电脑试裁，板端复测仍使用现有坐标。[拆挡板后板端日志](work/hardware/fixed-roi/live-missing-after-divider.log) · [误识别轮廓](work/hardware/fixed-roi/live-missing-after-divider-detail.png)

轮廓 INT8 初次部署时，用 SD 卡中的 S07 原图回放，板上答对 30/30，10,290 项量化输入与电脑逐项一致。三格处理 P95 为 420.5 ms，程序分区为 3 MiB。首次调整取景后，再用 SD 卡回放 `S07P004` 的三张小图，结果一致。筛选规则启用前的上一版固件存于 `work/hardware/fixed-roi/previous-shape.bin`。[轮廓初次实机指标](work/formal/shape-device/comparison.json)

同板也对照了加入桌面 S01 后的 [FP32](firmware/parts_tray_fp32.bin) 和 [INT8](firmware/parts_tray_int8.bin) 卷积模型。两版同权重导出，6 组固定输入的 18 张图在电脑和板端分类一致。三格处理第 95 百分位分别为 1533.0 ms 和 535.1 ms。S01 卷积 INT8 固件 SHA-256 为 `9e4d78cdd77eb3dbea7ab0b235ba65fb5292effcbf0c2022aa811780a6bb7420`。前一版 USB 同步固件在 `work/hardware/parts_tray_int8.previous.bin`。[卷积复核日志和指标](work/formal/s01-device/metrics.json)

USB 读卡功能验证时，`S01P001` 至 `S01P010` 的 30 张 PGM 两次读回字节一致。[同步版烧录校验](work/hardware/sd-usb-board.log) · [桌面首轮对照](work/pilot/试训结果.md#桌面首轮补采)

桌面 `S07` 首批 10 组完成 USB 同步和电脑回放。换版前的对比度模型答对 16/30，加入 S01 后的对比度候选答对 27/30，轮廓候选答对 29/30。`S07` 本轮保留作验证，三组结果使用相同的 30 张图。[验证记录](work/pilot/试训结果.md#桌面-s07-验证)

暂停拍摄时，利用已拍的桌面 174 张和旧试训 138 张做小样本对照。合并数据的卷积 INT8 在桌面 S07 电脑回放答对 28/30，轮廓 INT8 答对 30/30。[现有照片训练记录](work/pilot/试训结果.md#暂停采集后用现有照片训练)

11,776 B 的卷积模型随固件存入闪存，`inspect` 使用相机实时推理。更新前的对比度固件已实测插卡后运行 `snap S99P027`、`replay S99P027`、100 轮 `bench S99P027` 和 `unmount`。同一组三格的模型处理时间中位数 534.8 ms，第 95 百分位 534.8 ms。此次是单个输入的功能和计时检查，整盘准确率要按正式摆放测试。[原固件闪存校验](work/hardware/current-board-flash.log) · [计时日志](work/hardware/current-board-sd.log)

课程的 [Final Project Guideline](<../Final Project Guideline(1).pdf>) 第 1 页要求有原型或实验、至少覆盖三个课程主题。小组 3–4 人，PPT 写明每个人的贡献，汇报 5 分钟、问答 3 分钟，每人单独提交报告。正式采集将 [ESP32 项目手册](<../ESP32S3_INT8(1).pdf>) 的 400 次摆放缩减为 200 次，按实物编号划分，采用同一种桌面光照，并进行同板 FP32／INT8 对照。实测结论对应本次桌面光照。现有试训图和结果见 [试训记录](work/pilot/试训结果.md)。

## USB 实时预览

连接板子后，在 Windows 双击 [Camera Preview.cmd](<Camera Preview.cmd>)。程序发现只有一块 ESP32 USB 板子时会自动开始。也可以手动选串口，本机是 `COM3`。窗口显示 320×240 彩色画面，格位框跟随板上坐标。点 **保存预览 PNG** 可直接保存到桌面「采集画面」。预览只需要 USB。

按窗口提示摆放零件，点 **采一组** 就能把一张整图和三张格位小图按编号存进 `captures/`。**定时拍本轮** 每 15 秒拍一组，每轮四组，拍够自动停。每张拍完会提示下一组摆法。再次打开会从未完成的编号接着拍。这是试采入口，正式采图按下方摆放表在固定工位用 `snap` 保存到 SD 卡。

换电脑时，在项目目录装一次预览依赖。有最新版采集固件时，之后直接双击启动文件。暂停预览或关闭窗口后，就能在同一个串口上运行其他命令。

```powershell
uv venv --python 3.11 .venv
uv pip install --python .venv/Scripts/python.exe Pillow==12.0.0 pyserial==3.5
```

## 先在电脑看一遍

在项目根目录打开 PowerShell，使用 Python 3.11。

```powershell
uv venv --python 3.11
uv pip install -r requirements.txt
.\.venv\Scripts\python.exe pc/demo.py
```

已有 Python 3.11 时也可用 `python -m venv .venv`，再用 `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`。电脑演示生成绘制图，训练一次，导出 FP32 和全整数 INT8，回放齐全、缺 B、A 错放。输出在 `work/demo/`，摘要是 `demo_report.json`。演示图和模型只用于打通程序。

## 先拍一张整图和三张格位图

板卡为微雪 ESP32-S3-CAM-GC0308（SKU 33701）。板子只接 USB 就可以试拍，电脑会收到一张整图和从同一张照片裁出的三个格位小图。数据集在电脑上用于训练，训练好的模型随固件写入板子的闪存。SD 卡用来在板上保存照片、回放样本和跑固定样本计时。

`COM3` 是本机的板卡端口。当前的 INT8 固件已包含采集和回放命令，可直接执行 `python pc/usb_capture.py --port COM3`。首次使用一块尚未安装项目固件的板子时，可在项目根目录运行以下命令，安装[采集固件](firmware/parts_tray_capture.bin)后试拍。

```powershell
python -m pip install esptool==4.14.0
python -m esptool --chip esp32s3 --port COM3 --before usb_reset write_flash 0x0 firmware/parts_tray_capture.bin
python pc/usb_capture.py --port COM3
```

整图在 `work/usb_capture/S00P001F.PGM`，A、B、C 是三张 64×64 小图。重复试拍会更新这四个文件。用 `python pc/preview.py work/usb_capture/S00P001F.PGM` 生成三框预览。按实拍改 `firmware/main/roi_config.h`，重新烧录。把同一颗螺母轮流放进三格，确认它只出现在对应小图中，再固定工位。

需要修改格位坐标或挂载模型时，将工程放到英文路径，例如 `D:\parts_tray`。使用 ESP-IDF 5.5.2 的终端，在 `firmware` 运行以下命令。首次设置目标时运行 `set-target`。

```powershell
idf.py set-target esp32s3
idf.py build
idf.py -p COM3 flash monitor
```

插了 SD 卡时，可以用 `python -m serial.tools.miniterm COM3 115200 --eol CRLF` 打开串口，看到 `tray>` 后输入以下命令。退出串口终端用 Ctrl+]。看到成功保存与卸载回执后，将卡里的 PGM 复制到项目根目录的 `captures/`。

```text
preview S00P001
snap S00P001
unmount
```

## 正式采集和两版固件

1. 保持相机、桌面 A、B、C 三个位置和光源稳定，核对螺钉能否完整入框。每类实物分别编号 01–06。按 [正式摆放表](collect_plan.csv)，01–03 用于训练，04 用于验证，05–06 用于测试。三类零件在三个格位轮换。每次移动或转动零件，手离开画面后再拍。
2. 关闭已有的预览窗口，运行 `Camera Preview.cmd --formal-all`。照窗口提示摆放后点 **采一组 · 存卡并同步**，成功后会显示下一组。本场结束会自动显示下一场的摆法，关闭重开从首个缺图编号接拍。需要单场运行可用 `--formal-session 1`。按钮用 `snap` 存卡，再用 `fetch` 将同一组三张 PGM 通过 USB 读到 `work/formal/captures/`。同步中断后再点一次可补读该组。工位检查整图可用 `preview S01P000` 和 `unmount` 存到卡上。
3. 正式采集共 10 场、200 次摆放。训练用 `S01`、`S32` 至 `S36`，验证用 `S07` 和 `S38`，测试用 `S39`、`S40`。每场 20 次，每格每类各 5 张。S01 第 11 至 20 组中 7 组可直接使用，3 组按原摆法安排补拍，原片保留。采完据实核对标签、实物编号和文件，再把正式记录保存为项目根目录的 `manifest.csv`。[首批照片记录](work/pilot/sd-pilot-plan.csv) · [第二批照片核对](work/formal/s01-11-20-contact.png) · [补拍编号](work/formal/retakes.csv)

正式摆放表可用 `python pc/plan.py --per-session 20 --first-session 31 --capture-dir work/formal/captures --reuse-sd-trials --retakes work/formal/retakes.csv --single-light` 重新生成。已有表时，脚本会保留原记录。正式数据就绪后，在项目根目录运行以下训练命令。

需要从卡上补读已有编号时，暂停预览后运行 `python pc/usb_capture.py --port COM3 --out work/formal/captures --from-sd S01P011 S01P012`。程序核对已存在的文件，再复制缺失的文件。

```powershell
python pc/pipeline.py audit
python pc/pipeline.py train
python pc/pipeline.py export
python pc/pipeline.py evaluate --split val --threshold 0.80
python pc/pipeline.py evaluate --split test --threshold 0.80
python pc/pipeline.py embed --model artifacts/parts_int8.tflite
```

正式训练、验证、测试分别有 360、120、120 张。训练集每类 90 张，仍可各抽取 75 张作为 INT8 校准图。`audit` 检查跨组实物编号、缺图、图片格式和跨组复制。用验证集确定置信度门槛，写到 `roi_config.h` 后再跑测试。USB 试训与复跑命令见 [试训结果](work/pilot/试训结果.md)。

在 ESP-IDF 终端运行 `idf.py reconfigure`、`idf.py build`、`idf.py -p COM3 flash monitor`。从验证组挑 4–8 组三格小图，覆盖四类。确认原样 PGM 在卡根目录。板上运行 `replay S07P001`，和电脑端 `python pc/replay.py work/formal/captures/S07P001` 的同一份模型输出核对，再用 `inspect` 看现场。用同一组测试 PGM 执行 `bench S39P001`。换成同一训练权重导出的 `parts_fp32.tflite` 后重复嵌入、编译和测试，记录两版的启动日志、模型字节和工作区。

```powershell
python pc/summarize.py --bench fp32_bench.log
python pc/summarize.py --bench int8_bench.log --trials trial_log.csv
```

`--trials` 读取填写完的正式测试表。独立摆放 100 次，包含齐全、缺件、错放各 30 次，以及缺件和错放同时出现 10 次。记录整盘完全正确、异常误放行、复检和端到端延迟。异物与遮挡另记。说明和 PPT 的实机栏目用实际日志和汇总补齐。

## 轮廓 INT8 固件复现

从 [ESP Component Registry](https://components.espressif.com/components/espressif/opencv/versions/4.10.0~3/readme) 获取 `espressif/opencv` `4.10.0~3`，解包后用项目的 `firmware/prepare_shape_opencv.py` 限定所需模块。`PARTS_OPENCV_DIR` 指向解包得到的 `opencv` 目录。普通卷积固件沿用基本配置。轮廓固件使用 `sdkconfig.shape` 与 `partitions_shape.csv`。

```powershell
python firmware/prepare_shape_opencv.py D:/libraries/opencv
python pc/shape_int8.py embed --model-dir work/formal/available-data/combined-shape --filter-weak-border
Set-Location firmware
idf.py -B build-shape -D PARTS_OPENCV_DIR=D:/libraries/opencv -D SDKCONFIG=sdkconfig.shape.local -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;sdkconfig.shape" build
```

板上可用 `replay S07P004` 回放三格，`shape_inputs S07P004` 输出 343 项量化输入，`bench S07P004` 进行 100 轮固定图计时。电脑回放用 `pc/shape_int8.py replay` 时同样传入 `--filter-weak-border`。[具体结果](work/pilot/试训结果.md#轮廓-int8-的板端回放)

技术依据见 [微雪板卡资料](https://docs.waveshare.com/ESP32-S3-CAM-OVxxxx)、[乐鑫 ESP-IDF v5.5.2](https://github.com/espressif/esp-idf/releases/tag/v5.5.2)和 [Google 整数量化说明](https://developers.google.com/edge/litert/conversion/tensorflow/quantization/post_training_integer_quant)。

## 交付记录

2026-11-27 用同一批实拍图对照了形状识别。先减去格底的背景，把零件移到小图中央，再把轮廓特征交给 INT8 分类器。在电脑回放中，留出的 `S25` 从 22/36 提升到 36/36，0.80 门槛下有 31 张答对并通过。模型头为 7,624 B，图像仍由电脑上的 OpenCV 处理。板子的 `inspect` 继续使用已烧录的对比度版。[试验和复跑命令](work/pilot/试训结果.md#轮廓识别对照)

2026-11-27 定向采集 `S26` 的 12 组已核对，`S26P002` 按要求排除，`S26P003` 和 `S26P004` 因 B、C 交换排除。`pilot_targeted.csv` 用其余 9 组补充训练，留出的 `S25` 上 INT8 从 19/36 提升到 22/36，螺母与垫片合计从 1/18 提升到 4/18。最新电脑试训模型在 `work/pilot/targeted/`。[对照结果](work/pilot/试训结果.md#螺母和垫片定向补采)

2026-11-27 增加 `Camera Preview.cmd --training-round 26`。螺母、垫片、空格在 A、B、C 间轮换，六种摆法各拍两组，共 12 组。每个格位各有四张螺母图、四张垫片图和四张空格图，用于定向补充训练。[对照采集安排](work/pilot/试采清单.md)

2026-11-27 对比度处理接入电脑训练、量化校准、电脑回放和板端。`pilot_contrast.csv` 留出 `S25`。验证 174 张小图的 Python/C++ 结果逐像素一致。对比度版 INT8 在旧验证集答对 20/24，在 `S25` 答对 19/36。当时烧录的 INT8 试验固件 SHA-256 为 `a4c7501007178580113c6a9b3036a19cf60178f38752708b20063229c3e721ce`。COM3 的 `inspect` 返回复检，实测 1.36 秒，预览和采集均通过。[板端日志](work/pilot/contrast-board.log)

2026-11-27 `S25P001` 至 `S25P012` 摆法核对通过。`pilot.csv` 现有 171 张格位图。直接加入 `S25` 微调，原验证集为 13/24，低于室内光版的 17/24，室内光版的样本快照为 `pilot_model.csv`。留出 `S25` 做另一次对照时，统一小图对比度使该批 INT8 从 9/36 增至 19/36。[每种摆法三组的效果](work/pilot/试训结果.md#每种摆法三组的效果)

2026-11-27 增加 `Camera Preview.cmd --training-round 25`。窗口保持同一种摆法连续拍三组，分别提示居中、转角度和在格内微移，四种摆法合计 12 组。下一步核对 `S25P001` 至 `S25P012` 的实际摆放再加入训练。[补采安排](work/pilot/试采清单.md)

2026-11-27 室内光 `S24P001` 至 `S24P008` 全部核对通过。`pilot.csv` 现有 135 张格位图，111 张训练，原 24 张仍用于验证。与从头训练和按摆法平衡的对照相比，旧大框权重加室内光样本微调在同一批验证图上答对最多，INT8 为 17/24，其中 1 张达到 0.80 并答对。已保留微调版和复现用起始权重。[室内光试训](work/pilot/试训结果.md#室内光补采结果)

2026-11-27 增加室内光补采入口 `Camera Preview.cmd --training-round 24`，沿用四种摆法各拍两组的流程，使用编号 `S24P001` 至 `S24P008`。界面提示稳住相机和盒子、先看清轮廓，第二遍换零件角度。[补采安排](work/pilot/试采清单.md)

2026-11-27 复核亮度与识别下降。当前大框 INT8 的 24 张验证图整体增亮 20 个灰度级后，从答对 12 张降至 8 张。受控微调中，使用或省略亮度与位置扰动均为 16/24。采集优先固定镜头和灯光，保留同光照下的不同摆法用于对照。[诊断记录](work/pilot/试训结果.md#拍摄与错分复核)

2026-11-27 补采 8 组核对完成，三框加宽 5 至 6 像素、加高 16 至 17 像素。使用 `pc/recrop.py` 从 37 张原始整图重裁出 111 张小图，电脑重裁与板上裁图逐像素相同。大框固件已刷入并验证，SHA-256 为 `8d4b4565a10b365ef27c1aca8f9e819284039cb1c8a25449ddfa5dd971aa9242`。加入新样本后在同一批 24 张验证图上，旧框和大框 INT8 分别答对 11 张、12 张。[新旧框对照](work/hardware/tray-alignment-check.png) · [试训对照](work/pilot/试训结果.md)

2026-11-27 增加 `Camera Preview.cmd --training-round`。窗口依次显示 `S23P001` 至 `S23P008` 的摆法和角度提示，按文件进度续拍。此轮包含同四种摆法的两遍，每组手动确认画面后拍摄。[补采安排](work/pilot/试采清单.md)

2026-11-26 `S21P005` 核对通过，四种基础摆法齐全。按实际画面建立 `pilot.csv`，用 63 张实拍格位图训练，24 张按拍摄场次留作验证。经类别权重平衡后，FP32 答对 17 张，INT8 答对 18 张。两版均未有格位达到 0.80 门槛。保留当前模型和逐图分数，继续补拍换位和新实物验证。[实拍试训结果](work/pilot/试训结果.md)

2026-11-26 核对补拍的 7 组照片，实际全部为 A 螺母、B 螺钉、C 空。其中 `S21P001` 和 `S22P002` 与提示一致。原图保留，按实际摆放使用。`S21P004` 已拍到 A 螺钉、B 空、C 垫片，整图和各格小图核对通过。下一组用 `--retake S21P005` 采集 A 空、B 垫片、C 螺母。[补拍核对](work/pilot/补拍核对.png)

2026-11-26 首轮采集收到 20 张整图和 60 张格位图，文件尺寸和内容完整。逐图核对后确认 20 组均为 A 垫片、B 螺母、C 螺钉，保留为齐全样例。从 `S21P001` 开始补拍三种换位及空格摆法；`S22P001` 至 `S22P004` 留作第二套实物验证。补齐并核对实际摆放后再建 `pilot.csv` 和训练。[60 张格位图对照](work/pilot/60格位检查.png)

2026-11-26 用最新保存图检查校准结果，三件零件均完整入框。[试采清单](work/pilot/试采清单.md)已就绪，USB 可以按编号保存样本，遇到重复编号或整张同灰度的画面会停止写入。当天板上 SD 挂载返回 `ESP_ERR_TIMEOUT`，实时相机返回同灰度画面，复位后结果相同。先恢复清晰画面，再从 `S01P001` 开始采集。

2026-11-26 根据桌面 `采集画面/tray-20261126-203056.png` 校准十二格盒子中同一排的三格。相邻框边的横向间距由 20 像素调整为 13 和 11 像素。电脑端叠框和板上裁图共用 `firmware/main/roi_config.h`。COM3 验证了实时预览使用校准坐标，`grab` 返回一张整图和三张 64×64 格位图。此版后来更新为 11 月 27 日的大框版本。

2026-11-25 新增 USB 彩色预览。COM3 上连续收到 40 帧，平均 6.14 帧/秒，从请求画面到解码完成的时间中位数为 157 毫秒。窗口实测通过格位框开关、PNG 保存、暂停与恢复。原 `grab` 命令仍能返回四张图。

2026-11-25 实机试跑。COM3 上烧录和校验通过，板子启动并通过 8 MB PSRAM 内存自检，识别到 GC0308。未装 SD 卡时，通过 USB 收到一张 320×240 灰度整图和三张 64×64 格位图。[实拍预览](work/hardware/photo/roi_preview.png)和[启动日志](work/hardware/boot.log)已保存。整图和三格来自同一帧。

用绘制图训练的 INT8 模型也在无卡时跑通 `inspect`，返回 A、B、C 三格结果和整盘复检提示。此次试跑只验证程序能执行。真实零件识别准确率、格位坐标对齐和 SD 卡读写留待搭好工位后验证。[INT8 串口日志](work/hardware/int8-smoke.log)

首次烧录前已备份从 `0x0` 开始的 1 MiB，覆盖项目固件的写入区域，位于 `work/hardware/original-first-1MiB.bin`，SHA-256 为 `821c943b7732057914097ce40ea957f3d81f3c79477378eec60fa9339b00386d`。

2026-11-24 优化一轮。默认模型沿用原架构。INT8 固件在加载模型时一次算出 256 个灰度值对应的整数，识别时直接查表。每张 64×64 小图省去 4,096 次逐像素浮点换算，查表占 256 字节。板端耗时留待实测。

| 同一批 120 张绘制图 | 原版 INT8 | 轻量 INT8 |
|---|---:|---:|
| 单格理论乘加次数 | 2,654,336 | 663,680 |
| 最高分标签正确数 | 119 | 120 |
| 达到 0.80 置信度门槛的图数 | 115 | 110 |
| 模型文件大小 | 11,776 B | 11,776 B |

轻量版让第一层卷积每次移动两个像素，减少后续卷积的工作量。它在绘制图上少算约 75%，同一门槛下多了 5 张低分图。两个模型均通过齐全、缺件、错放和两帧变化请求复检的电脑回放。明细见 [优化对照记录](work/demo/optimization_compare.json)，其 SHA-256 为 `cf026b8b1c6ff206f7cb2948dec7f852827a44cfb7418867718a2bc3a0282542`。复现轻量版可用 `python pc/demo.py --profile compact --out work/compact-demo`。

数据检查用缺图、尺寸错误、跨组复用三项故障验证过。查表结果与原公式逐值核对，覆盖 3 组量化参数的全部 256 个灰度值。ESP-IDF 5.5.2 重新构建采集版、原架构 FP32、原架构 INT8 和轻量架构 INT8，四种均通过。采齐实拍图后，用同一批图对照两种架构。

2026-11-24。基于原手册的起步工程补齐电脑演示、固定输入回放、板端共用判定规则和实测结果汇总。起步手册 SHA-256 为 `4e6e60edfa978fbb313492ef79605a995e9f16fd5ab9ce8bc3af3d0643c17a57`。

- `python pc/demo.py` 通过。用绘制图训练、导出 FP32 与全整数 INT8，并回放三种托盘，得到 OK、B 格 MISSING、A 格 WRONG。`work/demo/demo_report.json` 记录电脑输出与模型大小。硬件和实拍数据栏留待实测。
- 采集计划核过 400 次摆放和 1200 张区域图。主机编译并执行 `pc/test_rules.cpp`，检查分类状态、复检优先级和 256 个整数像素值。另用小记录核对 `pc/summarize.py` 的分母和 P50/P95。
- ESP-IDF 5.5.2 下，采集版、嵌入绘制图训练的 FP32 版、嵌入绘制图训练的 INT8 版均已构建成功。采集固件后来更新为 11 月 25 日的 USB 试拍版本。
- 实施说明和讲稿各 3 页，PPT 共 6 页并含逐页备注，全部完成渲染检查。重建脚本在 `docs/`。演示文稿使用 [PPT Master](https://github.com/hugohe3/ppt-master) 的 `63a0367` 导出为原生可编辑对象，文档参考 [Anthropic DOCX skill](https://github.com/anthropics/skills/tree/main/skills/docx) 的可编辑结构和渲染检查流程。
