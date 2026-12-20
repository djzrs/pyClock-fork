# pyClock 固件

这个仓库用于通过 GitHub Actions 编译 01Studio pyClock 的最新 MicroPython 固件。

- 目标芯片：ESP32-C3，4MB Flash
- 屏幕驱动：ST7789，240×240
- 编译配置：[`micropython/boards/PYCLOCK`](micropython/boards/PYCLOCK)
- 构建脚本：[`micropython/prepare-pyclock.py`](micropython/prepare-pyclock.py)
- Actions：[`build-pyclock.yml`](.github/workflows/build-pyclock.yml)
- Detailed guide: [pyclock-github-actions-build-guide.md](pyclock-github-actions-build-guide.md)

向 `main` 推送提交，或在 Actions 页面手动运行工作流后，构建产物会自动发布到 **Releases**。每个 Release 包含合并固件 `pyClock-firmware.bin`、应用固件 `pyClock-micropython.bin`、可用时的 UF2 文件和 SHA-256 校验文件。

`资料/` 是本地参考资料，已加入 `.gitignore`，不会上传到 GitHub。

## 烧录地址

请使用 GitHub Release 中的完整合并固件 `pyClock-firmware.bin`，烧录地址填写 `0x0`。使用 esptool 烧录的示例：

```sh
esptool --chip esp32c3 --port COMx write-flash 0x0 pyClock-firmware.bin
```

将 `COMx` 替换为开发板对应的串口号。
