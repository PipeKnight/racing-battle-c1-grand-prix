"""List the entry points the static scan misses: start-up constructors, function pointers and reported misses.

The program is one segment without symbols: code, data, then the C++ start-up
constructors, whose code follows the data. Only addresses in those two code
ranges are accepted. Pointer-like values in data are otherwise read as code.
"""
import argparse
import hashlib
from pathlib import Path
import struct
import sys

PROGRAM = "b1ad3268c685d3c1a020506a1bf0009d886d7bc061c12a92b049e15d52befb87"  # SLPM-65897 v1.03
CONSTRUCTORS = 0x566FF0, 0x5670F4  # table walked by the start-up code at 0x101000
STARTUP = 0x564A00, 0x566FF0
RETURN = b"\x08\0\xe0\3"  # jr ra


def segment(data):
    offset, base, _, size = struct.unpack_from("<4I", data, struct.unpack_from("<I", data, 28)[0] + 4)
    return offset, base, size


def main_code_end(data):
    """End of the last function before 32 KB without any return instruction.

    A kernel patch that the program copies elsewhere sits further on in the data.
    """
    offset, base, size = segment(data)
    last = 0
    for at in range(0, size, 4):
        if data[offset + at:offset + at + 4] == RETURN:
            if last and at - last > 0x8000:
                break
            last = at
    return base + last + 8


def constructors(data):
    offset, base, _ = segment(data)
    first, end = CONSTRUCTORS
    found = struct.unpack_from(f"<{(end - first) // 4}I", data, offset + first - base)
    if not all(STARTUP[0] <= pc < STARTUP[1] and pc % 4 == 0 for pc in found):
        raise ValueError("The constructor table does not point at the start-up code")
    return set(found)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", type=Path, help="scripts/ of AlexWooz/gt4-staticrecomp at fa4ce44e")
    parser.add_argument("program", type=Path)
    parser.add_argument("generated", type=Path, help="output of a translation without extra entries")
    parser.add_argument("entries", type=Path, help="list to write")
    parser.add_argument("--misses", type=Path, nargs="*", default=[])
    args = parser.parse_args()
    data = args.program.read_bytes()
    if hashlib.sha256(data).hexdigest() != PROGRAM:
        parser.exit(2, "Unknown program: check the code ranges first\n")
    sys.path.insert(0, str(args.scripts.resolve()))
    import spec2_entry_seeds as seeds
    end = main_code_end(data)
    candidates = set(seeds.collect(args.program, args.generated)["candidates"])
    scan = {pc for pc in candidates if pc < end or STARTUP[0] <= pc < STARTUP[1]}
    table = constructors(data)
    missed = {int(t, 16) for path in args.misses if path.exists() for t in path.read_text().split()}
    result = sorted(scan | table | missed)
    args.entries.write_text("".join(f"{pc:x}\n" for pc in result))
    print(f"code ends at {end:#x}; {len(table)} constructors, {len(scan)} from the scan "
          f"({len(candidates) - len(scan)} outside code left out), {len(missed - scan - table)} only from misses, "
          f"{len(result)} in all")


if __name__ == "__main__":
    main()
