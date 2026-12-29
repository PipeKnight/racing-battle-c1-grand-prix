# RecompLauncher features

[recomplauncher.json](../recomplauncher.json) holds what the launcher needs for the rows below. Its site counts four features
since December 2026 and gave this game 3 of 4 on 26 December; "Straight to Game" was missing. "Tested" means what `tools/check_profile.py` did with a package on Linux: it runs the profile's own commands with a real disc image, without
the launcher and without a real screen. The launcher itself has not been tried.

| Feature | Where in the profile | Evidence |
| --- | --- | --- |
| Easy Setup | `inputs`, `start` | The profile fits the launcher's schema and lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball; `tools/check_artifacts.py` compares each with the source. The game starts with the profile's command. |
| Straight to Game | `start.opens` | Since 1.0.0. With the profile's arguments the finished AppImage of 0.1.2 showed no window but the game's own, and asked for no file. The Windows EXE under Wine, with a small program in the place of the game, showed its console for a moment and then only the game. Untested on macOS. |
| Settings in the launcher | `settings` | The game started with every choice: display mode, internal resolution, controller layout. That a choice looks right on a screen is untested. |
| Save backups | `saves` | The game puts its memory card and `keys.ini` exactly where the profile says. A restored backup is untested; the card itself keeps money, setup and records after a restart. |
| Setup step | `prepare` | It builds the game from the disc without a window, prints rising progress and ends with code 0. A second start uses the finished build. While the game runs, it ends with code 3 and says so. |
| Checks the player's copy | `inputs.check` | The profile names the serial `SLPM-65897` and the file `BUILD.DAT`. The setup refuses a wrong file with a `wrong-input game` line, and a changed boot program with a reason. |
| Mods | - | Not claimed. The game has no mod support. |
