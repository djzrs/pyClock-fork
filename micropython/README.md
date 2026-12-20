# pyClock MicroPython build overlay

这个目录只保存 pyClock 编译所需的板级配置和准备脚本。GitHub Actions 会在构建时拉取 `01studio-lab/micropython` 的最新 `master`，然后执行 `prepare-pyclock.py`：

- 加入 `PYCLOCK` 板级配置；
- 只保留 PYCLOCK 需要的 ESP32 板级文件；
- 只保留 ST7789 LCD、SPI 总线、字体和图片解码驱动；
- 编译 ESP32-C3 固件并把合并固件发布到 GitHub Releases。

PYCLOCK 的硬件配置来自 01Studio 原始 PYCLOCK 固件工程：ESP32-C3、4MB Flash、ST7789 240×240 LCD。
