#!/usr/bin/env python3
"""Prepare an 01Studio MicroPython checkout for the pyClock build."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

BOARD_FILES = {
    "manifest.py",
    "make-pins.py",
    "pins_prefix.c",
    "sdkconfig.base",
    "sdkconfig.riscv",
    "sdkconfig.c3",
    "sdkconfig.ble",
    "PYCLOCK",
}

CUSTOM_FILES = {
    "ST7789.c",
    "ST7789.h",
    "lcd_spibus.c",
    "lcd_spibus.h",
    "modtftlcd.c",
    "modtftlcd.h",
    "global.h",
    "font.h",
    "picture",
}

PICTURE_FILES = {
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


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {Path(sys.argv[0]).name} MICROPYTHON_CHECKOUT", file=sys.stderr)
        return 2

    checkout = Path(sys.argv[1]).resolve()
    port = checkout / "ports" / "esp32"
    board_dir = port / "boards"
    custom_dir = port / "01studio"
    overlay = Path(__file__).resolve().parent
    overlay_board = overlay / "boards" / "PYCLOCK"

    required = [
        checkout / "py" / "mkrules.cmake",
        port / "Makefile",
        board_dir / "sdkconfig.base",
        board_dir / "sdkconfig.ble",
        board_dir / "sdkconfig.c3",
        board_dir / "sdkconfig.riscv",
        custom_dir / "modtftlcd.c",
        custom_dir / "global.h",
        custom_dir / "picture" / "piclib.c",
        custom_dir / "picture" / "piclib.h",
        custom_dir / "picture" / "bmp.c",
        custom_dir / "picture" / "bmp.h",
        custom_dir / "picture" / "integer.h",
        custom_dir / "picture" / "tjpgd.c",
        custom_dir / "picture" / "tjpgd.h",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit("MicroPython checkout is missing required files:\n" + "\n".join(missing))

    target_board = board_dir / "PYCLOCK"
    if target_board.exists():
        remove_path(target_board)
    shutil.copytree(overlay_board, target_board)

    prune_directory(board_dir, BOARD_FILES)
    prune_directory(custom_dir, CUSTOM_FILES)
    prune_directory(custom_dir / "picture", PICTURE_FILES)

    required_after_prune = [
        target_board / "mpconfigboard.cmake",
        target_board / "mpconfigboard.h",
        target_board / "sdkconfig.board",
        custom_dir / "modtftlcd.c",
        custom_dir / "global.h",
        custom_dir / "lcd_spibus.c",
        custom_dir / "ST7789.c",
        custom_dir / "picture" / "piclib.c",
        custom_dir / "picture" / "piclib.h",
        custom_dir / "picture" / "bmp.c",
        custom_dir / "picture" / "bmp.h",
        custom_dir / "picture" / "integer.h",
        custom_dir / "picture" / "tjpgd.c",
        custom_dir / "picture" / "tjpgd.h",
    ]
    missing = [str(path) for path in required_after_prune if not path.exists()]
    if missing:
        raise SystemExit("Required pyClock build files were removed:\n" + "\n".join(missing))

    print("Prepared MicroPython checkout for PYCLOCK")
    print(f"  board files: {', '.join(sorted(p.name for p in board_dir.iterdir()))}")
    print(f"  01Studio files: {', '.join(sorted(p.name for p in custom_dir.iterdir()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
