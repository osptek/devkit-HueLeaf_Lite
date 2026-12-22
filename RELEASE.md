# 彩叶 HueLeaf Lite · V0.1 预发布

本次发布的 **固件 1.0.2 使用和开发资料**适用于 V1.0 主板和 1.54 英寸 E6 彩屏。V0.1 是资料版本号，机身显示的软件版本为 V1.0.2。

[双面上手卡](docs/quickstart.pdf)介绍开机和传图步骤。没有设备时，可下载[按键体验页](docs/try.html)，用浏览器体验自检、相册翻页和墨水流体。

## 1.0.2 有什么变化

安装新固件后，第一次正常关机会显示白底字标和六色条。选「取消」不计入关机次数。此后，选「保留画面关机」可留下当前照片，选「清屏关机」可将屏幕刷白。两种方式都不会删除相册里的照片。

| 设置 → 软件版本 | 关机菜单 | 第一次关机后 |
| :---: | :---: | :---: |
| ![软件版本 1.0.2](docs/images/software.png) | ![三个关机选项](docs/images/off-0-battery.png) | ![白底字标和六色条](docs/images/shutdown.png) |

## 开发资料

- [电路图](hardware/HueLeaf_Lite_Schematic_V1.0.pdf)、[元件位号](hardware/HueLeaf_Lite_Placement_V1.0.pdf)和[引脚表](docs/hardware.md)
- [微信传图协议](docs/ble.md)、[存储格式](docs/storage.md)和[离线检查工具](examples/README.md)
- [ESP-IDF 外设探测示例](examples/lite_probe/README.md)，仅供可覆盖的开发板使用

本包不含产品固件、恢复镜像或小程序源码。界面图由固件绘制，图中的尾号、照片、读数和测试结果仅作示例。实板测试结果见[验证记录](docs/validation.md)。
