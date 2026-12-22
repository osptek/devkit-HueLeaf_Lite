"""Offline HueLeaf Lite 1.0.0 Mini Program packet inspector. Python 3.9+."""

import argparse
import json
from pathlib import Path
import struct
import zlib

FORMATS = {"e6n4": (2, 4), "e6f6": (3, 6), "e6q9": (5, 9)}
NAMES = {code: name for name, (code, _) in FORMATS.items()}
STATES = ("IDLE", "RECEIVING", "READY", "REFRESHING", "DONE", "ERROR")
SLOTS = 10
THUMB_MAX = 3800
HEADER = struct.Struct("<4BII2BH4B")
ORDER_AT = HEADER.size + SLOTS * 5


def inspect_frame(name, data, tx=1, expected_crc=None, save=False):
    """Build the same BEGIN bytes as Refresh screen or Save to device."""
    if name not in FORMATS:
        raise ValueError("unsupported E6 format")
    if not 1 <= tx <= 0xFFFFFFFF:
        raise ValueError("tx must be a nonzero uint32")
    code, bits = FORMATS[name]
    expected = 240 * 240 * bits // 8
    if len(data) != expected:
        raise ValueError(f"{name} expects {expected} bytes, got {len(data)}")
    if bits == 4:
        for i, value in enumerate(data):
            for half, color in enumerate((value >> 4, value & 15)):
                if color not in (0, 1, 2, 3, 5, 6):
                    pixel = 2 * i + half
                    raise ValueError(f"invalid color {color} at ({pixel % 240}, {pixel // 240})")
    crc = zlib.crc32(data)
    if expected_crc is not None and crc != expected_crc:
        raise ValueError(f"CRC mismatch, computed {crc:08x}")
    op = 9 if save else 1 if code == 2 else 4
    begin = struct.pack("<BIII", op, tx, len(data), crc)
    if op != 1:
        begin += bytes([code])
    return {"format": name, "format_id": code, "bytes": len(data),
            "crc32": f"{crc:08x}", "tx": tx, "begin_hex": begin.hex()}


def _slot(index):
    if not 0 <= index < SLOTS:
        raise ValueError("wire slot must be 0..9")
    return index


def playlist(slots):
    if len(slots) > SLOTS or len(set(slots)) != len(slots):
        raise ValueError("playlist requires at most ten unique slots")
    return struct.pack("<BIB", 13, 0, len(slots)) + bytes(_slot(i) for i in slots)


def nav(action, slot=None):
    if action in ("prev", "next") and slot is None:
        arg = int(action == "next")
    elif action in ("show", "delete") and slot is not None:
        arg = (0x10 if action == "show" else 0x20) + _slot(slot)
    else:
        raise ValueError("only show and delete require a wire slot")
    return struct.pack("<BIB", 7, 0, arg)


def thumb_select(slot, offset=0):
    if not 0 <= offset < THUMB_MAX:
        raise ValueError("JPEG byte offset must be 0..3799")
    return struct.pack("<BIBH", 12, 0, _slot(slot), offset)


def thumb_chunk(data, offset=0):
    if not 0 <= offset < THUMB_MAX or not 2 <= len(data) <= 402:
        raise ValueError("invalid JPEG read offset or packet length")
    total = int.from_bytes(data[:2], "little")
    count = len(data) - 2
    if total == 0 and count == 0:
        return {"total": 0, "payload": 0, "next_offset": None}
    if not count or total > THUMB_MAX or offset + count > total:
        raise ValueError("JPEG chunk conflicts with its total length")
    end = offset + count
    return {"total": total, "payload": count, "next_offset": end if end < total else None}


