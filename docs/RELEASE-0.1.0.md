This is the first public build of my independent port of Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005). It needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v0.1.0/RacingBattle-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage or extract the tarball and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy RacingBattle to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.0/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

### Driving

Classic controls are the default. Space accelerates, B brakes, A and D steer, R is the handbrake (R2), Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** A test program drove the game on Linux without a screen. It finished a time attack on the C1 and a licence test, came third against five cars on Suzuka East, won against five cars on the C1 and won a drift battle on Tsukuba. Money, car setup and the lap record were still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from the disc with these packages.

### Known limits

- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- I have not tried the Windows setup with a real disc yet.
- Starting the game through RecompLauncher is untested.
- I have not looked at rain, in-game replays or every menu.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v0.1.0/docs/ACCEPTANCE.md)
