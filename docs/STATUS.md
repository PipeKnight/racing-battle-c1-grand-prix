# Status

## 2027-01-02 · After 1.0.4

**16:9, wished by a player** (`tools/view.py`, `patches/picture-format.patch`, `patches/keep-shapes.patch`): a wider view, switched in F1 at any time. The game's code loads 0.75 at three places, for the view, the reflections and
the rear mirror. The translation now holds 0.5625 as well and takes the number that stands in the game's memory there. The runner writes the one of the format that is shown. The places come from PCSX2's patch collection (see the README's credits).
Still to do: build it, compare 4:3 with the pictures of 1.0.4, and look at 16:9 on several courses by day and night: scenery missing at the sides, flashing strips, mirrors, race display and menus.

**Smaller things, none of them built with the game yet:** the screen may sleep while the game is minimized (`patches/screen-awake.patch`, ps2nr 7a43df3). The check for the system's compiler on Linux waits 15 minutes, and a compiler that is too slow is not missing.
**Loops that could run for ever:** in WRC 2001 and Initial D a game hung in a loop that only a comparison of two decimal numbers ends. I read all loops of this kind in the boot program: one skips zero digits, one looks up a table, two walk over a grid, one counts down in ones, two are data and no code, eight turn an angle back into one round.
None waits for two calculated numbers to be equal. The eight would hang only with a huge angle, which would be the sign of an earlier fault. Nothing to mend.

**VSync has a third choice in F1, strict** (`patches/strict-vsync.patch`, from my engine ps2nr, 731d69c): every picture waits its turn. On stays as it was. The line says strict only where the system's own mode for On is another one. The start window and
`--vsync on` always took the strict mode, so they need no new entry. One thing is different from ps2nr: its version said at a start with VSync off that the system does not offer that, although it did. `ps2displaysettingstest` passes on Linux.
Not built with the game yet, and nobody has seen whether it ends the tearing that a player of another port reported.

## 2027-01-01 · A start window on Windows, and what 1.0.4 still needs

Started without options, the Windows program now shows one window instead of the choice of a file: disc image, full screen, resolution, VSync, controls and graphics interface. It remembers them in `start.txt` in the game's folder. It can be
switched off; `--settings` or Ctrl held at the start brings it back. An image that is not there or is another game is named in the window, which stays open. Starts with options, RecompLauncher's among them, do not show it.

`packaging/StartWindow.cs` and its tests come from my port of WRC II Extreme (e14a55c), where they pass on Windows. Changed here: the choice of a file also shows `.bin` images. There is no entry for 16:9: the port draws 4:3 only. `tests/windows_folder.py` uses the window as a player would, and `tests/test_tools.py` checks that the program knows every option it can give.
The Windows job builds this game's program and passes all of it, with a picture of the window
([run 53193406578](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/53193406578), ebaf3d6). Nobody has used it on a real PC, and not with the real disc.

**F1 has a page "Display settings"** (`patches/f1-display-settings.patch`, from my Battle Gear 3 port, 88f03f4) in the place of the line "Full screen": full screen, window size, VSync, less input lag, show speed. The choices are kept in `keys.ini`
and count at once; without a choice nothing changes. Only the place of its test in `CMakeLists.txt` is different here. `ps2displaysettingstest` checks the rules without a window. Not tried in this game's window yet.

**Auto for the resolution waits for the compiler** (`patches/auto-compiling.patch`, from my TOCA Race Driver 3 port, 61414bf, by way of WRC II Extreme). Programs that are still being compiled run slowly. Auto took that for a slow graphics card, went
from 2x to 1x and stayed there. Now these pictures do not count, for about a minute at most. `ps2autoscaletest` checks the rule without a game and passes on Linux; the package run builds it on all systems. The limit, 200 slow calls a picture,
was measured in that other game. Not tried with this one, where the setup prepares all programs, so it should seldom matter.

**Three repairs from my engine ps2nr (64fc91c, f8e0c26), for 1.0.4:**

- `packaging/GameFolder.cs` is now the same file as there. It refuses the folder of another of my ports and every place inside it, for the first choice and for moving. A game's folder is known by the first line of `About this folder.txt`, else by its
  memory card. `tests/game_folder.ps1` tries the class with its real window, `tests/windows_folder.py` the built program.
- `tools/scratch.py` replaces an argument of Python's temporary folders that came with 3.10. With Apple's own 3.9 the setup compiled the game and then ended with an error. No player reported it. `tests/player_python.py` looks for anything else
  that 3.9 lacks in the player's scripts, and finds nothing. The package run now uses `/usr/bin/python3` on the Mac for the made-up program, and tries the setup's first start with it. Green on all three systems ([run 53244692720](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/53244692720), 33b498e).
- The tool installer loads its two PowerShell modules by name. Measured in ps2nr with 300 made-up modules: 0.5 s instead of 40.6 s for a first start.

**The signed files of 1.0.4 (33b498e, the same run), checked on Linux on 2 January 2027:** the checksums are right and `provenance.jsonl` names exactly the six files. The packages differ from 1.0.3 only in files that a commit or an engine patch changed.

- **Update:** the finished 1.0.3 was set up with the data of an installation that went through every version since 0.1.0, then the AppImage of 1.0.4 over it. The setup ran once more (38 minutes on a busy server, 162 vector programs), the build of 1.0.3 is gone,
  and all 65 files of the player are the same. The second start builds nothing, 300 pictures of the game run, and two quick saves from 29 December load. Another game's disc is refused.
- **Recorded drives with both installations:** drift battle 3 of 3, Suzuka 10 of 10 and the C1 race from picture 6,000 to 15,000 10 of 10 compared pictures the same as in 1.0.3, with the same number of cycles; nothing was compiled later. Drawn by the processor, without a window.
- Not done: everything that needs Windows with the real disc, and a graphics card.

Open before 1.0.4 can go out, all with the real disc and the finished packages of one commit:

- [x] The package run is green on Windows, Linux and macOS, with the new steps for the folder and Apple's Python (33b498e). The picture of the start window was looked at with ebaf3d6; the window has not changed since.
- [ ] The Windows EXE itself accepts the disc through the start window, refuses another game's, sets the game up, and the chosen settings arrive: full screen, 2x, VSync, trigger layout, graphics interface.
- [x] The update from the finished 1.0.3 on Linux: memory card, keys and quick saves stay, the setup runs once more, and the build of 1.0.3 is gone.
- [ ] The same on Windows, if there is time for it. Otherwise the release text says that only Linux was tried.
- [x] The final disc reader with the game: first film with a slowed disk, start with the demo, recorded C1 race. Same pictures, sound and cycles as without it (ebaf3d6, built from the source on Linux).
- [ ] The display settings in F1, each tried in the game's window and kept after a restart.
- [x] The setup itself from the finished packages, on Linux without a graphics card: 162 vector programs ready.
- [ ] The same with the Windows EXE.
- [x] Recorded drives with the finished setup: C1 race, Suzuka, drift battle, the same pictures as 1.0.3.
- [x] The engine's start program compiled with all patches, on GitHub's three systems and with the game on Linux (ebaf3d6).

## 2026-12-31 · Changes after 1.0.3

- **The blur at speed no longer ends a drawing pass for any triangle** (`patches/depth-writes.patch`). 1.0.3 still cut about 90 passes a picture there, because the renderer took these triangles for ones that write depth into the buffer
  they read from. They can't: the game's alpha test never passes and then lets only colour through. The renderer now looks at that test and at a depth test that never passes. The session of my engine ps2nr found
  the cause and the rule. In the C1 race on software Vulkan at 1x, 71.5 passes a picture instead of 161, and none ended by depth. The run of the old way broke off at its time limit; the 123 pictures it had drawn are the same.
  From a saved moment at speed on the C1, 200 pictures long: 76.2 passes a picture instead of 185.1 at 1x, 10 of 10 compared pictures the same; at 4x 130 pictures in a row are the same, with 76.9 passes instead of 170.9.
  `ps2depthpagestest` has five new cases, with alpha tests that let through no depth, only depth, some and all of it: byte for byte the same as triangle by triangle at 1x, 2x and 4x on software Vulkan. With the
  old rule the two cases without depth fail, as they should. Direct3D 12 on WARP, Vulkan on llvmpipe and Metal on GitHub's Mac pass at 1x, 2x and 3x
  ([run 52997917177](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52997917177)). On an NVIDIA card with Vulkan at 4x,
  2,600 pictures of the race: 71.7 passes a picture at speed instead of 167.7, the copies fell from 94,751 to 4,883, and 130 of 130 pictures are the same. Not tried: cards of other makers. How many more pictures a second it brings, I have not measured.
- **A slow disk stops the picture and the sound far less often** (`patches/disc-beside.patch`, on top of `slow-second-parts.patch`; the final form from ps2nr, the engine that my ports are going to share, at `dfd8b2b`; after a report on Tokyo Xtreme Racer Zero). The disc image was
  read on the game's own thread, so a hard disk that had to wake up froze everything. Now a thread of its own reads. Where the game reads on in a row it stays ahead by as much as the row is long already, 4 MB at most, in four places side by side. If something is still missing, the game waits as before, so it
  always sees the same. Played in a window, 1,000 pictures of the first film, 16.7 seconds, with a disk made slow. The computer played
  it seven to twelve times too slowly, so a pause of the disk weighs less there than for a player; the last column says what it is at full speed.

  | Pause of the disk | Reading on the game's thread | Now | At full speed about |
  | --- | --- | --- | --- |
  | 0.4 s at every tenth read | held 28 times, 11.4 s together | never | 0.04 s |
  | 4 s at every fortieth read | not played | never longer than 0.05 s | 0.6 s |
  | 20 s, twice in the film | not played | never | 3 s |
  | 4.8 s at every tenth read, slower than the film | not played | held 14 times, 16.4 s of the 139 s that the disk slept | 0.5 s |
  | 18 s at every twentieth read, slower than the film | not played | held 14 times, 92 s of the 270 s that the disk slept | 1.5 s |

  So a disk that wakes up or stops now and then is no longer felt in a film, as long as the pause is shorter than the lead of about three seconds. A disk that is slower than the film itself still makes it stop. In all of these runs the pictures
  (48 compared), their sound and the number of cycles are those of an undisturbed run. The same holds with a quick disk over the start with the demo and the recorded C1 race (30 and 19 pictures). A read in a new place still has to wait. Up to
  frame 9,000 the C1 race reads nothing from the disc.
  An earlier form of mine let the game go on without its data: then sound and picture of the film drifted up to 29 pictures apart, and in two of my other ports the film hung. `ps2discbesidetest` checks the thread and the
  game's disc calls without game data, also as on a busy computer, and that the program can end in the middle of a read.
  Nobody has reported it for this game. Not tried: a real hard disk that sleeps, the whole game on Windows or macOS.
- **A slow computer may take as long as it needs to prepare the vector programs** (`tools/desktop.py`, after the setup of my port of Tourist Trophy was lost this way). The setup gave each unseen race one hour in all. A computer that needed longer
  lost the rest: the game started, but compiled the missing programs while playing and stuttered. Now every new picture, program and line of the log counts, and only a run in which nothing moves for an hour is ended. The short runs that
  check the start and prepare the graphics card follow the same rule, with ten and three minutes. Tested with a made-up race of more than two hours and with one that stands still. Nobody has reported it for this game, and no real
  setup has taken that long.
- **The log says what a slow second waited for** (`patches/slow-second-parts.patch`): the screen, the graphics card, the drawing thread, the disc or the window system, and the longest pause between two pictures.
- **Vector programs, checked because of the same report:** the port accepts one edition, and the setup prepares all 162 programs of it. In five recorded drives (power-on with the demo, C1, Suzuka, the fifth course, the drift battle) not one was
  compiled later.
- **Windows setup: a clearer message when the build tools could not be fetched** (`packaging/Launcher.cs`, found by my port of WRC 3). If the installer reported success but left no folder, the player read an error about
  `tidied.txt`. Nobody has reported it. Compiled on GitHub only with the next packages, not tried yet.

## 2026-12-31 · The finished 1.0.3 files

[Released](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v1.0.3) from 5651024 ([run 52949248800](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52949248800)). The checksums are right and `provenance.jsonl` names exactly the six files. Everything that differs from 1.0.2 is a file
that a commit or an engine patch changed. The icon is there on every platform.

- **Windows EXE under Wine:** accepts the real disc and refuses another game's. Update over 1.0.2 in `%LOCALAPPDATA%`, second start, move to another drive, start there, a compiler that still works after the clean-up, and a
  damaged game that is compiled again (stopped after 400 s). All 65 files of the player stayed the same. The tools came from a local copy, not from the internet.
- **Linux AppImage:** update over 1.0.2, second start, 300 pictures of the game; the 65 files stayed the same.
- **Recorded drives with that setup:** drift battle 3 of 3 pictures identical, Suzuka 10 of 10, both with the same cycle count as before, and nothing compiled later. C1 race, against the engine with the lamps repaired: frames 6,000 to 9,000 of the whole drive, 4 of 4
  (it ended at the script's limit of 90 minutes on the busy machine), then from a state at 7,700 every 200th frame to 10,000, 12 of 12. Frames 8,000 and 9,000 are in both, so that is 14 different pictures. Not compared with this setup: the race after 10,000.
- Not started here: the Mac app. GitHub's Mac built it and ran the package check.

## 2026-12-31 · Changes after 1.0.2

- **Races on the C1 no longer wait for the graphics card in every picture** (`patches/late-count.patch`, on top of `late-depth.patch`, `late-depth-places.patch` and `late-sun.patch` from my ports of
  Enthusia, Rumble Racing and WRC II Extreme). A player reported 18 to 31 pictures a second in a race, and hardly more at 1x than at 4x. The log showed one wait for the card in every picture, 17 to 35 ms long. At
  the end of a picture the game reads 16 x 16 depth values at the sun's place, counts how many are untouched and stores that share for the lens flare of its next picture. The port waited at the read until the card
  had drawn everything. Now the share comes later, but before the game uses it. In one recorded C1 race the game does this 7,797 times, on Suzuka, in the drift battle and on the fifth course never.
  My own speed measurements had not shown it.
  Checked in the game with the software renderer and the drawing thread, waiting against not waiting, 65 pictures of the C1 race from 7,701 on, where a little of the sun
  shows (1 to 3 of 256 points in five pictures): the pictures are the same, and a state saved in one of the five holds the same share in main memory, also when a wrong one
  was left there first. A control that stores the late share elsewhere ends with a wrong one. The states differ in four bytes, two copies of a processor register that held the
  sum. So little sun does not show in the picture, the control looks the same: a bright flare has not been compared.
  The waits, counted in a window on two processor cores with an NVIDIA card and Vulkan, frames 7,158 to 7,900 of the C1 race, 1.0.2 against this version: at 1x every one of 38 slow seconds held waits, 20 on average
  and 274 ms, against 20 slow seconds without any; at 4x 72 with 10 waits and 317 ms against 42 without any. The computer was shared, so the seconds say nothing about pictures a second.
  `ps2latecounttest` checks it in the package without game data.
- **The blur at speed needs a sixth of the drawing passes** (`patches/depth-pages.patch`, found while looking for the cause of the same report). In a race on the C1 the game shrinks the picture into a corner
  of its depth buffer and draws it back as about a thousand triangles. The renderer compared memory from the first to the last address, saw an overlap for each of them and gave it a pass and a copy of its own.
  It now compares the pages of memory. On an NVIDIA card with Vulkan, 2,600 pictures of the race: 1,022 passes in a picture became 161, the passes of all pictures fell from 1,032,263 to 267,537 and the copies
  from 858,120 to 93,394, and 130 of 130 pictures are the same, at 1x and at 4x. `ps2depthpagestest` compares one go with triangle by triangle, byte for byte, at 1x to 4x, with a control that must fail. A first
  version failed it above 1x. It needs a graphics card or a software adapter and has a workflow of its own (`drawing.yml`): Direct3D 12 on WARP, Vulkan on llvmpipe and
  Metal on GitHub's Mac pass at 1x, 2x and 3x ([run 52947164985](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52947164985)). Not tried: the game itself with Direct3D 12 or Metal, cards of other makers. What it brings in pictures a second is not measured.
- **Street lamps at night, and signs and gantries by day** (`patches/mip-addresses.patch`, from my port of Tokyo Xtreme Racer 3). The game lets the console work out where the smaller copies of a texture lie. The
  port had its own rule for that and read other parts of the memory: at night golden scraps instead of round lamps, by day smeared blocks instead of the lattice of the gantries. The right rule was measured on a
  console by TellowKrinkle, F0bes and refractionpcsx2 (github.com/PCSX2/pcsx2/discussions/5604; their findings, no code). Three of 13 recorded drives change: the C1 race in 127 of 227 pictures, the third course in
  40 of 65 and the seventh in 41 of 65. The others stay the same picture for picture, and all 13 take the same number of cycles. On the graphics card (NVIDIA, Vulkan) the C1 race and the seventh course change in the same places.
  One railing, far away on the third course, was striped and is now dark: the game itself puts another picture over the smallest copy of that texture, so a console should read the same. Not compared with one. All released versions have this fault.
- **Closing the game ends its compilers on Linux and macOS too** (`patches/stop-compilers.patch`, from my engine ps2nr by way of WRC II Extreme). Until now they could go on for a while and slow the computer. On Windows the
  EXE already did this.
- A clean-up that was ended by force left a small folder behind; the next start deletes it (from WRC II Extreme, 96eb32c).

## 2026-12-30 · Changes after 1.0.2

- **Windows: the first start asks where the game's files go, and an installation can be moved** (`packaging/GameFolder.cs`, from my port of The Fast and the Furious, 7339adb,
  bfea995 and aef3831). Before, everything went to `%LOCALAPPDATA%` on drive C without a question. An installation of 1.0.0 to 1.0.2 is found there and goes on unchanged. With `--data-dir`, as RecompLauncher
  starts the game, nothing changes. A finished build no longer depends on the folder of its compiler, so it stays valid after a move. `tests/windows_folder.py` tries all of it with a stand-in for the
  tools: the first start, later ones, moves on the same drive and to another, and moves that are cut off.
  Nothing moves while the game or its setup runs, also if only the game itself is left without its start script: Windows opens no running program for writing, so each one in the folder is asked.
- **Vulkan before the old shader compiler of Windows** (`patches/old-compiler-last.patch`, from my port of Rumble Racing, 6eae5f8). When Direct3D 12 does not start with the newer compiler DXC, or
  DXC is missing, the game took the old one, FXC. That needs many times as long, and its work is not kept for the next start. Now Vulkan comes first in these two cases. With DXC nothing changes.
- **Under Wine the setup works in a folder whose path has square brackets** (`CMakeBin()` in `packaging/Launcher.cs`, from my port of Rumble Racing, 56c21ec). CMake reads its own folder as a pattern and
  then finds no compiler: a rebuild in `New place [2]` stopped there with the real disc. Until now the program passed the folder's short name. On a real Windows that helps, as Rumble Racing measured on
  GitHub, so players were not affected; under Wine CMake gets the long name again. Now CMake runs from a copy in the temporary folder. `tests/windows_brackets.py` sets up in such a folder on GitHub's
  Windows, with the finished EXE, its real installer and after a real clean-up.
- **A setup that broke off in such a folder goes on** (`forget_old_places()` in `tools/build.py`, from my port of Rumble Racing, 559d0dd; the idea is from my port of WRC 3). Every start runs a copy of
  CMake of its own there, and the files of a build name the CMake that made them, so the next start stopped. Now it configures again and keeps what was compiled. That also helps where a package manager
  moves CMake with a new version. The first configuration already knows the game's translated code, so that its objects are not taken for leftovers. Rumble Racing has shown the repair on Linux, under
  Wine and on GitHub's Windows; here `tests/windows_brackets.py` breaks a build off twice and looks whether the finished objects stay, the game's own among them.
- **After the setup, what only the setup needed is deleted** (`tools/tidy.py`, from the same port, 3d87b95): the generated source, the objects and the runtime's source; on Windows also CMake, Ninja, the
  downloads and the parts of llvm-mingw for other processors. These go by an exact list with sizes and checksums, and a folder with one foreign file in it stays whole. The compiler stays, because the
  game compiles vector programs that turn up late. The game is ready before this begins, has to start once without the build's files, and otherwise gets them back. If it has to be compiled again,
  after an update for example, the Windows program says so and downloads about 115 MB again. Without a connection that
  fails, but the note about the missing tools stays, so an older version that is still finished goes on. A deleted plain copy of a raw disc image is made again without a new build. Both from my port of
  Rumble Racing (4bf516a). A finished setup now also deletes the folder of an earlier one that broke off; before, only finished builds of older versions went, and 285 MB stayed in a trial.
- **Tried with the real disc under Wine, finished EXE** (8b8a1f4, then e5b40b9): update over 1.0.2 in `%LOCALAPPDATA%`, clean-up, move to another drive, start there, and a damaged game that is compiled
  again in `New place [2]`. Card, keys and all quick saves (65 files) stayed the same byte for byte. Compiler and game take 464 MB, before about 1.4 GB. After the clean-up the game still compiled 37 vector
  programs that turned up late. Linux: the same update, 61 MB in the build. A small program stood in for PowerShell and took the tools from a local copy; the real installer ran on GitHub's Windows.
- **The analog triggers use their whole travel.** The game does nothing below a pressure of about 22 and takes everything from 97 as full,
  so a trigger was at full throttle after 40 % of its way. Its travel is now spread over 22 to 97, for accelerator and brake alike, also
  for a wheel's pedals (`patches/pad-pedal-range.patch`, from my Kaido Battle 2 port). Buttons and keys press as hard as before.
  Measured on Tsukuba's straight, each pressure held for 90 frames at about 88 km/h and then let go, with `tools/pilot.py pedals`:

  | Pressure | 0 | 20 | 22 | 41 | 60 | 78 | 97 | 255 |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | accelerator, km/h | 77.9 | 78.2 | 85.0 | 91.3 | 93.0 | 96.0 | 99.5 | 99.5 |
  | brake, km/h | 77.9 | 77.9 | 73.0 | 63.1 | 53.3 | 44.2 | 35.1 | 35.1 |

  A virtual controller confirms the other half, from the trigger to the pressure: half pressed gives 59, fully pressed 97, let go 0, both
  triggers at once 97 and 59. Nobody has driven with a real controller's triggers since this change.
- **On the Mac, the engine's threads wake each other.** Until now a thread without work slept for a millisecond and looked again, because
  the wake-up that Linux and Windows have was missing there (`patches/mac-wake.patch`). In the engine's own test, a part that consists
  almost only of handovers took 107 ms instead of 59,935 on macOS 15 and 165 ms instead of 55,988 on macOS 26, with the same results.
  These are GitHub's virtual Macs and a test made of waiting. How much the game gains on a real Mac, nobody has measured.
- **No wake-up gets lost.** The first run on GitHub's Macs reported some. The stress test counted wrongly: it took every long sleep for a
  loss, also when the virtual machine had only stopped the thread that delivers the work. A log of both sides showed 916 sleeps of over
  100 ms. Every one ended when that thread went on, and the sleeper was back within 2.6 ms. The test now goes by how a
  sleep ends: a woken thread that runs late returns before its limit, one that nobody woke sleeps until the limit
  (`patches/queue-stress-stopped-thread.patch`). On Linux, with a stand-in for Apple's calls, it caught three kinds of lost wake-ups put in
  on purpose and ignored stopped threads on both sides. On GitHub's macOS 15, macOS 26 and Windows it then passed every time, alone and as
  three copies at once. On macOS 26 a woken thread ran late three times, by up to 170 ms, which the former test would have called a loss.
- The Windows program of 1.0.2 passed its test on GitHub's Windows machine: an editor opened for `keys.ini` stays open when the game ends,
  and everything else ends with the EXE. My trial under Wine could not show the editor's part.

## 2026-12-30 · The finished files of 1.0.2

The whole check was done with the packages of ef9d860. After it came one more fix, for letters in folder names on Windows (e37d20b, [run
52686409222](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52686409222)). In those packages only `tools/desktop.py` and the Windows EXE differ, besides the build date
in the Linux description and 32 bytes of the Mac app's signature. All on Linux, the EXE under Wine.

With the files of ef9d860:

- Compared with the published 1.0.1, only what this version changes differs. The checksums are right, and all three systems carry the icon.
- The setup from an empty folder and the update over 1.0.1 both finish; the update removes the old compiled game. Memory card, keys and quick saves stay as they were. The old save leads into
  the garage as in 1.0.1 (75 of 75 pictures the same), and a quick save of 1.0.1 goes on in 1.0.2. It was made while the game was starting, so those pictures show little.
- A second start is refused while the first game runs, with `--direct` and with `--prepare`. All settings of the RecompLauncher profile start the game; tried without RecompLauncher.
- With the build of the updated installation, the race on Suzuka East and the drift battle give the pictures of the build I had checked before, 13 of 13, with the same cycle counts.
- Both installations show the game's first pictures in a window on the graphics card. No race was drawn on the card with these files.

With the files of e37d20b:

- The EXE accepts the real disc and refuses another game. In a folder named "José Ł Ж", with its output in a pipe, it did the whole setup, 162 vector programs included, and then ran
  300 pictures of the game without a window.
- Its last step, preparing the graphics card, failed under Wine: Direct3D 12 did not start with the newer shader compiler there, and Wine has no working old one. The setup said so and went on, as
  it should. On GitHub's Windows machine the graphics programs of this package compiled.
- The update over 1.0.1 finishes, and the game starts afterwards. Memory card, keys and quick saves stay as they were.

**The files to publish** come from d0b5d01 ([run 52720427559](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52720427559)). That commit only lets GitHub sign the files of a
release branch. Everything inside the packages is the same as in e37d20b, byte for byte. The Windows EXE itself differs in its build time and in the random number that the compiler gives each
build. The signature in `provenance.jsonl` names exactly these six files.

The Mac app was not started here. GitHub's Mac built it and ran the package check.

## 2026-12-29 · Changes after 1.0.1

**Setup that keeps talking, second start, closed setup** (from my ports of Battle Gear 3, 018888b and 85302f4, and the first WRC, e7a758f; the refusal comes from the TOCA
Race Driver ports, 8f30352).

- The setup counts the steps of the compiler, the vector programs and the pictures of the race that it plays unseen. After five seconds without news it reports the next
  step that is done. A first setup with the real disc from an empty folder, with two compile jobs and without a compiler cache, took 1,828 seconds on a busy server. The
  longest time without news was 31 seconds, while large files were compiled, and the progress never went back.
- A second start while the game runs waited without a word, on Windows for up to 30 minutes, because the start program holds the lock of the setup during the game. It now
  ends with "The game is already running" and code 3. Tried with the real game on Linux with `--direct`, `--prepare`, without options and without a memory card: refused
  after 0.2 to 0.3 seconds, the first game went on to its end, and the next start worked. Not tried on Windows, and I have not seen the message windows.
- Ended by force while it translated, compiled and prepared the vector programs, the setup left no program running after a second and a half, and the next one finished.
- On Windows the EXE ties everything it starts to itself. Under Wine, with a small program in place of the setup, that program went on when the former EXE was ended by force
  and ended together with the new one. `tests/windows_launcher.py` checks the same on GitHub's Windows machine. A game that is ended this way gets no time to finish a save.
- An editor that the player opened from the F1 menu with `keys.ini` stays open when the game ends by itself (from my ports of R: Racing Evolution, be22391, and Battle Gear 3,
  2947634). In 1.0.1 it could be closed with the game after a first start, with unsaved text.
  Under Wine this holds for `tools/together.py`, with the real Python for Windows. For the EXE my trial under Wine could not show it: the editor ended there with and
  without the change. The same lines passed on Windows 11 in the two other ports, and `tests/windows_launcher.py` checks them on GitHub.
- While the build tools are downloaded on Windows, the setup still shows no progress.
- **Letters in the folder's name stopped the setup on Windows** (from my port of Rumble Racing, 0f781df). Python read and printed in the old code page of Windows, while
  the translator names its files in UTF-8. So some letters in the path of the data folder, such as a user's name, stopped the setup: Ł on a Western Windows, the capital И
  on a Russian one. Now every part of the setup uses UTF-8. In the Rumble Racing port GitHub's Windows machine failed in such a folder before the change and passed
  after it. The package check of this game now builds in such a folder, too.

**A short way for the most frequent vector data commands** (`patches/vif-quick-commands.patch`, back again). It was left out of 1.0.1 because its test did not end on
GitHub's Mac. The test was only slow there: on macOS the engine's threads sleep for a millisecond whenever they wait for each other. With fewer lists on macOS it passes on
Linux, Windows and the Mac.

- At a race start the game sends about 46,000 of these commands a picture on Suzuka East, more than a third of them empty. Now a row of empty commands is read in one go, and
  two other frequent kinds are done in place. Counted on 2026-12-29, the whole game needs about 3 % fewer instructions on Suzuka East and a little over 2 % on the C1.
- `ps2vifquicktest` compares random command lists on both ways; it fails with each of four faults that I built in. `PS2_VIF_QUICK=0` switches the short way off.
- Both changes together, with the program and the vector programs of the finished setup: the whole races on the C1 and on Suzuka East give the same 33 pictures, cycle
  counts and nine minutes of sound as before.

**Less work for the I/O processor on the C1** (`patches/iop-held-blocks.patch`, new). The game's music driver does most of its work with interrupts switched off. When a
more important thread becomes ready meanwhile, the switch has to wait. The emulation then left its interpreter after every single instruction, about 16,000 times a picture
on the C1 and hardly ever on Suzuka. Now whole blocks run in this state, up to the next event. An instruction that can look at the time, reach the hardware or call the
kernel still runs alone.

- At the race start on the C1 the whole game needs 2.65 million instructions a picture less, about 3 %. On Suzuka nothing changes. These are counted instructions; no frame rate
  was measured.
- Five drives with and without the change: the whole races on the C1 and on Suzuka East, the drift battle, the garage and a drive in the rain. All 53 pictures compared,
  the cycle counts and 766 seconds of the sound chip's output are the same.
- `ps2iopheldtest` runs 150 random programs both ways and compares registers, memory, time and thread switches. It fails with each of five faults that I built in. It is
  part of the package check. `PS2_IOP_HOLD_BLOCKS=0` switches the change off.
- Checked on Linux only.

**Direct3D 12 with the older FXC shader compiler** (`patches/ps2-native-recomp-z-zzzzzzzzzzzzzzzzzz-scale-cache.patch`, changed). When Direct3D 12 falls back to FXC on
Windows, the start no longer compiles the shaders of resolutions that are not in use. The first change to another resolution by hand can then take longer. Auto keeps its
fast return to 1x. DXC, Vulkan and Metal do what they did before. Not yet tried with this game on Windows.

**Tried and not taken: a short way for the main processor's sums and products.** It gave the same bits and flags as the present code in 256 million comparisons, but games
use many round numbers, and those take the short way and the long one. At the race start on Suzuka East the thread needed 39.3 instead of 38.8 million instructions a picture.

## 2026-12-29 · Version 1.0.1

[Released](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v1.0.1) from 5c66b80.

**The game may not start from RecompLauncher on Windows: "[WinError 50] The request is not supported".** RecompLauncher starts the finished game with
`--direct`. The EXE then closes its own empty console, but the number of that console's input stayed behind and went on to Python. Python copies the input for
every program whose output it redirects, and Windows refuses a number that no longer belongs to an input. Players reported it for two of my other ports; this one had the
same start program. Now the EXE hands on an empty input, and every such start in the tools names one as well. Fix and tests come from my port of Kaido Battle 2,
where the old EXE fails with this error on GitHub's Windows Server 2022 and 2025 and the new one does not. Both tests run with every Windows build of the packages here. Nobody has
tried the whole way from RecompLauncher into this game on such a computer.

**Not in this version:** a short way for the most frequent vector data commands (commit 5cc24bb). Its test passes on Linux, but on GitHub's Mac it did not end within
120 seconds, and I don't know yet whether the test or the short way is the reason. It comes back when that is known.

**The finished files of 1.0.1**, from [run 52476942770](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52476942770), on Linux:

- Compared with the published 1.0.0, only the files that this version changes differ, in the packages for all three systems. The checksums are right.
- The Windows EXE accepts the real disc under Wine and refuses another game and a file that is no disc image. It was not used to play.
- A fresh setup and an update over 1.0.0 both finish; the update removes the old compiled game. Memory card, keys and 20 quick saves stay as they were. A quick save of
  1.0.0 loads in 1.0.1; from there on 50 of 50 pictures are the same as in a run from the start.
- With the build that the updated installation made, the whole race on Suzuka East and the drift battle give the pictures of the build I had checked before, 13 of
  13, with the same cycle counts. Nothing was compiled while driving.
- Sound: the builds that the setups of 1.0.0 and 1.0.1 made, from power-on over the menus into a time attack on the C1. In 10,200 pictures the emulated sound chip puts out
  169.9 seconds, 139 of them not silent. 1.0.0 and 1.0.1 give the same bytes and the same cycle count, and so does 1.0.0 run a second time. No other car drives there.
  The first 72 seconds of the race against five cars on Suzuka East, from the same saved start, also give the same bytes (compared after the release). Nobody listened.
- All settings of the RecompLauncher profile start the game. This was tried without RecompLauncher.
- Both installations show the game's first pictures in a window on the graphics card. The race itself was not drawn on the card with these files.


**All vector programs are ready before the first race** (`tools/vectors.py`, `patches/vu1-prepare-programs.patch`). The setup of 1.0.0 played three unseen
drives and compiled the 47 vector programs that they started. The first race on the C1, the first race on Suzuka East, the first drift battle and the
garage in Quest Mode each still compiled two more while playing. Until such a program is ready, the slow interpreter runs it, and the game can stutter. Now the setup
finds every place in the player's own boot program where a vector program can start, 162 of them, and compiles them all. One unseen drive is left; it shows
that the game runs with them. No address is written down. The search comes from my Kaido Battle 2 port, its method from my TOCA Race Driver ports, and the
patch from my port of The Fast and the Furious.

| | 1.0.0 | now |
| --- | --- | --- |
| Vector programs from the setup | 47 | 162 |
| Compiled later: race on the C1, race on Suzuka East, drift battle, garage | 2 each | 0 |
| Compiled later: a lap of the C1, nine other time attack courses, one drive in the rain | 0 | 0 |
| Processor time of this step | 441 s | 471 s |
| Size | 1.2 MB | 4.9 MB |

- With the old and the new programs, 199 of 199 pictures of these 15 drives are identical, and so are the cycle counts.
- A fresh setup with the new version took 28 minutes on a busy server with two compile jobs, 5 of them for the vector programs. The next start loaded all
  162, and the garage gave the same four pictures as 1.0.0.
- Not checked: races, drift battles and quest events other than these.
- **The setup counts what was made.** Its last check compared the programs loaded at the next start with the places it had asked for. The generator may leave
  a place to the interpreter, and then the setup would have said wrongly that not everything was prepared. With this disc all 162 compile, so nobody saw
  that message. Fix and test come from my port of Battle Gear 3; the test fails with the old code.

**Less work for the vector unit** (five patches at the end of `patches/order.txt`). The vector programs round toward zero, as the console does, and the
processor itself cleans up tiny numbers. Most of the checks around each result are no longer needed. Three patches are later changes of ps2-native-recomp by exoteric33 and
ripsnort, two come from my ports of The Fast and the Furious and WRC 3.

| Million instructions a picture at the race start, vector unit's thread | before | now |
| --- | --- | --- |
| Suzuka East | 37.1 | 32.9 |
| C1 | 31.8 | 27.8 |

- That is 11 to 13 % less for this thread and about 4 % less for the whole game. These are counted instructions; no frame rate was measured.
- In 15 drives (199 pictures) the cycle counts stay the same. 174 pictures differ in single pixels, mostly along edges and road markings; at worst 2122 of
  286720 pixels differ clearly. I looked at the six pictures that differ most: nothing is missing or in another place.
- Against the exact interpreter, in four short scenes: closer than before on the C1 and in the rain. On Suzuka East and in a drift battle slightly more
  pixels differ, but fewer of them clearly.
- The package check now runs the backend's tests for this rounding and this clean-up as well.
- Not taken: `vu1-exact-madd.patch` from my WRC ports adds exactly as the backend's interpreter does. The pictures then are almost the same as the
  interpreter's, but the thread needs 14 to 16 % more than before instead of less.
- Tried and not taken, because they save nothing in this game: `upstream-timer-wait.patch` (the game spends practically nothing on reading timers) and
  `upstream-decode-rows.patch` (as much picture data is decoded at the two race starts with it as without).

## 2026-12-28 · Version 1.0.0

[Run 52176900690](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52176900690) built the packages for Windows, Linux and macOS from
e0b2f75. I checked the finished files on Linux; the server was busy, so none of this says anything about speed.

- **Windows EXE, under Wine:** accepts the real disc and begins the setup; refuses another game and a file of zeros. Wine has no real PowerShell, so the
  setup ends there at the build tools.
- **Fresh setup** with only the programs of SteamOS, in a folder with spaces and brackets: finished, all 47 vector programs and the graphics card
  prepared. The build tools came from a copy.
- **Update over 0.1.2:** memory card, a `keys.ini` with one key of its own and 20 quick saves are the same files afterwards, and the compiled 0.1.2 is gone. F8 in
  1.0.0 loaded a quick save that F5 had made in 0.1.2, and showed the same scene. A saved game from the card gives the same picture as in 0.1.2 in 75 of 75
  places, a saved state of 0.1.2 in 50 of 50.
- **Settings:** the game started with every choice in the RecompLauncher profile, and with options but without `--disc`.
- **Keys**, with the `keys.ini` that 1.0.0 wrote itself: A, D and the left and right arrow keys each steer the right way. With the shift assist off, E went from
  third to fifth gear in two presses and Q back to fourth.
- **On the graphics card** (NVIDIA RTX 4000 SFF Ada, Vulkan) the fresh and the updated installation show the opening screens cleanly in a window.
- **Sound chip:** in one of my other ports a fault started engine sounds again up to 690 times a second. Not here: in the first 20 seconds of the race against five cars
  78 voices start, and no sound starts again within 50 ms.

## 2026-12-27 · Changes after 0.1.2, for 1.0.0

**Keys for driving** (`patches/driving-keys.patch`, from my Rally Evolved port with a table for this game). Up to 0.1.2 the brake was on B and the left mouse
button and the handbrake on R. I pressed each of the controller's buttons in a lap of the C1 and in the menus to see what it does: Cross
accelerates and chooses, Square brakes, Circle looks back, R2 is the handbrake, R3 changes the camera, L1 and R1 change gear with the shift assist off, Triangle
goes back in menus, Start pauses. L2, L3, Select, the right stick and up and down did nothing that I could see in a race. Then I pressed the new keys in a real
window (Linux, a virtual screen, software renderer): W, S, A, D, Space, B, C and Esc do in a race what the README says. The arrow
keys, E and Q followed in the finished version, see above. Esc is Triangle and Start together: it
pauses, goes on, leaves a submenu, and does nothing in the main menu. A `keys.ini` of 0.1.2 without
a change got the new keys; one with a single key of its own stayed as it was, byte for byte.

**A note how to leave the game** (`patches/start-hint.patch`, from the same port): "F1: menu and quit" stands over the first loading screen, clear of its text, and is gone
in the sixth second.

**A log line for slow seconds** (`patches/slow-seconds.patch`, from my Kaido Battle 2 port): it says how busy the processor was and how often the program waited for the
graphics card. Seen in the log of a run on a busy computer.

With these three the start of the game up to the first lap of the C1 gives the same pictures as before, 108 of 108, after the same number of processor cycles in the game.

**No empty console beside the game on Windows.** RecompLauncher starts the EXE without hiding its console, so an empty window
stood beside the game as long as it ran. Started with `--direct` and a console that nobody else uses, the EXE now lets go of
it and passes the messages and the exit code on. The setup, a double-click and a start from a terminal are as before. The
correction comes from my Wangan Midnight port. I tested old and new EXE under Wine, started by a program with a window of its own,
with a small program in the place of Python and the game: the old console was there each time I looked, the new one only for a
moment before the game's window. Messages and exit codes are the same. Not seen on a real Windows PC with this game.

**No hitch after a save.** About a second after a save the card file is written beside the running game. The copy of the
whole card for that was made within one picture, which could hold it up; now it is made in 32 parts over 32 pictures. The new form of `patches/ps2-native-recomp-z-card-write.patch` comes
from my WRC and Initial D ports, with their test for interrupted writes. I saved the C1 lap record with 0.1.2 and with the change:
the same picture in all 34 compared places and the same memory card, byte for byte, also when the game was ended in the middle of
the save and right after it. After a cold start with that card the record is there. The hitch itself I have not measured in
this game. The inputs are `tests/c1-lap.inputs.gz` before frame 29300, then `tests/save-record.inputs`.

**Controllers that SDL does not know.** Up to 0.1.2 a controller without a layout in SDL was ignored. Now it joins when a button
on it is pressed, with the usual layout. The change comes from my other PS2 ports, in the form of the Rumble Racing port
(`patches/pad-layout.patch`). The test program with virtual controllers passes in the classic layout (155 checks), with
racing triggers (157) and with a wheel (22); against the old window code 63 of the 155 checks fail. A recorded lap of the
C1 from power-on gives the same picture as 0.1.2 in all 161 compared places. No real controller was tried.

**The community's list of controllers.** A controller without a layout in SDL is now looked up in SDL_GameControllerDB first
(`third_party/gamecontrollerdb`, `patches/pad-list.patch`, from my Initial D port). SDL's own layouts and the player's changes come
first. The test presses every button, hat and axis of all 71 entries for 8BitDo controllers on Windows: 151 checks, none fails.
With a missing or a broken list the game runs and the controller gets the usual layout. Of several controllers of one model that
only the list knows, connected at the same time, only the first one joined. My Bomberman Kart port found and corrected this. The
test now plugs in two of them at once: 154 checks, none fails; without the correction one does.

**A controller that comes back** after an empty battery or a loose cable belongs to the same player as before
(`patches/pad-ports.patch`, from my Rumble Racing port). A message says whose controller is gone or back, and F1 has a page to swap
the controllers. With it the controller test has 180 checks in the classic layout and 182 with racing triggers, none fails. With all changes
of this section but the two about RecompLauncher, the save of the lap record and the cold start after it give the same pictures as 0.1.2 (34 of 34 and
108 of 108) and the same memory card. When the controller is pulled out in a race, the game now
opens its own pause menu within 20 pictures; up to 0.1.2 it was never told. In my test a virtual controller came back
200 pictures later, closed the menu with its first button and accelerated.

**A computer without a usable graphics card.** Where Windows offers only Microsoft's Basic Render Driver, a player of my Enthusia port
had a crash at the start, and this game took that driver in the same way. `patches/no-software-card.patch` from that port
passes over it. The software renderer draws, and a note over the picture names the cause for 12 seconds; the setup says it too.
I started the runner with a small test program, not with the game, on Linux: without a driver, with a software driver (lavapipe)
and with the same asked for by name the note comes; with `PS2_GPU_SOFTWARE_ADAPTER=1` that driver is taken, and a real card is used as before.
In the first form of the patch the note never went away; my Wangan Midnight port corrected that. With the correction I looked at the
window 90 times in 42 seconds: the note is there until 12 seconds after the start and then stays away. The package check now starts the runner as a player does, without choosing an API. It is **too slow to play** like that:
at a race start with six cars the software renderer needs about 735 million processor cycles for a picture (E-cores of an i5-13500,
300 pictures), so two cores at 1.7 GHz reach at best 5 pictures a second instead of 60. This is counted, not measured on such a computer.

**Preparing the graphics card on a Mac.** This step of the setup opened a window without a screen, where SDL offers no Metal, so it could never
work there; the setup said so and went on. Now it does without such a window, also from the Enthusia port. I have not run it on a Mac.

**A setup that goes on.** The setup prepares the vector programs with three unseen drives. When one of them failed or took longer than an hour,
for example on a slow computer, the whole setup failed, although the game was built. Now it goes on and says so, and the game compiles what is
missing while it runs, which can stutter. It stops only when the game does not draw one picture in software either. Found in my Wangan
Midnight port; the form comes from my port of The Fast and the Furious. Tested with a stand-in for the game (`tests/test_tools.py`), not on a slow computer.

**Options without a disc.** Up to 0.1.2 the packages stopped when they were started with options but without `--disc`, although a start without
options remembers the image. Now they take that one, and say what to do when there is none. From my Kaido Battle 2 port. Tested
with made-up discs, the Windows program under Wine; `tools/package.py` repeats the test on Windows.

## 2026-12-26 · Version 0.1.2

[Version 0.1.2](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v0.1.2) is out, built from c9de3a2. I tested exactly those files on
a Linux server before they were published:

- All checksums match. The packages for Windows, Linux and macOS carry the cover as their icon,
  and the Linux package the engine of this repository: 255 files with 96 patches.
- **Windows, under Wine:** the EXE accepts the real disc and goes on to the setup. It refuses another
  game, whose name it gives, and a file of zeros. The setup itself ends there for want of build tools.
- **A new installation** with only the programs that SteamOS has, in a data folder named `Racing Battle:
  C1 Grand Prix, a [2]`: the whole setup ran, and the build tools went to `~/.local/share/game-build-tools`.
  They came from a copy, so the download is still not tested in full.
- **The update** from 0.1.1 ran at the same time. Memory card and `keys.ini` stayed the same, byte for
  byte. The save looks the same in both versions (75 of 75 compared pictures), and a state saved by 0.1.1
  loads (50 of 50). The old compiled game is gone.
- Both setups took 50 minutes on a busy server that stops my work at times. Each has 47 vector
  programs and prepared the graphics card.
- Every setting of the launcher profile starts the game, and a wrong file is refused.
- Both installations played 900 pictures of the opening in a window and ended normally. I looked at
  pictures of the window: logos, notice and loading screen are right. On a virtual screen this ran
  far below full speed, as with the versions before, and says nothing about the speed on a real one.

I did not run the macOS packages with the game.

## 2026-12-26 · Linux systems without build tools, such as SteamOS

Up to 0.1.1 the setup stopped at once on a system without Clang and left no log. Now it fetches a fixed set of build tools
from conda-forge and checks each file's SHA-256. The three common files come from my port of
[Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage).

I set the finished AppImage up twice at the same time on a busy Linux server: once with only the programs that SteamOS has,
and once as usual.

| Check | Only SteamOS's programs | The server's own tools |
| --- | --- | --- |
| 0.1.1 | stops: "Clang (clang++) is missing" | works |
| Setup of this version | complete in 24 minutes, 47 vector programs | the same, and no build tools fetched |
| Headers of the server used in the build | none | |
| From power-on to driving on the C1, 6,200 frames | 62 of 62 compared pictures the same as in the other build | |

In a window on the graphics card, still with SteamOS's programs only, 2,306 frames of the opening ran, and the 23 pictures I
took of the window look right. I had planned 3,000 frames. Other work on the server stopped the game for two minutes, so
my time limit ended it.

**Folder names.** Two things went wrong in data folders with unusual names. CMake cannot work with build tools below a path that has
characters such as `:` `,` `[` in it; the tools then go to `~/.local/share/game-build-tools` instead. And with round brackets, an
apostrophe or `&` in the path, eight build steps of the engine stopped with a shell error, with any compiler;
`patches/any-folder.patch` corrects that and does not change the program. I tested both in the folders `Racing Battle: C1 Grand
Prix, a [2]` and `Racing Battle: it's (SD card) & [2], #1`: the tools were installed, the engine was configured and its own
build steps ran. The whole setup above ran in a folder with blanks in its name, before this change. Both corrections come from
[Initial D: Special Stage](https://github.com/PipeKnight/initial-d-special-stage).

Not tested: a real SteamOS, a Radeon card, and the download itself. The test took the same files from a copy.

## 2026-12-26 · The disc check of the Windows program

In three of my other ports the Windows program refused every right disc, because the file with the game's serial lies further
back on those discs than it looked. Here it lies near the start, at sector 346. I ran the published 0.1.1 EXE
itself under Wine with the real disc: it accepts the disc, goes on to the setup and refuses another disc. The setup ends there
because Wine cannot install the build tools.

The program now reads the disc's directory, as in [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3), and names
the disc it found instead. The package build on Windows tries this with made-up discs. Compiled with Wine's Mono, the
new code accepts the real disc and refuses that of another game. A real Windows PC is still untested.

## 2026-12-26 · Nothing goes on when the setup is ended

At its end the setup plays races unseen. A launcher that ended only the setup could leave that hidden
game running for minutes. Now everything the setup starts ends with it (`tools/together.py`, from my
port of WRC 3).

I tried it with the AppImage of this version on Linux. I ended the setup once by force and once in the
ordinary way while the hidden game was running, and five seconds later nothing was left. The next
setup finished with all 47 vector programs, and the game started. I did not try the old version for
comparison. A unit test covers the same with made-up programs. On a real Windows PC and a Mac
it is untested, and a launcher that ends only the Windows EXE still leaves the setup itself running.

## 2026-12-26 · Version 0.1.1

[Version 0.1.1](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v0.1.1) is out, built from 52b7dd8. I tested exactly those files on
Linux before they were published:

- All checksums match. The packages for Windows, Linux and macOS carry the cover as their icon,
  and the Linux package the engine of this repository: 255 files with 95 patches.
- The AppImage set the game up in an empty home folder and over an installed 0.1.0, both at the
  same time in 21 minutes on a busy server. Each has 47 vector programs and prepared the
  graphics card. The old compiled game is gone.
- Memory card and `keys.ini` from 0.1.0 stayed the same, byte for byte. Its save looks the same in
  both versions (75 of 75 compared pictures), and a state saved by 0.1.0 loads (50 of 50).
- Every setting of the launcher profile starts the game, and a wrong file is refused.
- Both installations played 900 pictures of the opening in a window and ended normally. I looked
  at pictures of the window: they show the logos.

One of these starts had to be repeated. Another program had stopped all my work on the server for
four minutes, so the first try ran into the time limit of my script before the first picture.

I did not run the Windows and macOS packages with the game.

## 2026-12-26 · Setting up over 0.1.0, and a window of normal size

The AppImage of the build before 0.1.1 (the same program code), on Linux:

| Check | Result |
| --- | --- |
| Engine files in the package against the repository | 255 files with 95 patches, no difference |
| Setup in an empty home folder and over an installed 0.1.0 | both finish; the old compiled game is gone |
| Memory card and `keys.ini` from 0.1.0 | the same, byte for byte |
| The save from that card in both versions, 4,500 pictures | 75 of 75 compared pictures the same |
| A state saved by 0.1.0, loaded by the new build | 50 of 50 compared pictures the same |
| Every setting that RecompLauncher offers | starts |

**A window of 1280x960 is slow on my test computer.** The opening ran at about 10 pictures a
second at 2x. The released 0.1.0 beside it, on the same cores, took 125.6 seconds for 1,200
pictures and the new build 126.9, and both showed the same scenes. So the new version does not
cause it. The computer has no monitor: its simulated screen is not connected to the graphics
card. In my project [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) the same computer gave about 17 pictures a second in a
window of normal size, and 60 in one of 320x240 or without a window. I have not repeated that
with this game, and the speed on a real monitor is not measured.

One run ended with a crash while the game was closing, because my test script had already
stopped the simulated screen. Closing the game with the screen still there ended normally.

## 2026-12-26 · A shorter black window at the first start

At the very first start the graphics driver compiles the game's shaders, and the window stays
black meanwhile. The setup now does this at its end: it runs two pictures without a window, and
the driver keeps the result. The step comes from my project
[Kaido Battle 2](https://github.com/PipeKnight/kaido-battle-2). Each run here began with an empty shader cache, on an NVIDIA card
under Linux, with the computer very busy:

| First start | Time until the second picture |
| --- | --- |
| Without the step | 28.6 and 49.2 seconds |
| After the step, which itself took 37 and 44 seconds | 6.5 and 6.0 seconds |

Without a usable card the setup says so and still finishes. I have not seen whether other drivers,
Windows and macOS keep the shaders. After a driver update the wait can come back once.

## 2026-12-26 · The game's textures change over too

When the game had [changed the way it uploads](#2026-12-25--when-the-game-changes-the-way-it-uploads), textures still went to the
card the slow way. My project [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) found this in two starts with the
real fault: races ran at 8.0 and 12.5 pictures a second, and at 70.3 and 59.8 with the new form
of `host-uploads.patch`. Now the textures change over as well, and slow textures alone are
enough to cause it. After a change the game uses up to 96 MB more memory.

I compared the pictures here with those of the usual way:

| Run | Same pictures |
| --- | --- |
| C1 at 1x and 2x, through ordinary memory from the start | 20 of 20 each |
| The opening at 1x and 2x, the same | 36 of 36 each |
| The opening at 1x, only textures slowed: changed over after 11 in a row | 36 of 36 |
| The opening at 1x, every second texture slowed: after 5 in a row | 36 of 36 |

I have not met the real fault in the textures of this game, and have not measured its speed after a change.

## 2026-12-26 · Triangle strips in blocks

The game sends almost everything on the track as triangle strips. `strip-blocks.patch` sets them up eight
triangles at a time instead of one by one. It comes from my projects
[The Fast and the Furious](https://github.com/PipeKnight/the-fast-and-the-furious) and WRC 4 and needs seven smaller patches. Four
of those are by ripsnort and Stilgear, from [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) (MIT).

The card has to get exactly the same shapes, so I compared the shape data of every frame and the
pictures with the blocks off and on:

| Scene | Scale | Frames with the same shapes | Same pictures | Shapes through blocks |
| --- | --- | --- | --- | --- |
| C1 race | 2x, 4x | 1,401 of 1,401 each | 70 of 70 each | 96 % |
| Start at Suzuka | 2x, 4x | 401 of 401 each | 20 of 20 each | 95 % |
| Replay | 2x, 4x | 601 of 601 each | 30 of 30 each | 83 %, 84 % |
| Drive in the rain, from power-on | 2x | 7,585 of 7,585 | 190 of 190 | 91 % |
| Drift event, from power-on | 2x | 7,584 of 7,584 | 190 of 190 | 94 % |
| C1 and Suzuka | 1x | 401 of 401 each | 20 of 20 each | 97 %, 95 % |

All of these scenes also read back pictures the game has just drawn. That matters: an earlier form of
the patch checked for this too early and changed motion blur above 1x, which showed in
[Enthusia Professional Racing](https://github.com/PipeKnight/enthusia-professional-racing). `ninja ps2striporder` tests that order. The
earlier form fails 3 of its 12 cases, this one none.

**What it brings.** On two slow cores the drawing thread needed 3.8 instead of 4.2 ms a picture at 1x,
and 4.6 instead of 5.2 ms at 2x. I measured that with the earlier form, while the computer was
busy with other work. The pictures a second did not change by more than they vary from run to run.

## 2026-12-25 · No sound driver, and full screen without a window manager

Three patches from my projects [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) and
[Enthusia Professional Racing](https://github.com/PipeKnight/enthusia-professional-racing), tested here on Linux:

- `sound-driver.patch`: where SDL finds no usable sound driver, 0.1.0 stops at once. The game now
  starts and plays 1,500 pictures of the opening without sound.
- `silent-clock.patch`: without a sound device a light scene could run a little too fast. Here it
  did not: the opening ran at 60.0 pictures a second before and after, so I have only seen that
  the patch does no harm.
- `fullscreen-guard.patch`: on X11 without a window manager, full screen now fills the display. Its
  test measures the real window with and without a window manager; I have not looked at the
  game itself in full screen.

The first two bring tests that the package check now runs.

## 2026-12-25 · Speed with the picture drawn straight to a window

The C1 start with six cars, 600 pictures a run, without a speed limit. The computer had
nothing else to do: slow cores of a Core i5-13500 and an NVIDIA RTX 4000 SFF Ada. 60 pictures
a second leave 16.7 ms.

| Scale | Cores | Pictures a second | Mean ms | Slowest 5 % | Slowest 1 % | Longest | Over 16.7 ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1x | 2 | 128 | 7.8 | 11.2 | 12.5 | 14.0 | 0 |
| 1x | 4 | 187 | 5.4 | 6.3 | 7.2 | 8.9 | 0 |
| 1x | 8 | 194 | 5.1 | 6.0 | 6.2 | 6.6 | 0 |
| 2x | 2 | 115 | 8.7 | 12.0 | 13.2 | 15.1 | 0 |
| 2x | 4 | 168 | 6.0 | 8.2 | 10.0 | 10.7 | 0 |
| 2x | 8 | 180 | 5.6 | 6.3 | 6.8 | 8.9 | 0 |
| 3x | 2 | 94 | 10.7 | 15.0 | 17.2 | 18.7 | 7 |
| 3x | 4 | 119 | 8.4 | 10.2 | 12.5 | 13.7 | 0 |
| 3x | 8 | 121 | 8.3 | 9.1 | 9.8 | 11.8 | 0 |
| 4x | 2 | 76 | 13.2 | 18.8 | 20.4 | 23.6 | 64 |
| 4x | 4 | 87 | 11.5 | 12.6 | 13.5 | 18.1 | 1 |
| 4x | 8 | 88 | 11.4 | 12.6 | 13.4 | 15.6 | 0 |

So in this scene four such cores keep 60 pictures a second up to 4x, apart from one picture in
600, and two keep it up to 2x.

**The card's own work** for a picture: 2.8 ms at 1x, 4.0 at 2x, 6.0 at 3x and 8.0 at 4x. This is
a fast card. One that needs twice as long would just miss 60 at 4x where a picture is heavy.

**Why these figures replace the older ones.** My earlier runs had no window. The program then
copies every picture back from the card, which players never do: at 1x on eight cores that gives
97 pictures a second instead of 194.

Limits: 10 seconds of one race start, one run each, in a window of 64x48 pixels, without sound.
A real screen adds a little work for the card. Suzuka, rain and replays have no such figures.

## 2026-12-25 · When the game changes the way it uploads

[The change of 24 December](#2026-12-24--a-game-that-slowed-to-03-pictures-a-second) looks at one copy of 1 MB or more.
That was both too eager and too lax:

- A single pause of the computer was enough. I stopped the running game 24 times for 0.4
  seconds each, and one stop during a copy made it change over. The pictures stayed the same.
- Slow small copies went unnoticed. In my project [Battle Gear 3](https://github.com/PipeKnight/battle-gear-3) the
  opening, with about 0.1 MB a picture, ran at 21.5 instead of 60 pictures a second in one of
  three starts.

**Now** every copy counts with the time it loses against 50 MB/s. The game changes over when two or
more slow copies in a row have lost 250 ms, or four or more within about a second have lost 500 ms
without the longest of them. The log says how near a run came to it.

| Run | Changed over after | Same pictures |
| --- | --- | --- |
| C1 at 4x, copies slowed to 2.3 MB/s | 2 in a row | 30 of 30 |
| C1 at 4x, every second copy slowed | 4 within a second | 30 of 30 |
| The opening at 1x, 0.1 MB each, slowed | 5 in a row | 36 of 36 |
| The opening at 1x, every second copy slowed | 10 within a second | 36 of 36 |
| C1 at 4x with 24 stops of 0.4 seconds | never | 30 of 30 |
| The opening, five busy programs on the same core | never | 36 of 36 |
| C1 at 4x, five busy programs on the same core, twice | never | 60 of 60 |

**What a change without need costs.** C1 at 4x, 1,000 pictures with loading, three pairs in turn:
27.2 seconds the usual way and 27.6 through ordinary memory. The usual way alone varied from
25.9 to 28.7 seconds. Those runs had no window, so a small cost could hide there.

**The real fault.** The form in 0.1.0 has met it in my project [Rumble Racing](https://github.com/PipeKnight/rumble-racing): two
of 14 starts were slow, with 2.0 MB in 878 ms and 2.5 MB in 1,584 ms. Both changed over at once and
went on, and the 38 pictures compared were the same as without the fault.

The new form most likely met it too, in one more run of C1 with a busy core. The first two copies
took 28 seconds together; the two repeats in the table had the same load and nothing like it. The
game changed over after the second copy, the other 598 were normal, and all 30 pictures were the
same. The driver had reported "can't alloc VA space for mapping" ten seconds before that run. That
alone proves nothing, as the message also came before runs without the fault.

## 2026-12-24 · Version 0.1.0

[Version 0.1.0](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v0.1.0) is out, built from 9a4a82c. I tested exactly
those files on Linux before they were published:

- All checksums match. The packages for Windows, Linux and macOS carry the cover as their
  icon and the runtime source I had tested.
- The AppImage set the game up from my disc in 17 minutes on a busy server, with 47 vector
  programs ready, and refused a wrong file.
- Every setting of the launcher profile starts the game, and saves lie where the profile
  says. The tarball holds the same files and starts the finished build.

I did not run the Windows and macOS packages with the game.

## 2026-12-24 · A game that slowed to 0.3 pictures a second

**What happened.** On Linux with an NVIDIA card some starts ran at about 0.3 pictures a
second until the game ended. I saw it six times in one evening, each time beside other
programs that used the card. 24 starts with the card to itself were normal, which at this
rate can still be luck.

**Where the time went.** In one slow start I recorded the copy: every picture needs 5 to
9 MB, which wgpu copies into the card's memory. That copy ran at 2.3 MB/s, one byte at a
time, instead of 1,200 MB/s or more. The kernel no longer tracked the memory type of that
mapping, so I think it was mapped uncached. The driver had reported "can't alloc VA space
for mapping" shortly before the slow starts. What makes it do this is not known. A
program of mine that only filled the card's window for the processor did not cause it.

**What the game does now.** `host-uploads.patch` times each large copy. If one takes 250 ms
or more at under 50 MB/s, the game says so in its log and sends the data through ordinary
memory from then on. The change was forced in the middle of a run on the C1 and on Suzuka:
70 of 70 and 32 of 32 pictures stayed the same at 4x. With this way from the start, C1 (70
pictures) and a drift battle (30) stayed the same too.

In 42 more starts beside other programs, half of them with this patch, the fault did not
come at all, although the driver gave its message once. So I have not yet seen the change
rescue a game from the real fault.

Only Linux with Vulkan does this. I have not looked for the fault on Windows or on
cards of other makers. My speed figures below start after the opening of the race, and none
of those runs was slow.

## 2026-12-24 · A longer setup, rain, and the cover as icon

**Setup.** The game sends small programs to the console's vector units. One that is not
compiled yet runs slowly at first. The setup played only a time attack, so the C1 race start
lacked 7 of them and the drift battle 16. It now also plays a solo drift event on Tsukuba and
a drive on a wet C1; 2 are left for each, and 2 for Suzuka. The whole setup took 20 minutes on a
busy server and needs about 390 MB.

**Rain.** Those runs showed the C1 in the rain for the first time, with headlights, spray
and wet asphalt. I saw nothing wrong in small pictures and have not looked closer.

**Icon.** The packages carry the game's cover; [ICON.md](../packaging/ICON.md) names its owners
and source.

## 2026-12-24 · Windows setup under Wine

I ran the steps behind the Windows launcher under Wine 9.0 on Linux, with the files inside
the Windows EXE and my own disc image. The packaged Python and Clang start, the right disc is
accepted and another game's disc is refused with a reason. The setup translated and
compiled the game and got its vector programs ready in 13 minutes on a busy server. The game then
opened a window on a virtual screen and showed its loading screen and opening notice; I
stopped it after about 670 frames, drawn in software and very slowly.

Two gaps remain. The launcher itself is a .NET program and stops under this Wine, which has
no Mono; GitHub's Windows machine tests it without game data. I also placed the downloads in
their folder myself, because Wine lacks the `curl.exe` that Windows has; the setup still
checked their checksums. It is not a test on a real Windows PC. The build was the one before the
longer setup.

## 2026-12-24 · Pedal pressure and the release build

**Pedals.** The game reads how hard Cross and Square are pressed. I held each at a fixed
pressure for 90 frames on Tsukuba's straight, starting at 76 km/h, and then let go
(a test hook that is not in this version). Speed in km/h after 87 frames:

| Pressure of 255 | 0, 20 | 24 | 40 | 60 | 80 | 96 | 100 to 255 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Accelerator | 65.9 | 73.1 | 78.3 | 84.7 | 91.0 | 91.7 | 91.9 |
| Brake | 65.9 | 60.0 | 51.6 | 41.7 | 31.4 | 23.0 | 22.6 |

Both react from about 24 and are full at about 97; after release the car rolls on. A
trigger therefore uses only the first 40 % of its travel for now. The measuring mode and a
range that spreads the pressure over the whole trigger come with a later version.

**Release build.** A manual start of the package workflow with a version builds the files
without "-dev", collects them with their checksums, attests where they come from and
verifies that. It publishes nothing. The version stands in `tools/package.py` only. The
launcher profile now lies at the top of the AppImage and the tarball too; RecompLauncher
does not read a copy that is only in the repository. [LAUNCHER.md](LAUNCHER.md) lists the
launcher features with their evidence.

## 2026-12-24 · Winning a drift battle

Quest Mode, day 1, DP battle on Tsukuba against the first of four rivals, Fairlady Z.
The game shows its film about the rules, starts the car rolling at 80 km/h and counts
points while the car slides through two marked sections. It stops counting when the car
leaves the road. The test driver won with 4,022 DP against the target of 4,000 in
0'35"237. The result pays 96,000 + 3,000 + 4,000 = 103,000 CP, which takes the account
from 73,000 to 176,000 CP, and the paddock then offers four of five attempts.

`tools/pilot.py drift` drives it. R2 is the handbrake, and the direction the car points in
lies at `0x635860`, so the driver can hold a slip angle: 22 degrees won, 30 and 38 degrees
spun or slid off. `tests/drift-battle.inputs` holds the pad input alone, from a checkpoint
in the event list. Replayed without the driver on a newer build it reaches the same score,
time and result. 26 of 32 captures are identical; the other six differ in at most 118
pixels, all but 46 of them by one level of 255. The newer build contains the texture
rounding fix, which would explain that; I did not test it separately.

## 2026-12-24 · Packages and the player's setup

The packaging of my Bomberman Kart port (f472002) now builds this game's packages, with
a setup, an entry program per system and `recomplauncher.json`. Checked on Linux from the
files that go into the packages:

- The packaged tools build and run a small made-up program, reuse its vector programs on
  the next start and pass the controller tests for the classic, racing trigger and wheel
  layouts.
- The setup refuses a wrong image, translates and compiles the game from the disc and
  plays unseen into the first time attack, which prepares 36 vector programs. That took
  about 11 minutes with four compile jobs on a busy server.
- The prepared game starts with every setting of the launcher file, for 150 frames each,
  without a real screen. Card and key settings are where the file says.

The first try stopped in the setup: without a memory card the game waits at a question,
so the race was never reached. The setup now uses a blank card of its own, which it
deletes afterwards.

[Run 51611054246](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/51611054246)
built the packages of all three systems from commit 79db297. Each entry program starts,
lists its options and refuses a wrong image; the packaged runtime builds and runs the
made-up program; the launcher file fits RecompLauncher's schema; and all packages hold
the same sources. A first run failed on Windows only: the icon was so large that Python
no longer recognised the program as an archive. It is smaller now, with a test.

[Run 51620716345](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/51620716345)
on 6f67eb3 corrects a fault the first one did not show: on Windows the setup would have
stopped before translating the game, because the small Python that players get does not
find a script's neighbours by itself. The Windows job now builds and runs the made-up
program with that same Python, and a unit test starts every packaged script that way.

Not checked yet: the launcher itself, and the game from a disc on Windows or macOS. Races use more vector programs than the setup prepares;
those are compiled while playing.

## 2026-12-24 · Speed on slow cores

**Out of date:** these runs copied every picture back from the card, so the times are too long. See
[the figures of 25 December](#2026-12-25--speed-with-the-picture-drawn-straight-to-a-window).

`tools/measure_race.py`, 600 frames of the race start on Suzuka East with six cars,
on the efficiency cores of an otherwise nearly idle Linux PC with a strong graphics
card. 60 frames a second leave 16.7 ms. All 12 runs ended in the same machine state
for their scale.

| Scale, cores | Mean | Median | 95 % | 99 % | Longest |
| --- | --- | --- | --- | --- | --- |
| 1x, eight | 12.5 | 12.5 | 14.2 | 14.6 | 15.7 |
| 1x, two | 12.8 | 12.8 | 14.6 | 19.4 | 24.5 |
| 2x, eight | 14.2 | 14.3 | 16.0 | 16.5 | 18.7 |
| 2x, two | 14.8 | 14.6 | 18.5 | 26.3 | 27.2 |

The long frames on two cores had no known cause at that time.

**The C1 start with six cars** (`--scene c1`), measured later the same day with the runner
the package itself builds, on the same cores and the same card. Two frame-by-frame passes
each; all runs ended in the same machine state for their scale.

| Scale, cores | Mean | 99 % | Longest |
| --- | --- | --- | --- |
| 1x, eight | 12.7 | 13.7 / 14.1 | 16.8 / 14.4 |
| 1x, two | 12.8 | 14.0 / 13.5 | 14.2 / 13.7 |
| 2x, eight | 12.7 | 15.7 / 15.4 | 16.0 / 16.1 |
| 2x, two | 14.0 | 15.7 / 14.9 | 15.9 / 15.7 |

One frame of 4,800 took longer than 16.7 ms. Two cores had no long frames here, so those
on Suzuka came most likely from other work on that computer; Suzuka was not measured
again. At 2x the margin is small: the longest frames leave less than 1 ms.

Limits: 600 frames of two race starts, without a window, a sound device or a weak graphics
card. Later parts of a race, rain and replays have not been measured. The build leaves out
a second picture SDL draws only where there is no screen (`no-sdl-picture.patch`, a test
aid that is off for players).

## 2026-12-24 · Winning a race on the C1

Quest Mode, day 2, RP battle on the outer C1: one lap from sixth and last on the
grid against five cars, with the car, tyres and money loaded from the memory card
after a cold boot. `tools/pilot.py` finished first after 5'52"949 with 72 of 100
RP left. The result lists 301,800 CP and the total goes from 121,000 to 422,000 CP
(again without the last hundreds). No missing code from the event list to the
result menu.

Two earlier attempts were lost. In the first the driver could not see the other
cars, ran into them and the game ended the battle when the RP reached zero. In the
second it was pinned against a wall. The driver now finds the six car records in
memory (0x14A0 bytes apart, the player's first), keeps to a free lane and slows
down behind a car it cannot pass. The fourth number of a course record is the full
width of the road, not half of it.

`tests/c1-race.inputs.gz` holds the pad input as rows of frame, buttons and stick,
from the local saved state on the grid.

## 2026-12-24 · Shared fixes and processor choice

Taken over from the sister projects: `held-textures.patch`, `live-sse41.patch`,
`texel-rounding.patch` and `state-version-message.patch`. `build-simd.patch` lets
the build choose AVX2, SSE4.1 or SSE2 for the PC that builds; `PS2_SIMD` forces
one. Compared on four scenes: power-on to the C1, 2,100 frames of the race start
on Suzuka East, its finish, and 260 frames of the start with full drawing.

| Builds | Pictures | Sound and saved machine |
| --- | --- | --- |
| before, and with everything except the texel fix | 246 of 246 identical | identical |
| AVX2 against SSE4.1 and against SSE2 | 246 of 246 identical each | identical |
| before, and with the texel fix | 180 of 246 identical | sound identical; saved machine identical, but for one pixel of picture memory in the scene with full drawing |

So the texel fix alone changes the picture, by at most 442 pixels a frame. It is
an improvement: PRESS START BUTTON on the title had ragged letters and is clean,
and stray pixels at the loading dot and at GO are gone.

**Broken lines on the graphics card.** The lower edge of the map frame came out
dotted. An earlier text here called it small print; that was wrong. The edge lies on
half a pixel, so every one of its pixels is decided by a tie, and small errors of the
card's division pushed some to the wrong side. `exact-lines.patch` computes lines in
whole sixteenths of a pixel, the same way in both renderers. Its test draws lines on
the card and in software: no holes and no differing pixel, against 221 holes and 419
differing pixels with the rounding fix used before. On the race start both renderers
now agree within 2 of 255 levels, except for a few single pixels (up to 36). The
software picture did not change: 246 of 246 captures in four scenes are identical,
with the same sound and saved state. Still open: a line whose length is not a whole
number of pixels can leave out one pixel, in both renderers alike.

**More shared fixes.** The same four scenes also stayed identical with
`vif-in-place.patch` (less copying of graphics data) and
`quick-load-version-notice.patch` (a refused quick save says why).

**Timing script.** `tools/measure_race.py` once compared runs that were not the
same: its frame-stamp run started without the accelerator held. That is fixed,
and 48 runs in four passes ended in the same saved machine for their scale.
The figures are above.

## 2026-12-24 · Money and car setup after a full restart

After the race on Suzuka East I changed the front tyres in Setting 1 from SM to
NORMAL, bought a helmet for 70,000 CP (191,000 to 121,000 CP) and saved through
the options. The game formatted the blank card and reported a successful save.

A new process booted from the disc with a copy of that card
(`tests/quest-restart.inputs`) and chose Continue. It shows day 2, 206 NP and
121,000 CP. The garage shows NORMAL front and SM rear tyres in Setting 1, and the
paddock shows N and SM. The menu for fitting car goods was greyed out before the
purchase and is open now; the helmet itself was not looked up in the list.

## 2026-12-24 · A race against five other cars

Quest Mode, field 1, RP battle: two laps of Suzuka East from sixth on the grid,
with all six cars on the course. `tools/pilot.py` drove with cross, square and
the left stick; it does not look out for other cars, was hit-penalised twice and
kept 96 of 100 RP. BATTLE FINISHED after 2'39"662, third; lap 1 took 1'22"767.
The result lists 20,000 CP and 1 NP for each of the three cars beaten, 38,400 CP
for the remaining RP and 118,400 CP in all, and the total goes from 73,000 to
191,000 CP. The day's result then shows 118,000 CP, so the game seems to drop the
last 400; not compared with a console. After that day 2 begins at the Quest home.
No missing code from the grid to the home screen.

`tests/suzuka-race.inputs` is the pad input of the race as rows of frame, buttons
and stick, from the local saved state on the grid. The centre line is 2,236 m
long, read with `tools/road.py`.

## 2026-12-24 · Quest Mode, first event

New Game: intro film, garage, a Nissan Fairlady Z Version ST for 4,927,000 of
5,000,000 CP, driving aids, then the C licence test: one lap of Tsukuba from the
pit lane. `tools/pilot.py` drove it in about 1'21 and the game reported ATTACK
FINISHED and "Obtained C Class License!", then opened the first battle field.

The driver now reads the car's position at `0x632480`, which stays fixed in
Challenge Mode and Quest Mode. `0x17C93C0` below is on the heap and moves.
Tsukuba's centre line is stored like the C1's with points every 2.5 m, 2,113 m.

## 2026-12-24 · A full lap of the C1

**Lap.** Challenge Mode, Time Attack, outer C1 course, dry, Lancer Evolution VIII
GSR, automatic gears. `tools/pilot.py` drove with cross, square and the left
stick only. Lap 1 was recorded as **5'21"443**, with sections at 0'46"266,
2'53"316 and 4'09"932 and the lap counter moving to 02/09. After retiring in
lap 2 the result screen shows 05:21:443 with NEW, and the next attempt lists it
as RECORD. The result also carries a HIT mark, so the game counted a contact.
The driving log shows no sudden loss of speed and at most 3.7 m from the centre
line; where the contact was is unknown. No run met missing code.

**Save and restart.** Leaving Challenge Mode offers to save. The blank card was
formatted by the game, which then reported a successful save. The card holds
`BISLPM-65897-SYS.00` with 5 files and passes the backend's card check. A cold
boot in a new process with a copy of that card shows RECORD 05'21'443 at the
start of the same course. Without a card the field is empty.

**Lap repeated in part.** After the change of the vector patch the driver ran the
first 2,000 frames again: same inputs, same cycle count, 33 of 33 identical
captures.

**Whole lap replayed from pad input alone.** `tests/c1-lap.inputs.gz` holds every
button and stick value from power-on. A cold boot with it, without the driver and
without reading game memory, gave the same 144,507,980,427 cycles over 29,400
frames and all 74 captures of the original lap. The last 1,260 frames up to and
over the finish line were run again with full drawing: 5'21"443 again, and the 4
captures both runs share are identical.

**Course line.** The game keeps the centre line in memory as 72-byte records
about 10 m apart. `tools/road.py` chains the sections to a closed loop of
13,182 m. The car's centre is at `0x17C93C0` in this mode.

**Stick.** Up to 32 units from the centre have no effect. The car starts to turn
about half a second after the stick moves.

**Vector packets.** The game changes the last vertex of a strip right after
`XGKICK`, and the backend read the packet too early. `vu-kick-store.patch` from
Kaido Battle 2 (c3233b3) fixes that. On one saved state on the C1, 0.5–1 % of the
pixels change: without a patch a bright wedge lies along the guard rail, with it
the rail is evenly lit. In a close-up of one car about 150 pixels change and the
body is whole. Compiled and interpreted vector code give identical pictures in
both scenes. It replaced `vu-deferred-kick.patch`, which removes body panels in
Kaido's showroom; in these two scenes both patches give the same picture.

**Test switch.** `PS2_TEST_DRAW_EVERY=60` draws only around captures. On 2,000
frames of the C1 the inputs, the cycle count and all 33 captures were identical
to a full run, in 70 seconds and not 9.5 minutes. It is inactive without the
variable. Cross-fades that blend in an older picture come out wrong with it: a
camera change in the car view showed coloured noise, and a clean fade with full
drawing.

**Not seen at that point:** opponents, Quest Mode, a drift event, replays, the graphics
card renderer, sound, other cars and courses, rain.

**Code boundary.** Builds before and after the corrected code range gave 70 of
70 identical captures up to the start of the lap.

## 2026-12-23 · Boots, menus work, first drive on the C1

Headless Linux runner, software renderer, interpreted vector code. Every
statement below is from captures in `local/runs/`.

**Disc.** `SLPM-65897` v1.03, NTSC. The image has 3,966,763,008 bytes, SHA-256
`f3aa1986290047c969f616a408121f7053dc6513d57f7ef2a46362d87abb17c1`. The boot
program is `SLPM_658.97`, SHA-256 `b1ad3268…2befb87`, with 16 IOP modules. It
is the only EE program and there is no language selector. The last 21 MB after
the last file are padding (14 non-zero bytes). Not compared with a published
dump database.

**Translation.** 1,135 extra entry points, 926,491 instructions, 8,025
functions, 79,588 entries. The program is one segment without symbols. Main
code ends at `0x48DBEC`. The C++ start-up constructors sit behind the data at
`0x564A00`–`0x566FF0` and are reached only through a table of 65 pointers at
`0x566FF0`. Without them the first boot stopped at `0x00564A00` before frame 1.
`tools/entries.py` adds them.

The translator reports 10,747 rejected seeds. These are pointers into the data
between the two code ranges, which it tests and turns down. Two unsupported
instructions remain (`tlbwi` at `0x499FD0` and `0x49A034`). They are in a
kernel patch stored in the data section, and no run has reached them there.

**Seen, with no missing code in any run:** Genki logos, legal screens, opening
movie, title, main menu, Challenge Mode, brand, car and colour selection,
Challenge home, course and weather selection, paddock, loading, rolling start,
countdown and HUD on the outer C1 course in a Lancer Evolution VIII.

**Not seen at that point:** a finished lap, opponents, Quest Mode, a drift event, saving,
replays, the graphics card renderer, sound.

## Reproduce

```sh
python3 tools/backend.py local/backend
GT4_SCRIPTS=.../gt4/scripts tools/build.sh DISC.iso
python3 tools/probe.py local/backend/build/native-rbc1/ps2run DISC.iso \
  local/backend/games/rbc1 local/runs/NAME --frames 6200 --every 40 --inputs tests/c1-start.inputs
```
