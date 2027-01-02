"""The finished Windows program on a real PC, without questions: another game's disc, the whole setup, the display settings in F1, two more starts
and, if the time is enough, an update.

  pc_check.py fetch FOLDER --from HOST:IMAGE --sha256 SUM        copy the disc image first; over four connections
  pc_check.py check FOLDER --exe PROGRAM.exe --wrong OTHER.iso   uses FOLDER/disc.iso or --disc; at most --minutes (20)
      --old FOLDER2        then also an update, with the memory card, keys.ini and states of an older version in FOLDER2
  pc_check.py stand-in FOLDER                                    the same check with made-up programs, to try this one; no download, no game

FOLDER has to be new for a stand-in and may hold only the disc image for a check. At the end everything in it is deleted, and the note of the game's folder in
%LOCALAPPDATA%. The results stay in --out. It ends early when the drive has less than --keep-free GB left, and does not begin where the game is installed already.
Keys go as messages to the game's own window and to no other, so nothing can reach another program. The game has no sound. The setup runs below normal priority,
the game itself at normal priority, as for a player. Everything ends with this program, also when that is ended from outside.
The update begins only when --update-needs minutes (8) are left and the first setup took less. Two setups do not fit into the time, so the older installation is
not a real one: it is the one just made, with its build under another name and the player's files of the older version in it. Its tools are cleaned up as after every setup.
The start window and folder window are used as in tests/windows_folder.py. The pictures in --out have to be looked at by somebody."""
import argparse
import ctypes
from ctypes import wintypes
import hashlib
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib

HERE = Path(__file__).resolve().parent
command_line, sys.argv = sys.argv, sys.argv[:1]  # windows_folder takes its part from there
sys.path.insert(0, str(HERE))
import windows_folder as by_message  # noqa: E402
sys.argv = command_line
sys.path.insert(0, str(HERE.parent / "tools"))
import together  # noqa: E402

user, gdi, kernel = ctypes.WinDLL("user32", use_last_error=True), ctypes.WinDLL("gdi32"), ctypes.WinDLL("kernel32", use_last_error=True)
HANDLE = ctypes.c_void_p
for call in (user.GetDC, user.MonitorFromWindow, gdi.CreateCompatibleDC, gdi.CreateCompatibleBitmap, gdi.SelectObject, kernel.OpenProcess, kernel.CreateToolhelp32Snapshot):
    call.restype = HANDLE
FLAGS = 0x4000 | 0x08000000  # below normal, and no console window
TITLE, FILES = "Racing Battle: C1 Grand Prix", "RacingBattleRecomp"
KEYS = {"F1": (0x70, 0x3B, 0), "F8": (0x77, 0x42, 0), "Down": (0x28, 0x50, 1), "Up": (0x26, 0x48, 1), "Right": (0x27, 0x4D, 1), "Enter": (0x0D, 0x1C, 0), "Esc": (0x1B, 0x01, 0)}
OLDER = "00000000000000000103"  # the build's folder of the made-up older installation
DISPLAY_PAGE = 7  # its place in the quick menu, counted from Resume


class Stop(Exception):
    pass


# --- programs and windows -------------------------------------------------------------------------------------------------------------------------

class Entry(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("usage", wintypes.DWORD), ("pid", wintypes.DWORD), ("heap", ctypes.c_size_t), ("module", wintypes.DWORD), ("threads", wintypes.DWORD),
                ("parent", wintypes.DWORD), ("priority", wintypes.LONG), ("flags", wintypes.DWORD), ("name", wintypes.WCHAR * 260)]


def image_of(pid):
    process = kernel.OpenProcess(0x1000, False, pid)
    if not process:
        return None
    size, path = wintypes.DWORD(1000), ctypes.create_unicode_buffer(1000)
    good = kernel.QueryFullProcessImageNameW(HANDLE(process), 0, path, ctypes.byref(size))
    kernel.CloseHandle(HANDLE(process))
    return path.value if good else None


