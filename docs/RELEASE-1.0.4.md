### Changes since 1.0.3

- **Windows: a start window with the settings.** Until now the program only asked for the disc image. Now one window has the image, full screen, resolution, VSync, controls and the graphics interface, and it remembers them. You can switch it off; hold Ctrl at the start or use `--settings` to see it again. Starting from RecompLauncher works as before.
- **New in the F1 menu: Display settings,** with full screen, window size, VSync, less input lag and the pictures a second in a corner. A change counts at once and is kept. With VSync off a picture no longer waits for the screen, but it may tear. *Less input lag* lets no picture wait to be drawn, so a press shows sooner; it can cost speed on slow PCs. Until you choose something, everything stays as it was.
- **The blur at speed needs less than half the drawing passes of 1.0.3.** In pictures at speed on the C1 about 72 instead of 168, with an NVIDIA card at 4x. The picture stays the same. How many more pictures a second you get depends on your PC, and I have no figure for it.
- **A slow disk stops the game far less often.** Until now picture and sound stood still while the PC waited for the disc image, for example when a hard disk had to wake up. Now the image is read beside the game and ahead of it. In a film that bridges pauses of up to about three seconds. A disk that is slower than the film itself, or a jump to a new place, can still hold the game.
- **The setup gives slow computers the time they need.** Preparing the vector programs was cut off after an hour, and the rest was then compiled while you drove, with stutter. Now it only stops if nothing moves for an hour.
- **Auto for the resolution no longer takes compiling for a slow graphics card.** It could drop from 2x to 1x because of that and stay there. Auto is new in the start window; with `--scale auto` it existed before.
- **Windows: a clear message if the build tools could not be downloaded.** In one case an error about a file called `tidied.txt` appeared instead.
- **Windows: the folder of another of my ports is refused** when you choose or move this game's folder. Before, the files could end up inside it, and deleting that game would have taken your memory card along.
- **Mac: the setup also works with the Python that Apple's command line tools bring** (3.9). Before, it compiled the game and then ended with an error, unless you had a newer Python. The same goes for Linux systems with Python 3.9.
- **Windows: a quicker start on PCs with many PowerShell modules.** With 300 of them, made up for a test, the first start took 40 seconds longer than needed.
- **The log says what a slow second waited for:** the screen, the graphics card, the disc or the game itself. That helps me if you report a stutter.

**After the update the first start sets the game up once more,** which takes as long as the first time. Keep the disc image at hand. Your memory card, your own keys, settings and quick saves stay.

### Start here

Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.4/RacingBattle-Windows-x64.exe), run it, choose your disc image and the settings you like, then a folder for the game's files. The setup needs 2.5 GB free. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.4/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.4/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.4/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.4/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.4/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs only Python 3.9+ and curl; macOS needs [build tools](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.4/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares its vector programs. This can take tens of minutes. Keep the ISO available for play.

### Driving

| Key | In a race |
| --- | --- |
| W, S | Accelerate, brake |
| A, D or left, right | Steer |
| Space | Handbrake |
| E, Q | Gear up, gear down (with the shift assist off) |
| C, B | Camera, look back |
| Esc | Pause |

In the menus the arrow keys move, Enter chooses and Esc goes back. W chooses, too, because the game has throttle and choice on the same button. F1 opens my own menu with quick saves, picture, display settings, keys and quit.

With a controller the classic layout is the default. For analog triggers, choose them in the start window on Windows or in RecompLauncher, or launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** Test programs did all of this:

- **The blur at speed:** 130 pictures of a race are the same as in 1.0.3, on an NVIDIA card with Vulkan at 4x. The test of the new rule also passes with Direct3D 12, Vulkan and Metal on GitHub's machines, without the game.
- **The slow disk:** the first film in a window on Linux, with a disk that I made pause. Two pauses that correspond to about three seconds each at full speed were not felt. With a disk slower than the film, the film still stopped, 14 times. Picture, sound and timing were always the same as with a quick disk, also in the start with the demo and in a recorded race on the C1. The computer played the film far too slowly, so the seconds are converted.
- **The setup on a slow computer:** only tried with a made-up race of more than two hours and one that stands still.
- **The display settings in F1:** their rules pass a test without the game. **[OPEN: each setting tried in the game's window]**
- **The start window:** on GitHub's Windows machine a test used the window like a player, with made-up programs in place of the setup and the game: image, every setting, switching it off and back on. **[OPEN: the finished Windows program with my disc and another game's]**
- **The folder on Windows and the setup with Apple's Python:** tested on GitHub's Windows and Mac machines, with made-up programs instead of the game.
- **The finished program:** on Linux I updated 1.0.3 to this version. The memory card, keys and quick saves stayed the same, and quick saves of an older version still load. Recorded drives on the C1, on Suzuka and in the drift battle show the same pictures as 1.0.3 wherever I compared them, 23 in all, drawn without a graphics card. **[OPEN: the Windows update, or that it was tried on Linux only]**
- **From earlier versions:** every controller button in a lap and in the menus, the driving keys in a real window, saving and loading of the lap record, money and car setup after a restart, and virtual controllers with all 71 layouts of the list for 8BitDo controllers.
- **Speed:** I have no figure for this version. The ones I gave before came from a fast graphics card and did not show the waits on the C1.

### Known limits

- Nobody has checked the picture on a monitor, the sound from speakers, a real controller, a real Windows PC, a real Mac or a Steam Deck.
- I tried no graphics cards from AMD or Intel.
- The setup downloads its build tools on SteamOS. I tested it with the same files from a copy, not the whole download.
- After a driver update the first start can take longer once.
- Nobody has tried the analog triggers with a real controller.
- Nobody has tried a real hard disk that goes to sleep.
- I have not started the game through RecompLauncher itself.
- I have not looked at every menu.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owner, Genki, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.4/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.4/docs/ACCEPTANCE.md)
