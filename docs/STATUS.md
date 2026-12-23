# Status

## 2026-12-23 · Boots, menus work, first drive on the C1

Headless Linux runner, software renderer, interpreted vector code. Every
statement below is from captures in `local/runs/`.

**Disc.** `SLPM-65897` v1.03, NTSC. The image has 3,966,763,008 bytes, SHA-256
`f3aa1986290047c969f616a408121f7053dc6513d57f7ef2a46362d87abb17c1`. The boot
program is `SLPM_658.97`, SHA-256 `b1ad3268…2befb87`, with 16 IOP modules. It
is the only EE program and there is no language selector. The last 21 MB after
the last file are padding (14 non-zero bytes). Not compared with a published
dump database.

**Translation.** 1,135 extra entry points, 926,491 instructions, 8,025
functions, 79,588 entries. The program is one segment without symbols. Main
code ends at `0x48DBEC`. The C++ start-up constructors sit behind the data at
`0x564A00`–`0x566FF0` and are reached only through a table of 65 pointers at
`0x566FF0`. Without them the first boot stopped at `0x00564A00` before frame 1.
`tools/entries.py` adds them.

The translator reports 10,747 rejected seeds. These are pointers into the data
between the two code ranges, which it tests and turns down. Two unsupported
instructions remain (`tlbwi` at `0x499FD0` and `0x49A034`). They are in a
kernel patch stored in the data section, and no run has reached them there.

**Seen, with no missing code in any run:** Genki logos, legal screens, opening
movie, title, main menu, Challenge Mode, brand, car and colour selection,
Challenge home, course and weather selection, paddock, loading, rolling start,
countdown and HUD on the outer C1 course in a Lancer Evolution VIII.

**Not seen yet:** a finished lap, opponents, Quest Mode, a drift event, saving,
replays, the graphics card renderer, sound.

## Reproduce

```sh
python3 tools/backend.py local/backend
GT4_SCRIPTS=.../gt4/scripts tools/build.sh DISC.iso
python3 tools/probe.py local/backend/build/native-rbc1/ps2run DISC.iso \
  local/backend/games/rbc1 local/runs/NAME --frames 6200 --every 40 --inputs tests/c1-start.inputs
```
