# HueLeaf Lite

[简体中文](README.md) · [V0.1 pre-release](RELEASE.md) · [Quick guide](docs/quickstart.pdf) · [Illustrated manual](docs/03-User-Manual.pdf)

![A whale, a latte and a planet on three bags](docs/images/carry.png)

HueLeaf Lite is a 1.54-inch six-color e-paper charm. Save up to ten photos from WeChat, then tap **POWER** to switch between them without your phone. The screen can keep showing your photo after shutdown.

## Send your first photo

| Connect | Menu | Album | Ink |
| :---: | :---: | :---: | :---: |
| ![Device name](docs/images/connect.png) | ![Menu](docs/images/menu-0.png) | ![Album](docs/images/album-2.png) | ![Ink](docs/images/fluid.png) |

1. If TEST appears, follow the [device checks](docs/factory.md). From a photo, hold **BOOT** for one second to see the device name.
2. Search WeChat Mini Programs for **鱼鹰开源**. Open **彩叶 HueLeaf Lite → 选择设备**. Match the last four characters on the display, accept the pairing request and wait for the battery level and photo count.
3. Open **刷新墨水屏图片**, crop your photo and tap **生成预览**.

**刷新屏幕** changes the display without adding a photo. **存到设备** saves a photo without changing the display. To see the photo you just saved, open **设备存储**, tap the thumbnail and choose **显示到墨水屏**.

## Two buttons

Tap **BOOT** to open the menu. Tap it again to move the selection, then press **POWER** to confirm. Each album page has five slots. Select a plus sign to open the transfer screen. In the ink demo, tilt the device to move the ink. Press POWER to reset or BOOT to leave.

Hold BOOT for one second to return to your photo. Hold POWER for two seconds to choose whether to keep the picture or clear the screen. The first shutdown after installing a new build shows the HueLeaf Lite wordmark and a six-color strip. Your album stays intact.

## Tools

We’re planning an injection-molded case for HueLeaf Lite. As a little extra, we made a [case color picker](https://github.com/osptek/devkit-HueLeaf_Lite/raw/refs/heads/main/docs/HueLeaf-Lite%E8%AF%95%E8%89%B2%E5%99%A8.html). Download the file and open it in a browser to rotate the model, adjust the color and finish, and compare two options. Colors on screen may differ from the molded samples.

Use the [image converter](https://github.com/WardHard/HueLeaf-Lite-Monitor) to preview photos on e-paper, adjust the crop and colors, and export a PNG preview or BIN pixel data.

## Hardware and examples

This preview covers firmware **1.0.2** on V1.0 hardware with the 240 × 240 E6 panel. The guides and demo are in Chinese. To try the controls, download the [offline demo](docs/try.html) and open it in a browser. The package does not include product firmware.

[Specifications](docs/02-Specification.pdf) · [Schematic](hardware/HueLeaf_Lite_Schematic_V1.0.pdf) · [Placement](hardware/HueLeaf_Lite_Placement_V1.0.pdf) · [Board probe](examples/lite_probe/README.md#english) · [BLE](docs/ble.md) · [Python examples](examples/README.md) · [Validation](docs/validation.md)

![HueLeaf Lite front view](docs/images/desk.png)
