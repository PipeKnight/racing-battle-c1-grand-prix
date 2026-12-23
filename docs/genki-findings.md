# Findings from the other Genki ports

Candidates only: none has been checked against this game. Paths are relative to
the sibling projects `tokyo-xtreme-racer-3` (3), `-zero` (Z), `-drift` (D) and
`-drift-2` (D2). `P` stands for `patches/ps2-native-recomp`.
"Applies" means `git apply` succeeds on this repository's stack, nothing more.

## Already in the stack

The backend revision is the same, and so are most patches the four ports share:
display, VU1 setup drain, pad pressure and triggers, wheel, audio, card
writes, exact GS reads, FIFO copy and VU0 returns.

## Likely to be useful

| Finding | Where | Applies | When to try it |
| --- | --- | --- | --- |
| 16:9 race camera, found by the layout of Genki's camera array and not by address | 3 `P-z-wide-camera.patch`, `scripts/test_wide_camera.py` | No: `window.cpp`, `gpu.cpp`, `gs.cpp` need a rebase | After the first race at 4:3 |
| Small HUD digits lose strokes at higher scales | 3 `P-z-zzzzzzzzzzzzzzzzzzzzzzz-hud-samples.patch` | Yes | With scaling |
| Moiré when a high internal scale is shown in a small window | 3 `P-z-zzzzzzzzzzzzzzzzzzzzzzzzzzz-reduce-aa.patch` | Yes | With scaling |
| Coloured flashes on clipped strips in a wide view | 3 `P-*-strip-lighting`, `-strip-endpoints`, `-strip-fallback`; `docs/strip-and-presentation.md`; `tests/strip_lighting.py` | Yes, in that order | Only with the wide camera |
| First window presentation stalls the game clock | D2 `P-z-zzzzzzzz-warm-surface.patch` | Yes | Desktop window |

## Same symptom possible, but the rule must be measured again

| Symptom | Where | Applies |
| --- | --- | --- |
| Nearby rival covers the chase camera on C1 | 3 `P-txr3-camera.patch` (`PS2_TXR3_CAMERA_GUARD`) | Yes |
| Trees, fences and rails cross the view | D2 `P-txrd2-foliage.patch`, then `P-txrd2-rails.patch`; `docs/hakone-rails.md` | Yes, in that order |
| Shimmering tree cutouts | D2 `P-*-canopy.patch`, `P-*-leaf-grid.patch` | First canopy patch: no. Others not tried |
| Counter digits lose even rows | Z `P-txrz-hud.patch` (`PS2_TXRZ_HUD`) | Yes |

These match exact texture sizes and draw states. Trace the bad draw here first
and write a rule for it. Do not enable another game's switch as a fix.

## Disc and boot

- 3, D and D2 keep their data in `BUILD.TOC` and `BUILD.DAT`; Z uses
  `CDDATA.LOC` and `CDDATA.000`. See `scripts/Inspect-Disc.py` in each. This disc
  uses `BUILD.TOC` and `BUILD.DAT`.
- Repacked discs of 3, Z and D2 boot a language selector that reports PAL,
  while the game in D2 asks for NTSC. Two games even share the selector ID
  `PBPX_955.06`. Identify the program by its contents and trust `SetGsCrt`.
- Z stops at a blank memory card prompt before the title. A headless route
  needs a press there (Z `README.md`).

## Tests worth copying

- `scripts/Test-Route.ps1` (all): scripted drive, then a new process reads the
  copied card. Same shape as "does the setup survive a restart".
- 3 `scripts/Check-Camera.py`, D2 `scripts/Check-Hakone.py`: count visible road
  pixels to detect a covered camera.