def busy(seconds=2):
    """How much of the processor is in use, in percent, and for how long nobody has touched mouse and keyboard, in seconds."""
    def times():
        idle, core, own = ctypes.c_uint64(), ctypes.c_uint64(), ctypes.c_uint64()
        kernel.GetSystemTimes(ctypes.byref(idle), ctypes.byref(core), ctypes.byref(own))
        return idle.value, core.value + own.value  # the idle time is part of the core's
    before = times()
    time.sleep(seconds)
    after, last = times(), (ctypes.c_uint32 * 2)(8)
    user.GetLastInputInfo(last)
    return 100 - 100 * (after[0] - before[0]) / max(1, after[1] - before[1]), (kernel.GetTickCount() - last[1] & 0xFFFFFFFF) / 1000


def programs(folder):
    """{process id: program} of everything that runs out of this folder."""
    snapshot, entry, found = kernel.CreateToolhelp32Snapshot(2, 0), Entry(), {}
    entry.size = ctypes.sizeof(Entry)
    more = kernel.Process32FirstW(HANDLE(snapshot), ctypes.byref(entry))
    while more:
        path = image_of(entry.pid)
        if path and Path(path).is_relative_to(folder):
            found[entry.pid] = Path(path)
        more = kernel.Process32NextW(HANDLE(snapshot), ctypes.byref(entry))
    kernel.CloseHandle(HANDLE(snapshot))
    return found


def owner(window):
    pid = wintypes.DWORD()
    user.GetWindowThreadProcessId(wintypes.HWND(window), ctypes.byref(pid))
    return pid.value


def game_window(folder):
    """The visible window of the ps2run.exe that runs out of this folder."""
    mine, found = {pid for pid, path in programs(folder).items() if path.name == "ps2run.exe"}, []

    def each(window, _):
        if owner(window) in mine and user.IsWindowVisible(wintypes.HWND(window)) and inside(window)[0] > 16:
            found.append(window)
        return True
    user.EnumWindows(by_message.EACH(each), 0)
    return found[0] if found else None


def inside(window):
    rect = wintypes.RECT()
    user.GetClientRect(wintypes.HWND(window), ctypes.byref(rect))
    return rect.right, rect.bottom


def screen_of(window):
    info = (ctypes.c_long * 10)(40)
    user.GetMonitorInfoW(HANDLE(user.MonitorFromWindow(wintypes.HWND(window), 2)), info)
    return info[3] - info[1], info[4] - info[2]


def picture(window, path, client=True):
    """What this window shows, also when something lies over it. A PNG at half size."""
    if not user.SendMessageTimeoutW(window, 0, 0, None, 2, 5000, None):  # WM_NULL; PrintWindow would wait for ever for a window that does not answer
        return False
    rect = wintypes.RECT()
    (user.GetClientRect if client else user.GetWindowRect)(wintypes.HWND(window), ctypes.byref(rect))
    width, height = rect.right - rect.left, rect.bottom - rect.top
    screen = user.GetDC(None)
    paper, bitmap = gdi.CreateCompatibleDC(HANDLE(screen)), gdi.CreateCompatibleBitmap(HANDLE(screen), width, height)
    before = gdi.SelectObject(HANDLE(paper), HANDLE(bitmap))
    user.PrintWindow(wintypes.HWND(window), HANDLE(paper), 3 if client else 2)
    gdi.SelectObject(HANDLE(paper), HANDLE(before))
    data, head = ctypes.create_string_buffer(width * height * 4), struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, 0, 0, 0, 0, 0)
    gdi.GetDIBits(HANDLE(paper), HANDLE(bitmap), 0, height, data, ctypes.create_string_buffer(head, len(head) + 16), 0)
    gdi.DeleteObject(HANDLE(bitmap))
    gdi.DeleteDC(HANDLE(paper))
    user.ReleaseDC(None, HANDLE(screen))
    by, data = 2 if width > 1000 else 1, memoryview(data).cast("B")
    w, h, rows = width // by, height // by, []
    for y in range(h):
        line, out = bytes(data[y * by * width * 4:(y * by + 1) * width * 4]), bytearray(w * 3)
        for c in range(3):
            out[c::3] = line[2 - c::4 * by][:w]
        rows.append(b"\0" + bytes(out))

    def part(name, body):
        return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(b"".join(rows), 6)) + part(b"IEND", b""))
    return len({bytes(row) for row in rows}) > 20  # more than an empty window


