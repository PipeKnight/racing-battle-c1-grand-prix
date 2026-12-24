"""Time a race start with the full field of six cars on Suzuka East, unpaced and without pictures.

    python3 -B tools/measure_race.py [--gs vulkan] [--cpus 12-19 --cpus 12-13] [--build local/backend/build/native-rbc1]

Resumes a local checkpoint on the grid and replays recorded pad input. Runs before the first timed one are not counted; they are
repeated until every vector program is compiled. After that a run that had to compile one stops the script. "mean" is the
runtime's own PS2_TIME figure. The percentiles come from one extra run in which this script takes the time at every video frame;
that costs a little and is only comparable with itself. 60 frames a second need 16.7 ms. No window, scaling or sound device is
involved, so a real game has more to do. Nothing here is evidence unless the cores and the graphics card are otherwise idle; the
load average is printed for that reason. The method is that of Enthusia Professional Racing's script of the same name.
"""
import argparse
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


def run(args, cpus, stamps=False, warm=False):
    last = args.first + args.frames
    with tempfile.TemporaryDirectory(dir=ROOT / "local") as folder:
        folder = Path(folder)
        command = [args.build / "ps2run", "--disc", GAME / "disc.iso", "--game-dir", GAME, "--memcard", folder / "card.ps2",
                   "--no-record", "--rtc", "1700000000", "--load-state", args.state, "--frames", last + 5,
                   "--misses", folder / "misses.txt"]
        env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
        env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(GAME / "vu-live"), PS2_VU_CXX=shutil.which("clang++") or "",
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        if warm:  # wait for every vector program instead of going on without it
            env["PS2_VU_LIVE_DRAIN"] = "1"
        env.update({"PS2_GS": "software"} if args.gs == "software" else {"PS2_GS": "gpu", "PS2_GPU_BACKEND": "vulkan"})
        rows = [tuple(map(int, line.split())) for line in args.inputs.read_text().splitlines()]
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
        log = folder / "log.txt"
        with log.open("wb") as out:
            runner = subprocess.Popen([*map(str, ["taskset", "-c", cpus, *command])], cwd=folder, env=env,
                                      stdout=out, stderr=subprocess.STDOUT)
            times, pad = {}, {frame: struct.pack("<HBB", buttons, stick, 0) for frame, buttons, stick in rows}
            held = struct.pack("<HBB", 0, 128, 0)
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
                raise SystemExit(f"A run took more than {args.limit} s; the lines above are complete") from None
        text = log.read_text(errors="replace")
    cycles = re.search(r"\[ee\] stopped after \d+ frames, (\d+) cycles: frame limit reached", text)
    if not cycles:
        raise SystemExit(f"Unexpected halt\n{text[-800:]}")
    if stamps:
        steps = sorted((times[f + 1] - times[f]) * 1000 for f in range(args.first, last) if f in times and f + 1 in times)
        if len(steps) != args.frames:
            raise SystemExit(f"Frames are missing\n{text[-800:]}")
        result = [steps[int(len(steps) * share)] for share in (0.5, 0.95, 0.99)] + [steps[-1]]
    else:
        took = re.search(r"\[time\] frames .*?: ([\d.]+) ms", text)
        if not took:
            raise SystemExit(f"No time line\n{text[-800:]}")
        result = float(took[1])
    return result, "new vector programs compiled" in text, int(cycles[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--gs", choices=("software", "vulkan"), default="vulkan")
    parser.add_argument("--cpus", action="append", help="cores for taskset; may be given more than once")
    parser.add_argument("--first", type=int, default=17300, help="first frame timed")
    parser.add_argument("--frames", type=int, default=600)
    parser.add_argument("--repeat", type=int, default=2)
    parser.add_argument("--limit", type=int, default=120, help="seconds before a run is stopped")
    parser.add_argument("--state", type=lambda p: Path(p).resolve(strict=True), default=ROOT / "local/keep/suzuka-start.state")
    parser.add_argument("--inputs", type=Path, default=ROOT / "tests/suzuka-race.inputs", help="rows of FRAME BUTTONS STICK")
    parser.add_argument("--build", type=lambda p: Path(p).resolve(strict=True), default=ROOT / "local/backend/build/native-rbc1")
    args = parser.parse_args()
    cores = args.cpus or ["12-19", "12-13"]
    began = time.monotonic()
    print(f"{args.build.name}, {args.gs}, {args.frames} frames per run, load average before {os.getloadavg()[0]:.1f}", flush=True)
    for _ in range(4):
        if not run(args, cores[0], warm=True)[1]:
            break
    else:
        raise SystemExit("Vector programs are still being compiled after four warm-up runs")
    for cpus in cores:
        runs = [run(args, cpus) for _ in range(args.repeat)]
        frames = run(args, cpus, stamps=True)
        if any(compiled for _, compiled, _ in [*runs, frames]):
            raise SystemExit("A vector program was compiled during a timed run; run the script again")
        if len({cycles for _, _, cycles in [*runs, frames]}) != 1:
            raise SystemExit("The runs ended on different cycle counts, so they did not do the same work")
        print(f"Suzuka East start, cores {cpus}: mean {' '.join(f'{ms:.2f}' for ms, _, _ in runs)} ms per frame | "
              "50 % {:.1f}, 95 % {:.1f}, 99 % {:.1f}, longest {:.1f} ms".format(*frames[0]) + f" | {runs[0][2]} cycles", flush=True)
    print(f"{time.monotonic() - began:.0f} s in all, load average after {os.getloadavg()[0]:.1f}")


if __name__ == "__main__":
    main()
