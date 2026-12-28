**Happy New Year!** 🎄

This is version 1.0.0 of my independent port of Racing Battle: C1 Grand Prix, one of the New Year releases of all my racing ports. Thank you to everyone who played, sent logs and told me what was broken. Many of the fixes in these games started with your reports.

1.0.0 doesn't mean finished. It's a new starting point, and I'll keep improving the games in the new year. Have a great 2027, and drive carefully, at least outside the game!

### Changes since 0.1.2

- **New default keys for driving:** W accelerates, S brakes, A and D or the arrow keys steer, Space is the handbrake, Q and E change gear. Before, the brake was on B and the left mouse button. If you never changed a key, you get the new ones by themselves. If you changed one or more, yours all stay; F1, Change keys can reset them.
- **How to leave the game:** a short note at the start says that F1 opens the menu, where you can quit.
- **Controllers:** many more get their right button layout at once, from the list that the community keeps, for example 8BitDo controllers in D-input mode. One that is not on the list joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys swaps them.
- **A controller that comes back** after an empty battery or a loose cable belongs to the same player as before, and a message says whose controller is gone or back. When player 1's controller goes away in a race, the game pauses.
- **No usable graphics card:** on a computer whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, the game could crash before it began. It now starts and says what is missing. It is still **too slow to play** there.
- **Saving:** about a second after a save, the memory card is written to disk in small parts, so that it does not hold up a picture.
- **Setup on slow computers:** when the preparation of the first races does not finish, the setup now goes on and says so. Before, all of it failed. The game then compiles the rest while you play and can stutter.
- **Starting with options:** `--controls racing-triggers`, for example, now works without `--disc`. The game takes the disc image of your last normal start.
- **RecompLauncher on Windows:** no empty console window beside the game any more, and the launcher knows that Play goes straight to the game.
- **Mac:** the setup can now prepare the graphics card, so the first picture should come sooner.
- **Logs:** when the game runs too slowly, the log now says for each slow second how busy the processor was. That helps me with your reports.

### Start here

Racing Battle: C1 Grand Prix (レーシングバトル, Genki, 2005) needs your own **Japanese PS2 disc image (SLPM-65897, version 1.03)** as `.iso`. No game files or BIOS are included. The game's menus are in Japanese.

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.0/RacingBattle-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.0/RacingBattle-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.0/RacingBattle-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.0/RacingBattle-Linux-x64.tar.gz) and run `RacingBattle/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.0/RacingBattle-macOS-arm64.dmg) and copy RacingBattle to Applications. The [ZIP](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/download/v1.0.0/RacingBattle-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux needs only Python 3.10+ and curl; macOS needs [build tools](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.0/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and prepares the first race. This can take tens of minutes. Keep the ISO available for play.

**Coming from an older version:** start the new one with the same ISO. It runs the setup once more and removes the old compiled game. Your memory card, your own keys and saved states stay.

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

**I have not played this version by hand.** Test programs did all of this on Linux:

- **Keys:** the test program tried every controller button in a lap of the C1 and in the menus. Then it pressed the new keys for gas, brake, steering (A and D), handbrake, camera, look back and pause in a real window.
- **Saving:** I saved the C1 lap record with 0.1.2 and with the changed saving. The pictures and the memory card are the same, also when the game was ended in the middle of the save. The record is there after a restart.
- **Controllers:** with virtual controllers only, among them all 71 layouts of the list for 8BitDo controllers.
- **No usable graphics card, and a setup that cannot finish the preparation:** with a small test program in the place of the game.
- **The game:** with 0.1.0 and earlier builds the test program finished a time attack on the C1 and a licence test, came third against five cars on Suzuka East, won against five cars on the C1 and won a drift battle on Tsukuba. Money, car setup and the lap record were still there after a restart.
- **Speed:** measured with a build from before 0.1.1. In a tiny test window, the start of a race with six cars on the C1 reached 87 pictures a second at 4x on four slow processor cores, and 115 at 2x on two. The game needs 60. The graphics card was a fast one (NVIDIA RTX 4000 SFF Ada).

### Known limits

- Nobody has checked the picture on a monitor, the sound from speakers, a real controller, a real Windows PC, a real Mac or a Steam Deck.
- I tried no graphics cards from AMD or Intel.
- The setup downloads its build tools on SteamOS. I tested it with the same files from a copy, not the whole download.
- After a driver update the first start can take longer once.
- With analog triggers, throttle and brake are full at about 40 % of the travel.
- Starting the game through RecompLauncher itself is untested.
- I have not looked at every menu.
- The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/racing-battle-c1-grand-prix/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owner, Genki, and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.0/README.md) · [Tested routes](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/racing-battle-c1-grand-prix/blob/v1.0.0/docs/ACCEPTANCE.md)
