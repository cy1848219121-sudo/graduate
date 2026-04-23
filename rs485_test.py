#!/usr/bin/env python3
"""USB serial send/receive tool.

Example:
    python rs485_test.py --port /dev/ttyUSB0
"""

from __future__ import annotations

import argparse
import sys
import threading
import time

try:
    import serial
    from serial import SerialException
except ImportError:
    print("未安装 pyserial，请先执行: pip install pyserial", file=sys.stderr)
    sys.exit(1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="通过 USB 串口发送消息，并显示接收到的消息。"
    )
    parser.add_argument(
        "--port",
        required=True,
        help="串口设备名，例如 /dev/ttyUSB0 或 COM3",
    )
    parser.add_argument(
        "--baudrate",
        type=int,
        default=9600,
        help="波特率，默认 9600",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=0.2,
        help="串口读取超时时间（秒），默认 0.2",
    )
    parser.add_argument(
        "--hex",
        action="store_true",
        help="发送和显示十六进制数据，输入示例: 01 03 00 00 00 02",
    )
    parser.add_argument(
        "--newline",
        choices=["none", "lf", "crlf"],
        default="none",
        help="发送文本时自动追加换行，默认 none",
    )
    return parser.parse_args()


def get_newline_bytes(mode: str) -> bytes:
    if mode == "lf":
        return b"\n"
    if mode == "crlf":
        return b"\r\n"
    return b""


def build_serial(port: str, baudrate: int, timeout: float) -> serial.Serial:
    return serial.Serial(
        port=port,
        baudrate=baudrate,
        bytesize=serial.EIGHTBITS,
        stopbits=serial.STOPBITS_TWO,
        parity=serial.PARITY_NONE,
        timeout=timeout,
    )


def receiver(ser: serial.Serial, stop_event: threading.Event, hex_mode: bool) -> None:
    while not stop_event.is_set():
        try:
            data = ser.read(ser.in_waiting or 1)
        except SerialException as exc:
            print(f"\n串口读取失败: {exc}", file=sys.stderr)
            stop_event.set()
            return

        if not data:
            continue

        timestamp = time.strftime("%H:%M:%S")
        if hex_mode:
            text = " ".join(f"{byte:02X}" for byte in data)
        else:
            text = data.decode("utf-8", errors="replace")
        print(f"\n[{timestamp}] 收到: {text}", flush=True)


def main() -> None:
    args = parse_args()
    newline = get_newline_bytes(args.newline)

    try:
        ser = build_serial(args.port, args.baudrate, args.timeout)
    except SerialException as exc:
        print(f"打开串口失败: {exc}", file=sys.stderr)
        sys.exit(1)

    stop_event = threading.Event()
    recv_thread = threading.Thread(
        target=receiver,
        args=(ser, stop_event, args.hex),
        daemon=True,
    )
    recv_thread.start()

    print(
        f"已打开串口 {ser.port} | {ser.baudrate} bps | 8 data bits | 2 stop bits | no parity"
    )
    print("输入内容后按回车发送，输入 exit 或 quit 退出。")
    if args.hex:
        print("当前为十六进制模式，输入示例: 01 03 00 00 00 02")

    try:
        while not stop_event.is_set():
            try:
                line = input("> ")
            except EOFError:
                break

            if line.strip().lower() in {"exit", "quit"}:
                break
            if not line.strip():
                continue

            try:
                if args.hex:
                    payload = bytes.fromhex(line)
                else:
                    payload = line.encode("utf-8") + newline
                ser.write(payload)
                ser.flush()
                timestamp = time.strftime("%H:%M:%S")
                if args.hex:
                    sent_text = " ".join(f"{byte:02X}" for byte in payload)
                else:
                    sent_text = payload.decode("utf-8", errors="replace")
                print(f"[{timestamp}] 已发送: {sent_text}")
            except ValueError:
                print("十六进制输入格式错误，请使用类似 01 03 00 00 00 02 的格式。")
            except SerialException as exc:
                print(f"串口发送失败: {exc}", file=sys.stderr)
                break
    except KeyboardInterrupt:
        print("\n用户中断，准备退出。")
    finally:
        stop_event.set()
        recv_thread.join(timeout=1)
        if ser.is_open:
            ser.close()
        print("串口已关闭。")


if __name__ == "__main__":
    main()
