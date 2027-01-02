"""Checks of the disc reader and the player's options with made-up images. No game data."""
import argparse
import ast
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import desktop
import disc
import tidy


def record(name, lba, size, flags=0):
    data = bytearray(33 + len(name) + (len(name) + 1) % 2)
    data[0], data[25], data[32] = len(data), flags, len(name)
    struct.pack_into("<I4xI", data, 2, lba, size)
    data[33:33 + len(name)] = name
    return bytes(data)


def sectors(serial=b"SLPM_658.97", elf=b"\x7fELF" + bytes(100), gap=0):
    """gap: sectors in front of SYSTEM.CNF. The directory then gives its size in bytes and not in whole sectors, as real discs do."""
    cnf = b"BOOT2 = cdrom0:\\" + serial + b";1\r\nVER = 1.01\r\nVMODE = NTSC\r\n"
    volume = bytearray(2048)
    volume[:6] = b"\x01CD001"
    struct.pack_into("<I", volume, 80, 21 + gap)
    folder = record(b"\0", 18, 2048, 2) + record(b"\1", 18, 2048, 2) + record(b"SYSTEM.CNF;1", 19 + gap, len(cnf)) + record(serial + b";1", 20 + gap, len(elf))
    volume[156:156 + 34] = record(b"\0", 18, len(folder) if gap else 2048, 2)
    return [*[bytes(2048)] * 16, bytes(volume), bytes(2048), folder.ljust(2048, b"\0"), *[bytes(2048)] * gap, *(d.ljust(2048, b"\0") for d in (cnf, elf))]


class Discs(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="images [test] ")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def image(self, name, data, before=0, after=0):
        path = self.folder / name
        path.write_bytes(b"".join(b"\xAA" * before + s + b"\xBB" * after for s in data))
        return path

    def test_plain_and_raw_images_give_the_same_disc(self):
        plain = self.image("plain.iso", sectors())
        for name, before, after in (("mode2.bin", 24, 280), ("mode1.bin", 16, 288), ("sub.bin", 24, 376)):
            source = disc.Disc(self.image(name, sectors(), before, after))
            self.assertEqual(disc.identify(source)[:2], ("SLPM-65897", "SLPM_658.97"))
            info = disc.prepare(source, self.folder / name[:-4], source.file.name)
            self.assertEqual(Path(info["image"]).read_bytes(), plain.read_bytes())
            source.file.close()
        source = disc.Disc(self.image("gap.iso", sectors(gap=3000)))
        self.assertEqual(disc.identify(source)[:2], ("SLPM-65897", "SLPM_658.97"))
        source.file.close()
        source = disc.Disc(plain)
        self.assertEqual(disc.prepare(source, self.folder / "game", plain)["image"], str(plain.resolve()))
        source.file.close()

    def test_other_and_damaged_images_are_refused(self):
        other = disc.Disc(self.image("other.iso", sectors(b"SLES_000.01")))
        with self.assertRaisesRegex(ValueError, "found SLES-00001"):
            disc.identify(other)
        other.file.close()
        with self.assertRaisesRegex(ValueError, "not a plain disc image"):
            disc.Disc(self.image("empty.iso", [bytes(2048)] * 20))
        short = disc.Disc(self.image("short.iso", sectors()[:20]))
        with self.assertRaisesRegex(ValueError, "truncated"):
            disc.identify(short)
        short.file.close()


@contextlib.contextmanager
def unusable_input():
    """Windows: the standard input is a number that cannot be copied, as a launcher without a console can leave it. Error 50 if this process
    has a handle of a kind that Windows refuses to copy, otherwise error 6 with a number that belongs to nothing."""
    import _winapi
    import ctypes
    from ctypes import wintypes
    kernel, me, name = ctypes.WinDLL("kernel32"), _winapi.GetCurrentProcess(), wintypes.DWORD(-10)
    kernel.SetStdHandle.argtypes = [wintypes.DWORD, wintypes.HANDLE]
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE

    def refusal(handle):
        try:
            _winapi.CloseHandle(_winapi.DuplicateHandle(me, handle, me, 0, True, _winapi.DUPLICATE_SAME_ACCESS))
        except OSError as error:
            return error.winerror
    handle = next((h for h in range(4, 4000, 4) if refusal(h) == 50), 0x7FFFFFF0)
    before = kernel.GetStdHandle(name)
    kernel.SetStdHandle(name, handle)
    try:
        yield refusal(handle)
    finally:
        kernel.SetStdHandle(name, before)


class View(unittest.TestCase):
    def test_the_translation_and_the_game_use_the_same_places_for_16_9(self):
        import view
        numbers = [line.split() for line in view.numbers().splitlines()]
        self.assertEqual(numbers, [["167318", "3C043F10", "167318", "3F10"], ["16783C", "3C033F10", "16783C", "3F10"], ["167A58", "3C043F10", "167A58", "3F10"]])
        written = [line.split() for line in view.lines().splitlines()]
        self.assertEqual({(when, value) for when, _, _, value in written}, {("3", "3f40"), ("4", "3f10")})  # place 3 counts at 4:3, place 4 at 16:9
        for when in "34":
            self.assertEqual([int(place, 16) for w, place, _, _ in written if w == when], [int(n[0], 16) for n in numbers])


