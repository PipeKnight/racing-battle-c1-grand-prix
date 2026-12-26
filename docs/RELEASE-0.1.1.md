This update makes the port of Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) start on more computers and quicker the first time. It still needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

### Changes since 0.1.0

- **No sound driver:** the game now also starts on a computer without a usable sound driver, and plays without sound there. 0.1.0 stopped at once.
- **First start:** the setup now also prepares the graphics card, so the window stays black for less time: 6 instead of 29 to 49 seconds on my busy test computer (Linux, NVIDIA).
- **Very slow starts on Linux with an NVIDIA card:** the driver sometimes takes the game's pictures only very slowly. The game now notices this in more cases, also when only small amounts are slow, and changes the way for its textures too. A short pause of the computer no longer sets this off.
- **Full screen on Linux without a window manager** now fills the display.
- The processor has a little less work with the cars and the track. The pictures stay the same.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.1/RacingBattle-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.1/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.1/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.1/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.1/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.1/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.1/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

**Coming from 0.1.0:** start the new version with the same ISO. It runs the setup once more and removes the old compiled game. Your memory card and your keys stay as they are, and a saved state made by 0.1.0 still loads. I checked this on Linux.

### Driving

Classic controls are the default. Space accelerates, B brakes, A and D steer, R is the handbrake (R2), Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** Test programs did all of this on Linux, without a screen:

- **The package:** set up from the disc in an empty home folder and over one from 0.1.0. It started with every setting that RecompLauncher offers, and showed the first logos of the opening in a window. That was a build from just before this version with the same program code.
- **The pictures:** the same as before in two races, a replay, a drive in the rain, a drift event and the opening, compared at 1x to 4x with an NVIDIA card.
- **Speed:** in a tiny test window, the start of a race with six cars on the C1 reached 87 pictures a second at 4x on four slow processor cores, and 115 at 2x on two. The game needs 60. The graphics card was a fast one (NVIDIA RTX 4000 SFF Ada), the build one from the day before this version. In a window of normal size my test computer reaches only about 10 pictures a second, with 0.1.0 just the same. It has no monitor, and its simulated screen is not connected to the graphics card. So the speed on a real monitor is not measured.
- **The game:** with 0.1.0 and earlier builds the test program finished a time attack on the C1 and a licence test, came third against five cars on Suzuka East, won against five cars on the C1 and won a drift battle on Tsukuba. Money, car setup and the lap record were still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- The Windows setup has run with a real disc only on Linux under Wine, with the files of 0.1.0 and without its start window.
- The quicker first start is seen only on Linux with an NVIDIA card. After a driver update the wait can come back once.
- If the game stays extremely slow on Linux with an NVIDIA card, restart it and please send me the log.
- With analog triggers, throttle and brake are full at about 40 % of the travel.
- Starting the game through RecompLauncher is untested.
- I have not looked at every menu, and at slower graphics cards or cards of other makers not at all.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owner, Genki, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.1/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.1/docs/ACCEPTANCE.md)
