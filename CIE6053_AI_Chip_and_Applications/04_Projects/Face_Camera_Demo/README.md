# USB 人脸识别演示

连接 ESP32-S3 摄像头后，双击 [Face Camera Demo.cmd](<Face Camera Demo.cmd>)。本机板子在 `COM3`。这个窗口读取板上 USB 实时预览的画面，由电脑运行人脸检测和匹配。

1. 把脸放进画面，让窗口框出人脸。黄色框表示未匹配。
2. 画面里只留一张脸，点 **录入当前脸**，输入一个名字。
3. 人脸再次进入画面时，匹配成功会显示绿色框和录入的名字。点 **清空录入** 可以重新试。

录入的特征保留在当前窗口的内存中，关闭窗口后清空。一个串口同时由一个窗口使用。切换到另一套相机界面前，先暂停这里的预览。

## 换一台电脑

板子需要支持 `live` 命令的 USB 预览固件。模型已放在 `models/`。在演示目录安装一次电脑端依赖，之后可双击启动。

```powershell
uv venv --python 3.11 .venv
uv pip install --python .venv/Scripts/python.exe -r requirements.txt
```

人脸框用 YuNet，匹配用 SFace。模型的许可证随文件保存在 `models/`。[OpenCV 人脸检测与识别文档](https://docs.opencv.org/4.x/d0/dd4/tutorial_dnn_face.html)

2026-11-25 实测。COM3 连续处理 24 张 320×240 彩色画面，试跑平均约 6.7 帧/秒。用三张缩放至同样尺寸的样例照片验证了同人匹配、异人未匹配，以及窗口的录入和清空操作。本次板端画面中没有检测到人脸，现场录入可在窗口内直接试。
