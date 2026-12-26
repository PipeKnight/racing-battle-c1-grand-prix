This update lets Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) install on SteamOS and other Linux systems without build tools. It still needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

### Changes since 0.1.1

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the data folder, nothing in the system. An interrupted download goes on where it stopped. Systems that have the tools use their own, as before.
- **Folder names:** on Linux the setup now works in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)".
- **When a setup fails:** the newest file in the folder `logs` now says why. Started without RecompLauncher, the game on Linux also shows the error in a window, on KDE as well.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **Ending the setup early** now also ends the game that it plays unseen.
- **Disc images:** forms such as `.chd` get a message that says what to do. On Windows the program now names the disc it found when it is another one.

The game itself is the same as in 0.1.1.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.2/RacingBattle-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.2/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.2/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.2/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.2/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.2/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs only Python 3.10+ and curl; macOS needs [build tools](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.2/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

**Coming from 0.1.1 or 0.1.0:** start the new version with the same ISO. It runs the setup once more and removes the old compiled game. Your memory card, keys and saved states stay.

### Driving

Classic controls are the default. Space accelerates, B brakes, A and D steer, R is the handbrake (R2), Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** Test programs did all of this on Linux, without a screen:

- **SteamOS:** the whole setup with only the programs that SteamOS has, on a Linux server and not on a real SteamOS or a Radeon card. The game then showed its opening in a window. The download itself was not tested in full: the test took the same files from a copy.
- **A system with its own build tools** fetched nothing. Both builds gave the same pictures from power-on to driving on the C1.
- **Windows:** the EXE of 0.1.1 accepted the real disc under Wine and refused another one. For this version the disc check is new and is tested with made-up discs.
- **Speed:** measured with a build from before 0.1.1. In a tiny test window, the start of a race with six cars on the C1 reached 87 pictures a second at 4x on four slow processor cores, and 115 at 2x on two. The game needs 60. The graphics card was a fast one (NVIDIA RTX 4000 SFF Ada). The speed on a real monitor is not measured.
- **The game:** with 0.1.0 and earlier builds the test program finished a time attack on the C1 and a licence test, came third against five cars on Suzuka East, won against five cars on the C1 and won a drift battle on Tsukuba. Money, car setup and the lap record were still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- The whole Windows setup has run with a real disc only on Linux under Wine, with the files of 0.1.0 and without its start window.
- The quicker first start is seen only on Linux with an NVIDIA card. After a driver update the wait can come back once.
- If the game stays extremely slow on Linux with an NVIDIA card, restart it and please send me the log.
- With analog triggers, throttle and brake are full at about 40 % of the travel.
- Starting the game through RecompLauncher is untested.
- I have not looked at every menu, and at slower graphics cards or cards of other makers not at all.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owner, Genki, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.2/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.2/docs/ACCEPTANCE.md)
