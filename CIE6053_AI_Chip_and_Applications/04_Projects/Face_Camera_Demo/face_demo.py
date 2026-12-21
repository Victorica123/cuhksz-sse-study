"""Live USB face detection and one-shot enrollment on the computer."""

from collections import deque
from threading import Event, Thread
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

import cv2
import numpy as np
from PIL import Image, ImageTk
from serial import SerialException
from serial.tools.list_ports import comports

from camera_usb import open_camera, read_jpeg
from face_models import FaceModels, match_face


BACKGROUND = "#142331"
VIEWPORT = "#0b141d"
TEXT = "#eaf0f5"
MUTED = "#bdc9d4"
MATCHED = "#73edb8"
UNKNOWN = "#ffd08a"


class FaceWindow:
    def __init__(self, root, models):
        self.root = root
        self.models = models
        self.root.title("USB 人脸识别演示")
        self.root.geometry("900x730")
        self.root.minsize(620, 470)
        self.root.configure(bg=BACKGROUND)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.device = tk.StringVar()
        self.connection = tk.StringVar(value="接好板子后开始预览。")
        self.enrollment_status = tk.StringVar(value="对着镜头，画面里只留一张脸时可以录入。")
        self.enrolled = {}
        self.worker = None
        self.stop = Event()
        self.result = None
        self.pending = deque(maxlen=1)
        self.error = None
        self.tk_frame = None

        tk.Label(root, text="USB 人脸识别", fg=TEXT, bg=BACKGROUND,
                 font=("Microsoft YaHei UI", 20, "bold")).pack(anchor="w", padx=22, pady=(16, 10))
        toolbar = ttk.Frame(root, padding=(10, 8))
        toolbar.pack(fill="x", padx=22, pady=(0, 10))
        ttk.Label(toolbar, text="串口").pack(side="left", padx=(0, 7))
        self.port_box = ttk.Combobox(toolbar, textvariable=self.device, width=8, state="readonly")
        self.port_box.pack(side="left")
        self.refresh_button = ttk.Button(toolbar, text="刷新", command=self.refresh_ports)
        self.refresh_button.pack(side="left", padx=(7, 12))
        self.preview_button = ttk.Button(toolbar, text="开始预览", command=self.toggle_preview)
        self.preview_button.pack(side="left")
        self.clear_button = ttk.Button(toolbar, text="清空录入", command=self.clear, state="disabled")
        self.clear_button.pack(side="right", padx=(6, 0))
        self.enroll_button = ttk.Button(toolbar, text="录入当前脸", command=self.enroll, state="disabled")
        self.enroll_button.pack(side="right")

        self.canvas = tk.Canvas(root, bg=VIEWPORT, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=22)
        self.canvas.bind("<Configure>", self.draw)
        footer = tk.Frame(root, bg=BACKGROUND)
        footer.pack(fill="x", padx=22, pady=(8, 12))
        tk.Label(footer, textvariable=self.connection, anchor="w", fg=TEXT, bg=BACKGROUND,
                 font=("Microsoft YaHei UI", 10)).pack(fill="x")
        tk.Label(footer, textvariable=self.enrollment_status, anchor="w", fg=MUTED, bg=BACKGROUND,
                 font=("Microsoft YaHei UI", 10)).pack(fill="x")

        self.refresh_ports()
        if self.device.get():
            root.after(100, self.toggle_preview)
        root.after(30, self.poll)

    def refresh_ports(self):
        ports = sorted(comports())
        devices = [port.device for port in ports]
        boards = [port.device for port in ports if (port.vid, port.pid) == (0x303A, 0x1001)]
        self.port_box.configure(values=devices)
        if self.device.get() not in devices:
            self.device.set(boards[0] if len(boards) == 1 else "")

    def toggle_preview(self):
        if self.worker is not None:
            self.stop.set()
            self.preview_button.configure(text="正在暂停…", state="disabled")
            return
        device = self.device.get()
        if not device:
            self.connection.set("先连接 USB，然后点击刷新并选中板子的串口。")
            return
        self.stop.clear()
        self.pending.clear()
        self.result = None
        self.error = None
        self.port_box.configure(state="disabled")
        self.refresh_button.configure(state="disabled")
        self.enroll_button.configure(state="disabled")
        self.preview_button.configure(text="暂停")
        self.connection.set(f"正在连接 {device} …")
        self.worker = Thread(target=self.receive, args=(device,), daemon=True)
        self.draw()
        self.worker.start()

    def receive(self, device):
        try:
            with open_camera(device) as port:
                port.reset_input_buffer()
                while not self.stop.is_set():
                    jpeg = read_jpeg(port)
                    bgr = cv2.imdecode(np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR)
                    if bgr is None:
                        raise ValueError("收到的画面无法解码。")
                    faces = self.models.detect(bgr)
                    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
                    self.pending.append((Image.fromarray(rgb), faces))
        except SerialException:
            self.error = f"无法打开或读取 {device}。检查 USB，或先暂停另一个相机窗口。"
        except (TimeoutError, ValueError) as exc:
            self.error = str(exc)
        except cv2.error:
            self.error = "人脸模型处理画面失败，请重新开始预览。"

    def poll(self):
        if self.pending:
            self.result = self.pending.pop()
            self.draw()
            _, faces = self.result
            self.enroll_button.configure(state="normal" if len(faces) == 1 else "disabled")
            self.connection.set(f"{self.device.get()}   ·   检测到 {len(faces)} 张脸   ·   已录入 {len(self.enrolled)} 人")
        if self.worker is not None and not self.worker.is_alive():
            self.worker = None
            self.port_box.configure(state="readonly")
            self.refresh_button.configure(state="normal")
            self.preview_button.configure(text="开始预览", state="normal")
            self.enroll_button.configure(state="disabled")
            self.connection.set("预览已暂停。" if self.stop.is_set() else self.error or "预览已结束。")
        self.root.after(30, self.poll)

    def draw(self, _event=None):
        canvas = self.canvas
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if self.result is None:
            message = "正在等待相机画面…" if self.worker is not None else "连接板子后，点击开始预览"
            canvas.create_text(width / 2, height / 2, text=message, fill=MUTED,
                               font=("Microsoft YaHei UI", 13))
            return
        image, faces = self.result
        scale = min(width / image.width, height / image.height)
        size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
        left, top = (width - size[0]) / 2, (height - size[1]) / 2
        self.tk_frame = ImageTk.PhotoImage(image.resize(size, Image.Resampling.BILINEAR))
        canvas.create_image(left, top, image=self.tk_frame, anchor="nw")
        for face in faces:
            name = match_face(face, self.enrolled)
            color = MATCHED if name else UNKNOWN
            x, y, w, h = face.box
            x0, y0 = left + max(0, x) * scale, top + max(0, y) * scale
            x1 = left + min(image.width, x + w) * scale
            y1 = top + min(image.height, y + h) * scale
            canvas.create_rectangle(x0, y0, x1, y1, outline=color, width=2)
            label = canvas.create_text(x0 + 6, max(top + 12, y0 - 12), text=name or "未匹配",
                                       anchor="w", fill=VIEWPORT, font=("Microsoft YaHei UI", 11, "bold"))
            lx0, ly0, lx1, ly1 = canvas.bbox(label)
            background = canvas.create_rectangle(lx0 - 4, ly0 - 2, lx1 + 4, ly1 + 2, fill=color, outline="")
            canvas.tag_lower(background, label)

    def enroll(self):
        if self.result is None or len(self.result[1]) != 1:
            return
        face = self.result[1][0]
        name = simpledialog.askstring("录入当前脸", "给这张脸起个名字", initialvalue="我", parent=self.root)
        if not name or not name.strip():
            return
        name = name.strip()[:18]
        self.enrolled[name] = face.embedding.copy()
        self.enrollment_status.set(f"已录入「{name}」。转开再看镜头，试试能不能认出来。")
        self.clear_button.configure(state="normal")
        self.draw()

    def clear(self):
        self.enrolled.clear()
        self.clear_button.configure(state="disabled")
        self.enrollment_status.set("已清空。画面里只留一张脸时可以重新录入。")
        self.draw()

    def close(self):
        self.stop.set()
        if self.worker is not None and self.worker.is_alive():
            self.root.after(50, self.close)
        else:
            self.root.destroy()


def main():
    root = tk.Tk()
    try:
        models = FaceModels()
    except cv2.error:
        root.withdraw()
        messagebox.showerror("USB 人脸识别", "模型没有加载成功。请检查 models 目录里的两个 ONNX 文件。")
        root.destroy()
        return
    FaceWindow(root, models)
    root.mainloop()


if __name__ == "__main__":
    main()
