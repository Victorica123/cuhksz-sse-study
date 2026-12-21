"""Interactive ESP32-S3 live demo video recorder (color camera + real serial inspect -> 1280x720 H.264 MP4)."""

import argparse
import re
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from collections import deque
from datetime import datetime
from pathlib import Path
from queue import Empty, SimpleQueue
from tkinter import ttk

from PIL import Image, ImageDraw, ImageFont, ImageTk
from serial import SerialException
from serial.tools import list_ports

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pc"))
from camera_gui import read_preview  # noqa: E402
from usb_capture import camera_serial  # noqa: E402

VIDEO_W, VIDEO_H = 1280, 720
VIDEO_FPS = 12
# Visually uniform aligned overlay boxes (actual on-board crop ROIs in roi_config.h remain unchanged)
DISPLAY_ROIS = ((54, 96, 64, 68), (135, 96, 64, 68), (206, 96, 64, 68))

STEPS = [
    "步骤 1/3 · 齐全合格：摆好 A 垫片、B 螺母、C 螺钉（任意角度），手移开后按【空格 / 执行检查】",
    "步骤 2/3 · 缺件检测：拿走 B 格螺母（A 垫片、C 螺钉保留），手移开后按【空格 / 执行检查】",
    "步骤 3/3 · 错放检测：把 A/B 互换（A 放螺母、B 放垫片、C 留螺钉），手移开后按【空格 / 执行检查】",
    "可选加测 · 遮挡复检：或直接点【停止并导出 MP4】完成录制",
]

RE_SLOT = re.compile(
    r"SLOT\s+([ABC])\s+expected=(\w+)\s+got=(\w+)\s+status=(\w+)\s+confidence=([0-9.]+)"
)
RE_TRAY = re.compile(r"TRAY\s+(\w+)\s+latency_us=(\d+)\s+threshold=([0-9.]+)")

STATUS_COLORS = {
    "OK": (22, 163, 74),
    "MISSING": (217, 119, 6),
    "WRONG": (220, 38, 38),
    "UNKNOWN": (100, 116, 139),
    "NG": (220, 38, 38),
    "RECHECK": (217, 119, 6),
}
CN_LABEL = {"empty": "空位", "nut": "螺母", "washer": "垫片", "screw": "螺钉", "unknown": "未知"}


