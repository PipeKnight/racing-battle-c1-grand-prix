On Windows, if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.

This update fixes a **Windows start error**: the game may not start from RecompLauncher and say "[WinError 50] The request is not supported". If you play Racing Battle on Windows, please take it.

### Changes since 1.0.0

- **Windows:** when RecompLauncher starts the finished game, my own start program could pass on an input that no longer exists, and the start failed with "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid". That is fixed. The mistake was mine, not RecompLauncher's. I'm sorry about that.
- **Fewer stutters:** the setup now prepares all 162 of the game's vector programs. Before, it prepared 47, and the first race on the C1, the first race on Suzuka East, the first drift battle and the garage in Quest Mode each still had to compile two while you played.
- **A little less work for the processor:** at the start of a race the game needs about 4 % fewer instructions, which helps slow computers most. Single pixels along edges can look different from 1.0.0.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, your own keys, settings and quick saves stay.

### Start here

Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.1/RacingBattle-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.1/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.1/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.1/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.1/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.1/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs only Python 3.10+ and curl; macOS needs [build tools](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.1/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares its vector programs. This can take tens of minutes. Keep the ISO available for play.

### Driving

| Key | In a race |
| --- | --- |
| W, S | Accelerate, brake |
| A, D or left, right | Steer |
| Space | Handbrake |
| E, Q | Gear up, gear down (with the shift assist off) |
| C, B | Camera, look back |
| Esc | Pause |

In the menus the arrow keys move, Enter chooses and Esc goes back. W chooses, too, because the game has throttle and choice on the same button. F1 opens my own menu with quick saves, picture, keys and quit.

With a controller the classic layout is the default. For analog triggers, launch with `--controls racing-triggers` or choose it in RecompLauncher: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** Test programs did all of this, on Linux unless I say otherwise:

- **The start error:** in my port of Kaido Battle 2, which has the same start program, the old EXE fails with this error on GitHub's Windows Server 2022 and 2025, and the changed one passes on a usable input. **Nobody has tried the whole way from RecompLauncher into the game on such a computer.** If it still does not start, please tell me.
- **Whole races with the changed vector code:** a race with six cars on the C1 and one on Suzuka East, both to the finish, more than a lap of the C1 alone, a drift battle, the garage, nine other time attack courses and a drive in the rain. Nothing is missing or in another place in the pictures I looked at, and nothing had to be compiled while driving.
- **Less work:** counted instructions at two race starts. I measured no frame rate.
- **From earlier versions:** every controller button in a lap and in the menus, the driving keys in a real window, saving and loading of the lap record, money and car setup after a restart, and virtual controllers with all 71 layouts of the list for 8BitDo controllers.
- **Speed:** measured with a build from before 0.1.1. In a tiny test window, the start of a race with six cars on the C1 reached 87 pictures a second at 4x on four slow processor cores, and 115 at 2x on two. The game needs 60. The graphics card was a fast one (NVIDIA RTX 4000 SFF Ada).

### Known limits

- Nobody has checked the picture on a monitor, the sound from speakers, a real controller, a real Windows PC, a real Mac or a Steam Deck.
- I tried no graphics cards from AMD or Intel.
- The setup downloads its build tools on SteamOS. I tested it with the same files from a copy, not the whole download.
- After a driver update the first start can take longer once.
- With analog triggers, throttle and brake are full at about 40 % of the travel.
- I have not started the game through RecompLauncher itself.
- I have not looked at every menu.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owner, Genki, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.1/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.1/docs/ACCEPTANCE.md)
