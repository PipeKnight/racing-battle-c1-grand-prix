"""Deterministic bounded run: fixed clock, scripted pad, captures and SHA-256 list.

Fails if the guest halts early, reaches untranslated code or draws only uniform
pictures. The software renderer is the default so that captures do not depend on
a GPU driver.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from disc import LATE_COUNT  # noqa: E402
import view  # noqa: E402

CLOCK = "1700000000"


def summarize(folder, frames, allow_misses=False):
    log = (folder / "run.log").read_text(errors="replace")
    stop = re.search(r"\[ee\] stopped after (\d+) frames, (\d+) cycles: ([^\r\n]+)", log)
    if not stop or int(stop[1]) != frames or stop[3] != "frame limit reached":
        raise SystemExit(f"Unexpected halt: {stop[0] if stop else 'no stop line'}; see {folder / 'run.log'}")
    misses = (folder / "misses.txt")
    count = len(set(misses.read_text().split())) if misses.exists() else 0
    if count and not allow_misses:
        raise SystemExit(f"{count} untranslated entries; see {misses}")
    lines, varied = [], 0
    for path in sorted(folder.glob("frame_*.ppm")):
        data = path.read_bytes()
        head = re.match(rb"P6\n(\d+) (\d+)\n255\n", data)
        if not head or len(data) - head.end() != 3 * int(head[1]) * int(head[2]):
            raise SystemExit(f"Invalid capture {path.name}")
        pixels = data[head.end():]
        varied += pixels != pixels[:3] * (len(pixels) // 3)
        lines.append(f"{hashlib.sha256(data).hexdigest()}  {path.name}\n")
    (folder / "SHA256SUMS").write_text("".join(lines))
    print(f"{frames} frames, {stop[2]} cycles, {len(lines)} captures ({varied} non-uniform), {count} misses")
    if lines and not varied:
        raise SystemExit("Every capture is a single colour")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", type=Path)
    parser.add_argument("iso", type=Path)
    parser.add_argument("game", type=Path, help="prepared game folder")
    parser.add_argument("out", type=Path, help="new output folder")
    parser.add_argument("--frames", type=int, required=True)
    parser.add_argument("--inputs", type=Path, help="text file of FRAME:BUTTON:HOLD or FRAME:AXIS:VALUE:HOLD")
    parser.add_argument("--at", type=int, nargs="*", default=[])
    parser.add_argument("--every", type=int)
    parser.add_argument("--card", type=Path, help="copy this memory card into the run")
    parser.add_argument("--load-state", type=Path)
    parser.add_argument("--save-state", help="FRAME:FILE, passed to the runner")
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--allow-misses", action="store_true")
    parser.add_argument("--renderer", default="software", choices=("software", "gpu"))
    parser.add_argument("--pilot", help="arguments for tools/pilot.py, which sets the pad through the PS2_DRIVE hook")
    parser.add_argument("--timeout", type=int, default=2400)
    parser.add_argument("--compiled", action="store_true", help="compile vector programs in the software renderer too")
    parser.add_argument("--format", choices=("4:3", "16:9"), help="write the numbers of this picture format as tools/desktop.py does; default: write none")
    parser.add_argument("--set", action="append", default=[], metavar="PS2_NAME=VALUE")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    card = out / "card.ps2"
    if args.card:
        shutil.copyfile(args.card, card)
    command = [args.runner.resolve(), "--disc", args.iso.resolve(), "--game-dir", args.game.resolve(),
               "--memcard", card, "--frames", str(args.frames), "--frames-dir", out,
               "--misses", out / "misses.txt", "--rtc", CLOCK, "--no-record"]
    if args.format:
        (out / "view.txt").write_text(view.lines())
        command += ["--patches", out / "view.txt", *(["--widescreen"] if args.format == "16:9" else [])]
        args.set.insert(0, "PS2_KEEP_SHAPES=1")
    for frame in args.at:
        command += ["--frame-at", str(frame)]
    if args.every:
        command += ["--frame-every", str(args.every)]
    for token in args.inputs.read_text().split("\n") if args.inputs else []:
        for item in token.split("#")[0].split():
            command += ["--press" if item.count(":") == 2 else "--axis", item]
    if args.load_state:
        command += ["--load-state", args.load_state.resolve()]
    if args.save_state:
        command += ["--save-state", args.save_state]
    env = {k: v for k, v in os.environ.items() if not k.startswith("PS2_")}
    env["PS2_GS"] = args.renderer
    env["PS2_LATE_COUNT"] = LATE_COUNT
    if args.compiled or args.renderer == "gpu":  # compiled vector programs, kept between runs
        cache = args.game.resolve() / "vu-live"
        cache.mkdir(exist_ok=True)
        env.update(PS2_EE_LIVE="0", PS2_VU_LIVE=str(cache), PS2_VU_CXX=shutil.which("clang++") or "",
                   PS2_VU_LIVE_DRAIN="1", PS2_VU_LIVE_JOBS="2", SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    if args.renderer == "gpu":
        env["PS2_GPU_BACKEND"] = "vulkan"
    env.update(item.split("=", 1) for item in args.set)
    pilot = None
    if args.pilot:
        for pipe in ("commands", "replies"):
            os.mkfifo(out / pipe)
        env["PS2_DRIVE"] = f"{out / 'commands'},{out / 'replies'}"
        with (out / "pilot.log").open("wb") as log:
            pilot = subprocess.Popen([sys.executable, "-B", Path(__file__).with_name("pilot.py"), out,
                                      *args.pilot.split()], stdout=log, stderr=log)
    with (out / "run.log").open("wb") as log:
        try:  # the limit also ends a run whose pilot hangs or never opened its pipe
            code = subprocess.run(command, cwd=out, env=env, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=args.timeout).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
        finally:
            if pilot:
                try:
                    pilot.wait(10)
                except subprocess.TimeoutExpired:
                    pilot.kill()
    if code:
        raise SystemExit(f"Runner exited with {code}; see {out / 'run.log'}")
    lines = summarize(out, args.frames, args.allow_misses)
    if args.reference and sorted(args.reference.read_text().splitlines()) != sorted(l.rstrip() for l in lines):
        raise SystemExit(f"Captures differ from {args.reference}")


if __name__ == "__main__":
    main()
