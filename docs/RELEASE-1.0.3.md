**Draft. Version 1.0.3 is not released yet.**

### Changes since 1.0.2

- **Races on the C1 no longer wait for the graphics card in every picture.** Until now my port waited each time until the graphics card had finished drawing, only to learn whether the sun is visible. A lower resolution hardly helped against that. That wait is gone, and the picture stays the same. How many more pictures a second you get, I have not measured. Thanks to the player whose log showed it.
- **Less work for the graphics card in races on the C1.** The blur at speed takes about a sixth of the drawing passes, and the picture stays the same.
- **Street lamps and signs look right.** At night, lamps could turn into golden scraps, and by day the gantries over the road were smeared. All versions until now had this fault.
- **Windows: you choose where the game goes.** Until now the build tools and the compiled game went to drive C without asking. I'm sorry about that. The first start now asks for a folder, shows how much space is free and suggests one beside the program. Everything of the game is in that one folder, so deleting it removes the game. Only a small text file in `%LOCALAPPDATA%` notes where the folder is.
- **Windows: an existing installation can move,** to another drive for example. Hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. Without that everything stays where it is. `--where` lists where everything is.
- **The game takes less space.** After the setup, whatever only the setup needed is deleted, also with RecompLauncher. On Windows about 0.5 GB remain instead of 1.4 GB. What an earlier setup left behind when it broke off goes as well. On Linux and macOS the compiled game shrinks; the build tools stay.
- **What that costs on Windows:** if the game has to be compiled again, after an update or because its files were damaged, the program says so first and downloads about 115 MB of build tools again. That needs the internet.
- **Analog triggers use their whole travel.** Before, accelerator and brake were full after about 40 % of the way. This holds for the racing triggers and for the pedals of a wheel; buttons and keys are as before.
- **Windows without the newer shader compiler:** if Direct3D 12 can't use Microsoft's DXC, the game now takes Vulkan before the old compiler, which can need minutes at every start. Most players won't notice.
- **Linux and Mac:** when you close the game, its compilers now end with it.
- **Mac: the threads of the engine no longer wait for each other in small sleeps.** In a test made only of such waiting this takes a hundredth of the time or less. How much the game gains, I have not measured.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, your own keys, settings and quick saves stay.

### Start here

Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.3/RacingBattle-Windows-x64.exe), run it, select the ISO and choose a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.3/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.3/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.3/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.3/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.3/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs only Python 3.10+ and curl; macOS needs [build tools](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.3/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares its vector programs. This can take tens of minutes. Keep the ISO available for play.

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

**I have not played this version by hand.** Test programs did all of this:

- (follows with the check of the finished files)
- **From earlier versions:** every controller button in a lap and in the menus, the driving keys in a real window, saving and loading of the lap record, money and car setup after a restart, and virtual controllers with all 71 layouts of the list for 8BitDo controllers.
- **Speed:** measured with a build from before 0.1.1. In a tiny test window, the start of a race with six cars on the C1 reached 87 pictures a second at 4x on four slow processor cores, and 115 at 2x on two. The game needs 60. The graphics card was a fast one (NVIDIA RTX 4000 SFF Ada).

### Known limits

- Nobody has checked the picture on a monitor, the sound from speakers, a real controller, a real Windows PC, a real Mac or a Steam Deck.
- I tried no graphics cards from AMD or Intel.
- The setup downloads its build tools on SteamOS. I tested it with the same files from a copy, not the whole download.
- After a driver update the first start can take longer once.
- Nobody has tried the new trigger travel with a real controller.
- I have not started the game through RecompLauncher itself.
- I have not looked at every menu.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owner, Genki, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.3/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.3/docs/ACCEPTANCE.md)
