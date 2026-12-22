# 离线检查 E6 图片与微信小程序协议

[项目首页](../README.md) · [蓝牙传图](../docs/ble.md) · [设备存储](../docs/storage.md)

[inspect_e6.py](inspect_e6.py) 使用 Python 3.9 及以上版本的标准库，按 1.0.0 固件格式生成和检查模拟报文。请在仓库根目录执行以下命令。工具只读取本地图片或命令行数据，输出 JSON，不连接蓝牙，也不修改设备。

## 对照「刷新屏幕」和「存到设备」

```sh
python -B examples/inspect_e6.py sample
python -B examples/inspect_e6.py sample --save
```

两条命令都生成同一张 240 × 240 的原生六色白图。每字节为 `11`，共 28,800 字节，CRC32 为 `775b27d9`。小程序会根据按下的按钮选择不同的起始报文。

| 操作 | 事务号为 1 的起始报文 | 实机提交成功后的行为 |
| --- | --- | --- |
| 刷新屏幕 | `01 01000000 80700000 d9275b77` | 刷新当前画面，不增加相册项目 |
| 存到设备 | `09 01000000 80700000 d9275b77 02` | 写入空槽，屏幕保持原画面 |

用 `frame` 检查量化后裸图的长度、颜色编码和 CRC。请将示例文件名换成实际路径。输入文件不能含 BLE 分包头。用 `--tx` 指定非零事务号，用 `--crc32` 提供独立的预期值。

```sh
python -B examples/inspect_e6.py frame e6f6 picture.bin --tx 42 --save
```

| 画质 | 格式 | ID | 字节数 | 刷新操作码 |
| --- | --- | --- | --- | --- |
| 6色 | `e6n4` | 2 | 28,800 | 1 |
| 真彩 | `e6f6` | 3 | 43,200 | 4 |
| 全彩 | `e6q9` | 5 | 64,800 | 4 |

三档存图都使用操作码 9。原生六色只允许色号 0、1、2、3、5、6。遇到无效色号时，工具会报告从零开始计数的像素坐标。色表、实物色差和残影仍需单独核对。

## 读十个槽位与播放框

```sh
python -B examples/inspect_e6.py sample-status
python -B examples/inspect_e6.py playlist 9 0
python -B examples/inspect_e6.py playlist
python -B examples/inspect_e6.py nav show 9
python -B examples/inspect_e6.py nav prev
python -B examples/inspect_e6.py nav next
```

**设备第 1 到 10 格对应协议序号 0 到 9。** 这些命令采用协议序号。`sample-status` 生成一条 73 字节的模拟回包，第 1、10 格有图，`playlist` 为 `[9, 0]`，表示先播第 10 格再播第 1 格。`curSlot=-1` 表示当前画面未关联存图。空播放框恢复按存图顺序切换。设备只接受已占用、无重复的槽位。

把示例输出的 `status_hex` 或实际读取的完整 STATUS 十六进制值交给 `status` 即可检查。属性值长度为 71 加上播放框中的图片数，最长 81 字节，不包括 ATT 头。以下命令与前面的模拟回包对应。

```sh
python -B examples/inspect_e6.py status "0104000180700000010000005505d20f02ff0a0002d9275b770000000000000000000000000000000000000000000000000000000000000000000000000000000003815573df020900"
```

## 检查缩略图读取

```sh
python -B examples/inspect_e6.py thumb 9
python -B examples/inspect_e6.py thumb 9 --offset 400
python -B examples/inspect_e6.py thumb 9 --reply "06 00 ff d8"
```

读取第 10 格时，先生成选择槽号和偏移的控制报文，再检查 DATA 读取回包。返回值前两字节为小端 JPEG 总长，后面最多 400 字节。最后一行只演示分片长度，总长 6，已取 2，下一偏移为 2。`00 00` 表示当前没有可读缩略图。脚本只做长度与偏移检查，不解码 JPEG。

## 自测

```sh
python -B -m unittest discover -s examples -v
```

[单元测试](test_inspect_e6.py)覆盖三档图片、非法颜色、CRC、十槽回包、全部播放框长度、空槽与重复序号、缩略图边界及命令行错误。工具校验成功退出码为 0，输入无效为 2。
