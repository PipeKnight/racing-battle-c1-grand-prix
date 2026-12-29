# Racing Battle: C1 Grand Prix Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `4814ac0986bfa44f2387a50639f03c59c9d61b11`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


An independent port of *Racing Battle: C1 Grand Prix* (レーシングバトル, Genki, 2005) for PlayStation 2. It
compiles the game on your computer from your own disc and runs it in a window. It works with the Japanese disc
`SLPM-65897`, version 1.03, only. The game's menus are in Japanese.

**Nobody has played it by hand yet.** A test program has driven it on Linux: a time attack on the C1, a licence test, two races against five
cars and a drift battle, with money, car setup and lap record kept after a restart.
Picture on a screen, sound from speakers, a real controller, and the game on a real Windows PC or Mac are untested. See
[status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included. You need an `.iso` image of your own disc.

## Download

Finished versions are on the [releases page](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases).
A new version runs the setup once more; memory card, keys and quick saves stay.

The game needs a graphics card with Direct3D 12 or Vulkan (on a Mac: Metal). On Windows, Intel graphics of the 4th Core
generation (2013, such as HD Graphics 4400) and older have neither. There the game starts from 1.0.0 on, but the processor has
to draw the picture, and that is too slow to play.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `RacingBattle-Windows-x64.exe`; the Easy Setup ZIP is the same program for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `RacingBattle-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15, Apple Silicon | `RacingBattle-macOS-arm64.dmg`; the ZIP is the same app for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher.
`SHA256SUMS` lists the checksums. Where the files come from can be checked with GitHub's tool:

```sh
gh attestation verify RacingBattle-Windows-x64.exe --repo PipeKnight/racing-battle-c1-grand-prix
```

## Playing

Start it and choose your disc image. The first start builds the game, which can take tens of minutes and about 390 MB, on
Windows about 1 GB more for the build tools. A Linux system without Clang, CMake, Ninja and the SDL2 development files, such
as SteamOS, downloads 320 MB of build tools into the data folder; they take 1.5 GB there, need 4 GB free while they are
unpacked and change nothing in the system. If the data folder's path has characters such as `:` `,` `[` in it, the tools go to
`~/.local/share/game-build-tools` instead, because CMake cannot work from such a place. At its end it prepares the graphics card, so that the window is not black for
long at the first start. Later starts go straight to the game. If something fails, the
newest file in the folder `logs` says why. Keep the image where it is. Memory
card, keys, quick saves and logs are kept in the data folder: `%LOCALAPPDATA%\RacingBattleRecomp`,
`~/.local/share/RacingBattleRecomp` or `~/Library/Application Support/RacingBattleRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit. A note at the start says so.
- **Keyboard:** W accelerates, S brakes, A and D or the left and right arrow keys steer, Space is the handbrake, E and Q shift up and
  down when the shift assist is off, C changes the camera, B looks back, Esc pauses. In the menus the arrow keys move, Enter
  chooses and Esc goes back; W chooses, too, because the game has both on one button. An older `keys.ini` gets these keys only if none in
  it was changed.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press
  a button on it. If its buttons are in the wrong places, F1,
  Change keys swaps them. If a pad has an X-input mode, that one is always known.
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

The runtime is [ps2nr](https://github.com/PipeKnight/ps2nr), adapted from ps2-native-recomp by exoteric33 and the
[patch stack](patches/order.txt) shared with my other PS2 ports. The patches whose names begin with `upstream-` are later changes from
that project, by exoteric33, ripsnort and Stilgear; each file names its commits. The entry point scan uses
[gt4-staticrecomp](https://github.com/AlexWooz/gt4-staticrecomp). Achievements use
[rcheevos](https://github.com/RetroAchievements/rcheevos). MIT licence.

The button layouts of controllers that SDL does not know come from the community's
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE).

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this
project's files; each package keeps its own licence.

The icon is the game's official cover art. It belongs to its owner, Genki, and is [not covered by the MIT licence](packaging/ICON.md).

I use AI coding tools to help implement and test the port.
