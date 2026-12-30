"""Build test programs of the engine without a game and run them. No game data.
python tests/one_engine_test.py ps2vifquicktest; with --installer FILE: only write the script that installs the player's build tools on Windows."""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import backend  # noqa: E402
import build  # noqa: E402


def run(program, work, extra):
    start = time.monotonic()
    test = subprocess.Popen([program], cwd=work, stdin=subprocess.DEVNULL, env=dict(os.environ, **extra))
    if sys.platform == "darwin":
        try:
            test.wait(400)
        except subprocess.TimeoutExpired:  # what every thread is doing, before the test ends itself
            subprocess.run(["sample", str(test.pid), "3", "-mayDie"], check=False)
    code = test.wait(600)
    print(f"{program.stem}: exit {code} after {time.monotonic() - start:.1f} s", flush=True)
    return code


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("names", nargs="+")
    p.add_argument("--before", metavar="NAME=VALUE", help="run the last test twice, first with this variable set")
    p.add_argument("--installer", type=Path)
    p.add_argument("--define", help="a name to define in the build")
    p.add_argument("--build-only", action="store_true")
    p.add_argument("--card", action="store_true", help="a second run that starts the graphics card as well, only to see how long that takes")
    args = p.parse_args()
    work = ROOT / "local/one-test"
    source = work / "src"
    backend.prepare(source, ROOT / "local/downloads")
    if args.installer:
        import package
        args.installer.write_text(package.portable_installer(source), encoding="utf-8-sig")
        return
    compiler = os.environ.get("CXX", "clang++")
    flags = build.FLAGS[build.best_cpu(compiler)] + (f" -D{args.define}" if args.define else "")
    subprocess.run(["cmake", "-S", source, "-B", work / "build", "-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_CXX_COMPILER={compiler}",
                    f"-DCMAKE_CXX_FLAGS={flags}", "-DCMAKE_REQUIRE_FIND_PACKAGE_SDL2=ON", "-DPS2_GENERATED="], check=True)
    subprocess.run(["cmake", "--build", work / "build", "-j", "4", "--target", *args.names], check=True)
    if os.name == "nt":
        for dll in (Path(shutil.which(compiler)).parent / "libwinpthread-1.dll", source / "third_party/sdl2/bin/SDL2.dll", *(source / "third_party/dxc").glob("*.dll")):
            shutil.copyfile(dll, work / "build" / dll.name)
    if args.build_only:
        return
    code = 0
    for name in args.names:
        program = work / "build" / (name + build.EXE)
        for extra in ([dict([args.before.split("=", 1)])] if args.before and name == args.names[-1] else []) + [{}]:
            print(f"== {name}, {args.before if extra else 'as it is'}", flush=True)
            code = run(program, work, extra) or code
    if args.card and not code:
        print("With the graphics card, only for the time:", flush=True)
        run(program, work, {"PS2_TEST_CARD": "1", "PS2_TEST_LIMIT": "150"})
    sys.exit(code)


if __name__ == "__main__":
    main()