def parse_status(data):
    """Decode one complete STATUS attribute in Mini Program wire slot order."""
    if not ORDER_AT + 1 <= len(data) <= ORDER_AT + 1 + SLOTS:
        raise ValueError("STATUS must be 71..81 bytes")
    (ver, state, err, flags, received, tx, pct, power, mv,
     stored, cur, capacity, reserved) = HEADER.unpack_from(data)
    if ver != 1 or state >= len(STATES) or capacity != SLOTS or reserved:
        raise ValueError("unsupported STATUS header")
    if pct > 100 and pct != 255:
        raise ValueError("invalid battery percentage")
    slots = []
    used = set()
    for i in range(SLOTS):
        fmt, crc = struct.unpack_from("<BI", data, HEADER.size + 5 * i)
        if fmt:
            if fmt not in NAMES:
                raise ValueError("unknown slot format")
            used.add(i)
        elif crc:
            raise ValueError("empty slot has nonzero CRC")
        slots.append({"index": i, "format": NAMES.get(fmt), "crc32": f"{crc:08x}" if fmt else None})
    if stored != len(used) or (cur != 255 and cur not in used):
        raise ValueError("invalid stored count or current slot")
    order = list(data[ORDER_AT + 1:])
    if len(order) != data[ORDER_AT] or len(order) != len(set(order)) or not set(order) <= used:
        raise ValueError("invalid playlist length or slot reference")
    return {"version": ver, "state": STATES[state], "error": err, "lutLoaded": bool(flags & 1),
            "received": received, "tx": tx, "battery": -1 if pct == 255 else pct, "batteryMv": mv,
            "vin": bool(power & 1), "chgStat": (power >> 1) & 3,
            "shutdownPending": bool(power & 16), "stored": stored, "slotCap": capacity,
            "curSlot": -1 if cur == 255 else cur, "slots": slots, "playlist": order}


def sample_status():
    """Synthetic photos occupy the first and last slots."""
    return (HEADER.pack(1, 4, 0, 1, 28800, 1, 85, 5, 4050, 2, 255, 10, 0)
            + struct.pack("<BI", 2, 0x775B27D9) + bytes(40)
            + struct.pack("<BI", 3, 0xDF735581) + bytes([2, 9, 0]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("frame", "sample"):
        sub = commands.add_parser(action)
        if action == "frame":
            sub.add_argument("format", choices=FORMATS)
            sub.add_argument("file", type=Path)
        sub.add_argument("--tx", type=int, default=1)
        sub.add_argument("--crc32", type=lambda s: int(s, 16))
        sub.add_argument("--save", action="store_true", help="model Save to device instead of Refresh")
    commands.add_parser("sample-status", help="decode synthetic two-photo STATUS")
    commands.add_parser("status").add_argument("hex")
    commands.add_parser("playlist").add_argument("slots", nargs="*", type=int)
    sub = commands.add_parser("nav")
    sub.add_argument("operation", choices=("prev", "next", "show", "delete"))
    sub.add_argument("slot", type=int, nargs="?")
    sub = commands.add_parser("thumb")
    sub.add_argument("slot", type=int)
    sub.add_argument("--offset", type=int, default=0)
    sub.add_argument("--reply", help="hexadecimal DATA read response")
    args = parser.parse_args()
    try:
        if args.action in ("sample", "frame"):
            if args.action == "sample":
                name, data = "e6n4", b"\x11" * 28800
            else:
                name = args.format
                with args.file.open("rb") as stream:
                    data = stream.read(64801)
            result = inspect_frame(name, data, args.tx, args.crc32, args.save)
        elif args.action == "sample-status":
            raw = sample_status()
            result = {"status_hex": raw.hex(), **parse_status(raw)}
        elif args.action == "status":
            result = parse_status(bytes.fromhex(args.hex))
        elif args.action == "playlist":
            result = {"control_hex": playlist(args.slots).hex()}
        elif args.action == "nav":
            result = {"control_hex": nav(args.operation, args.slot).hex()}
        else:
            result = {"control_hex": thumb_select(args.slot, args.offset).hex()}
            if args.reply is not None:
                result.update(thumb_chunk(bytes.fromhex(args.reply), args.offset))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
