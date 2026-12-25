"""Time a race start with the full field of six cars on Suzuka East or the C1, unpaced and without pictures.

    python3 -B tools/measure_race.py [--scene c1] [--gs vulkan] [--cpus 12-19 --cpus 12-13] [--build local/backend/build/native-rbc1]

Resumes a local checkpoint on the grid and replays recorded pad input, at 1x and 2x scale. Runs before the first timed one are not
counted; they are repeated until every vector program is compiled. Every run prints its line at once, and local/measure/ keeps a
copy with the runner's own output. After the timed frames each run saves the machine: a different state from the first run of the
same scale means different work, and a vector program compiled during a timed run spoils its figure. The script goes on in both
cases, says so and ends with an error. "mean" is the runtime's own PS2_TIME figure. The percentiles come from extra runs in which this script takes the time at every video frame;
that costs a little and is only comparable with itself. Those runs also name their slowest frames: the same ones each time point at
the game's own work, others at the computer. 60 frames a second need 16.7 ms. No window, scaling or sound device is
involved, so a real game has more to do. Nothing here is evidence unless the cores and the graphics card are otherwise idle; the
load average is printed for that reason. The method is that of Enthusia Professional Racing's script of the same name.
"""
import argparse
import gzip
import hashlib
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "local/backend/games/rbc1"
# name: (checkpoint on the grid, recorded pad, first frame timed)
SCENES = {"suzuka": ("local/keep/suzuka-start.state", "tests/suzuka-race.inputs", 17300), "c1": ("local/keep/c1-start.state", "tests/c1-race.inputs.gz", 6000)}


