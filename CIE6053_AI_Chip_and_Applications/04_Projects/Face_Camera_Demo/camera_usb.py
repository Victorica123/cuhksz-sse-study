"""Read preview frames from the camera board's USB console."""

import binascii
from time import monotonic

import serial


def open_camera(device):
    port = serial.Serial(port=None, baudrate=115200, timeout=0.2, write_timeout=2)
    port.dtr = port.rts = False
    port.port = device
    return port


def receive_lines(port, deadline):
    pending = b""
    while monotonic() < deadline:
        pending += port.read(min(max(port.in_waiting, 1), 4096))
        *complete, pending = pending.split(b"\n")
        for line in complete:
            yield line.rstrip(b"\r")
    raise TimeoutError("板子没有发回画面。请检查 USB 连接和板上的预览固件。")


def read_jpeg(port):
    port.write(b"\rlive\r")
    lines = receive_lines(port, monotonic() + 4)
    for line in lines:
        if b"ERR live:" in line:
            raise ValueError("板子未能拍照，请检查相机排线。")
        _, marker, header = line.partition(b"LIVE ")
        if marker:
            break

    fields = header.split()
    if len(fields) != 13:
        raise ValueError("画面格式与相机固件不一致。")
    size = int(fields[0])
    if not 0 < size <= 2 * 320 * 240:
        raise ValueError("板子发送了无效的图像长度。")
    jpeg = bytearray()
    for offset in range(0, size, 320):
        line = next(lines)
        if len(line) != 2 * min(320, size - offset):
            raise ValueError("摄像头画面传输不完整。")
        jpeg.extend(binascii.unhexlify(line))
    if next(lines) != b"LIVE_DONE":
        raise ValueError("摄像头画面传输没有正常结束。")
    return jpeg
