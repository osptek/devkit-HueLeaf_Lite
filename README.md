# 彩叶 HueLeaf Lite

[English](README_EN.md)　·　[V0.1 预发布](RELEASE.md)　·　[用户手册](docs/03-User-Manual.pdf)  ·　[规格书](docs/02-Specification.pdf)

![书包上的蓝鲸、挎包上的拿铁和手提包上的星球](docs/images/carry.png)
<img width="1122" height="566" alt="image" src="https://github.com/user-attachments/assets/e1c7064f-db0c-4ec1-9541-7cb64e77b5e6" />
<img width="932" height="1040" alt="image" src="https://github.com/user-attachments/assets/9067e862-22fd-4d1c-82b5-d004c775788d" />



HueLeaf Lite 是一枚 1.54 英寸的墨水屏挂件。用微信传图，最多可存 10 张。短按 **POWER** 切换照片，关机后也能保留画面。
请知悉：当前发布的为开发者版本，由于我们的注塑外壳还在生产中，因此会对现阶段下单购买的用户赠送9600光固化树脂打印的外壳以及金属按键，组装成成品出货*

## 硬件说明
| 项目 | 参数 |
| --- | --- |
| 主控 | ESP32-H2FH4，内置 4 MiB Flash |
| 显示屏 | 1.54 英寸 E6 六色电子纸，240 × 240 像素 |
| 显示区域 | 27 × 27 mm，像素间距 0.1125 mm |
| 屏幕控制器 | IST7513，四线 SPI |
| 无线传图 | 低功耗蓝牙（BLE），通过 GATT 传输图片和设备状态 |
| 相册 | 最多 10 张，机身每页显示 5 格 |
| 加速度计 | MSA321，用于体感校准和墨水流体 |
| 电源管理 | AW32001ECSR，电池容量 210 mAh |
| USB | USB Type-C，供电和数据共用 |
| 漏电流 | 关机状态下通过功耗分析仪实测漏电流约2.3uA，理论上可以达到10年关机保电，实际会因为电池自放电而缩短时长。可以确定的是：在每天切换一次图片，然后关机的情况下，可以维持超过60天 |

## 传一张照片

| 微信传图 | 菜单 | 相册 | 流体 |
| :---: | :---: | :---: | :---: |
| ![设备尾号示例 A123](docs/images/connect.png) | ![菜单](docs/images/menu-0.png) | ![相册第 1 页](docs/images/album-2.png) | ![墨水流体](docs/images/fluid.png) |

1. 在照片页长按 **BOOT** 约 1 秒，记下设备名的末四位。如果开机时出现 TEST，先[完成自检](docs/factory.md)。一般情况下，出厂测试会完成TEST环节，在用户拿到手第一次开机的时候，会出现仅有的一次OPEN-OSPTEK动画
2. 在微信中搜索小程序 **鱼鹰开源**，打开「彩叶 HueLeaf Lite → 选择设备」。核对尾号，确认蓝牙配对，等页面显示电量和已存张数。
3. 点「刷新墨水屏图片」，选好照片，裁剪后生成预览。

点 **刷新屏幕** 可更换当前画面，不占用相册空间。点 **存到设备** 可将照片存入相册，屏幕保持原样。

**查看刚保存的照片。** 打开「设备存储」，点选对应的缩略图，再选「显示到墨水屏」。

## 两个键怎么按

| 在哪里 | 短按 BOOT | 短按 POWER |
| --- | --- | --- |
| 照片 | 打开菜单 | 下一张 |
| 菜单 | 换一项 | 打开 |
| 相册 | 移动选框，第 5 格后自动翻页 | 显示照片，选中「＋」则打开传图页 |
| 流体 | 回菜单 | 重置墨水 |

在菜单中长按 **BOOT** 约 1 秒可回到照片页。长按 **POWER** 约 2 秒可选择保留画面、清屏或取消。安装新固件后，第一次关机会显示白底字标和六色条。相册中的照片不会删除。

[第一次使用](docs/getting-started.md)　·　[相册翻页与排序](docs/album.md)　·　[下载按键体验页](docs/try.html)　·　[常见问题](docs/troubleshooting.md)

## 小工具

我们计划推出彩叶 Lite 注塑外壳。为了方便大家调色，做了个小彩蛋，叫[外壳试色器](https://github.com/osptek/devkit-HueLeaf_Lite/raw/refs/heads/main/docs/HueLeaf-Lite%E8%AF%95%E8%89%B2%E5%99%A8.html)。下载后用浏览器打开，转动模型，调一调颜色和表面质感。点「存为对照」，换个颜色后，用「按住对比」查看前后的差别。实际颜色以打样为准。

[图片转换器](https://github.com/WardHard/HueLeaf-Lite-Monitor) 可以预览照片在墨水屏上的效果，调整构图和颜色，导出 PNG 预览图或 BIN 像素数据。

## 图纸和代码

本页适用于固件 **1.0.2**、V1.0 主板和 240 × 240 E6 彩屏。按键体验页下载后可直接用浏览器打开，无需连接设备。

| 资料 | 文件 |
| --- | --- |
| 产品 | [产品介绍](docs/01-HueLeaf-Lite.pdf) · [规格书](docs/02-Specification.pdf) |
| 硬件 | [原理图](hardware/HueLeaf_Lite_Schematic_V1.0.pdf) · [位号图](hardware/HueLeaf_Lite_Placement_V1.0.pdf) · [引脚表](docs/hardware.md) |

我们预计推出新的外壳，目前正在注塑生产中，请等待...<img width="800" height="800" alt="05487159385e8df67255d6420acf02e1_720" src="https://github.com/user-attachments/assets/74377671-8f57-4915-87cf-b646b5e93739" />

| 开发 | [BLE 协议](docs/ble.md) · [相册与存储](docs/storage.md) · [Python 示例](examples/README.md) · [ESP-IDF 外设探测](examples/lite_probe/README.md) |
| 维护 | [固件说明](docs/firmware.md) · [验证记录](docs/validation.md) · [版本记录](CHANGELOG.md) · [反馈问题](CONTRIBUTING.md) |