def load_font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def load_mono(size):
    for path in (r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\lucon.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return load_font(size)


FONTS = {
    "title": load_font(22, bold=True),
    "sub": load_font(15, bold=False),
    "badge": load_font(16, bold=True),
    "big": load_font(28, bold=True),
    "card": load_font(16, bold=True),
    "small": load_font(14, bold=False),
    "mono": load_mono(13),
}


def find_esp_port():
    ports = sorted(list_ports.comports())
    boards = [p.device for p in ports if (p.vid, p.pid) == (0x303A, 0x1001)]
    if len(boards) == 1:
        return boards[0]
    for p in ports:
        if p.device.upper() == "COM3":
            return p.device
    return ports[0].device if ports else "COM3"


def send_inspect(port, timeout=15.0):
    port.reset_input_buffer()
    port.write(b"\rinspect\r\n")
    port.flush()
    buf = ""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        chunk = port.read(4096)
        if chunk:
            buf += chunk.decode("utf-8", errors="replace")
            if buf.rstrip().endswith("tray>"):
                break
        else:
            time.sleep(0.02)
    slots = {}
    for m in RE_SLOT.finditer(buf):
        s, exp, got, st, conf = m.groups()
        slots[s] = {"expected": exp, "got": got, "status": st, "confidence": float(conf)}
    tm = RE_TRAY.search(buf)
    tray = tm.group(1) if tm else "RECHECK"
    lat_ms = int(tm.group(2)) / 1000.0 if tm else 0.0
    clean_lines = [ln.strip() for ln in buf.splitlines() if ln.strip() and ln.strip() != "tray>"]
    return {"slots": slots, "tray": tray, "latency_ms": lat_ms, "lines": clean_lines, "raw": buf}


def compose_video_frame(preview_img, rois, last_result, inspecting, recording, elapsed_s, step_text, log_lines):
    canvas = Image.new("RGB", (VIDEO_W, VIDEO_H), (245, 247, 250))
    draw = ImageDraw.Draw(canvas)

    # Top header bar
    draw.rectangle([0, 0, VIDEO_W, 64], fill=(15, 37, 55))
    draw.text((28, 12), "CIE6053 · ESP32-S3 三格零件完整性检查实机演示", fill=(255, 255, 255), font=FONTS["title"])
    draw.text((28, 40), "清单：A 垫片 · B 螺母 · C 螺钉    |    模型：轮廓+HOG+360°旋转增强 INT8 (7.4 KiB)    |    双帧门槛 0.80",
              fill=(186, 212, 228), font=FONTS["small"])

    # REC pill on top right
    if recording:
        mins, secs = divmod(int(elapsed_s), 60)
        rec_txt = f"● REC  {mins:02d}:{secs:02d}"
        draw.rounded_rectangle([VIDEO_W - 182, 16, VIDEO_W - 26, 48], radius=16, fill=(220, 38, 38))
        draw.text((VIDEO_W - 164, 22), rec_txt, fill=(255, 255, 255), font=FONTS["badge"])
    else:
        draw.rounded_rectangle([VIDEO_W - 182, 16, VIDEO_W - 26, 48], radius=16, fill=(51, 65, 85))
        draw.text((VIDEO_W - 156, 22), "待机预览中", fill=(226, 232, 240), font=FONTS["badge"])

    # Left: Camera viewport (640x480)
    cam_x, cam_y, cam_w, cam_h = 28, 86, 640, 480
    draw.rounded_rectangle([cam_x - 2, cam_y - 2, cam_x + cam_w + 2, cam_y + cam_h + 2], radius=6,
                           fill=(20, 28, 38), outline=(203, 213, 225), width=2)
    if preview_img is not None:
        cam_resized = preview_img.resize((cam_w, cam_h), Image.BILINEAR)
        canvas.paste(cam_resized, (cam_x, cam_y))
        sx, sy = cam_w / 320.0, cam_h / 240.0
        for name, (rx, ry, rw, rh) in zip("ABC", DISPLAY_ROIS):
            st = (last_result or {}).get("slots", {}).get(name, {}).get("status")
            col = STATUS_COLORS.get(st, (16, 185, 129))
            x0, y0 = int(cam_x + rx * sx), int(cam_y + ry * sy)
            x1, y1 = int(cam_x + (rx + rw) * sx), int(cam_y + (ry + rh) * sy)
            draw.rectangle([x0, y0, x1, y1], outline=col, width=3)
            slot_info = (last_result or {}).get("slots", {}).get(name)
            if slot_info:
                lbl = f"{name}: {CN_LABEL.get(slot_info['got'], slot_info['got'])} {slot_info['confidence']:.2f}"
            else:
                lbl = f"格位 {name}"
            tw = max(72, len(lbl) * 11)
            draw.rectangle([x0, max(cam_y, y0 - 24), x0 + tw, y0], fill=col)
            draw.text((x0 + 6, max(cam_y, y0 - 22)), lbl, fill=(255, 255, 255), font=FONTS["small"])
    else:
        draw.text((cam_x + 210, cam_y + 225), "等待 ESP32-S3 画面...", fill=(148, 163, 184), font=FONTS["card"])

    # Camera footer caption
    draw.text((cam_x, cam_y + cam_h + 10), "ESP32-S3-CAM (GC0308) 实时 USB 顶视画面与片上裁剪 ROI",
              fill=(71, 85, 105), font=FONTS["small"])

    # Right: Decision card + Slot cards + Serial console
    rx, ry, rw = 696, 86, 556
    # Tray status banner
    if inspecting:
        banner_col = (30, 58, 95)
        banner_title = "板端双帧实时推理中..."
        banner_sub = "ESP32-S3 正在采集两帧（间隔 100 ms）并执行轮廓特征 + INT8 推理"
    elif last_result:
        tray_st = last_result["tray"]
        banner_col = STATUS_COLORS.get(tray_st, (30, 58, 95))
        cn_tray = {"OK": "整盘合格 · TRAY OK", "NG": "检出异常 · TRAY NG", "RECHECK": "请复检 · TRAY RECHECK"}.get(tray_st, tray_st)
        banner_title = cn_tray
        banner_sub = f"双帧端到端实测耗时：{last_result['latency_ms']:.1f} ms   |   置信度门槛：0.80"
    else:
        banner_col = (51, 65, 85)
        banner_title = "就绪 · 等待触发 inspect"
        banner_sub = "摆好零件、手离开画面后按空格键或点击【执行检查】"

    draw.rounded_rectangle([rx, ry, rx + rw, ry + 102], radius=8, fill=banner_col)
    draw.text((rx + 20, ry + 14), banner_title, fill=(255, 255, 255), font=FONTS["big"])
    draw.text((rx + 20, ry + 62), banner_sub, fill=(241, 245, 249), font=FONTS["sub"])

    # 3 Slot mini cards
    card_y = ry + 116
    card_w = (rw - 20) // 3
    for idx, (s_name, exp_cn) in enumerate([("A", "预期：垫片"), ("B", "预期：螺母"), ("C", "预期：螺钉")]):
        cx = rx + idx * (card_w + 10)
        info = (last_result or {}).get("slots", {}).get(s_name)
        st = info["status"] if info else None
        accent = STATUS_COLORS.get(st, (148, 163, 184))
        draw.rounded_rectangle([cx, card_y, cx + card_w, card_y + 104], radius=6, fill=(255, 255, 255), outline=(203, 213, 225), width=1)
        draw.rectangle([cx, card_y, cx + card_w, card_y + 6], fill=accent)
        draw.text((cx + 12, card_y + 14), f"格位 {s_name}  ({exp_cn})", fill=(71, 85, 105), font=FONTS["small"])
        if info:
            draw.text((cx + 12, card_y + 42), f"{CN_LABEL.get(info['got'], info['got'])} · {info['status']}", fill=accent, font=FONTS["card"])
            draw.text((cx + 12, card_y + 72), f"置信度：{info['confidence']:.3f}", fill=(30, 41, 59), font=FONTS["small"])
        else:
            draw.text((cx + 12, card_y + 48), "等待检查", fill=(148, 163, 184), font=FONTS["card"])

    # Serial console log box
    con_y = card_y + 118
    con_h = 246
    draw.rounded_rectangle([rx, con_y, rx + rw, con_y + con_h], radius=8, fill=(15, 23, 42))
    draw.text((rx + 14, con_y + 10), "ESP32-S3 USB 串口实时输出 (COM3 · 115200)", fill=(126, 227, 207), font=FONTS["small"])
    draw.line([rx + 14, con_y + 34, rx + rw - 14, con_y + 34], fill=(51, 65, 85), width=1)
    y_cursor = con_y + 42
    for line in list(log_lines)[-11:]:
        color = (226, 232, 240)
        if "TRAY OK" in line:
            color = (74, 222, 128)
        elif "TRAY NG" in line or "WRONG" in line:
            color = (248, 113, 113)
        elif "MISSING" in line or "RECHECK" in line or "UNKNOWN" in line:
            color = (251, 191, 36)
        elif line.startswith(">"):
            color = (125, 211, 252)
        draw.text((rx + 14, y_cursor), line[:66], fill=color, font=FONTS["mono"])
        y_cursor += 18

    # Bottom step guide bar
    draw.rounded_rectangle([28, 626, VIDEO_W - 28, 694], radius=8, fill=(255, 255, 255), outline=(203, 213, 225), width=1)
    draw.text((48, 648), step_text, fill=(15, 37, 55), font=FONTS["card"])

    return canvas


class DemoRecorderApp:
    def __init__(self, root, port_name, out_mp4: Path):
        self.root = root
        self.port_name = port_name
        self.out_mp4 = out_mp4
        self.out_log = out_mp4.with_suffix(".log")
        self.root.title("ESP32-S3 实机演示录像工具")
        self.root.geometry("1040x680")
        self.root.configure(bg="#f1f5f9")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.stop_event = threading.Event()
        self.inspect_queue = SimpleQueue()
        self.lock = threading.Lock()
        self.latest_preview = None
        self.latest_rois = ((54, 89, 64, 74), (135, 104, 62, 61), (206, 96, 62, 68))
        self.last_result = None
        self.inspecting = False
        self.log_lines = deque(["就绪：点击【开始录制】后，按底部提示依次测试三种工况。"], maxlen=40)
        self.raw_log_history = []
        self.step_idx = 0

        self.recording = False
        self.rec_start = 0.0
        self.ffmpeg_proc = None
        self.writer_thread = None
        self.tk_img = None

        # Top control bar
        bar = ttk.Frame(root, padding=(12, 8))
        bar.pack(fill="x")
        self.rec_btn = ttk.Button(bar, text="● 开始录制 MP4", command=self.toggle_record)
        self.rec_btn.pack(side="left", padx=(0, 8))
        self.inspect_btn = ttk.Button(bar, text="▶ 执行板端检查 inspect (空格)", command=self.trigger_inspect)
        self.inspect_btn.pack(side="left", padx=(0, 8))
        self.next_btn = ttk.Button(bar, text="切换下一步提示", command=self.next_step)
        self.next_btn.pack(side="left", padx=(0, 12))
        self.status_var = tk.StringVar(value=f"串口：{self.port_name}  |  输出：{self.out_mp4.name}")
        ttk.Label(bar, textvariable=self.status_var).pack(side="right")

        self.canvas = tk.Canvas(root, bg="#0f172a", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.root.bind("<space>", lambda _e: self.trigger_inspect())
        self.root.bind("<q>", lambda _e: self.on_close())

        self.serial_thread = threading.Thread(target=self.serial_loop, daemon=True)
        self.serial_thread.start()
        self.root.after(40, self.refresh_ui)

    def serial_loop(self):
        try:
            with camera_serial(self.port_name) as port:
                port.reset_input_buffer()
                while not self.stop_event.is_set():
                    try:
                        self.inspect_queue.get_nowait()
                        do_inspect = True
                    except Empty:
                        do_inspect = False

                    if do_inspect:
                        with self.lock:
                            self.inspecting = True
                            self.log_lines.append(f"[{datetime.now().strftime('%H:%M:%S')}] > inspect")
                        res = send_inspect(port)
                        with self.lock:
                            self.last_result = res
                            self.inspecting = False
                            for ln in res["lines"]:
                                if ln != "inspect":
                                    self.log_lines.append("  " + ln)
                            self.raw_log_history.append(
                                f"=== {datetime.now().isoformat()} (Step {self.step_idx + 1}) ===\n{res['raw']}\n"
                            )
                            if self.step_idx < len(STEPS) - 1:
                                self.step_idx += 1
                        continue

                    port.write(b"\rlive\r")
                    frame = read_preview(port)
                    with self.lock:
                        self.latest_preview = frame.image.copy()
                        self.latest_rois = frame.rois
        except (SerialException, TimeoutError, ValueError, OSError) as exc:
            with self.lock:
                self.log_lines.append(f"[串口异常] {exc}")
            self.root.after(0, lambda: self.status_var.set(f"串口异常：{exc}"))

    def trigger_inspect(self):
        with self.lock:
            if self.inspecting:
                return
        self.inspect_queue.put(True)

    def next_step(self):
        with self.lock:
            self.step_idx = (self.step_idx + 1) % len(STEPS)

    def toggle_record(self):
        if not self.recording:
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                self.status_var.set("未找到 ffmpeg，无法导出 MP4！")
                return
            self.out_mp4.parent.mkdir(parents=True, exist_ok=True)
            cmd = [
                ffmpeg, "-y",
                "-f", "rawvideo", "-vcodec", "rawvideo",
                "-pix_fmt", "rgb24", "-s", f"{VIDEO_W}x{VIDEO_H}", "-r", str(VIDEO_FPS),
                "-i", "-",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "20",
                "-movflags", "+faststart",
                str(self.out_mp4),
            ]
            self.ffmpeg_proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.recording = True
            self.rec_start = time.monotonic()
            self.rec_btn.configure(text="■ 停止并导出 MP4")
            self.status_var.set(f"正在录制 → {self.out_mp4.name}（按空格触发检查）")
            self.writer_thread = threading.Thread(target=self.video_writer_loop, daemon=True)
            self.writer_thread.start()
        else:
            self.stop_recording()

    def stop_recording(self):
        if not self.recording:
            return
        self.recording = False
        if self.writer_thread is not None:
            self.writer_thread.join(timeout=3.0)
        if self.ffmpeg_proc is not None:
            try:
                self.ffmpeg_proc.stdin.close()
            except Exception:
                pass
            self.ffmpeg_proc.wait(timeout=10)
            self.ffmpeg_proc = None
        if self.raw_log_history:
            self.out_log.write_text("\n".join(self.raw_log_history), encoding="utf-8")
        size_mb = self.out_mp4.stat().st_size / (1024 * 1024) if self.out_mp4.exists() else 0
        self.rec_btn.configure(text="● 重新录制 MP4")
        self.status_var.set(f"录制完成！已保存 {self.out_mp4.name}（{size_mb:.2f} MB）")

    def current_composed(self):
        with self.lock:
            img = self.latest_preview.copy() if self.latest_preview is not None else None
            rois = self.latest_rois
            res = self.last_result
            insp = self.inspecting
            step_t = STEPS[self.step_idx]
            logs = list(self.log_lines)
        elapsed = (time.monotonic() - self.rec_start) if self.recording else 0.0
        return compose_video_frame(img, rois, res, insp, self.recording, elapsed, step_t, logs)

    def video_writer_loop(self):
        interval = 1.0 / VIDEO_FPS
        next_t = time.monotonic()
        while self.recording and not self.stop_event.is_set():
            frame = self.current_composed()
            try:
                self.ffmpeg_proc.stdin.write(frame.tobytes())
            except Exception:
                break
            next_t += interval
            sleep_s = next_t - time.monotonic()
            if sleep_s > 0:
                time.sleep(sleep_s)
            else:
                next_t = time.monotonic()

    def refresh_ui(self):
        if self.stop_event.is_set():
            return
        composed = self.current_composed()
        cw = max(320, self.canvas.winfo_width())
        ch = max(180, self.canvas.winfo_height())
        scale = min(cw / VIDEO_W, ch / VIDEO_H)
        nw, nh = max(1, int(VIDEO_W * scale)), max(1, int(VIDEO_H * scale))
        shown = composed.resize((nw, nh), Image.BILINEAR)
        self.tk_img = ImageTk.PhotoImage(shown)
        self.canvas.delete("all")
        self.canvas.create_image(cw // 2, ch // 2, image=self.tk_img)
        self.root.after(80, self.refresh_ui)

    def on_close(self):
        self.stop_event.set()
        self.stop_recording()
        self.root.destroy()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", default=None, help="Serial port (default: auto-detect ESP32-S3 / COM3)")
    ap.add_argument("--out", type=Path, default=ROOT / "docs/ESP32S3_实机演示录像.mp4", help="Output MP4 path")
    ap.add_argument("--self-test", action="store_true", help="Render one test frame without opening serial/GUI")
    args = ap.parse_args()

    if args.self_test:
        sample = Image.open(ROOT / "work/hardware/fixed-roi/session-correct.png").convert("RGB")
        fake_res = {
            "tray": "OK",
            "latency_ms": 1116.9,
            "slots": {
                "A": {"expected": "washer", "got": "washer", "status": "OK", "confidence": 0.953},
                "B": {"expected": "nut", "got": "nut", "status": "OK", "confidence": 0.988},
                "C": {"expected": "screw", "got": "screw", "status": "OK", "confidence": 0.992},
            },
        }
        frame = compose_video_frame(
            sample,
            ((54, 89, 64, 74), (135, 104, 62, 61), (206, 96, 62, 68)),
            fake_res, False, True, 18.0, STEPS[0],
            ["[18:20:01] > inspect",
             "  SLOT A expected=washer got=washer status=OK confidence=0.953",
             "  SLOT B expected=nut got=nut status=OK confidence=0.988",
             "  SLOT C expected=screw got=screw status=OK confidence=0.992",
             "  TRAY OK latency_us=1116894 threshold=0.80"],
        )
        out_png = ROOT / "docs/assets/recorder_preview_test.png"
        frame.save(out_png)
        print("Self-test frame saved:", out_png, "ffmpeg:", shutil.which("ffmpeg"))
        return

    port_name = args.port or find_esp_port()
    root = tk.Tk()
    DemoRecorderApp(root, port_name, args.out)
    root.mainloop()


if __name__ == "__main__":
    main()