def run(args, scale, cpus, stamps=False, warm=False, extra=None):
    last = args.first + args.frames
    with tempfile.TemporaryDirectory(dir=args.temp) as folder:
        folder = Path(folder)
        command = [args.build / "ps2run", "--disc", GAME / "disc.iso", "--game-dir", GAME, "--memcard", folder / "card.ps2",
                   "--no-record", "--rtc", "1700000000", "--load-state", args.state, "--frames", last + 5,
                   "--misses", folder / "misses.txt", "--save-state", f"{last + 3}:{folder / 'end.state'}"]
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(GAME / "vu-live"), PS2_VU_CXX=shutil.which("clang++") or "",
                   PS2_SCALE=str(scale), PS2_NO_SDL_PICTURE="1", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if warm:  # wait for every vector program instead of going on without it
            env["PS2_VU_LIVE_DRAIN"] = "1"
        env.update({"PS2_GS": "software"} if args.gs == "software" else {"PS2_GS": "gpu", "PS2_GPU_BACKEND": "vulkan"})
        data = args.inputs.read_bytes()
        rows = [tuple(map(int, line.split())) for line in (gzip.decompress(data) if args.inputs.suffix == ".gz" else data).decode().splitlines()]
        rows = [row for row in rows if row[0] <= last + 5]
        for (frame, buttons, stick), end in zip(rows, [row[0] for row in rows[1:]] + [last + 6]) if not stamps else ():
            command += ["--axis", f"{frame}:lx:{stick}:{end - frame}"]
            for bit, name in ((12, "triangle"), (14, "cross"), (15, "square")):
                if buttons >> bit & 1:
                    command += ["--press", f"{frame}:{name}:{end - frame}"]
        if stamps:
            os.mkfifo(folder / "commands")
            os.mkfifo(folder / "replies")
            env["PS2_DRIVE"] = f"{folder / 'commands'},{folder / 'replies'}"
        else:
            env["PS2_TIME"] = f"{args.first},{args.frames}"
        env.update(extra or {})
        log = folder / "log.txt"
        with log.open("wb") as out:
            runner = subprocess.Popen([*map(str, ["taskset", "-c", cpus, *command])], cwd=folder, env=env,
                                      stdout=out, stderr=subprocess.STDOUT)
            times, pad = {}, {frame: struct.pack("<HBB", buttons, stick, 0) for frame, buttons, stick in rows}
            held = struct.pack("<HBB", *rows[0][1:], 0)  # the first row is in force before the checkpoint
            if stamps:
                with open(folder / "commands", "wb", 0) as commands, open(folder / "replies", "rb") as replies:
                    while len(header := replies.read(8)) == 8:
                        frame = struct.unpack("<Q", header)[0]
                        times[frame] = time.perf_counter()
                        held = pad.get(frame, held)
                        commands.write(b"G" + held)
            try:
                runner.wait(args.limit)
            except subprocess.TimeoutExpired:
                runner.kill()
                tail = log.read_text(errors="replace")[-1500:]
                raise SystemExit(f"{tail}\nA run took more than {args.limit} s; its last output is above, the lines before it are complete") from None
        text = log.read_text(errors="replace")
        state = hashlib.sha256((folder / "end.state").read_bytes()).hexdigest()[:12] if (folder / "end.state").exists() else "none"
    args.raw.write(f"\n===== {scale}x, cores {cpus}, {'warm-up' if warm else 'stamps' if stamps else 'timed'}, state {state}\n{text}")
    args.raw.flush()
    cycles = re.search(r"\[ee\] stopped after \d+ frames, (\d+) cycles: frame limit reached", text)
    if not cycles:
        raise SystemExit(f"Unexpected halt\n{text[-800:]}")
    if stamps:
        took = {f: (times[f + 1] - times[f]) * 1000 for f in range(args.first, last) if f in times and f + 1 in times}
        if len(took) != args.frames:
            raise SystemExit(f"Frames are missing\n{text[-800:]}")
        args.raw.write("ms per frame: " + " ".join(f"{f}:{ms:.1f}" for f, ms in took.items()) + "\n")
        steps, slow = sorted(took.values()), sorted(took, key=took.get)[-6:]
        result = [steps[int(len(steps) * share)] for share in (0.5, 0.95, 0.99)] + [steps[-1], ", ".join(map(str, sorted(slow)))]
    else:
        took = re.search(r"\[time\] frames .*?: ([\d.]+) ms", text)
        if not took:
            raise SystemExit(f"No time line\n{text[-800:]}")
        result = float(took[1])
    return result, "new vector programs compiled" in text, int(cycles[1]), state


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--gs", choices=("software", "vulkan"), default="vulkan")
    parser.add_argument("--cpus", action="append", help="cores for taskset; may be given more than once")
    parser.add_argument("--scale", type=int, action="append", help="may be given more than once; 1 and 2 if left out")
    parser.add_argument("--scene", choices=SCENES, default="suzuka", help="sets --state, --inputs and --first")
    parser.add_argument("--first", type=int, help="first frame timed")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--limit", type=int, default=120, help="seconds before a run is stopped")
    parser.add_argument("--temp", type=Path, default=ROOT / "local", help="folder for what a run writes")
    parser.add_argument("--state", type=lambda p: Path(p).resolve(strict=True))
    parser.add_argument("--inputs", type=Path, help="rows of FRAME BUTTONS STICK")
    parser.add_argument("--build", type=lambda p: Path(p).resolve(strict=True), default=ROOT / "local/backend/build/native-rbc1")
    args = parser.parse_args()
    state, inputs, first = SCENES[args.scene]
    args.state, args.inputs, args.first = args.state or (ROOT / state).resolve(strict=True), args.inputs or ROOT / inputs, args.first or first
    cores = args.cpus or ["12-19", "12-13"]
    began, spoiled = time.monotonic(), []
    folder = ROOT / "local/measure"
    folder.mkdir(exist_ok=True)
    name = folder / time.strftime("%Y%m%d-%H%M%S.txt")

    def say(line):
        print(line, flush=True)
        args.raw.write(line + "\n")
        args.raw.flush()

    with name.open("w") as args.raw:
        say(f"{args.build.name}, {args.gs}, {args.frames} frames per run, load average before {os.getloadavg()[0]:.1f}, raw output {name.relative_to(ROOT)}")
        for scale in args.scale or [1, 2]:
            for _ in range(4):
                if not run(args, scale, cores[0], warm=True)[1]:
                    break
            else:
                raise SystemExit("Vector programs are still being compiled after four warm-up runs")
            first = None
            for cpus in cores:
                for number in range(args.repeat + 2):
                    stamps = number >= args.repeat
                    result, compiled, cycles, state = run(args, scale, cpus, stamps=stamps)
                    first = first or state
                    fault = "; A VECTOR PROGRAM WAS COMPILED" * compiled + "; DIFFERENT STATE" * (state != first or state == "none")
                    figure = "50 % {:.1f}, 95 % {:.1f}, 99 % {:.1f}, longest {:.1f} ms, slowest frames {}".format(*result) if stamps else f"mean {result:.2f} ms per frame"
                    say(f"{args.scene} start, {scale}x, cores {cpus}: {figure} | {cycles} cycles, state {state}{fault}")
                    if fault:
                        spoiled.append(fault)
        say(f"{time.monotonic() - began:.0f} s in all, load average after {os.getloadavg()[0]:.1f}, " +
            (f"{len(spoiled)} RUNS SPOILED" if spoiled else "every run ended in the same state"))
    if spoiled:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
