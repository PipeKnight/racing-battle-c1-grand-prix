### Changes since 1.0.1

- **Faster start on some Windows PCs:** when Direct3D 12 uses the older FXC shader compiler, the start now skips the shaders of resolutions that you don't use. The first time you change to another resolution by hand, the picture can stand still for some seconds. Auto still prepares its way back to 1x. With the DXC compiler, Vulkan and Metal nothing changes.
- **Less work for the processor:** at the start of a race the game needs about 5 % fewer instructions on the C1 and about 3 % on Suzuka East, with the same pictures and the same sound.
- **The setup says how far it is:** it now counts its long steps. Before, one line could stand still for minutes and look like a hang.
- **Second start:** if the game is already running, the port now says so and ends. Before, the second start waited without a word.
- **Letters in folder names:** on Windows, some letters in the folder's path stopped the setup, for example in user names like Łukasz or Иван. It now takes them.
- **Closed setup:** if you end the setup by force, its compilers end too. On Windows everything now ends together with the EXE, the game as well, so a save that is just being written can be lost.
- **Windows, `keys.ini`:** if you open it from the F1 menu, your editor stays open after the game ends. After a first start, 1.0.1 could close it with unsaved text.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, your own keys, settings and quick saves stay.

If you come from 1.0.0 or earlier: since 1.0.1 the start error "[WinError 50] The request is not supported" on Windows is fixed.

### Start here

Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.2/RacingBattle-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.2/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.2/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.2/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.2/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.2/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs only Python 3.10+ and curl; macOS needs [build tools](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.2/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares its vector programs. This can take tens of minutes. Keep the ISO available for play.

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

**I have not played this version by hand.** Test programs did all of this, on Linux:

- **Less work for the processor:** whole races on the C1 and on Suzuka East with the finished setup. The 33 pictures I compared, the game's timing and nine minutes of the emulated sound chip's output are the same as before. I counted instructions, each change on its own, and measured no frame rate.
- **The setup, with my disc:** closed by force at three steps, it left nothing running, and the next setup finished. A first setup from an empty folder with two compile jobs took 30 minutes on a busy server. The longest time without news in it was 31 seconds, and the bar never went back.
- **A second start** while the game was running, in four ways: refused within half a second, and the first game went on to its end.
- **The Windows program,** under Wine and with small programs in place of the setup: ended by force, it takes the setup with it.
- **The faster start with FXC:** not tried with this game on Windows. In my port of Battle Gear 3 I took the same path with Vulkan on Linux: the first change to each other resolution stood still for about 6 seconds, later ones for half a second.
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

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.2/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.2/docs/ACCEPTANCE.md)
