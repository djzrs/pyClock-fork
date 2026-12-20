# pyClock MicroPython firmware build

This repository keeps only the pyClock ESP32-C3 board configuration and the display sources needed to build its firmware. The `资料/` folder is local reference material and is excluded from Git.

GitHub Actions checks out the current `master` branch from the official `micropython/micropython` repository, applies the pyClock build overlay, removes unrelated ESP32 board definitions from the temporary checkout, and builds the 4 MB ESP32-C3 firmware. The board overlay adds the 240×240 ST7789 display driver and picture decoding support required by pyClock.

A successful workflow publishes the merged firmware, application image, build information, and SHA-256 checksums to GitHub Releases. A UF2 image is included when produced by the build.
