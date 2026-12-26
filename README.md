# Racing Battle: C1 Grand Prix Recomp

An independent port of *Racing Battle: C1 Grand Prix* (レーシングバトル, Genki, 2005) for PlayStation 2. It
compiles the game on your computer from your own disc and runs it in a window. It works with the Japanese disc
`SLPM-65897`, version 1.03, only. The game's menus are in Japanese.

**Early version.** A test program has driven it on Linux: a time attack on the C1, a licence test, two races against five
cars and a drift battle, with money, car setup and lap record kept after a restart. **Nobody has played it by hand yet.**
Picture on a screen, sound from speakers, a real controller, and the game on a real Windows PC or Mac are untested. See
[status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included. You need an `.iso` image of your own disc.

## Download

Finished versions are on the [releases page](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases).
A new version runs the setup once more; memory card, keys and quick saves stay.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `RacingBattle-Windows-x64.exe`; the Easy Setup ZIP is the same program for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `RacingBattle-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+, Clang, CMake, Ninja, curl, SDL2 development files |
| macOS 15, Apple Silicon | `RacingBattle-macOS-arm64.dmg`; the ZIP is the same app for RecompLauncher | the same, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.
`SHA256SUMS` lists the checksums. Where the files come from can be checked with GitHub's tool:

```sh
gh attestation verify RacingBattle-Windows-x64.exe --repo PipeKnight/racing-battle-c1-grand-prix
```

## Playing

Start it and choose your disc image. The first start builds the game, which can take tens of minutes and about 390 MB, on
Windows about 1 GB more for the build tools. At its end it prepares the graphics card, so that the window is not black for
long at the first start. Later starts go straight to the game. Keep the image where it is. Memory
card, keys, quick saves and logs are kept in the data folder: `%LOCALAPPDATA%\RacingBattleRecomp`,
`~/.local/share/RacingBattleRecomp` or `~/Library/Application Support/RacingBattleRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--help` lists every option.

## Developing

```sh
python3 tools/disc.py IMAGE local/game          # identify the disc
CXX=clang++ python3 tools/build.py --entries tools/entries.txt --cpu auto  # translate and build the runner
python3 tools/probe.py local/build/ps2run IMAGE local/game local/runs/first --frames 6200 --every 40 --inputs tests/c1-start.inputs
python3 -m unittest discover -s tests
python3 tools/package.py                        # packages for this system, in local/packages
```

`tools/entries.txt` lists code addresses the translator cannot find by itself; `tools/entries.py` says where they come
from. For the Windows package see [docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md).
[Findings from the other Genki ports](docs/genki-findings.md) lists what to try first when something looks wrong.

Images, the boot program, generated code, saves and captures stay under `local/`, outside Git.

## Credits

The runtime is [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) at a pinned revision plus the
[patch stack](patches/order.txt) shared with my other PS2 ports. The entry point scan uses
[gt4-staticrecomp](https://github.com/AlexWooz/gt4-staticrecomp). Achievements use
[rcheevos](https://github.com/RetroAchievements/rcheevos). MIT licence.

The icon is the game's official cover art. It belongs to its owner, Genki, and is [not covered by the MIT licence](packaging/ICON.md).

I use AI coding tools to help implement and test the port.
