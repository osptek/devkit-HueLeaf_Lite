# HueLeaf Lite

[简体中文](README.md) · [V0.1 pre-release](RELEASE.md) · [User manual](docs/03-User-Manual.pdf) · [Specifications](docs/02-Specification.pdf)

![A whale on a backpack, a latte on a sling bag and a planet on a tote](docs/images/carry.png)
<img width="1122" height="566" alt="image" src="https://github.com/user-attachments/assets/e1c7064f-db0c-4ec1-9541-7cb64e77b5e6" />
<img width="932" height="1040" alt="image" src="https://github.com/user-attachments/assets/9067e862-22fd-4d1c-82b5-d004c775788d" />

HueLeaf Lite is a 1.54-inch e-paper charm. Send photos from WeChat and store up to 10 on the device. Tap **POWER** to switch photos. The display can keep showing a photo after you turn the device off.

**Developer edition:** Our injection-molded cases are still in production. In the meantime, orders ship fully assembled with a 3D-printed case made from 9600 photopolymer resin and a set of metal buttons, both included at no extra charge.

## Hardware

| Component | Specifications |
| --- | --- |
| Microcontroller | ESP32-H2FH4 with 4 MiB of built-in flash |
| Display | 1.54-inch E6 six-color e-paper, 240 × 240 pixels |
| Active area | 27 × 27 mm, 0.1125 mm pixel pitch |
| Display controller | IST7513, four-wire SPI |
| Wireless transfer | Bluetooth Low Energy (BLE) with GATT for image transfer and device status |
| Album | Up to 10 photos, 5 slots per page |
| Accelerometer | MSA321 for tilt calibration and the ink simulation |
| Power management | AW32001ECSR with a 210 mAh battery |
| USB | USB Type-C for power and data |
| Shutdown current | Approximately 2.3 µA, measured with a power analyzer. At that current, a 210 mAh battery would theoretically last about 10 years in shutdown. Battery self-discharge shortens that time. With one photo change per day followed by shutdown, battery life exceeds 60 days. |

## Send a photo

| WeChat transfer | Menu | Album | Ink |
| :---: | :---: | :---: | :---: |
| ![Example device suffix A123](docs/images/connect.png) | ![Menu](docs/images/menu-0.png) | ![First album page](docs/images/album-2.png) | ![Ink simulation](docs/images/fluid.png) |

1. On the photo screen, hold **BOOT** for about 1 second and note the last four characters of the device name. If TEST appears at startup, [complete the self-test](docs/factory.md) first. We normally run this test at the factory, so you should see the one-time OPEN-OSPTEK animation when you first turn on your device.
2. In WeChat, search Mini Programs for **鱼鹰开源**. Open **彩叶 HueLeaf Lite → 选择设备** (Select device). Match the last four characters, accept the Bluetooth pairing request and wait for the battery level and saved photo count to appear.
3. Tap **刷新墨水屏图片** (Update display), select a photo, crop it and tap **生成预览** (Generate preview).

Tap **刷新屏幕** (Refresh screen) to change the displayed image without using an album slot. Tap **存到设备** (Save to device) to add the photo to the album without changing the display.

**To display a saved photo**, open **设备存储** (Device storage), tap its thumbnail and select **显示到墨水屏** (Show on e-paper).

## Button controls

| Screen | Tap BOOT | Tap POWER |
| --- | --- | --- |
| Photo | Open the menu | Show the next photo |
| Menu | Move to the next item | Open the selected item |
| Album | Move to the next slot. The page turns after slot 5. | Display the selected photo or open WeChat transfer if you selected “+” |
| Ink | Return to the menu | Reset the ink |

From the menu, hold **BOOT** for about 1 second to return to your photo. Hold **POWER** for about 2 seconds to keep the image at shutdown, clear the screen or cancel. The first shutdown after installing new firmware displays the HueLeaf Lite wordmark on a white background with a six-color strip. Your saved photos stay in the album.

[Getting started](docs/getting-started.md) · [Album navigation and photo order](docs/album.md) · [Download the button demo](docs/try.html) · [Troubleshooting](docs/troubleshooting.md)

## Tools

We made a [case color picker](https://github.com/osptek/devkit-HueLeaf_Lite/raw/refs/heads/main/docs/HueLeaf-Lite%E8%AF%95%E8%89%B2%E5%99%A8.html) so you can try out colors for the upcoming injection-molded case. Download the file and open it in a browser. Rotate the model and adjust the color and finish. Click **存为对照** (Save reference), choose another color, then hold **按住对比** (Hold to compare). Colors on screen may differ from the molded samples.

Use the [image converter](https://github.com/WardHard/HueLeaf-Lite-Monitor) to preview photos on e-paper, adjust the crop and colors, and export a PNG preview or BIN pixel data.

## Drawings and code

This guide covers firmware **1.0.2**, the V1.0 board and the 240 × 240 E6 display. The guides and button demo are in Chinese. Open the downloaded demo in a browser to try the controls without a device. The repository does not include product firmware.

| Topic | Files |
| --- | --- |
| Product | [Overview](docs/01-HueLeaf-Lite.pdf) · [Specifications](docs/02-Specification.pdf) |
| Hardware | [Schematic](hardware/HueLeaf_Lite_Schematic_V1.0.pdf) · [Component placement](hardware/HueLeaf_Lite_Placement_V1.0.pdf) · [Pinout](docs/hardware.md) |
| Development | [BLE protocol](docs/ble.md) · [Album and storage](docs/storage.md) · [Python examples](examples/README.md) · [ESP-IDF board probe](examples/lite_probe/README.md) |
| Maintenance | [Firmware guide](docs/firmware.md) · [Validation records](docs/validation.md) · [Changelog](CHANGELOG.md) · [Report an issue](https://github.com/osptek/devkit-HueLeaf_Lite/issues) |