class Program(by_message.Program):
    """The finished program, started as by a double-click, but without a console window and below normal priority."""
    def __init__(self, program, out, *options):
        together.windows_job()
        end = time.monotonic() + 30
        while time.monotonic() < end and any(user.GetAsyncKeyState(key) & 0x8000 for key in (0x10, 0x11)):
            time.sleep(0.05)  # somebody types: with Shift the program would ask about moving its files, with Ctrl it shows the start window
        self.options, self.out = options, out
        self.report = out.with_suffix(".none")
        with out.open("wb") as stream:
            self.process = subprocess.Popen([str(program), *map(str, options)], cwd=program.parent, stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT, creationflags=FLAGS,
                                            env={**{k: v for k, v in os.environ.items() if not k.upper().startswith("PS2_")}, "SDL_AUDIODRIVER": "dummy"})

    def said(self):
        return self.out.read_text(encoding="utf-8", errors="replace")


# --- the check ------------------------------------------------------------------------------------------------------------------------------------

class Check:
    def __init__(self, args):
        self.args, self.good, self.began, self.why = args, True, time.monotonic(), None
        args.out.mkdir(parents=True)
        self.result = (args.out / "result.txt").open("w", encoding="utf-8")
        self.data, self.exe = args.folder / "game", args.folder / "program" / args.exe.name
        self.note = Path(os.environ["LOCALAPPDATA"]) / f"{args.files}.txt"
        self.session = self.window = None

    def say(self, line):
        line = f"{time.monotonic() - self.began:5.0f} s  {line}"
        print(line, flush=True)
        print(line, file=self.result, flush=True)

    def check(self, name, good, seen=""):
        self.good &= bool(good)
        self.say(("ok      " if good else "FAILED  ") + name + (f": {seen}" if seen else ""))
        return good

    def guard(self):
        """Beside everything else: space on the drive and the time. Ends our programs, and with them whatever waits for them."""
        while self.why is None:
            free = shutil.disk_usage(self.args.folder).free / 1e9
            if free < self.args.keep_free:
                self.why = f"only {free:.1f} GB free"
            elif self.left() < 0:
                self.why = "the time is over"
            else:
                time.sleep(1)
                continue
            self.end_programs()

    def left(self):
        """Minutes"""
        left = self.args.minutes - (time.monotonic() - self.began) / 60
        return min(left, (self.args.until - time.time()) / 60) if self.args.until else left

    def end_programs(self):
        for _ in range(20):
            left = programs(self.args.folder)
            if not left:
                return True
            for pid in sorted(left, key=lambda p: left[p] != self.exe):  # the start program first: its end takes the others along
                process = kernel.OpenProcess(1, False, pid)
                if process:
                    kernel.TerminateProcess(HANDLE(process), 9)
                    kernel.CloseHandle(HANDLE(process))
            time.sleep(0.5)
        return False

    def until(self, what, seconds, look):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self.why:
                raise Stop(self.why)
            if got := look():
                return got
            time.sleep(0.1)
        raise Stop(f"{what}: nothing after {seconds} s")

    # the game's log and its keys
    def log(self):
        return self.session.read_text(encoding="utf-8", errors="replace")

    def press(self, key, times=1):
        code, scan, extended = KEYS[key]
        if Path(image_of(owner(self.window)) or "").name != "ps2run.exe":
            raise Stop("the game's window is gone")
        for _ in range(times):
            down = 1 | scan << 16 | extended << 24
            user.PostMessageW(wintypes.HWND(self.window), 0x100, code, down)
            time.sleep(0.06)
            user.PostMessageW(wintypes.HWND(self.window), 0x101, code, down | 3 << 30)
            time.sleep(0.25)

    def answer(self, key, pattern, name, seconds=5):
        """Press a key; the log has to say this afterwards."""
        before = len(self.log())
        self.press(key)
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if got := re.search(pattern, self.log()[before:]):
                self.check(name, True, got[0])
                time.sleep(0.5)
                return got
            time.sleep(0.1)
        self.check(name, False, self.log()[before:].strip()[-300:] or "the log says nothing")
        return None

    def shot(self, name, window=None, client=True):
        self.check(f"picture {name}.png", picture(window or self.window, self.args.out / f"{name}.png", client))

    def size_becomes(self, wanted, name):
        end = time.monotonic() + 5
        while time.monotonic() < end and inside(self.window) != wanted:
            time.sleep(0.1)
        time.sleep(0.7)
        self.check(name, inside(self.window) == wanted, f"{inside(self.window)[0]}x{inside(self.window)[1]}, wanted {wanted[0]}x{wanted[1]}")

    def page(self, row):
        """Opens the page with the display settings and goes to this line. 0: full screen."""
        if not self.answer("F1", r"the quick menu opens .*", "F1 opens the menu"):
            raise Stop("the menu does not open")
        self.press("Down", DISPLAY_PAGE)
        self.press("Enter")
        self.press("Down", row)

    def begin(self, run, seconds, agree=None):
        """After the start button: until the game shows a window. Says what the setup says. AGREE: a message with these words gets its OK button pressed."""
        said, agreed = 0, False

        def look():
            nonlocal said, agreed
            text = run.said()
            while said < len(text) and "\n" in text[said:]:
                line, said = text[said:text.index("\n", said)].strip(), text.index("\n", said) + 1
                if re.match(r"progress 0\.\d[05] |\d+ vector programs|Graphics card|The graphics card|No graphics|Warning|Error", line):
                    self.say(f"          {line}")
            if got := re.search(r"^Session log: (.*?)\r?$", text, re.M):
                return Path(got[1])
            for window in by_message.windows(run.process.pid):
                if by_message.kind(window) == "#32770":
                    words = " ".join(map(by_message.text, by_message.parts(window)))
                    if not agree or agreed or agree not in words:
                        raise Stop("a message: " + words)
                    agreed = self.check("the program asks before it compiles again", True, words)
                    user.PostMessageW(wintypes.HWND(window), 0x111, 1, 0)  # WM_COMMAND, IDOK
                    time.sleep(0.5)
            if run.process.poll() is not None:
                raise Stop(f"the program ended with {run.process.returncode}: {text.strip()[-400:]}")
            return None
        self.session = self.until("the game", seconds, look)
        self.window = self.until("the game's window", 60, lambda: game_window(self.args.folder))
        process = kernel.OpenProcess(0x200, False, owner(self.window))
        kernel.SetPriorityClass(HANDLE(process), 0x20)  # normal: on a busy computer the window would stand still otherwise
        kernel.CloseHandle(HANDLE(process))
        self.until("the card's way of showing pictures", 60, lambda: re.search(r"\[gpu\] presenting with .*\n", self.log()))
        self.say("          the processor is {:.0f} % busy, nobody has touched the computer for {:.0f} s".format(*busy()))
        for line in re.findall(r"^\[gpu\] (?:.* on (?:Vulkan|Direct3D 12)|presenting with .*)$", self.log(), re.M):
            self.say(f"          {line}")

    def close(self, run, name):
        user.PostMessageW(wintypes.HWND(self.window), 0x10, 0, 0)  # WM_CLOSE
        try:
            code = run.process.wait(60)
        except subprocess.TimeoutExpired:
            code = "none after a minute"
        self.check(f"{name}: closing the window ends the game well", code == 0, f"exit {code}")
        text = self.log()
        self.check(f"{name}: no crash in the log", "[crash" not in text)
        shutil.copy(self.session, self.args.out / f"{name}.log")
        self.say(f"          slow seconds in the log: {text.count('[video] slow second')}")

    def other_disc(self):
        done = subprocess.run([self.exe, "--inspect-disc", "--disc", self.args.wrong], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60, creationflags=FLAGS)
        self.check("another game's disc is refused with its name", done.returncode and "This disc starts" in done.stderr and "Expected Racing Battle" in done.stderr, (done.stdout + done.stderr).strip())
        known = subprocess.run([self.exe, "--inspect-disc", "--disc", self.args.disc], stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=60, creationflags=FLAGS)
        self.check("the right disc is known", known.returncode == 0 and known.stdout.strip() == "SLPM-65897", (known.stdout + known.stderr).strip())
        run = Program(self.exe, self.args.folder / "other.out")
        window, field, _, buttons, said = run.controls()
        run.write(field, self.args.wrong)
        run.press(buttons["Start the game"])
        time.sleep(1)
        self.check("the start window says so too and stays", "Expected Racing Battle" in said() and run.process.poll() is None)
        self.shot("1-other-disc", window, False)
        run.press(buttons["Quit"])
        self.check("closed there, nothing was made", run.process.wait(20) == 0 and not self.data.exists() and not self.note.exists())

    def first(self):
        run = Program(self.exe, self.args.out / "setup.txt")
        run.choose_disc(self.args.disc)
        field, buttons, _ = run.folder()
        run.write(field, self.data)
        run.press(buttons["Use this folder"])
        since = time.monotonic()
        self.begin(run, 60 * self.args.minutes)
        self.setup_took = (time.monotonic() - since) / 60
        self.check("the setup is done and the game starts by itself", True, f"{self.setup_took:.1f} minutes")
        self.check("all vector programs are ready", "162 vector programs ready" in run.said())
        time.sleep(self.args.film)
        self.shot("2-first-start")
        self.page(1)
        self.shot("3-page")
        size = None
        for step in ("the window size changes at once", "and once more"):
            if got := self.answer("Right", r"\[menu\] window_size = (\d+)x(\d+)", step):
                size = int(got[1]), int(got[2])
                self.size_becomes(size, "the window has that size")
        self.press("Down")
        for word in ("off", "on", "off"):
            self.answer("Right", rf"\[gpu\] presenting with {'Immediate' if word == 'off' else '(?!Immediate)'}\w* from now on[\s\S]*?\[menu\] vsync = {word}\b", f"VSync {word}")
        self.press("Down")
        self.answer("Right", r"\[menu\] less_lag = on", "less input lag on")
        self.press("Down")
        self.answer("Right", r"\[menu\] show_speed = on", "show speed on")
        self.press("Up", 4)
        screen = screen_of(self.window)
        self.press("Right")
        self.size_becomes(screen, "full screen fills the screen")
        self.shot("4-full-screen")
        self.press("Right")
        if size:
            self.size_becomes(size, "and back, with the size of before")
        self.press("Esc")
        self.answer("Esc", r"the quick menu closes .*", "Esc twice closes the menu")
        time.sleep(self.args.film)
        self.shot("5-with-speed")
        self.close(run, "first")
        keys = (self.data / "keys.ini").read_text(encoding="utf-8", errors="replace")
        wanted = ["vsync = off", "less_lag = on", "show_speed = on", *([f"window_size = {size[0]}x{size[1]}"] if size else [])]
        self.check("keys.ini keeps the four settings", all(re.search(rf"^{line}\s*$", keys, re.M) for line in wanted), ", ".join(wanted))
        return size

    def second(self, size):
        run = Program(self.exe, self.args.out / "second.txt")
        _, field, _, buttons, _ = run.controls()
        self.check("the next start knows the disc", by_message.text(field) == str(self.args.disc), by_message.text(field))
        run.press(buttons["Start the game"])
        since = time.monotonic()
        self.begin(run, 120)
        self.check("it builds nothing", "Compiling the game" not in run.said(), f"{time.monotonic() - since:.0f} s")
        if size:
            self.size_becomes(size, "the window has the kept size")
        self.check("VSync is still off", re.search(r"presenting with Immediate", self.log()))
        time.sleep(self.args.film)
        self.page(2)
        self.shot("6-kept")
        self.press("Esc", 2)
        self.close(run, "second")

    def third(self):
        run = Program(self.exe, self.args.out / "third.txt")
        window, _, boxes, buttons, _ = run.controls()
        for box, entry in zip(boxes, (1, 3, 1, 1, 2)):  # full screen, 2x, VSync on, triggers, Vulkan
            user.SendMessageTimeoutW(box, 0x14E, entry, None, 2, 5000, None)  # CB_SETCURSEL
        self.shot("7-start-window", window, False)
        run.press(buttons["Start the game"])
        self.begin(run, 120)
        self.size_becomes(screen_of(self.window), "chosen in the start window: full screen")
        self.check("Vulkan", re.search(r"^\[gpu\] .* on Vulkan$", self.log(), re.M))
        self.check("VSync on", re.search(r"presenting with Fifo", self.log()))
        time.sleep(self.args.film)
        self.say("          " + (re.findall(r"^\[video\] render .*$", self.log(), re.M) or ["no line about the resolution"])[-1])
        self.page(2)
        before = len(self.log())
        self.press("Right")
        time.sleep(1)
        self.check("VSync from the start window wins over F1", "vsync =" not in self.log()[before:])
        self.shot("8-chosen")
        self.press("Esc", 2)
        self.close(run, "third")

    def update(self):
        """The extra at the end: this program finds the files and the build of an older one."""
        needed = max(self.args.update_needs, self.setup_took + 1.5)
        if self.left() < needed:
            return self.say(f"          the update was not tried: {self.left():.1f} minutes are left, it needs {needed:.1f}")
        builds = self.data / "cache/setup"
        for build in [f.parent for f in builds.glob("*/ready.json")]:
            build.rename(builds / OLDER)
        shutil.rmtree(self.data / "states", ignore_errors=True)
        (self.data / "start.txt").unlink(missing_ok=True)  # the older version had no start window
        shutil.copytree(self.args.old, self.data, dirs_exist_ok=True)
        before = by_message.tree(self.args.old)
        run = Program(self.exe, self.args.out / "update.txt")
        _, field, boxes, buttons, _ = run.controls()
        self.check("update: the disc is known, no setting is chosen", by_message.text(field) == str(self.args.disc) and by_message.text(boxes[0]) == "Window", [by_message.text(box) for box in boxes])
        run.press(buttons["Start the game"])
        since = time.monotonic()
        self.begin(run, 60 * self.args.minutes, "The game has to be compiled again")
        self.check("update: the setup runs once more and the game starts", "has to be compiled again" in run.said(), f"{(time.monotonic() - since) / 60:.1f} minutes")
        now = [f.parent.name for f in builds.glob("*/ready.json")]
        self.check("update: the older build is deleted", len(now) == 1 and not (builds / OLDER).exists(), ", ".join(sorted(f.name for f in builds.iterdir())))
        changed = [name for name, digest in before.items() if not (self.data / name).is_file() or hashlib.sha256((self.data / name).read_bytes()).hexdigest() != digest]
        self.check(f"update: the player's {len(before)} files are the same", not changed, changed)
        time.sleep(self.args.film)
        self.answer("F8", r"\[state\] loaded frame \d+", "update: the older version's last quick save is loaded", 20)
        time.sleep(3)
        self.shot("9-update")
        self.close(run, "update")

    def clean(self):
        """Nothing stays but --out."""
        self.why = self.why or "the end"
        gone = self.end_programs()
        for _ in range(10):
            shutil.rmtree(self.args.folder, ignore_errors=True)
            if not self.args.folder.exists():
                break
            time.sleep(1)
        if self.note.is_file() and Path(self.note.read_text(encoding="utf-8").strip()) == self.data:
            self.note.unlink()
        self.check("no program is left, the folder and the note are deleted", gone and not self.args.folder.exists() and not self.note.exists(),
                   f"{shutil.disk_usage(self.args.out).free / 1e9:.1f} GB free")

    def run(self):
        free = shutil.disk_usage(self.args.folder).free / 1e9
        self.say(f"{free:.1f} GB free; {self.args.exe.name}, SHA-256 {hashlib.sha256(self.args.exe.read_bytes()).hexdigest()}")
        self.say("the processor is {:.0f} % busy, nobody has touched the computer for {:.0f} s".format(*busy()))
        usual = self.note.with_suffix("")
        if self.note.exists() or usual.exists():
            raise SystemExit(f"The game is installed here already ({self.note} or {usual}); nothing was started")
        if free < self.args.keep_free + 3:
            raise SystemExit(f"{free:.1f} GB free are too little; nothing was started")
        threading.Thread(target=self.guard, daemon=True).start()
        try:
            self.exe.parent.mkdir()
            shutil.copy(self.args.exe, self.exe)
            self.other_disc()
            size = self.first()
            self.second(size)
            self.third()
            if self.args.old:
                self.say("          all before the update: " + ("right" if self.good else "SOMETHING FAILED"))
                self.update()
        except (Stop, SystemExit, OSError, subprocess.SubprocessError, ValueError, StopIteration) as error:
            self.check("the check went through", False, self.why or f"{type(error).__name__}: {error}")
            if self.session and self.session.is_file():
                shutil.copy(self.session, self.args.out / "last.log")
        finally:
            self.clean()
        self.say("ALL THAT A PROGRAM CAN SEE IS RIGHT; now look at the pictures" if self.good else "SOMETHING FAILED, see above")
        return self.good


