#!/usr/bin/env python3
"""Prepare an official MicroPython checkout for the pyClock ESP32-C3 build."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

BOARD_SUPPORT_FILES = {
    "manifest.py",
    "make-pins.py",
    "pins_prefix.c",
    "mpconfigboard_esp32c3_common.cmake",
    "sdkconfig.base",
    "sdkconfig.ble",
    "sdkconfig.c3",
    "sdkconfig.riscv",
}

REQUIRED_01STUDIO_FILES = {
    "font.h",
    "global.h",
    "lcd_spibus.c",
    "lcd_spibus.h",
    "modtftlcd.c",
    "modtftlcd.h",
    "ST7789.c",
    "ST7789.h",
}
REQUIRED_PICTURE_FILES = {
    "bmp.c",
    "bmp.h",
    "integer.h",
    "piclib.c",
    "piclib.h",
    "tjpgd.c",
    "tjpgd.h",
}


def remove_path(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def prune_directory(directory: Path, keep: set[str]) -> None:
    for child in directory.iterdir():
        if child.name not in keep:
            remove_path(child)


def require_files(directory: Path, names: set[str], description: str) -> None:
    missing = sorted(name for name in names if not (directory / name).is_file())
    if missing:
        raise SystemExit(f"Missing {description}: " + ", ".join(missing))


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {Path(sys.argv[0]).name} MICROPYTHON_CHECKOUT", file=sys.stderr)
        return 2

    checkout = Path(sys.argv[1]).resolve()
    port = checkout / "ports" / "esp32"
    board_dir = port / "boards"
    overlay = Path(__file__).resolve().parent
    overlay_board = overlay / "boards" / "PYCLOCK"
    overlay_drivers = overlay / "ports" / "esp32" / "01studio"

    required_core = [
        checkout / "py" / "mpconfig.h",
        checkout / "py" / "mkrules.cmake",
        port / "Makefile",
        board_dir / "manifest.py",
        board_dir / "make-pins.py",
        board_dir / "pins_prefix.c",
        board_dir / "mpconfigboard_esp32c3_common.cmake",
        board_dir / "sdkconfig.base",
        board_dir / "sdkconfig.ble",
        board_dir / "sdkconfig.c3",
        board_dir / "sdkconfig.riscv",
    ]
    missing_core = [str(path) for path in required_core if not path.is_file()]
    if missing_core:
        raise SystemExit("Not a supported official MicroPython checkout; missing:\n" + "\n".join(missing_core))

    require_files(overlay_board, {"mpconfigboard.cmake", "mpconfigboard.h", "sdkconfig.board"}, "PYCLOCK board files")
    require_files(overlay_drivers, REQUIRED_01STUDIO_FILES, "pyClock display driver files")
    require_files(overlay_drivers / "picture", REQUIRED_PICTURE_FILES, "pyClock picture decoder files")

    target_board = board_dir / "PYCLOCK"
    if target_board.exists():
        remove_path(target_board)
    shutil.copytree(overlay_board, target_board)

    target_drivers = port / "01studio"
    if target_drivers.exists():
        remove_path(target_drivers)
    shutil.copytree(overlay_drivers, target_drivers)

    prune_directory(board_dir, BOARD_SUPPORT_FILES | {"PYCLOCK"})

    print("Prepared official MicroPython checkout for PYCLOCK")
    print(f"  board: {target_board}")
    print(f"  display drivers: {len(REQUIRED_01STUDIO_FILES | REQUIRED_PICTURE_FILES)} required files")
    print(f"  retained ESP32 board entries: {', '.join(sorted(path.name for path in board_dir.iterdir()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
