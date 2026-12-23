"""Record what a disc image contains, without assuming which edition it is."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

ELF = b"\x7fELF\x01\x01\x01"
EXPECTED = "SLPM-65897"


def config(text):
    fields = {}
    for line in text.splitlines():
        key, separator, value = line.partition("=")
        if separator:
            fields.setdefault(key.strip().upper(), value.strip())
    match = re.fullmatch(r"cdrom0:[\\/]*(.+?)(?:;1)?", fields.get("BOOT2", ""), re.I)
    if not match:
        raise ValueError("SYSTEM.CNF does not name a PS2 program")
    boot = match[1].replace("\\", "/").upper()
    serial = re.fullmatch(r"([A-Z]{4})_(\d{3})\.(\d{2})", boot)
    return {"boot": boot, "serial": f"{serial[1]}-{serial[2]}{serial[3]}" if serial else None,
            "version": fields.get("VER"), "video": fields.get("VMODE")}


def inspect(image):
    entries, seen = [], set()
    for path, _, sector, size in image.files():
        if path.upper() in seen:
            raise ValueError(f"Ambiguous disc entry: {path}")
        seen.add(path.upper())
        entries.append((path, sector, size))

    def read(path, limit=32 << 20):
        for name, sector, size in entries:
            if name.upper() == path:
                image.file.seek(sector * 2048)
                data = image.file.read(min(size, limit))
                if len(data) != min(size, limit):
                    raise ValueError(f"{name} is truncated")
                return data
        raise ValueError(f"The disc has no {path}")

    result = config(read("SYSTEM.CNF", 4096).decode("ascii", "replace"))
    boot = read(result["boot"])
    if boot[:7] != ELF or struct.unpack_from("<HH", boot, 16) != (2, 8):
        raise ValueError(f"{result['boot']} is not a little-endian MIPS executable")
    result.update(boot_sha256=hashlib.sha256(boot).hexdigest(), boot_size=len(boot),
                  entry=f"0x{struct.unpack_from('<I', boot, 24)[0]:08X}")
    # A language selector or repack boots a small loader. Its serial and
    # video mode can differ from the game it starts (see docs/genki-findings.md).
    result["save_ids"] = sorted({m.decode() for m in re.findall(rb"B[AEI]((?:SL|SC)[A-Z]{2}-\d{5})", boot)})
    result["expected_disc"] = result["serial"] == EXPECTED
    result["programs"], result["modules"], result["truncated"] = [], [], []
    for name, sector, size in entries:
        if sector * 2048 + size > image.size:
            result["truncated"].append(name)
            continue
        image.file.seek(sector * 2048)
        head = image.file.read(min(size, 20))
        if head[:4] != b"\x7fELF" or len(head) < 20:
            continue
        image.file.seek(sector * 2048)
        digest = hashlib.sha256(image.file.read(size)).hexdigest()
        kind = "modules" if name.upper().endswith(".IRX") else "programs"
        result[kind].append({"path": name, "size": size, "sha256": digest})
    result["largest"] = [{"path": n, "size": s} for n, _, s in sorted(entries, key=lambda e: -e[2])[:12]]
    result["files"] = len(entries)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backend", type=Path, help="directory prepared by tools/backend.py")
    parser.add_argument("image", type=Path)
    parser.add_argument("--hash-image", action="store_true", help="also hash the whole image")
    args = parser.parse_args()
    sys.path.insert(0, str(args.backend.resolve() / "scripts"))
    from disc import Image
    try:
        image = Image(args.image)
        with image.file:
            result = inspect(image)
            if args.hash_image:
                image.file.seek(0)
                result["image_sha256"] = hashlib.file_digest(image.file, "sha256").hexdigest()
    except (OSError, ValueError, struct.error) as error:
        parser.exit(2, f"Disc inspection failed. {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
