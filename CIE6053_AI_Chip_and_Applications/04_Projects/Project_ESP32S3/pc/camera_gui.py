"""Show the tray camera's live USB feed in a desktop window."""

import argparse
import binascii
import csv
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from io import BytesIO
from math import ceil
from pathlib import Path
from queue import Empty, SimpleQueue
from threading import Event, Thread
from time import monotonic
import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk
from serial import SerialException
from serial.tools import list_ports

from usb_capture import camera_serial, capture_paths, fetch_capture, read_frames, save_capture, sd_reply, serial_lines


FRAME_SIZE = (320, 240)
ROW_BYTES = 320
CHROME = "#172332"
VIEWPORT = "#0b121a"
TEXT = "#e6eef5"
MUTED = "#b3c1ce"
ACCENT = "#71e3c1"
PROJECT_DIR = Path(__file__).resolve().parents[1]
CAPTURE_DIR = PROJECT_DIR / "captures"
FORMAL_CAPTURE_DIR = PROJECT_DIR / "work" / "formal" / "captures"
SD_PROGRESS_DIR = FORMAL_CAPTURE_DIR.parent / "sd-progress"
PREVIEW_DIR = Path.home() / "Desktop" / "采集画面"
PILOT_LAYOUTS = (
    "A 垫片　 B 螺母　 C 螺钉",
    "A 螺母　 B 螺钉　 C 空",
    "A 螺钉　 B 空　　 C 垫片",
    "A 空　　 B 垫片　 C 螺母",
)
PILOT_ROUNDS = (
    (1, 1, "放在格子中间"),
    (1, 5, "稍转动零件"),
    (1, 9, "零件稍靠左"),
    (1, 13, "零件稍靠右"),
    (7, 1, "换一套零件，留作验证"),
)


@dataclass(frozen=True)
class PreviewFrame:
    image: Image.Image
    rois: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class PilotShot:
    sample_id: str
    round_number: int
    layout: str
    note: str


PILOT_SHOTS = tuple(
    PilotShot(f"S{session:02d}P{first + index:03d}", round_number, layout, note)
    for round_number, (session, first, note) in enumerate(PILOT_ROUNDS, 1)
    for index, layout in enumerate(PILOT_LAYOUTS)
)
SUPPLEMENT_SHOTS = tuple(
    PilotShot(f"S21P{index:03d}", 1, layout, "摆好后点采一组")
    for index, layout in enumerate(PILOT_LAYOUTS[1:], 1)
) + tuple(
    PilotShot(f"S22P{index:03d}", 2, layout, "换一套零件，留作验证")
    for index, layout in enumerate(PILOT_LAYOUTS, 1)
)
RETAKE_SHOTS = {
    "S21P004": PilotShot("S21P004", 1, PILOT_LAYOUTS[2], "先换好零件，再点采一组"),
    "S21P005": PilotShot("S21P005", 1, PILOT_LAYOUTS[3], "先换好零件，再点采一组"),
}
TRAINING_NOTES = (
    "三件放在各自格子中央，螺钉横放。",
    "螺母换到 A，螺钉横放在 B，C 留空。",
    "螺钉横放在 A，垫片移到 C，B 留空。",
    "垫片移到 B，螺母放进 C，A 留空。",
    "保持盒子和镜头原位，螺钉斜放，螺母稍转一下。",
    "螺母在 A 转个方向，螺钉斜放在 B，C 留空。",
    "螺钉斜放在 A，垫片移到 C，B 留空。",
    "垫片放进 B，螺母在 C 转个方向，A 留空。",
)
TRAINING_SESSIONS = (23, 24, 25, 26)
GROUPED_TRAINING_NOTES = (
    "零件放在各自格子中央。",
    "保持摆法，把格子里的零件转个角度。",
    "保持摆法，把零件在原格里稍挪一点，完整留在框内。",
)
NUT_WASHER_LAYOUTS = (
    "A 空　　 B 垫片　 C 螺母",
    "A 空　　 B 螺母　 C 垫片",
    "A 螺母　 B 空　　 C 垫片",
    "A 垫片　 B 空　　 C 螺母",
    "A 垫片　 B 螺母　 C 空",
    "A 螺母　 B 垫片　 C 空",
)
NUT_WASHER_NOTES = (
    "把螺母和垫片平放在各自格子中央。",
    "保持摆法，螺母转个方向，垫片在原格稍挪一点。",
)


