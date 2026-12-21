"""Save one camera capture from the board's USB serial console as four PGMs."""

import argparse
import binascii
from pathlib import Path
import re
from time import monotonic

import serial


FRAMES = (("F", 320, 240), ("A", 64, 64), ("B", 64, 64), ("C", 64, 64))


def camera_serial(device):
    port = serial.Serial(port=None, baudrate=115200, timeout=0.2, write_timeout=2)
    port.dtr = port.rts = False
    port.port = device
    return port


def serial_lines(port, deadline):
    pending = b""
    while monotonic() < deadline:
        pending += port.read(min(max(port.in_waiting, 1), 4096))
        *complete, pending = pending.split(b"\n")
        for line in complete:
            yield line.rstrip(b"\r")
    raise TimeoutError("Camera capture timed out. Check the port and the capture firmware.")


def read_frames(port, timeout=30, *, frames=FRAMES, done=b"GRAB_DONE"):
    lines = serial_lines(port, monotonic() + timeout)
    headers = [f"FRAME {slot} {width} {height}".encode("ascii")
               for slot, width, height in frames]
    for line in lines:
        if b"ERR grab:" in line:
            raise ValueError("The camera did not return a frame.")
        if b"ERR PGM:" in line or b"ERR sd mount:" in line or b"Unrecognized command" in line:
            raise ValueError(line.decode("utf-8", errors="replace"))
        if line.endswith(headers[0]):
            break

    images = {}
    for index, (slot, width, height) in enumerate(frames):
        if index and next(lines) != headers[index]:
            raise ValueError(f"Missing header for frame {slot}.")
        pixels = bytearray()
        for row_number in range(height):
            line = next(lines)
            if len(line) != 2 * width:
                raise ValueError(f"Incorrect row length in frame {slot}, row {row_number + 1}.")
            pixels.extend(binascii.unhexlify(line))
        images[slot] = f"P5\n{width} {height}\n255\n".encode("ascii") + pixels

    if next(lines) != done:
        raise ValueError("Camera transmission did not end cleanly.")
    return images


def capture_paths(directory, sample_id):
    return {slot: directory / f"{sample_id}{slot}.PGM" for slot, _, _ in FRAMES}


def save_capture(directory, sample_id, images, *, overwrite=False):
    paths = {slot: path for slot, path in capture_paths(directory, sample_id).items() if slot in images}
    if not overwrite and "F" in images:
        pixels = images["F"].split(b"\n", maxsplit=3)[3]
        if len(set(pixels)) == 1:
            raise ValueError("相机画面是整张同色。请确认实时画面后重拍。")

    created = []
    try:
        directory.mkdir(parents=True, exist_ok=True)
        for slot, image in images.items():
            path = paths[slot]
            with path.open("wb" if overwrite else "xb") as file:
                if not overwrite:
                    created.append(path)
                file.write(image)
    except OSError:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return paths.values()


def fetch_capture(port, directory, sample_id):
    port.write(f"\rfetch {sample_id}\r".encode("ascii"))
    images = read_frames(port, timeout=10, frames=FRAMES[1:], done=b"FETCH_DONE")
    existing = capture_paths(directory, sample_id)
    missing = {}
    for slot, data in images.items():
        path = existing[slot]
        if not path.exists():
            missing[slot] = data
        elif path.read_bytes() != data:
            raise FileExistsError(f"Local file differs from SD card: {path}")
    if missing:
        save_capture(directory, sample_id, missing)
    return [existing[slot] for slot in images]


def sd_reply(port, command, expected, timeout):
    port.write(f"\r{command}\r".encode("ascii"))
    for line in serial_lines(port, monotonic() + timeout):
        if expected in line:
            return
        if b"ERR file exists:" in line:
            raise FileExistsError("SD 卡已有这个编号，请核对该组三张 PGM。")
        if b"ERR sd mount:" in line:
            raise ValueError("SD 卡未能挂载，请检查卡是否插好及 FAT32 格式。")
        if b"ERR " in line or b"non-zero error" in line or b"Unrecognized command" in line:
            raise ValueError(line.decode("utf-8", errors="replace").strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True, help="Serial port, e.g. COM3")
    parser.add_argument("--out", type=Path, default=Path("work/usb_capture"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--id", dest="sample_id", metavar="S01P001", help="Save a numbered sample without replacing an existing capture")
    mode.add_argument("--from-sd", nargs="+", metavar="S01P001", help="Copy existing A/B/C images from the board's SD card")
    args = parser.parse_args()
    if args.from_sd:
        if any(not re.fullmatch(r"S[0-9]{2}P[0-9]{3}", sample_id) for sample_id in args.from_sd):
            parser.error("Each sample ID must use the form S01P001.")
        try:
            with camera_serial(args.port) as port:
                port.reset_input_buffer()
                try:
                    for sample_id in args.from_sd:
                        for path in fetch_capture(port, args.out, sample_id):
                            print(path)
                finally:
                    sd_reply(port, "unmount", b"SD_UNMOUNTED", 5)
        except (OSError, ValueError, binascii.Error) as exc:
            parser.exit(1, f"SD import failed: {exc}\n")
        return
    numbered = args.sample_id is not None
    sample_id = args.sample_id if numbered else "S00P001"
    if not re.fullmatch(r"S[0-9]{2}P[0-9]{3}", sample_id):
        parser.error("The sample ID must use the form S01P001.")
    paths = capture_paths(args.out, sample_id)
    if numbered and any(path.exists() for path in paths.values()):
        parser.error(f"Sample {sample_id} already has files in {args.out}.")

    try:
        with camera_serial(args.port) as port:
            port.reset_input_buffer()
            port.write(b"\rgrab\r")
            images = read_frames(port)
        saved = save_capture(args.out, sample_id, images, overwrite=not numbered)
    except (OSError, ValueError, binascii.Error) as exc:
        parser.exit(1, f"Capture failed: {exc}\n")

    for path in saved:
        print(path)


if __name__ == "__main__":
    main()