# --- before it ------------------------------------------------------------------------------------------------------------------------------------

def fetch(args):
    host, image = args.source.split(":", 1)
    args.folder.mkdir(parents=True, exist_ok=True)
    target, quoted = args.folder / "disc.iso", "'" + image.replace("'", "'\\''") + "'"
    size = int(subprocess.check_output(["ssh", host, f"stat -c %s {quoted}"], stdin=subprocess.DEVNULL, text=True))
    if args.limit:
        size = min(size, args.limit)
    if (shutil.disk_usage(args.folder).free - size) / 1e9 < args.keep_free:
        raise SystemExit("Too little space for the disc image")
    block, step, since, bad = 1 << 20, (size + 4 * (1 << 20) - 1) // (4 * (1 << 20)), time.monotonic(), []
    with target.open("wb") as file:
        file.truncate(size)

    def part(number):
        first, left = number * step * block, max(0, min(step * block, size - number * step * block))
        if not left:
            return
        with target.open("r+b") as file, subprocess.Popen(["ssh", host, f"tail -c +{first + 1} {quoted} | head -c {left}"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE) as source:
            file.seek(first)
            while data := source.stdout.read(block):
                file.write(data)
                left -= len(data)
        if left:
            bad.append(number)
    threads = [threading.Thread(target=part, args=(n,)) for n in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    with target.open("rb") as file:
        found = hashlib.file_digest(file, "sha256").hexdigest()
    print(f"{size / 1e9:.2f} GB in {(time.monotonic() - since) / 60:.1f} minutes, SHA-256 {found}", flush=True)
    if bad or (args.sha256 and found != args.sha256):
        target.unlink()
        raise SystemExit("The copy is not right and was deleted")


def stand_in(args):
    """Made-up programs in the place of the setup, Python and the game; the start program is the real one with another name for its files."""
    import zipfile
    made = args.folder.with_name(args.folder.name + "-made")
    made.mkdir(parents=True)
    compiler = str(Path(os.environ["SystemRoot"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe")
    references = ["/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll"]
    args.files = "PcCheckStandInRecomp"
    subprocess.run([compiler, "/nologo", "/platform:x64", *references, f"/out:{made / 'python.exe'}", HERE / "pc_stand_in.cs"], check=True, stdin=subprocess.DEVNULL)
    sources = []
    for name in ("Launcher.cs", "GameFolder.cs", "StartWindow.cs"):
        text = (HERE.parent / "packaging" / name).read_text(encoding="utf-8").replace("@NUMBER@", "1.0.0").replace("@VERSION@", "1.0.0").replace(f'"{FILES}"', f'"{args.files}"')
        sources.append(made / name)
        sources[-1].write_text(text, encoding="utf-8")
    with zipfile.ZipFile(made / "support.zip", "w") as archive:
        archive.writestr("portable.ps1", by_message.INSTALLER)
    args.exe = made / "StandIn.exe"
    subprocess.run([compiler, "/nologo", "/platform:x64", *references, f"/resource:{made / 'support.zip'},Support", f"/out:{args.exe}", *sources], check=True, stdin=subprocess.DEVNULL)
    os.environ["TEST_PYTHON"] = str(made / "python.exe")
    args.folder.mkdir()
    args.disc, args.wrong = by_message.made_up_disc(args.folder / "disc.iso"), made / "other.iso"
    args.wrong.write_bytes(b"".join(by_message.sectors(serial=b"SLES_501.15", gap=3000)))
    args.film = 1
    args.old, args.update_needs = made / "old", 0.5
    for name, size in (("RacingBattle.ps2", 300000), ("keys.ini", 900), ("states/quick.state", 200000), ("states/quick.state.ps2", 300000)):
        (args.old / name).parent.mkdir(parents=True, exist_ok=True)
        (args.old / name).write_bytes(os.urandom(size) if name != "keys.ini" else b"# the player's own\nfullscreen = off\n")
    return made


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("fetch", "check", "stand-in"))
    p.add_argument("folder", type=Path)
    p.add_argument("--from", dest="source", help="fetch: HOST:IMAGE, read with ssh")
    p.add_argument("--sha256", help="what the image (fetch) or the program (check) has to have")
    p.add_argument("--limit", type=int, help="fetch: only so many bytes, for a try")
    p.add_argument("--exe", type=Path)
    p.add_argument("--disc", type=Path)
    p.add_argument("--wrong", type=Path)
    p.add_argument("--out", type=Path, help="a new folder for the results; default: FOLDER-results")
    p.add_argument("--minutes", type=float, default=20)
    p.add_argument("--until", help="end at this time at the latest, such as 12:00")
    p.add_argument("--old", type=Path)
    p.add_argument("--update-needs", type=float, default=8)
    p.add_argument("--keep-free", type=float, default=35, help="GB")
    p.add_argument("--idle", type=float, default=0, help="begin only when nobody has touched mouse and keyboard for so many seconds")
    p.add_argument("--film", type=float, default=15, help="seconds before a picture of the running game")
    args = p.parse_args()
    if args.until:
        args.until = time.mktime(time.strptime(time.strftime("%Y-%m-%d ") + args.until, "%Y-%m-%d %H:%M"))
    args.folder, args.files, made = args.folder.resolve(), FILES, None
    args.out = (args.out or args.folder.with_name(args.folder.name + "-results")).resolve()
    user.SetProcessDpiAwarenessContext(HANDLE(-4))  # sizes in real pixels
    if args.what == "fetch":
        return fetch(args)
    if args.out.exists():
        p.error(f"{args.out} exists already")
    while args.idle and busy(1)[1] < args.idle:
        time.sleep(10)
    if args.what == "stand-in":
        if args.folder.exists():
            p.error(f"{args.folder} exists already")
        made = stand_in(args)
    else:
        args.disc = (args.disc or args.folder / "disc.iso").resolve()
        for needed in (args.exe, args.disc, args.wrong):
            if not needed or not needed.is_file():
                p.error(f"no such file: {needed}")
        args.exe, args.wrong = args.exe.resolve(), args.wrong.resolve()
        if args.sha256 and hashlib.sha256(args.exe.read_bytes()).hexdigest() != args.sha256.lower():
            p.error(f"{args.exe} is another program than the one to be checked")
        if args.old and not ((args.old / "RacingBattle.ps2").is_file() and list(args.old.glob("states/quick_*.state"))):
            p.error(f"{args.old} has no memory card or no quick save")
        args.folder.mkdir(parents=True, exist_ok=True)
        if set(args.folder.iterdir()) - {args.folder / "disc.iso"}:
            p.error(f"{args.folder} holds other files, and everything in it would be deleted")
    try:
        sys.exit(0 if Check(args).run() else 1)
    finally:
        if made:
            shutil.rmtree(made, ignore_errors=True)


if __name__ == "__main__":
    main()
