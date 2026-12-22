# HueLeaf Lite · Board probe

[中文首页](../../README.md) · [English](../../README_EN.md) · [Pin map](../../docs/hardware.md) · [main.c](main/main.c)

**只在专用开发板上运行。** 示例使用 ESP-IDF 默认分区布局。整套烧录会替换引导程序、分区表和产品应用，可能破坏原相册。已有照片的设备请先用[按键体验](../../docs/try.html)。本例不含相册、屏幕刷新、蓝牙或产品恢复功能。

## 编译

在 ESP-IDF 5.5.4 终端中进入本目录。示例适用于 V1.0 主板、4 MiB Flash 和 1.54 英寸 E6 屏幕。编译时无需连接设备。

~~~sh
idf.py -DIDF_TARGET=esp32h2 build
~~~

仅在确认可覆盖的空白开发板上烧录。用支持数据传输的 USB 线连接开发板，将 PORT 换成实际端口。复位时松开 BOOT。

~~~sh
idf.py -p PORT flash monitor
~~~

## 看懂输出

上电先将 GPIO2 置高，随后分别探测两条 I²C 总线。示意输出如下，实际时间戳会变化。

~~~text
MSA321 0x62: ESP_OK
AW32001E 0x49: ESP_OK
POWER=0 BOOT=0
POWER=0 BOOT=1
~~~

程序分别报告两个地址的探测结果。ESP_OK 只表示该地址有响应。若只有一组失败，先检查这组的 SDA、SCL 和上拉。两组都无响应时，先核对主板版本和供电。示例不会改写传感器或充电寄存器。

按键每 30 ms 采样一次，状态变化才输出，1 表示按下。POWER 为高有效，BOOT 为低有效。不要把采样日志视为消抖计数。例程不向电子纸发送命令，屏幕可能保留先前的画面。

## English

Use a spare V1.0 E6 board only. Flashing replaces the bootloader, partition table and application and may destroy album data. Run the build command above in an ESP-IDF 5.5.4 shell. For a blank board, replace PORT with the USB serial port. An ACK confirms only that something responds at that address. The probe checks MSA321 on GPIO4/5 and AW32001E on GPIO25/22, then logs button changes (1 = pressed). The screen is intentionally left unchanged. Build verified for ESP32-H2. On-board behavior has not been tested.