def formal_shots(session, limit):
    labels = {"empty": "空", "nut": "螺母", "washer": "垫片", "screw": "螺钉"}
    directions = {"center": "居中", "left": "稍往左挪", "right": "稍往右挪", "up": "稍往上挪", "down": "稍往下挪"}
    uses = {"train": "训练", "val": "验证", "test": "测试"}
    lighting = {"L0": "L0（原来的光）", "L1": "L1（第二种光）"}
    groups = {}
    current_plan = PROJECT_DIR / "collect_plan.csv"
    trial_plan = PROJECT_DIR / "work" / "pilot" / "sd-pilot-plan.csv"
    retake_plan = FORMAL_CAPTURE_DIR.parent / "retakes.csv"
    retakes = {}
    if retake_plan.is_file():
        with retake_plan.open(encoding="utf-8-sig", newline="") as file:
            retakes = {row["replacement"]: row["original"] for row in csv.DictReader(file)}
    plans = (current_plan,) if session is None else (current_plan, trial_plan)
    for path in plans:
        if not path.is_file():
            continue
        with path.open(encoding="utf-8-sig", newline="") as plan:
            for row in csv.DictReader(plan):
                if session is None or row["session_id"] == f"S{session:02d}":
                    groups.setdefault(row["frame_id"], []).append(row)
        if groups:
            break

    shots = []
    for sample_id, rows in list(groups.items())[:limit]:
        if sorted(row["slot"] for row in rows) != list("ABC"):
            raise ValueError(f"{sample_id} 必须有 A、B、C 三格记录。")
        layout, poses = [], []
        for row in sorted(rows, key=lambda row: row["slot"]):
            slot = row["slot"]
            label = labels[row["label"]]
            number = row["part_id"].rsplit("_", 1)[-1]
            layout.append(f"{slot} {label}" + (f" {number}" if number else ""))
            if number:
                poses.append(f"{slot} {directions[row['pose']]}、约 {row['angle_deg']}°")
        retake = f"补拍 {retakes[sample_id]}。" if sample_id in retakes else ""
        light = rows[0]["light"]
        light_hint = f"，光照 {lighting[light]}" if light != "fixed" else ""
        note = (f"{retake}{uses[rows[0]['split']]}{light_hint}。{'，'.join(poses)}。"
                "整件留在框内，空格保持干净。手移开、镜头稳住后再拍。")
        shots.append(PilotShot(sample_id, int(rows[0]["session_id"][1:]), "　·　".join(layout), note))
    if not shots:
        raise ValueError("采集表里没有可拍的正式场次。" if session is None else f"采集表里没有 S{session:02d} 场次。")
    return tuple(shots)


