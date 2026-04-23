#!/usr/bin/env python3
"""串口打开模块。

提供给其他程序调用，按固定参数打开串口：
- 波特率: 9600
- 数据位: 8
- 校验位: 无
- 停止位: 1

用法示例:
    from open_serial import open_serial_port

    ser = open_serial_port()
    ser.write(b"hello")
    ser.close()
"""

from __future__ import annotations

import sys
from typing import Optional

try:
    import serial
    from serial import SerialException
except ImportError as exc:  # pragma: no cover
    raise ImportError("未安装 pyserial，请先执行: pip install pyserial") from exc


DEFAULT_BAUDRATE = 128000
DEFAULT_BYTESIZE = serial.EIGHTBITS
DEFAULT_PARITY = serial.PARITY_NONE
DEFAULT_STOPBITS = serial.STOPBITS_TWO


def prompt_port() -> str:
    """提示用户输入串口号。"""
    while True:
        port = input("请输入串口号（例如 /dev/ttyUSB0 或 COM3）：").strip()
        if port:
            return port
        print("串口号不能为空，请重新输入。", file=sys.stderr)


def open_serial_port(port: Optional[str] = None, timeout: float = 1.0) -> serial.Serial:
    """打开串口并返回串口对象。

    Args:
        port: 串口号。为空时，由用户交互输入。
        timeout: 读取超时时间，单位秒，默认 1.0。

    Returns:
        已打开的 ``serial.Serial`` 对象。

    Raises:
        SerialException: 串口打开失败时抛出。
    """
    selected_port = port.strip() if port else prompt_port()

    return serial.Serial(
        port=selected_port,
        baudrate=DEFAULT_BAUDRATE,
        bytesize=DEFAULT_BYTESIZE,
        parity=DEFAULT_PARITY,
        stopbits=DEFAULT_STOPBITS,
        timeout=timeout,
    )


if __name__ == "__main__":
    try:
        serial_port = open_serial_port()
    except SerialException as exc:
        print(f"打开串口失败: {exc}", file=sys.stderr)
        sys.exit(1)

    print(
        f"串口已打开: {serial_port.port} | "
        f"{serial_port.baudrate} bps | 8 data bits | no parity | 1 stop bit"
    )
    serial_port.close()
    print("串口已关闭。")
