# 彩叶 Lite 1.0.2 固件与安装

[首页](../README.md) · [第一次使用](getting-started.md) · [分区与相册](storage.md) · [设备测试](factory.md) · [排障](troubleshooting.md)

**设备已安装固件时，可在「设置 → 软件版本」查看版本号。** 换照片时，在微信搜索小程序「鱼鹰开源」，进入[彩叶 HueLeaf Lite](getting-started.md#2-用微信连接)。重测设备时，打开「设置 → 设备测试」。这两项操作都不需要刷机。

本指南适用于 **V1.0 硬件、ESP32-H2、4 MiB Flash、1.54 英寸 E6 240 × 240 彩屏**。仓库提供文档和离线示例。以下步骤仅供已取得完整、可信的同版固件包的维护人员使用。包中的 `<version>` 代表实际版本号。请先对照[验证记录](validation.md)核实构建和目标板。相邻版本的测试结果不能替代本版验收。

## 选对镜像

| 现状 | 固件包内文件 | 写入地址 |
| --- | --- | --- |
| 已有照片，当前引导程序支持 DIO，分区表与数据格式均兼容 | `firmware/upgrade/HueLeaf-Lite-E6-<version>-app-0x10000.bin` | `0x10000`，只写应用 |
| 已确认全空的同型号新板 | `firmware/blank-board/HueLeaf-Lite-E6-<version>-blank-0x0.bin` | `0x0`，写引导程序、分区表与应用 |
| 不清楚旧版本、Flash 模式、分区或加密状态 | 先核实设备，保留原机备份 | 暂停写入 |

**已有数据的设备不要使用空板包。** 合并镜像会覆盖引导区、分区表和中间的 NVS、射频参数区。软件启动时会用 NVS 记录启动次数与校准值。原照片的字节即使仍在，旧目录和配对也可能无法继续使用。

本版本使用 ESP-IDF 5.5.4、Flash DIO。升级前请记录机身版本、已用相册位置和已有的播放顺序，另行保留原始照片。Flash 模式不匹配时，即使旧应用能启动，新应用也可能读错原有数据。检查原机串口的 `spi_flash: flash io: dio` 或已知的引导程序构建记录。若原机使用其他模式、旧的小容量媒体分区或需要迁移目录，先保留现状，参见[媒体保护规则](storage.md)。

## 已有设备升级

下面的命令使用 Windows PowerShell 和 esptool 4.12 的下划线命令名。请在已激活对应 ESP-IDF 环境的终端进入固件包根目录。关闭串口监视器，停止传图并保持 USB 供电。一次只操作一块板。**任一步报错都要停下，不能跳过检查。**

### 1. 确认版本、端口和目标板

```powershell
$ErrorActionPreference = 'Stop'
$Version = Read-Host '输入固件包的实际版本号'
$Port = Read-Host '输入目标串口'
$App = "firmware/upgrade/HueLeaf-Lite-E6-$Version-app-0x10000.bin"
$Blank = "firmware/blank-board/HueLeaf-Lite-E6-$Version-blank-0x0.bin"
$Table = 'firmware/partition-table.bin'
Get-FileHash -Algorithm SHA256 -LiteralPath $App,$Blank,$Table
python -B -m esptool --chip esp32h2 image_info --version 2 $App
if ($LASTEXITCODE -ne 0) { throw '应用镜像无法解析' }

function Invoke-HueLeafFlashTool {
    python -B -m esptool --chip esp32h2 --port $Port --baud 460800 @args
    if ($LASTEXITCODE -ne 0) { throw '串口操作失败，请停止写入' }
}
Invoke-HueLeafFlashTool --after no_reset flash_id
```

将文件摘要逐项对照同版校验清单。应用镜像应报告 ESP32-H2、4 MB、DIO，校验有效。串口输出应与手中这台设备和容量相符，核对时使用完整设备标识。若启用了 Flash 加密或安全启动，按该产品的配套流程处理，不要强制写入。

### 2. 整片备份并核对分区表

为每块板选一个**全新、本地私有**的备份路径。备份可能包含照片、蓝牙配对与设备标识，请勿上传仓库或工单。这里让设备暂留下载模式，防止两次校验之间应用启动并更新计数。

```powershell
$Backup = Read-Host '输入尚不存在的备份文件路径（含 .bin）'
if (Test-Path -LiteralPath $Backup) { throw '请换一个备份文件名' }
Invoke-HueLeafFlashTool --after no_reset read_flash 0x0 0x400000 $Backup
if ((Get-Item -LiteralPath $Backup).Length -ne 0x400000) { throw '备份大小不符' }
Invoke-HueLeafFlashTool --after no_reset verify_flash 0x0 $Backup
Get-FileHash -Algorithm SHA256 -LiteralPath $Backup
```

记录备份摘要和对应设备。下段从整片备份和同版空板包的 `0x8000` 处各取 `0xC00` 字节，连同单独的分区表逐字节比较。它也会核对应用是否与合并包内的应用一致。**此处只读取文件，不向硬件写入。**

```powershell
@'
from pathlib import Path
import struct, sys
old, blank, table, app = (Path(x).read_bytes() for x in sys.argv[1:])
if len(old) != 0x400000 or len(table) != 0xC00:
    raise SystemExit('Unexpected backup or table length')
if old[0x8000:0x8C00] != table or blank[0x8000:0x8C00] != table:
    raise SystemExit('Partition tables differ')
if not 0 < len(app) <= 0x1B9000 or blank[0x10000:0x10000+len(app)] != app:
    raise SystemExit('Application does not match the package')
layout = [(b'nvs',0x9000,0x6000), (b'phy_init',0xF000,0x1000),
          (b'factory',0x10000,0x1B9000), (b'image_cache',0x1C9000,0x20000),
          (b'movie',0x1E9000,0x217000)]
for i, expected in enumerate(layout):
    magic, start, size, name = struct.unpack_from('<HxxII16s', table, i*32)
    if magic != 0x50AA or (name.rstrip(bytes(1)), start, size) != expected:
        raise SystemExit('Unexpected layout')
print('PASS: partition tables and application match')
'@ | python -B - $Backup $Blank $Table $App
if ($LASTEXITCODE -ne 0) { throw '请保留备份并停止升级' }
```

`PASS` 只确认文件和分区布局匹配。还要确认原机相册目录为受支持的 HAL2 格式，或整个媒体分区均为空白，且没有中断的迁移或搬移。分区表中的 `movie` 是沿用的存储区名称，里面可能有相册目录和用户照片，**请勿擦除**。若不清楚媒体格式或备份未通过验证，请保留原机状态并停止写入。

### 3. 只写应用并验证

让新应用在所有校验通过后再启动。下面将第二次读取的整片数据保存在同一私有位置，文件名增加 `.after.bin`。它会验证应用内容、引导程序、分区表、NVS、射频参数、最近图片缓存和整个媒体分区。

```powershell
$After = "$Backup.after.bin"
if (Test-Path -LiteralPath $After) { throw '读回文件已存在，请先保留旧文件' }
Invoke-HueLeafFlashTool --after no_reset write_flash 0x10000 $App
Invoke-HueLeafFlashTool --after no_reset read_flash 0x0 0x400000 $After
@'
from pathlib import Path
import sys
old, new, app = (Path(x).read_bytes() for x in sys.argv[1:])
if len(old) != 0x400000 or len(new) != len(old):
    raise SystemExit('Readback size mismatch')
if new[:0x10000] != old[:0x10000] or new[0x1C9000:] != old[0x1C9000:]:
    raise SystemExit('An area outside the application partition changed')
if new[0x10000:0x10000+len(app)] != app:
    raise SystemExit('Application readback mismatch')
print('PASS: application verified, all other partitions preserved')
'@ | python -B - $Backup $After $App
if ($LASTEXITCODE -ne 0) { throw '设备保留在下载模式，请核实差异' }
Invoke-HueLeafFlashTool --after hard_reset verify_flash 0x10000 $App
```

最后一条命令复核应用后重启。开机后设备会更新启动次数，因此应在此之前完成上述字节比较。不要用整片擦除或全量烧录代替应用升级。

## 首启、复测与验收

新机或首次运行另一构建时，左上角显示 `TEST`，按[设备测试](factory.md)完成六项。启动记录刻意先于测试写入，测试中断后可从「设置」手动重测。**保留 NVS 重刷同一个 BIN，通常不会再次自动进入测试。** 设备按应用构建指纹识别首启。即使界面版本号相同，重新编译的镜像也可能触发测试。

1. 自检中，先看局刷黑块、高刷彩条和三张 Fast64 整图。观察双键页有没有残留的条纹，完成[滚球校准](factory.md#让小球沿圆环滚一圈)和电池测试。
2. 退出统计页，检查照片或「微信传图」页的浅色背景上是否还有旧字。查看「设置 → 软件版本」里的版本和启动次数。重启一次，应正常进入照片页或「微信传图」页。
3. 对照升级前的相册，检查每个已用槽位的图片、显示和 POWER 翻页。若旧存图缺少 JPEG 缩略图，请在机身相册打开核对，避免把没有预览的图片误当成空位。
4. 退出测试和设置页，在照片页长按 BOOT 约 1 秒，核对设备名称末四位。在微信小程序「鱼鹰开源」打开「彩叶 HueLeaf Lite → 选择设备」，连接对应的 `HueLeaf Lite-XXXX`，先读「设备存储」并检查播放框。满册时可只检查现有照片，保留全部数据。
5. 若启动提示存储受保护、相册异常变空或容量不符，停止上传和删除。保留备份与脱敏错误记录，见[排障指南](troubleshooting.md)。

### 断电和发货前确认

同一构建的各种关机方式共用一份完成记录。第一次正常关机时，屏幕刷成白底，中央显示黑色 HueLeaf Lite，底部色条从左到右依次为黑、白、红、黄、蓝、绿。手动选保留或清屏都会显示这张图。选取消可继续操作，不计入关机次数。测试默认空闲关机时需拔掉 USB。手动确认关机时若接着 USB，等图案稳定后再拔线。

第二次起手动按所选模式执行，自动保留照片。低电保护优先，此时不强行全刷。更换构建后会重新计次，保留 NVS 原样重写同一 BIN 不会重置已完成的记录。

## 同布局回退

**回退前先核对相册的两页内容。** 1.0.2 最多存 10 张，每页 5 格。第 7 至 10 格只要有一张照片，就不要用旧固件写入该相册，包括保存、删除或重排。即使只剩少量照片，也不能根据总张数判断这些格是否为空。旧版兼容性不明确时，保留当前固件和备份，停止回退。

优先使用升级前保留的原应用 BIN，核对原始摘要、目标芯片、分区表和媒体兼容性。先另存当前整片备份。保持同一块板和同一布局，将 `$App` 改为已核对的旧应用，使用新备份路径，按第 3 步只更新应用并核对保留区。回退构建也可能触发首启自检。

只恢复应用不能撤销已提交的媒体或 NVS 变化。若手里只有整片备份，或引导程序、分区与数据格式已经变化，先离线确认恢复范围。不要把整片备份当成应用写到 `0x10000`，也不要跨设备恢复配对和校准数据。

## 全新空板

限已确认没有用户数据的同型号空板。先执行第 1 步完成身份与镜像校验，随后**只执行下列空板命令**，不再重复写应用。

```powershell
Invoke-HueLeafFlashTool --after no_reset write_flash 0x0 $Blank
Invoke-HueLeafFlashTool --after hard_reset verify_flash 0x0 $Blank
```

同一固件负责设备测试和日常使用。第一轮自检后，按[第一次使用](getting-started.md)验证实际传图。具体测试范围见[验证记录](validation.md)。
