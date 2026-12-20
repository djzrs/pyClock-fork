# 使用 GitHub Actions 云端编译 pyClock 最新 MicroPython 固件

## 1. 参考文章的做法

我已经读取了你提供的三篇微信公众号文章。它们介绍的是同一类工作流：把本地编译 MicroPython 的工作交给 GitHub Actions，在云端完成编译。

文章的基本流程是：

1. Fork 一个带有工作流的 GitHub 仓库。
2. 在 .github/workflows/ 中编写 YAML 工作流。
3. 在工作流中配置 MicroPython、ESP-IDF 和开发板参数。
4. 使用 matrix 同时编译多个开发板、变体和 Flash 容量。
5. 推送代码后到 Actions 页面手动运行。
6. 从 Artifacts 下载生成的固件。

第一篇文章以 LVGL-MicroPython 为例，矩阵中还配置了显示屏和触摸输入设备。第二篇介绍普通 MicroPython 固件的云端编译，并说明如何修改版本和开发板。第三篇把 MicroPython 更新到 1.27，并加入 ESP32-P4、ESP32-C5 等开发板。

## 2. pyClock 项目的目标

pyClock 是 01Studio 的 ESP32-C3 开发板，使用 4MB Flash 和 240×240 ST7789 屏幕。原版固件多年没有更新，因此这次基于官方最新 MicroPython 重新编译。

本项目需要做到：

- 使用官方 micropython/micropython 的 master 源码。
- 编译 01Studio pyClock 的 ESP32-C3 固件。
- 保留 ST7789、LCD SPI 和图片解码功能。
- 删除和 pyClock 无关的开发板配置。
- 自动发布到 GitHub Releases。
- 资料文件夹只保留在本地，不上传 GitHub。

参考文章使用矩阵编译多个目标，本项目只编译一个 PYCLOCK 板卡，所以没有保留多板卡矩阵。

## 3. 这次实际做了什么

### 3.1 增加 GitHub Actions 工作流

工作流文件是 .github/workflows/build-pyclock.yml，支持：

- 推送 main 分支后自动编译。
- 在 Actions 页面使用 Run workflow 手动编译。

参考文章主要使用手动运行，本项目保留了手动运行，同时增加推送后的自动构建。

### 3.2 增加 PYCLOCK 板卡配置

micropython/boards/PYCLOCK/ 中包含三个文件：

- mpconfigboard.cmake：指定 ESP32-C3 公共板卡配置。
- mpconfigboard.h：定义板名、I2C、SPI、LCD 引脚和功能开关。
- sdkconfig.board：配置 ESP32-C3 的 USB Serial/JTAG 控制台。

### 3.3 保留屏幕和图片功能源码

micropython/ports/esp32/01studio/ 中保留了 ST7789 驱动、LCD SPI、字体、公共头文件、BMP 支持、JPEG 解码和图片显示代码，并通过 micropython/cmodules/micropython.cmake 编译进固件。

### 3.4 增加源码整理脚本

micropython/prepare-pyclock.py 在 Actions 中处理临时下载的官方源码：

1. 检查官方源码是否完整。
2. 复制 PYCLOCK 板卡配置。
3. 复制 pyClock 屏幕和图片源码。
4. 删除无关的 ESP32 开发板目录。
5. 保留 ESP32-C3 编译需要的公共配置。
6. 缺少文件时立即停止编译。

它清理的是 Actions 的临时构建目录，不会删除本地资料。

## 4. Actions 的编译流程

第一步，检出当前仓库配置。

第二步，从官方仓库检出 micropython/micropython 的 master 分支和子模块。

第三步，安装 ESP-IDF 5.5.6。

第四步，运行下面的整理脚本：

    python micropython/prepare-pyclock.py build/micropython

第五步，编译 MicroPython 交叉编译器：

    make -C mpy-cross -j2

第六步，准备 ESP-IDF 子模块并编译 PYCLOCK：

    make -C ports/esp32 BOARD=PYCLOCK USER_C_MODULES=$GITHUB_WORKSPACE/micropython/cmodules submodules
    make -C ports/esp32 BOARD=PYCLOCK USER_C_MODULES=$GITHUB_WORKSPACE/micropython/cmodules

这里直接指定 BOARD=PYCLOCK，只生成 pyClock 需要的固件。

## 5. Release 中有什么

编译完成后会生成：

| 文件 | 作用 |
| --- | --- |
| pyClock-firmware.bin | Bootloader、分区表和应用合并后的完整固件，推荐烧录 |
| pyClock-micropython.bin | 只有应用部分的固件 |
| build-info.txt | MicroPython、源码提交、ESP-IDF 和构建时间 |
| SHA256SUMS | 固件校验值 |

参考文章从 Actions 的 Artifacts 下载固件。本项目又增加了 Release 发布，因此固件可以长期从 Releases 页面下载。

已成功发布的版本：

    Release: pyclock-3
    MicroPython: 1.30.0-preview
    ESP-IDF: 5.5.6

## 6. 烧录地址

推荐下载 pyClock-firmware.bin，ESP32-C3 合并固件从 Flash 地址 0x0 开始写入：

    esptool --chip esp32c3 --port COMx erase-flash
    esptool --chip esp32c3 --port COMx write-flash 0x0 pyClock-firmware.bin

把 COMx 换成实际串口号。没有自动进入下载模式时，按住 BOOT 键接入 USB。

实际固件布局是：Bootloader 在文件偏移 0x0，分区表在 0x8000，应用在 0x10000。之前 README 中的 0x1000 是把通用 ESP32 地址套到了 ESP32-C3 上，已经改正为 0x0。

## 7. 资料文件夹为什么没有上传

.gitignore 中包含资料/，因此资料文件夹不会被 Git 追踪，也不会上传 GitHub。Actions 在线获取官方 MicroPython，仓库只保存 pyClock 的编译覆盖层、驱动和工作流。

## 8. 以后如何更新

1. 修改 PYCLOCK 配置或驱动。
2. 提交并推送到 main，或在 Actions 页面手动运行。
3. 等待新的 Release 生成。
4. 下载新的 pyClock-firmware.bin。
5. 按 0x0 地址烧录。

## 9. 这次工作的结果

官方 MicroPython master 会被临时下载，随后加入 PYCLOCK 板卡配置和 01Studio 驱动，删除无关板卡，最后由 GitHub Actions 编译并发布完整固件、应用固件、构建信息和校验文件。本地资料没有上传，根目录只保留 pyClock 编译需要的内容。

## 10. 参考文章

- 基于 GitHub Actions 自动化工作流云端编译 MicroPython 固件：https://mp.weixin.qq.com/s/5WjZ2FKNRNmrCjG386JJ_w
- GitHub Actions 工作流编译 LVGL-MicroPython 固件：https://mp.weixin.qq.com/s/PbZda4QwtAXkWwe6QndsrQ
- GitHub Actions 云端编译 MicroPython 1.27 固件：https://mp.weixin.qq.com/s/KQR1AiKTTOqMdzBpcfXGDw