def read_preview(port):
    lines = serial_lines(port, monotonic() + 4)
    for line in lines:
        if b"ERR live:" in line:
            raise ValueError("板子未能拍照或压缩画面，请检查摄像头连接。")
        _, separator, fields = line.partition(b"LIVE ")
        if separator:
            break

    values = [int(field) for field in fields.split()]
    if len(values) != 13 or not 0 < values[0] <= 2 * FRAME_SIZE[0] * FRAME_SIZE[1]:
        raise ValueError("收到了无法识别的画面数据。")
    size = values[0]
    rois = tuple(tuple(values[i:i + 4]) for i in range(1, len(values), 4))
    for x, y, w, h in rois:
        if not (0 <= x < x + w <= FRAME_SIZE[0] and 0 <= y < y + h <= FRAME_SIZE[1]):
            raise ValueError("板子发回的格位坐标超出了画面。")

    jpeg = bytearray()
    for offset in range(0, size, ROW_BYTES):
        line = next(lines)
        if len(line) != 2 * min(ROW_BYTES, size - offset):
            raise ValueError("画面传输不完整，请重新开始预览。")
        jpeg.extend(binascii.unhexlify(line))
    if next(lines) != b"LIVE_DONE":
        raise ValueError("画面传输没有正常结束，请重新开始预览。")
    with Image.open(BytesIO(jpeg), formats=["JPEG"]) as image:
        if image.size != FRAME_SIZE:
            raise ValueError("画面尺寸与采集固件不一致。")
        return PreviewFrame(image.convert("RGB"), rois)


