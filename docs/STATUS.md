# Status

## 2026-12-23 · Repository prepared, no disc

- The patch stack is identical to Tourist Trophy at `0c5cc23`, all 70 patches.
  It applies cleanly to the pinned backend source. It has not been compiled
  in this repository.
- `tools/inspect_disc.py` passes its tests on synthetic images only.
- Not done: disc identification, translation, boot, any capture.

## When the disc arrives

1. Unpack into `~/recomp/discs/racing-battle-c1-grand-prix/image/`. Run the
   inspector with `--hash-image` and record its result here, including any
   difference from `SLPM-65897`.
2. Prepare the backend in `local/backend`, then run
   `scripts/port.sh racing-battle IMAGE --native-only` there as a `build` job.
   It translates, runs headless to find missed entry points and rebuilds. For
   a disc that boots a selector, put the real program in
   `games/racing-battle/core.elf` first.
3. Record coverage, rejected seeds, unsupported instructions and the first
   picture. Then find input routes to a C1 loop race and a drift event.
