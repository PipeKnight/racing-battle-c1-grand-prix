# Acceptance

Open unless ticked. Evidence is in [STATUS.md](STATUS.md). What a person has to judge
is listed in [HAND-TEST.md](HAND-TEST.md).

- [x] Disc identified: boot program, revision, video mode, modules, SHA-256
- [x] Translation: every kind of rejected seed and unsupported instruction explained, no missing code in any run
- [ ] Boot to the title screen, with repeatable capture hashes
- [x] C1 time attack: lap counting, sections and recorded time
- [x] Race against five opponents on Suzuka East: finish and result
- [x] C1 race against opponents: finish and result
- [x] Drift event: scoring and result
- [x] Time attack record survives a restart from the memory card
- [x] Car setup and money survive a restart from the memory card
- [ ] Picture at 1× and higher scales; chase, bumper and mirror views
- [ ] Sound during a race, without gaps
- [x] Throttle and brake follow the pressure, from first reaction to full, in the game
- [ ] A real controller: classic layout and racing triggers
- [x] Windows x64, Linux x64 and macOS arm64 packages from one commit
      ([run 52949248800](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52949248800), 5651024, released as [1.0.3](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v1.0.3);
      [run 52720427559](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52720427559), d0b5d01, version 1.0.2;
      [run 52476942770](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52476942770), 5c66b80, released as [1.0.1](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v1.0.1);
      [run 52176900690](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/52176900690), e0b2f75, version 1.0.0;
      [run 51954010612](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/51954010612), c9de3a2, released as [0.1.2](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v0.1.2);
      [run 51892858094](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/51892858094), 52b7dd8, released as [0.1.1](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v0.1.1);
      [run 51666954310](https://github.com/PipeKnight/racing-battle-c1-grand-prix/actions/runs/51666954310), 9a4a82c, released as [0.1.0](https://github.com/PipeKnight/racing-battle-c1-grand-prix/releases/tag/v0.1.0))
- [x] Setup on Linux with only SteamOS's programs, up to a picture
- [ ] Setup on a real SteamOS, and the download of its build tools in full
- [x] The Windows EXE itself accepts the real disc and refuses another one, under Wine (0.1.1, 0.1.2, 1.0.0, 1.0.1, 1.0.2 and 1.0.3)
- [x] Updates from 0.1.0 to 0.1.1, from 0.1.1 to 0.1.2, from 0.1.2 to 1.0.0, from 1.0.0 to 1.0.1, from 1.0.1 to 1.0.2 and from 1.0.2 to 1.0.3 on Linux: memory card, keys and a saved state kept
- [ ] Setup from a disc and first start on a real Windows PC and a real Mac
- [ ] The profile used through RecompLauncher itself; [its features](LAUNCHER.md) are tested without it
- [ ] RecompLauncher: 4 of 4 features on the Developer Hub card (2026-12-26: 3 of 4, "Straight to Game" is missing, see [LAUNCHER.md](LAUNCHER.md))
- [x] The cover as icon in the finished packages
- [ ] The very slow copies seen on Linux with NVIDIA looked for on Windows and on cards of other makers
- [ ] The test by hand