class CameraWindow:
    def __init__(self, root, preferred_port=None, *, supplement=False, retake=None, training_round=False,
                 training_session=23, sd_shots=(), sd_all=False):
        self.root = root
        self.sd_mode = bool(sd_shots)
        self.sd_all = sd_all
        self.training_round = training_round
        self.ambient_round = training_round and training_session in (24, 25, 26)
        self.grouped_training = training_round and training_session in (25, 26)
        self.manual_only = self.sd_mode or training_round or supplement or retake is not None
        if self.sd_mode:
            self.shots = sd_shots
            self.phase = "SD 卡分组采集"
            title = "连续正式采集" if self.sd_all else f"SD 卡采集 S{self.shots[0].round_number:02d}"
        elif self.grouped_training:
            targeted = training_session == 26
            layouts = NUT_WASHER_LAYOUTS if targeted else PILOT_LAYOUTS
            notes = NUT_WASHER_NOTES if targeted else GROUPED_TRAINING_NOTES
            self.group_repeats = len(notes)
            self.shots = tuple(
                PilotShot(f"S{training_session:02d}P{group * self.group_repeats + index + 1:03d}",
                          group + 1, layout, note)
                for group, layout in enumerate(layouts)
                for index, note in enumerate(notes)
            )
            self.phase = "补采训练图"
            title = "USB 螺母与垫片对照" if targeted else "USB 每种摆法拍三组"
        elif training_round:
            self.shots = tuple(
                PilotShot(f"S{training_session:02d}P{index + 1:03d}", index // len(PILOT_LAYOUTS) + 1,
                          PILOT_LAYOUTS[index % len(PILOT_LAYOUTS)], note)
                for index, note in enumerate(TRAINING_NOTES)
            )
            self.phase = "补采训练图"
            title = "USB 室内光补采" if self.ambient_round else "USB 训练补采"
        elif retake is not None:
            self.shots = (RETAKE_SHOTS[retake],)
            self.phase = "补拍"
            title = "USB 补拍"
        elif supplement:
            self.shots = SUPPLEMENT_SHOTS
            self.phase = "补拍"
            title = "USB 补拍"
        else:
            self.shots = PILOT_SHOTS
            self.phase = "试采"
            title = "USB 实时预览"
        self.root.title(f"零件盒相机 · {title}")
        self.root.geometry("920x735")
        self.root.minsize(630, 510)
        self.root.configure(bg=CHROME)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.port = tk.StringVar(value=preferred_port or "")
        self.status = tk.StringVar(value="连接板子的 USB 后即可开始预览。")
        self.capture_status = tk.StringVar(value="每组保存三张格位小图到 SD 卡，并通过 USB 同步到电脑。" if self.sd_mode
                                           else "每组保存一张整图和三张格位小图。")
        self.progress = tk.StringVar()
        self.layout = tk.StringVar()
        self.pose_hint = tk.StringVar()
        self.delay = tk.StringVar(value="15")
        self.show_rois = tk.BooleanVar(value=True)
        self.stop = Event()
        self.worker = None
        self.pending_frames = deque(maxlen=1)
        self.requests = SimpleQueue()
        self.results = SimpleQueue()
        self.capture_id = None
        self.auto_round = None
        self.next_at = None
        self.error = None
        self.current = None
        self.tk_image = None

        heading = tk.Label(root, text="零件盒相机", fg=TEXT, bg=CHROME,
                           font=("Microsoft YaHei UI", 19, "bold"))
        heading.pack(anchor="w", padx=22, pady=(16, 9))
        toolbar = ttk.Frame(root, padding=(10, 8))
        toolbar.pack(fill="x", padx=22, pady=(0, 10))
        ttk.Label(toolbar, text="串口").pack(side="left", padx=(0, 5))
        self.port_box = ttk.Combobox(toolbar, textvariable=self.port, width=9, state="readonly")
        self.port_box.pack(side="left")
        self.refresh_button = ttk.Button(toolbar, text="刷新", command=self.refresh_ports)
        self.refresh_button.pack(side="left", padx=(6, 12))
        self.preview_button = ttk.Button(toolbar, text="开始预览", command=self.toggle_preview)
        self.preview_button.pack(side="left")
        ttk.Checkbutton(toolbar, text="显示格位", variable=self.show_rois,
                        command=self.draw).pack(side="left", padx=12)
        self.save_button = ttk.Button(toolbar, text="保存预览 PNG", command=self.save, state="disabled")
        self.save_button.pack(side="right")

        pilot = ttk.Frame(root, padding=(10, 8))
        pilot.pack(fill="x", padx=22, pady=(0, 10))
        ttk.Label(pilot, textvariable=self.progress, font=("Microsoft YaHei UI", 10, "bold")).pack(anchor="w")
        ttk.Label(pilot, textvariable=self.layout, font=("Microsoft YaHei UI", 12, "bold")).pack(anchor="w", pady=(3, 2))
        ttk.Label(pilot, textvariable=self.pose_hint, wraplength=520).pack(anchor="w", pady=(0, 7))
        actions = ttk.Frame(pilot)
        actions.pack(fill="x")
        self.capture_button = ttk.Button(actions, text="采一组 · 存卡并同步" if self.sd_mode else "采一组",
                                         command=self.request_capture, state="disabled")
        self.capture_button.pack(side="left")
        self.auto_button = ttk.Button(actions, text="定时拍本轮", command=self.toggle_auto, state="disabled")
        self.delay_box = ttk.Combobox(actions, textvariable=self.delay, values=(8, 15, 25), width=4, state="readonly")
        if not self.manual_only:
            self.auto_button.pack(side="left", padx=(8, 6))
            self.delay_box.pack(side="left")
            ttk.Label(actions, text="秒/组").pack(side="left", padx=(4, 0))
        ttk.Label(pilot, textvariable=self.capture_status, wraplength=520).pack(anchor="w", pady=(7, 0))

        self.canvas = tk.Canvas(root, bg=VIEWPORT, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=22)
        self.canvas.bind("<Configure>", self.draw)
        tk.Label(root, textvariable=self.status, fg=MUTED, bg=CHROME,
                 font=("Microsoft YaHei UI", 10), anchor="w").pack(fill="x", padx=22, pady=(8, 13))

        self.refresh_progress()
        self.refresh_ports()
        if self.port.get():
            self.root.after(100, self.toggle_preview)
        self.root.after(30, self.poll)

    def refresh_ports(self):
        ports = sorted(list_ports.comports())
        boards = [port.device for port in ports if (port.vid, port.pid) == (0x303A, 0x1001)]
        names = [port.device for port in ports]
        self.port_box.configure(values=names)
        if self.port.get() not in names:
            self.port.set(boards[0] if len(boards) == 1 else "")

    def toggle_preview(self):
        if self.worker is not None:
            if self.auto_round is not None:
                self.stop_auto("预览已暂停，定时拍已停止。")
            self.stop.set()
            self.preview_button.configure(text="正在暂停…", state="disabled")
            return

        device = self.port.get()
        if not device:
            self.status.set("没有选中板子。接上 USB 后点击刷新，再选择串口。")
            return
        self.stop.clear()
        self.current = None
        self.pending_frames.clear()
        self.requests = SimpleQueue()
        self.error = None
        self.save_button.configure(state="disabled")
        self.port_box.configure(state="disabled")
        self.refresh_button.configure(state="disabled")
        self.preview_button.configure(text="暂停")
        self.status.set(f"正在连接 {device} …")
        self.worker = Thread(target=self.receive, args=(device,), daemon=True)
        self.draw()
        self.worker.start()

    def receive(self, device):
        try:
            with camera_serial(device) as port:
                port.reset_input_buffer()
                sample_time = monotonic()
                fps = None
                while not self.stop.is_set():
                    try:
                        sample_id = self.requests.get_nowait()
                    except Empty:
                        sample_id = None
                    if sample_id is not None:
                        self.capture_from_board(port, sample_id)
                        sample_time = monotonic()
                        continue
                    port.write(b"\rlive\r")
                    frame = read_preview(port)
                    now = monotonic()
                    rate = 1 / (now - sample_time)
                    fps = rate if fps is None else 0.8 * fps + 0.2 * rate
                    sample_time = now
                    self.pending_frames.append((frame, fps))
        except TimeoutError:
            self.error = "没有收到画面。确认选对串口，并已刷入最新版采集固件。"
        except SerialException:
            self.error = f"无法读取 {device}。检查 USB 连接，并关掉占用串口的程序。"
        except OSError:
            self.error = "画面解码失败，请重新开始预览。"
        except ValueError as exc:
            self.error = str(exc)

    def capture_from_board(self, port, sample_id):
        try:
            if self.sd_mode:
                SD_PROGRESS_DIR.mkdir(parents=True, exist_ok=True)
                saved = SD_PROGRESS_DIR / sample_id
                if not saved.is_file():
                    sd_reply(port, f"snap {sample_id}", f"SAVED {sample_id} A B C".encode(), 10)
                    saved.touch()
                try:
                    fetch_capture(port, FORMAL_CAPTURE_DIR, sample_id)
                finally:
                    sd_reply(port, "unmount", b"SD_UNMOUNTED", 5)
            else:
                port.write(b"\rgrab\r")
                images = read_frames(port, timeout=6)
                save_capture(CAPTURE_DIR, sample_id, images)
        except SerialException:
            raise
        except TimeoutError:
            message = "等待 SD 卡同步超时。可再点一次，同步已拍照片。" if self.sd_mode else "等待板子发回照片超时，请重新采这一组。"
            self.results.put((sample_id, message))
        except FileExistsError as exc:
            message = str(exc) if self.sd_mode else "这个编号已有文件。请检查 captures 里的这组照片。"
            self.results.put((sample_id, message))
        except (OSError, ValueError) as exc:
            self.results.put((sample_id, str(exc)))
        else:
            self.results.put((sample_id, None))

    def refresh_progress(self):
        folder = FORMAL_CAPTURE_DIR if self.sd_mode else CAPTURE_DIR
        slots = "ABC" if self.sd_mode else "FABC"
        missing = []
        for shot in self.shots:
            paths = capture_paths(folder, shot.sample_id)
            if not all(paths[slot].is_file() for slot in slots):
                missing.append(shot)
        self.next_shot = missing[0] if missing else None
        count = len(self.shots) - len(missing)
        if self.next_shot is None:
            self.progress.set(f"已采 {count}/{len(self.shots)} 组")
            location = "SD 卡和电脑" if self.sd_mode else "项目的 captures 文件夹"
            self.layout.set(f"{self.phase}已完成，照片已保存到{location}。")
            self.pose_hint.set("")
            return
        shot = self.next_shot
        if self.sd_all:
            session_total = sum(item.round_number == shot.round_number for item in self.shots)
            session_left = sum(item.round_number == shot.round_number for item in missing)
            progress = f"S{shot.round_number:02d} 本场 {session_total - session_left}/{session_total} 组"
        elif self.sd_mode:
            progress = f"S{shot.round_number:02d} 场"
        elif self.grouped_training:
            repeats = self.group_repeats
            take = self.shots.index(shot) % repeats + 1
            progress = f"摆法 {shot.round_number}/{len(self.shots) // repeats}　 ·　这套摆法第 {take}/{repeats} 组"
        else:
            round_unit = "遍" if self.training_round else "轮"
            progress = f"第 {shot.round_number} {round_unit}"
        self.progress.set(f"{self.phase} {count}/{len(self.shots)} 组　 ·　{progress}　 ·　{shot.sample_id}")
        self.layout.set(shot.layout)
        light = "室内光下先看清零件边缘，镜头和盒子保持原位。\n" if self.ambient_round else ""
        self.pose_hint.set(light + shot.note)

    def request_capture(self):
        if self.next_shot is None or self.capture_id or not self.current or self.stop.is_set():
            return
        self.capture_id = self.next_shot.sample_id
        self.capture_status.set(f"正在采 {self.capture_id}，请稳住相机…")
        self.requests.put(self.capture_id)

    def toggle_auto(self):
        if self.manual_only:
            return
        if self.auto_round is not None:
            self.stop_auto("定时拍已停止。" if not self.capture_id else "定时拍将在这一组保存后停止。")
            return
        if self.next_shot is None or not self.current or self.capture_id or self.stop.is_set():
            return
        self.auto_round = self.next_shot.round_number
        self.next_at = monotonic() + int(self.delay.get())

    def stop_auto(self, message):
        self.auto_round = self.next_at = None
        self.capture_status.set(message)

    def poll(self):
        try:
            sample_id, error = self.results.get_nowait()
        except Empty:
            pass
        else:
            self.capture_id = None
            self.refresh_progress()
            if error:
                self.stop_auto(f"{sample_id}：{error}")
            elif self.auto_round is not None and self.next_shot and self.next_shot.round_number == self.auto_round:
                self.next_at = monotonic() + int(self.delay.get())
            elif self.auto_round is not None:
                self.stop_auto(f"已保存 {sample_id}。本轮拍完，定时拍已停止。")
            elif self.sd_mode:
                self.capture_status.set(f"{sample_id} 的三张小图已存卡并同步到电脑。")
            else:
                self.capture_status.set(f"已保存 {sample_id} 的整图和三张小图。")
        if self.pending_frames:
            self.current, fps = self.pending_frames.pop()
            self.draw()
            self.save_button.configure(state="normal")
            self.status.set(f"{self.port.get()}   ·   320 × 240   ·   {fps:.1f} 帧/秒")
        if self.worker is not None and not self.worker.is_alive():
            self.worker = None
            if self.capture_id or self.auto_round is not None:
                self.capture_id = None
                self.stop_auto("采集已停止，已保存组的进度会保留。" if self.sd_mode
                               else "采集已停止。已完成的组保存在 captures 中。")
            self.status.set("已暂停，可保存当前帧。" if self.stop.is_set() else self.error or "预览已结束。")
            self.port_box.configure(state="readonly")
            self.refresh_button.configure(state="normal")
            self.preview_button.configure(text="开始预览", state="normal")
        if self.next_at is not None:
            seconds = ceil(self.next_at - monotonic())
            if seconds <= 0:
                self.next_at = None
                self.request_capture()
            else:
                self.capture_status.set(f"还有 {seconds} 秒拍下一组，请按提示摆放并稳住相机。")
        ready = self.worker is not None and not self.stop.is_set() and self.current is not None and self.next_shot is not None
        self.capture_button.configure(state="normal" if ready and not self.capture_id and self.auto_round is None else "disabled")
        self.auto_button.configure(text="停止定时拍" if self.auto_round is not None else "定时拍本轮",
                                   state="normal" if self.auto_round is not None or (ready and not self.capture_id) else "disabled")
        self.delay_box.configure(state="disabled" if self.auto_round is not None else "readonly")
        self.root.after(30, self.poll)

    def draw(self, _event=None):
        canvas = self.canvas
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if self.current is None:
            text = "正在等待画面…" if self.worker is not None else "连接板子后，点击开始预览"
            canvas.create_text(width / 2, height / 2, fill=MUTED, text=text, font=("Microsoft YaHei UI", 13))
            return
        scale = min(width / FRAME_SIZE[0], height / FRAME_SIZE[1])
        size = (max(1, round(FRAME_SIZE[0] * scale)), max(1, round(FRAME_SIZE[1] * scale)))
        image = self.current.image.resize(size, Image.Resampling.BILINEAR)
        self.tk_image = ImageTk.PhotoImage(image)
        left, top = (width - size[0]) / 2, (height - size[1]) / 2
        canvas.create_image(left, top, image=self.tk_image, anchor="nw")
        if self.show_rois.get():
            for slot, (x, y, w, h) in zip("ABC", self.current.rois):
                x0, y0 = left + x * scale, top + y * scale
                canvas.create_rectangle(x0, y0, x0 + w * scale, y0 + h * scale, outline=ACCENT, width=2)
                canvas.create_rectangle(x0, y0, x0 + 24, y0 + 22, fill=ACCENT, outline="")
                canvas.create_text(x0 + 12, y0 + 11, text=slot, fill=VIEWPORT, font=("Segoe UI", 11, "bold"))

    def save(self):
        if self.current is None:
            return
        path = PREVIEW_DIR / f"tray-{datetime.now():%Y%m%d-%H%M%S-%f}.png"
        try:
            PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as file:
                self.current.image.save(file, format="PNG")
        except OSError:
            self.capture_status.set("写入桌面「采集画面」失败。")
        else:
            self.capture_status.set(f"已保存预览图 {path.name}")

    def close(self):
        self.auto_round = self.next_at = None
        self.stop.set()
        if self.worker is not None and self.worker.is_alive():
            self.root.after(50, self.close)
        else:
            self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", help="Serial port, e.g. COM3")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--supplement", action="store_true", help="Capture the missing tray layouts one at a time")
    mode.add_argument("--retake", choices=RETAKE_SHOTS, help="Capture just the specified missing layout")
    mode.add_argument("--training-round", nargs="?", type=int, choices=TRAINING_SESSIONS, const=23,
                      metavar="SESSION", help="Capture an additional training round, session 23 through 26")
    mode.add_argument("--formal-session", type=int, choices=range(1, 100), metavar="SESSION",
                      help="Read this session from collect_plan.csv and save each sample to microSD")
    mode.add_argument("--formal-all", action="store_true", help="Continue through every session in the formal plan")
    parser.add_argument("--formal-limit", type=int, choices=range(1, 41), default=40, metavar="COUNT",
                        help="Show only the first COUNT placements for the selected formal session")
    args = parser.parse_args()
    try:
        sd_shots = formal_shots(None, None) if args.formal_all else (
            formal_shots(args.formal_session, args.formal_limit) if args.formal_session else ())
    except (OSError, KeyError, ValueError) as exc:
        parser.error(f"无法读取正式采集表：{exc}")
    root = tk.Tk()
    CameraWindow(root, args.port, supplement=args.supplement, retake=args.retake,
                 training_round=args.training_round is not None, training_session=args.training_round or 23,
                 sd_shots=sd_shots, sd_all=args.formal_all)
    root.mainloop()


if __name__ == "__main__":
    main()
