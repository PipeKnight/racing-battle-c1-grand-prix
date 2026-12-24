# Racing Battle: C1 Grand Prix — static recompilation

Early work on a native port of *Racing Battle: C1 Grand Prix* (Genki, 2005,
Japan, `SLPM-65897`). It boots, the menus work and a
car can be driven on the C1 course. A complete lap
has been recorded and saved. Races against five cars on Suzuka East and
on the C1 have been driven to their results by a test program. Nobody has played it with a
window, sound device and controller yet, and there is no download. See
[status](docs/STATUS.md) and [acceptance](docs/ACCEPTANCE.md).

You will need your own disc image. Game files, generated code, saves and
captures stay in `local/`, outside Git.

The port uses [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/157e1781de61c1b338986a8f6350024838c048f1)
with the patches in [patches/order.txt](patches/order.txt).

```sh
python3 tools/backend.py local/backend
python3 tools/inspect_disc.py local/backend DISC.iso --hash-image
python3 -m unittest discover -s tests
```

[Findings from the other Genki ports](docs/genki-findings.md) lists what to try first.