class Input(unittest.TestCase):
    @unittest.skipUnless(os.name == "nt", "only Windows copies the input for a new program")
    def test_an_unusable_input_stops_neither_the_setup_nor_the_game(self):
        import build
        import together
        with tempfile.TemporaryDirectory() as temp:
            slot = Path(temp)
            (slot / "game").mkdir()
            (slot / "game/TEST.ELF").write_bytes(b"made up")
            args = argparse.Namespace(data_dir=slot / "data", api="auto", controls="classic", size=None, presentation="standard", vsync=None,
                                      scale=None, fullscreen=False, widescreen=False, no_card=True, frames=None)
            game = [sys.executable, "-I", "-c", "print('the game runs')"]

            def play():
                with mock.patch.object(desktop, "runner_command", return_value=game):
                    desktop.play(args, slot, {"program": "TEST.ELF"}, "disc.iso", sys.executable)
                self.assertIn("the game runs", next((args.data_dir / "logs").iterdir()).read_text())
                self.assertEqual((slot / "view.txt").read_text().splitlines()[0], "3 167318 2 3f40")  # both picture formats, for F1

            def part():
                with (slot / "part.log").open("wb") as log:
                    together.run(game, stdout=log)
            for name, start in (("version of the compiler", lambda: desktop.slot_for(slot, b"made up")), ("start of the game", play),
                                ("part of the setup", part), ("choice of the processor", lambda: build.best_cpu(sys.executable))):
                with self.subTest(name), mock.patch.dict(os.environ, CXX=sys.executable), contextlib.redirect_stdout(io.StringIO()):
                    with unusable_input() as code:
                        self.assertIn(code, (6, 50))
                        start()

    def test_the_builds_own_files_go_only_if_the_game_runs_without_them(self):
        with tempfile.TemporaryDirectory() as temp:
            slot, revision = Path(temp), "0123456789abcdef"
            built = [slot / n for n in ("generated/a.cpp", "src/runtime/a.cpp", "src-0123456789ab/a.cpp", "build/CMakeFiles/a.o", "build/libps2game.a", "build/.ninja_deps")]
            stay = [slot / n for n in (desktop.RUNNER, "build/SDL2.dll", "build/shaders-dx12/a.bin", "build/mine.cpp", "src-ffff/mine.txt", "vu/a.dll", "game/SLPM_658.97")]
            for file in (*built, *stay):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(file.name)

            def cut():
                raise KeyboardInterrupt  # ended by force in the middle

            def full():
                raise OSError("no space")
            for runs, after in ((lambda: False, built), (full, built), (cut, []), (lambda: not any(f.exists() for f in built), [])):
                with contextlib.suppress(KeyboardInterrupt):
                    self.assertEqual(tidy.build_files(slot, revision, runs), not after)
                self.assertEqual([f for f in built if f.exists()], after)
                self.assertEqual([f for f in stay if not f.exists() or f.read_text() != f.name], [])
            self.assertFalse((slot / "spare").exists() or (slot / "spent").exists())

    def test_only_downloaded_parts_of_the_tools_go(self):
        lines = [line.split("\t") for line in tidy.LIST.read_text().splitlines()]
        names = [line[1] for line in lines if line[0] == "part"]
        self.assertTrue({"cmake", "ninja", "llvm-mingw/bin/clangd.exe", "llvm-mingw/i686-w64-mingw32"} <= set(names))
        for needed in ("clang++.exe", "clang-23.exe", "ld.lld.exe", "libLLVM-23.dll", "libclang-cpp.dll", "x86_64-w64-mingw32-clang++.exe"):
            self.assertNotIn("llvm-mingw/bin/" + needed, names)
        self.assertFalse([n for n in names if "x86_64" in n or "*" in n or ".." in n or n.startswith("/")])

        def tree(root):
            files = {"llvm-mingw/bin/clang++.exe": "keep", "llvm-mingw/bin/clangd.exe": "tool", "llvm-mingw/bin/mine.exe": "keep", "llvm-mingw/python/a.py": "tool", "cmake/bin/cmake.exe": "tool",
                     "cmake/share/a.txt": "tool", "ninja/ninja.exe": "tool", "python/python.exe": "keep"}
            for name, text in files.items():
                (root / "portable" / name).parent.mkdir(parents=True, exist_ok=True)
                (root / "portable" / name).write_text(text)
            for name in ("llvm-mingw", "cmake", "ninja"):
                (root / "portable" / name / ".installed").write_text(name[0] * 64 + "\r\n")
            (root / "downloads").mkdir()
            (root / "downloads/a.zip").write_text("tool")
            return files
        with tempfile.TemporaryDirectory() as temp:
            made = Path(temp) / "list.txt"
            made.write_text("\n".join(["tool\tllvm-mingw\t" + "l" * 64, "part\tllvm-mingw/bin/clangd.exe\t4", "part\tllvm-mingw/python\t1\t" + tidy.listing([("a.py", 4)]),
                                       "tool\tcmake\t" + "c" * 64, "part\tcmake\t2\t" + tidy.listing([("bin/cmake.exe", 4), ("share/a.txt", 4)]),
                                       "tool\tninja\t" + "n" * 64, "part\tninja\t1\t" + tidy.listing([("ninja.exe", 4)]), "download\ta.zip\t4"]) + "\n")

            def go(name, change):
                root = Path(temp) / name
                files = tree(root)
                change(root)
                with mock.patch.object(tidy, "LIST", made):
                    tidy.tools(root / "portable", root / "downloads")
                self.assertFalse((root / "portable/.tidy").exists())
                self.assertEqual([n for n, t in files.items() if t == "keep" and not (root / "portable" / n).exists()], [])
                return root, {n for n, t in files.items() if t == "tool" and (root / "portable" / n).exists()}
            root, left = go("plain", lambda root: None)
            self.assertEqual(left, set())
            self.assertTrue((root / "portable/tidied.txt").is_file() and not (root / "downloads").exists())
            # one file of the player in a folder keeps the folder; another version of a tool is left alone; so is a download of another size
            root, left = go("mine", lambda root: ((root / "portable/cmake/share/mine.txt").write_text("x"), (root / "portable/llvm-mingw/python/mine.py").write_text("x"),
                                                  (root / "portable/ninja/.installed").write_text("other"), (root / "downloads/a.zip").write_text("longer")))
            self.assertEqual(left, {"llvm-mingw/python/a.py", "cmake/bin/cmake.exe", "cmake/share/a.txt", "ninja/ninja.exe"})
            self.assertTrue((root / "downloads/a.zip").exists() and (root / "portable/cmake/share/mine.txt").exists() and not (root / "portable/tidied.txt").exists())

    def test_a_finished_setup_is_cleaned_once_and_asks_for_the_tools_only_to_compile(self):
        """setup() with a made-up build: ready at once, cleaned once, a deleted copy of a raw image made again, and only a changed game needs the tools."""
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            temp = Path(temp).resolve()
            (temp / "disc.bin").write_bytes(b"".join(bytes(24) + data + bytes(280) for data in sectors()))
            slot = temp / "setup/slot"
            (slot / "build").mkdir(parents=True)
            (slot / desktop.RUNNER).write_text("game")
            (slot / "build/build.ninja").write_text("old")
            (slot / "tmplz5xp7ww").mkdir()  # of a clean-up that was ended by force
            (slot / "tmplz5xp7ww/misses.txt").write_text("")
            (slot / "ready.json").write_text(json.dumps({desktop.RUNNER: desktop.digest(slot / desktop.RUNNER)}))
            args = argparse.Namespace(disc=temp / "disc.bin", data_dir=temp, setup_dir=temp / "setup", direct=False, jobs=1, cpu="auto", api="software")
            with mock.patch.object(desktop, "slot_for", lambda *a: (slot, sys.executable)), mock.patch.object(desktop.discs, "known", lambda *a: None), \
                    mock.patch.object(desktop.linux_tools, "use", lambda *a: None), mock.patch.object(desktop, "starts", return_value=True) as starts, \
                    mock.patch.dict(os.environ, {"RACING_BATTLE_TOOLS": "tidied"}):
                image = desktop.setup(args)[2]
                self.assertEqual(image.read_bytes(), b"".join(sectors()))
                self.assertFalse((slot / "build/build.ninja").exists())
                self.assertEqual(list(slot.glob("tmp*")), [])
                desktop.setup(args)
                self.assertEqual(starts.call_count, 1)
                image.unlink()
                args.direct = True
                self.assertRaisesRegex(RuntimeError, "run --prepare", desktop.setup, args)
                args.direct = False
                desktop.setup(args)
                self.assertTrue(image.is_file())
                (slot / desktop.RUNNER).write_text("changed")
                self.assertRaises(desktop.ToolsGone, desktop.setup, args)
                (temp / "logs").mkdir(exist_ok=True)
                with self.assertRaises(desktop.ToolsGone), desktop.Log(temp / "logs/setup-1.log"):
                    desktop.setup(args)
                self.assertFalse((temp / "logs/setup-1.log").exists())
            self.assertEqual(said.getvalue().count("Deleting what only the setup needed"), 1)

    def test_a_finished_setup_deletes_former_builds_and_those_that_broke_off(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            slot, former, broken, others = base / ("0" * 20), base / ("a" * 20), base / ("b" * 20), (base / "downloads", base / "my own folder", base / ("c" * 19))
            for folder in (slot, former, broken, *others):
                (folder / "build").mkdir(parents=True)
                (folder / "build/file").write_text("x")
            (former / "ready.json").write_text("{}")
            (base / ("d" * 20)).write_text("a file")
            desktop.delete_others(base, slot)
            self.assertEqual({f.name for f in base.iterdir()}, {slot.name, *(o.name for o in others), "d" * 20})
            self.assertTrue((slot / "build/file").is_file())

    def test_an_interrupted_build_goes_on_with_another_cmake(self):
        import build
        with tempfile.TemporaryDirectory(prefix="build [2] ") as temp:
            temp = Path(temp).resolve()
            folder, source, old, now = temp / "build", temp / "src", temp / "old/cmake", temp / "now/cmake"
            for file in (old, now):
                file.parent.mkdir()
                file.write_text("")

            def left(used, made_from=source, names=("CMakeCache.txt", "a.obj", "build.ninja")):
                shutil.rmtree(folder, ignore_errors=True)
                folder.mkdir()
                for name in names:
                    (folder / name).write_text(f"CMAKE_COMMAND:INTERNAL={used.as_posix()}\nCMAKE_HOME_DIRECTORY:INTERNAL={made_from.as_posix()}\n")
                with mock.patch.object(build.shutil, "which", return_value=str(now)):
                    build.forget_old_places(folder, source)
                return sorted(f.name for f in folder.iterdir()) if folder.exists() else None
            whole = ["CMakeCache.txt", "a.obj", "build.ninja"]
            self.assertEqual(left(now), whole)
            self.assertEqual(left(now.parent / "../now/cmake"), whole)  # another name for the same file
            self.assertEqual(left(old), ["a.obj"])  # still there, but not the one that runs now
            old.unlink()
            self.assertEqual(left(old), ["a.obj"])
            self.assertEqual(left(now, names=whole[:2]), ["a.obj"])  # a compiler check that failed
            self.assertEqual(left(now, names=whole[1:]), ["a.obj", "build.ninja"])
            self.assertIsNone(left(now, temp / "another"))
            build.forget_old_places(folder, source)  # nothing there yet

    def test_a_finished_build_moves_with_its_compiler(self):
        said = "clang version {}\nTarget: x86_64-w64-windows-gnu\nInstalledDir: {}/bin\nConfiguration file: {}/bin/x86_64-w64-windows-gnu.cfg\n"

        def slot(number, folder):
            with mock.patch.object(desktop.shutil, "which", return_value=folder + "/bin/clang++"), \
                    mock.patch.object(desktop.subprocess, "check_output", return_value=said.format(number, folder, folder).replace("\n", "\r\n").encode()):
                return desktop.slot_for(Path("base"), b"made up")[0]
        self.assertEqual(slot("23.1.1", "C:/old place"), slot("23.1.1", "D:/new place"))
        self.assertNotEqual(slot("23.1.1", "C:/old place"), slot("23.1.2", "C:/old place"))

    def test_every_start_with_its_output_elsewhere_names_its_input(self):
        import package
        for name in package.TOOLS:
            if not name.endswith(".py"):
                continue
            for call in ast.walk(ast.parse((ROOT / name).read_text(encoding="utf-8"))):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and getattr(call.func.value, "id", "") == "subprocess":
                    options = {option.arg for option in call.keywords}
                    if call.func.attr == "check_output" or options & {"stdout", "stderr", "capture_output"}:
                        self.assertTrue(options & {"stdin", "input"}, f"{name}, line {call.lineno}")


class Program(unittest.TestCase):
    def test_only_the_known_program_is_accepted(self):
        with self.assertRaisesRegex(ValueError, "another version"):
            disc.known(b"\x7fELF" + bytes(100))


class Player(unittest.TestCase):
    def test_every_launcher_argument_is_known_to_both_entry_points(self):
        options = subprocess.check_output([sys.executable, "-B", ROOT / "tools/desktop.py", "--help"], text=True)
        windows = (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8")
        profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        lists = [profile["prepare"]["args"], profile["start"]["args"], *(c["args"] for s in profile["settings"] for c in s["choices"])]
        for flag in {a for args in lists for a in args if a.startswith("--")}:
            self.assertIn(flag, options)
            self.assertIn(flag, windows)

    def test_controller_list_is_packed_and_named_to_the_game(self):
        import package
        listed = desktop.PAD_LIST.relative_to(ROOT).as_posix()
        for name in (listed, *(f"third_party/gamecontrollerdb/{n}" for n in ("LICENSE", "COMMIT"))):
            self.assertIn(name, package.TOOLS)
            self.assertTrue((ROOT / name).is_file())
        self.assertIn("PS2_PAD_LIST=str(PAD_LIST)", (ROOT / "tools/desktop.py").read_text(encoding="utf-8"))
        commit = (ROOT / "third_party/gamecontrollerdb/COMMIT").read_text(encoding="utf-8").strip()
        self.assertIn(commit, (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_launcher_goes_straight_to_the_game(self):
        start = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))["start"]
        self.assertEqual(start["opens"], "game")
        # true only while a start with these arguments asks nothing: both entry points ask for a disc only without arguments
        self.assertIn("--direct", start["args"])
        self.assertIn("interactive = args.Count == 0;", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"))
        self.assertIn('if [ "$#" = 0 ]; then\n    plain=1', (ROOT / "packaging/AppRun").read_text(encoding="utf-8"))

    def test_every_choice_of_the_start_window_is_an_option(self):
        import shlex
        lists = re.findall(r"new StartWindow\.Setting\((.*?)\)[,)]", (ROOT / "packaging/Launcher.cs").read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(lists), 5)
        for setting in lists:
            choices = [(c + "|").split("|")[:2] for c in re.findall(r'"([^"]*)"', setting)[2:]]
            self.assertEqual([options for _, options in choices].count(""), 1, setting)
            self.assertEqual(choices[0][1], "", "the first choice is the one of a new player")
            for name, options in choices:
                with mock.patch.object(sys, "argv", ["desktop.py", "--inspect-disc", "--disc", "nothing.iso", *shlex.split(options)]), contextlib.redirect_stderr(io.StringIO()) as said:
                    try:  # a wrong option ends with 2, a missing image does not
                        code = desktop.main()
                    except SystemExit as end:
                        code = end.code
                    except OSError:
                        code = 1
                self.assertNotEqual(code, 2, f"{name}: {said.getvalue()}")

    def test_icons_are_whole_and_alike(self):
        import icons
        png, ico, icns = ((ROOT / f"packaging/icon.{kind}").read_bytes() for kind in ("png", "ico", "icns"))
        self.assertEqual(icons.check(png, ico, icns)["png"], [512])
        self.assertIn("MIT", (ROOT / "packaging/ICON.md").read_text(encoding="utf-8"))
        other = icns.replace(icons.read_icns(icns)[0][1], icons.read_icns(icns)[0][1][:-1] + b"\0")
        for damaged in (icns[:-1], icns.replace(b"ic07", b"ic08"), other):
            with self.assertRaises(ValueError):
                icons.check(png, ico, damaged)

        def plain(size):  # a grey picture instead of the real one
            chunk = lambda kind, body: struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
            return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) +
                    chunk(b"IDAT", zlib.compress((b"\0" + b"\x80" * 3 * size) * size)) + chunk(b"IEND", b""))
        with self.assertRaisesRegex(ValueError, "another picture"):
            icons.check(plain(512), ico, icns)

    def test_support_files_are_found_before_a_large_icon(self):
        import launcher_zip
        inner, outer = io.BytesIO(), io.BytesIO()
        with zipfile.ZipFile(inner, "w") as archive:
            archive.writestr("CMakeLists.txt", "inner")
        with zipfile.ZipFile(outer, "w") as archive:
            archive.writestr("VERSION", "1")
            archive.writestr("runtime.zip", inner.getvalue())
        with tempfile.TemporaryDirectory() as temp:
            program = Path(temp) / "program.exe"
            program.write_bytes(b"MZ" + bytes(5000) + outer.getvalue() + (ROOT / "packaging/icon.ico").read_bytes() + bytes(500))
            with launcher_zip.open_zip(program) as archive:
                self.assertEqual(archive.namelist(), ["VERSION", "runtime.zip"])
                self.assertEqual(archive.read("runtime.zip"), inner.getvalue())

    def test_packaged_scripts_start_with_the_portable_python(self):
        """The Python that Windows players get does not look for modules beside a script; -I does the same here."""
        import package
        scripts = [name for name in package.TOOLS if name.endswith(".py")]
        self.assertIn("tools/build.py", scripts)
        for name in scripts:
            with self.subTest(name):
                result = subprocess.run([sys.executable, "-I", "-B", ROOT / name, "--help"], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_little_memory_means_fewer_compile_jobs(self):
        real = desktop.available_memory, desktop.os.cpu_count
        try:
            desktop.os.cpu_count = lambda: 16
            for free, jobs in ((None, 6), (12 << 30, 6), (2 << 30, 4), (100 << 20, 1)):
                desktop.available_memory = lambda: free
                self.assertEqual(desktop.compile_jobs(), jobs)
        finally:
            desktop.available_memory, desktop.os.cpu_count = real

    def test_a_failed_setup_leaves_a_log(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "logs/setup.log"
            with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(RuntimeError):
                with desktop.Log(path):
                    print("a step")
                    raise RuntimeError("a reason")
            text = path.read_text(encoding="utf-8")
            self.assertTrue("a step" in text and "Error: a reason" in text and str(path) in out.getvalue(), text)
            self.assertNotIn(str(Path.home()), text)

    def test_a_card_that_cannot_be_prepared_does_not_stop_the_setup(self):
        with tempfile.TemporaryDirectory() as temp:
            for command in ([str(Path(temp) / "missing")], [sys.executable, "-c", "raise SystemExit(3)"], [sys.executable, "-c", "print('no card')"]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    desktop.warm_card(Path(temp), command, "clang++")
                self.assertIn("was not prepared", out.getvalue())

    def test_the_setup_says_what_draws_the_picture(self):
        card, end = "[gpu] Some card (1.0) on Vulkan", "[ee] stopped after 2 frames, 1 cycles: frame limit reached"
        for lines, answer in (((card, end), "Graphics card ready"), ((card,), "was not prepared"), ((card, "[gpu] shader x FAILED", end), "was not prepared"),
                              (("[gs] WebGPU unavailable, using the software renderer", end), "The processor will draw the picture")):
            with self.subTest(lines), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as out:
                desktop.warm_card(Path(temp), [sys.executable, "-c", f"print({chr(10).join(lines)!r})"], "clang++")
            self.assertIn(answer, out.getvalue())

    def test_vector_programs_that_cannot_be_prepared_do_not_stop_the_setup(self):
        # A stand-in for the runner: it fails in every long run and passes the short one, or fails there too.
        for short, passes in (("print('[ee] stopped after 1 frames, 1 cycles: frame limit reached')", True), ("raise SystemExit(1)", False)):
            with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", f"import sys\nif sys.argv[sys.argv.index('--frames') + 1] == '1': {short}\nelse: raise SystemExit(1)"]
                if passes:
                    desktop.warm_or_say(Path(temp), command, "clang++", b"")
                    self.assertIn("were not all prepared", said.getvalue())
                else:
                    with self.assertRaises(subprocess.CalledProcessError):
                        desktop.warm_or_say(Path(temp), command, "clang++", b"")

    def test_the_package_holds_every_tool_that_the_setup_loads(self):
        import package
        with tempfile.TemporaryDirectory() as temp:
            for name in package.TOOLS:
                (Path(temp) / name).parent.mkdir(parents=True, exist_ok=True)
                (Path(temp) / name).write_bytes((ROOT / name).read_bytes())
            result = subprocess.run([sys.executable, "-I", "-B", Path(temp) / "tools/desktop.py", "--help"], cwd=temp, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_setup_counts_the_vector_programs_that_were_made(self):
        """The runner names the places it was asked for and, in brackets, the programs made: the generator leaves some places to the interpreter.
        From the Battle Gear 3 project."""
        prepare = ("'[vu-live +9.1s] 24 new vector programs compiled in 9.0 s (22 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\\n"
                   "[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in'")
        runner = ("import sys; n = sys.argv[sys.argv.index('--frames') + 1]; "
                  f"print('[vu-live +0.0s] loaded %d compiled vector programs from 2 files in vu' if n == '1' else {prepare}); "
                  "print(f'[ps2run] stopped after {n} frames: frame limit reached')")
        for loaded, right in ((24, True), (26, False), (22, False)):
            with self.subTest(loaded), tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
                command = [sys.executable, "-c", runner % loaded]
                if right:
                    desktop.warm(Path(temp), command, "clang++", b"")
                    self.assertIn("24 vector programs ready; 2 places left out", said.getvalue())
                else:
                    with self.assertRaisesRegex(RuntimeError, f"24 vector programs were compiled, but the next start loaded {loaded}"):
                        desktop.warm(Path(temp), command, "clang++", b"")

    def test_vector_programs_are_found_in_the_boot_program(self):
        import vectors
        idle, end, jump, call, back, branch = (struct.pack("<II", low, 0x2FF | up) for low, up in (
            (0x8000033C, 0), (0x8000033C, 1 << 30), (0x20 << 25, 0), (0x21 << 25, 0), (0x24 << 25, 0), (0x28 << 25, 0)))
        number = struct.pack("<II", 0x21 << 25, 0x2FF | 1 << 31)  # the lower half is a number, not a call
        code = bytearray(idle * 300)
        for place, one in ((2, end), (10, jump), (20, call), (30, back), (40, branch), (50, number), (299, end)):
            code[place * 8:place * 8 + 8] = one
        first = struct.pack("<I", 0x4A000000) + code[:2048] + bytes(4)  # 256 instructions at most in one command
        second = struct.pack("<I", 0x4A000000 | 44 << 16 | 256) + code[2048:]
        noise = struct.pack("<I", 0x4A000000 | 4 << 16) + bytes(range(1, 33))  # looks like a command, but holds no code
        program = bytes(4) + first + second + bytes(4) + noise + bytes(64)
        self.assertEqual(list(vectors.modules(program)), [(0, bytes(code))])
        found = dict(vectors.images(program))
        self.assertEqual(sorted(found), ["0_0000.bin", "0_0020.bin", "0_0060.bin", "0_00B0.bin", "0_0100.bin"])
        self.assertEqual(set(found.values()), {bytes(code).ljust(16384, b"\0")})
        self.assertEqual(list(vectors.images(b"")), [])

    def test_options_alone_take_the_disc_of_the_last_time(self):
        with tempfile.TemporaryDirectory(prefix="data [test] ") as temp:
            data, image = Path(temp), Path(temp) / "other game.iso"
            image.write_bytes(b"".join(sectors(b"SLES_000.01")))
            start = lambda *more: subprocess.run([sys.executable, "-B", ROOT / "tools/desktop.py", "--data-dir", data, "--fullscreen", *more], capture_output=True, text=True)
            self.assertIn("no disc image known yet", start("--prepare").stderr)
            (data / "disc.txt").write_text(f"{image}\n")
            self.assertRegex(start("--prepare").stderr, "SLES.000.?01")
            self.assertIn("no disc image known yet", start("--inspect-disc").stderr)
            image.unlink()
            self.assertIn("no disc image known yet", start("--prepare").stderr)

    def test_no_part_of_the_setup_outlives_it(self):
        part = "import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True);print('up',flush=True);time.sleep(60)"
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together;together.run([sys.executable,'-c',{part!r}])"
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()  # nothing in the setup can answer to this
            start = time.monotonic()
            process.stdout.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)
        setup = f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\nwith together.started([sys.executable,'-c','raise SystemExit(5)']) as p: p.wait()\nsys.exit(p.returncode+2)"
        self.assertEqual(subprocess.run([sys.executable, "-c", setup]).returncode, 7)

    def test_the_setup_shows_how_many_vector_programs_are_done(self):
        """A stand-in for the runner compiles two files, makes a library of them and goes on with the next one."""
        runner = """if True:
            import pathlib, shutil, sys, time
            work = pathlib.Path(sys.argv[1]) / "vu/work-1/src"
            if sys.argv[sys.argv.index("--frames") + 1] == "1":
                print("[vu-live +0.0s] loaded 5 compiled vector programs from 2 files in vu")
                print("[ee] stopped after 1 frames, 5 cycles: frame limit reached")
                raise SystemExit
            def make(name, programs):
                (work / f"vu1_{name}.cpp").write_text("void vu1_x(Vu0Regs &r, std::uint8_t *mem) {\\n}\\n" * programs)
                (work / f"vu1_{name}.o").write_text("")
                time.sleep(2.2)
            work.mkdir(parents=True)
            make("000", 2)
            make("001", 1)
            shutil.rmtree(work.parent)
            print("[vu-live +9.1s] 4 new vector programs compiled in 9.0 s (3 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in", flush=True)
            work.mkdir(parents=True)
            make("000", 2)
            shutil.rmtree(work.parent)  # for a moment nothing says that these two are done
            pictures = pathlib.Path(sys.argv[sys.argv.index("--frames-dir") + 1])
            (pictures / "frame_00050.ppm").write_text("")
            time.sleep(2.2)
            print("[vu-live +12.1s] 2 new vector programs compiled in 3.0 s (2 with jump targets; generate 0.1, compile 2.4, link 0.5), switched in", flush=True)
            for number in (100, 200, 6100):
                (pictures / f"frame_{number:06d}.ppm").write_text("")
                if number != 100:
                    time.sleep(2.2)
            print(f"[ee] stopped after {sys.argv[sys.argv.index('--frames') + 1]} frames, 5 cycles: frame limit reached")
            """
        images = [(f"0_{n:04X}.bin", b"") for n in range(6)]
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said, mock.patch("vectors.images", return_value=images), mock.patch.object(desktop, "QUIET", 0):
            desktop.warm(Path(temp), [sys.executable, "-c", runner, temp], "clang++", b"")
        self.assertEqual(re.findall(r"progress ([\d.]+) Preparing the vector programs, (\d of \d)", said.getvalue()), [("0.79", "2 of 6"), ("0.81", "3 of 6"), ("0.84", "5 of 6")])
        self.assertEqual(re.findall(r"progress ([\d.]+) Playing the start of a race unseen, picture (\d+ of \d+)", said.getvalue()), [("0.84", "50 of 6200"), ("0.85", "200 of 6200"), ("0.95", "6100 of 6200")])
        self.assertIn("5 vector programs ready; 1 places left out", said.getvalue())

    def test_the_setup_says_which_steps_of_the_compiler_are_done(self):
        lines = ["[1/40] a\n", "[2/40] b\n", "900 units, 0 unsupported-instruction stops\n", "[0/1] Re-running CMake...\n", "[1/1000] c\n", "[10/1000] d\n", "[11/1000] e\n", "[12/1000] f\n"]
        clock = iter((0, 1, 7, 7, 8, 9, 9, 10, 15, 15))  # start; every step looks once and once more when it is reported
        with contextlib.redirect_stdout(io.StringIO()) as said, mock.patch.object(desktop.time, "monotonic", lambda: next(clock)):
            desktop.compiling(lines)
        self.assertEqual(said.getvalue().splitlines(), ["progress 0.04 Building the translator, 2 of 40", "900 units, 0 unsupported-instruction stops",
                                                        "progress 0.06 Compiling the game, 10 of 1000", "progress 0.06 Compiling the game, 12 of 1000"])

    def unseen_race(self, pictures, stops):
        """warm() with a runner and a clock that are made up: a picture every 100 seconds, no line in the log before the end. Returns the seconds that passed."""
        clock = [0]

        class Part:
            returncode = None

            def __init__(self, command, stream):
                self.log, self.began = stream, clock[0]
                self.frames = command[command.index("--frames") + 1]
                self.folder = Path(command[command.index("--frames-dir") + 1]) if "--frames-dir" in command else None

            def poll(self):
                return self.returncode

            def wait(self, seconds=None):
                clock[0] += 1
                done, rest = divmod(clock[0] - self.began, 100)
                if self.folder and done <= pictures:
                    if not rest:
                        (self.folder / f"frame_{done * 20:06d}.ppm").write_text("")
                elif not (self.folder and stops):
                    self.log.write(b"[vu-live +0.0s] loaded 2 compiled vector programs from 2 files in vu\n" if self.folder is None else
                                   b"[vu-live +9.1s] 1 new vector programs compiled in 9.0 s (1 with jump targets; generate 0.4, compile 8.1, link 0.5), switched in\n")
                    self.log.write(f"[ee] stopped after {self.frames} frames, 5 cycles: frame limit reached\n".encode())
                    self.log.flush()
                    self.returncode = 0
                    return 0
                if clock[0] > 50000:
                    raise AssertionError("nobody ends it")
                raise subprocess.TimeoutExpired("runner", seconds)

        @contextlib.contextmanager
        def started(command, stdout, **options):
            yield Part(command, stdout)

        with tempfile.TemporaryDirectory() as temp, mock.patch("vectors.images", return_value=[("0_0000.bin", b"")]), mock.patch.object(desktop.together, "started", started), \
                mock.patch.object(desktop.time, "monotonic", lambda: clock[0]), mock.patch.object(desktop, "ROUTES", {"prepare": 6200, "rain": 6200}), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                desktop.warm(Path(temp), ["runner"], "clang++", b"")
            except subprocess.TimeoutExpired:
                return clock[0], "ended"
        return clock[0], "ready"

    def test_pictures_count_as_progress(self):
        seconds, how = self.unseen_race(73, False)  # two races of more than two hours each
        self.assertEqual(how, "ready")
        self.assertGreater(seconds, 2 * 7300)
        seconds, how = self.unseen_race(50, True)  # it stands still after 5,000 seconds, and an hour later it is ended
        self.assertEqual(how, "ended")
        self.assertTrue(8600 <= seconds <= 8602, seconds)

    def test_a_line_in_the_log_counts_as_progress(self):
        talks = "import time\nfor n in range(6):\n print(n, flush=True)\n time.sleep(0.7)"  # four seconds, and never two of them without a line
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            desktop.watch([sys.executable, "-c", talks], None, log, timeout=3)
            self.assertEqual((Path(temp) / "log").read_bytes().split(), [b"0", b"1", b"2", b"3", b"4", b"5"])

    def test_an_unseen_run_that_never_ends_is_stopped(self):
        with tempfile.TemporaryDirectory() as temp, (Path(temp) / "log").open("wb") as log:
            start = time.monotonic()
            with self.assertRaises(subprocess.TimeoutExpired):
                desktop.watch([sys.executable, "-c", "import time; time.sleep(60)"], None, log, lambda: None, timeout=1)
            self.assertLess(time.monotonic() - start, 20)

    def test_a_part_that_ends_by_the_broken_pipe_leaves_nothing_either(self):
        part = ("import subprocess,sys,time;subprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'],start_new_session=True,stdout=subprocess.DEVNULL)\n"
                "while True: print('line',flush=True);time.sleep(0.01)")  # as Ninja with a compiler of its own process group
        setup = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\n"
                 f"with together.started([sys.executable,'-c',{part!r}],stdout=subprocess.PIPE) as p:\n for line in p.stdout: print('up',flush=True)")
        with subprocess.Popen([sys.executable, "-c", setup], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL) as process:
            self.assertEqual(process.stdout.readline().strip(), b"up")
            process.kill()
            start = time.monotonic()
            process.stderr.read()  # ends when the last program that holds the pipe is gone
            self.assertLess(time.monotonic() - start, 20)

    def test_a_second_start_is_refused_while_the_game_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            setup, data = Path(temp) / "setup", Path(temp)
            code = (f"import sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({str(setup)!r}),pathlib.Path({temp!r})):\n"
                    f" with desktop.playing(pathlib.Path({temp!r}),None): print('up',flush=True);sys.stdin.read()")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as game:
                self.assertEqual(game.stdout.readline().strip(), b"up")
                start = time.monotonic()
                with self.assertRaises(desktop.Running), desktop.locked(setup, data):
                    pass
                with self.assertRaises(desktop.Running), desktop.locked(Path(temp) / "other", data), desktop.playing(data, None):
                    pass
                self.assertLess(time.monotonic() - start, 10)
                game.kill()  # a crash leaves both files behind, but no lock
                game.wait()
            self.assertTrue((data / "game.lock").exists())
            with desktop.locked(setup, data), desktop.playing(data, data / desktop.CARD):
                pass

    @unittest.skipUnless(os.name == "nt", "Linux and macOS end only the parts of the setup")
    def test_an_editor_opened_after_a_setup_stays_open(self):
        for free in (False, True):
            code = (f"import subprocess,sys;sys.path.insert(0,{str(ROOT / 'tools')!r});import together\ntogether.run([sys.executable,'-c','pass'])\n"
                    + "together.let_go()\n" * free + "print(subprocess.Popen([sys.executable,'-c','import time;time.sleep(4);print(1)']).pid,flush=True)")
            with self.subTest(free=free):  # the editor writes a line when nobody ends it
                said = subprocess.run([sys.executable, "-c", code], stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout.split()
                self.assertEqual(said[1:], ["1"] if free else [])

    def test_a_second_start_waits_for_a_setup(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()) as said:
            code = (f"import sys,time;sys.path.insert(0,{str(ROOT / 'tools')!r});import desktop,pathlib\nwith desktop.locked(pathlib.Path({temp!r}),pathlib.Path({temp!r})):\n"
                    " print('up',flush=True);time.sleep(4)")
            with subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as other:
                self.assertEqual(other.stdout.readline().strip(), b"up")
                with desktop.locked(Path(temp), Path(temp)):
                    pass
            self.assertEqual(said.getvalue(), "Another start is still at work; waiting for it to end\n")

    def test_a_game_without_its_start_program_still_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            data, card = Path(temp), Path(temp) / desktop.CARD
            lock = Path(f"{card}.lock")
            if os.name == "nt":  # as the runtime does
                import ctypes
                kernel = ctypes.WinDLL("kernel32")
                kernel.CreateFileW.restype, kernel.CloseHandle.argtypes = ctypes.c_void_p, [ctypes.c_void_p]
                game = kernel.CreateFileW(str(lock), 0xC0000000, 0, None, 4, 0x04000080, None)
                self.assertNotIn(game, (None, ctypes.c_void_p(-1).value))
                close = lambda: kernel.CloseHandle(game)
            else:
                game = lock.open("w")
                self.assertTrue(desktop.grab(game))
                close = game.close
            try:
                with self.assertRaises(desktop.Running), desktop.playing(data, card):
                    pass
                with desktop.playing(data, None):  # such a start needs no card
                    pass
            finally:
                close()
            with desktop.playing(data, card):
                pass

    def test_the_package_takes_what_patches_add(self):
        import package
        with tempfile.TemporaryDirectory() as folder:
            source, patch = Path(folder) / "native", Path(folder) / "new.patch"
            (source / "runtime").mkdir(parents=True)
            for name, content in (("CMakeLists.txt", ""), ("LICENSE", ""), ("runtime/a.cpp", '#include "b.h"\n#include "far.h"\n'), ("runtime/b.h", ""), ("runtime/notes.txt", "")):
                (source / name).write_text(content)
            with self.assertRaisesRegex(RuntimeError, "runtime/b.h"):
                package.runtime_files(source, [])
            patch.write_text("--- /dev/null\n+++ b/runtime/b.h\n@@ -0,0 +1 @@\n+\n")
            names = [f.relative_to(source).as_posix() for f in package.runtime_files(source, [patch])]
            self.assertEqual(names, ["CMakeLists.txt", "LICENSE", "runtime/a.cpp", "runtime/b.h"])

    def test_the_version_stands_in_one_place(self):
        import package
        for name in ("Launcher.cs", "appdata.xml"):
            source, result = (ROOT / "packaging" / name).read_text(encoding="utf-8"), package.stamped(name).decode()
            self.assertTrue("@NUMBER@" in source and package.NEXT not in source, f"{name} has a version of its own")
            self.assertFalse(re.findall("@[A-Z]+@", result), name)
        self.assertTrue((ROOT / f"docs/RELEASE-{package.NEXT}.md").is_file())

        def version(wanted):
            code = "import sys; sys.path.insert(0, 'tools'); import package; print(package.VERSION)"
            return subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=dict(os.environ, RELEASE_VERSION=wanted), capture_output=True, text=True)
        self.assertEqual(version("").stdout.strip(), package.NEXT + "-dev")
        self.assertEqual(version(package.NEXT).stdout.strip(), package.NEXT)
        self.assertNotEqual(version("9.9.9").returncode, 0)


if __name__ == "__main__":
    unittest.main()
