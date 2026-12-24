"""Test driver for the PS2_DRIVE hook (patches/test-driver.patch). tools/probe.py --pilot starts it.

snap FIRST LAST STEP   hold the accelerator and save guest memory every STEP frames, to find addresses
race LINE [LATERAL] [TIGHT]   follow LINE from tools/road.py; LATERAL is the cornering limit in m/s2,
                       TIGHT 1 smooths less, for circuits with hairpins. Finds the other cars after the start,
                       keeps to a free lane and slows down behind a car it cannot pass
step FIRST STICK...    from FIRST on hold each stick value for 40 frames and log position and heading, to measure steering
"""
import math
from pathlib import Path
import struct
import sys

# SLPM-65897 v1.03: a point above the player's car, floats x, y, z in metres. Fixed in Challenge Mode and Quest Mode.
CAR = 0x632480
# The six cars of a race are records of this size on the heap, the player's first, each with the same point of its car.
CARS, CAR_SIZE = 6, 0x14A0
TRIANGLE, CROSS, SQUARE = 1 << 12, 1 << 14, 1 << 15


class Hook:
    def __init__(self, folder):
        self.commands = open(folder / "commands", "wb", 0)
        self.replies = open(folder / "replies", "rb")

    def frame(self):
        header = self.replies.read(8)
        return struct.unpack("<Q", header)[0] if len(header) == 8 else None

    def read(self, address, size):
        self.commands.write(b"R" + struct.pack("<II", address, size))
        return self.replies.read(size)

    def pad(self, buttons, stick=128, brake=0):
        self.commands.write(b"G" + struct.pack("<HBB", buttons, stick, brake))


def snap(hook, folder, first, last, step):
    while (frame := hook.frame()) is not None:
        if first <= frame <= last and (frame - first) % step == 0:
            (folder / f"ram_{frame:05d}.bin").write_bytes(hook.read(0, 32 << 20))
        hook.pad(CROSS if frame > first - 200 or frame % 40 < 6 else 0)


def step(hook, folder, first, *sticks):
    last = None
    with open(folder / "step.txt", "w") as out:
        while (frame := hook.frame()) is not None:
            x, _, z = struct.unpack("<3f", hook.read(CAR, 12))
            stick = sticks[(frame - first) // 40 % len(sticks)] if frame >= first else 128
            v = math.dist((x, z), last) * 60 if last else 0
            heading = math.atan2(z - last[1], x - last[0]) if last else 0
            last = x, z
            out.write(f"{frame} {stick} {x:.2f} {z:.2f} {v:.2f} {heading:.4f}\n")
            hook.pad(CROSS, stick)


class Line:
    """The closed centre line, resampled to 5 m and smoothed over 50 m, or 20 m with tight."""
    def __init__(self, path, lateral, tight):
        rows = [tuple(map(float, row.split())) for row in Path(path).read_text().splitlines()]
        raw = [row[:2] for row in rows]
        wide = [row[2] for row in rows]
        raw.append(raw[0])
        even, left, width = [], 0.0, []
        for a, b, here in zip(raw, raw[1:], wide):
            length = math.dist(a, b)
            while left < length:
                even.append((a[0] + (b[0] - a[0]) * left / length, a[1] + (b[1] - a[1]) * left / length))
                width.append(here)
                left += 5
            left -= length
        n = self.n = len(even)
        k, w = (2, 3) if tight else (5, 6)
        self.points = [tuple(sum(even[(i + j) % n][c] for j in range(-k, k + 1)) / (2 * k + 1) for c in (0, 1)) for i in range(n)]
        self.gap = [math.dist(self.points[i], self.points[(i + 1) % n]) for i in range(n)]
        self.edges = []  # how far the middle of a car may be to either side of the smoothed line: a car is about 1.8 m wide
        for i in range(n):
            (ax, az), (bx, bz), (mx, mz) = self.points[i], self.points[(i + 1) % n], even[i]
            middle = ((bx - ax) * (mz - az) - (bz - az) * (mx - ax)) / self.gap[i]
            self.edges.append((middle - width[i] / 2 + 1.2, middle + width[i] / 2 - 1.2))
        self.top = []
        for i in range(n):
            a, b, c = self.points[i - w], self.points[i], self.points[(i + w) % n]
            turn = math.remainder(math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]), math.tau)
            self.top.append(min(80.0, math.sqrt(lateral * (math.dist(a, b) + math.dist(b, c)) / 2 / max(1e-4, abs(turn)))))
        self.at = None

    def locate(self, me):
        window = range(self.n) if self.at is None else range(self.at - 10, self.at + 30)
        self.at = min(window, key=lambda i: math.dist(self.points[i % self.n], me)) % self.n
        a, b = self.points[self.at], self.points[(self.at + 1) % self.n]
        return ((b[0] - a[0]) * (me[1] - a[1]) - (b[1] - a[1]) * (me[0] - a[0])) / math.dist(a, b)

    def place(self, car, me):
        """Metres along the course and to its side, from the player, for a car near by."""
        def along(at, spot):
            a, b = self.points[at % self.n], self.points[(at + 1) % self.n]
            x, z, gap = b[0] - a[0], b[1] - a[1], self.gap[at % self.n]
            return (x * (spot[0] - a[0]) + z * (spot[1] - a[1])) / gap, (x * (spot[1] - a[1]) - z * (spot[0] - a[0])) / gap
        near = min(range(self.at - 12, self.at + 25), key=lambda i: math.dist(self.points[i % self.n], car))
        there, side = along(near, car)
        return (near - self.at) * 5 + there - along(self.at, me)[0], side

    def room(self, reach=12):
        """The lanes that stay on the road for the next metres."""
        low = max(self.edges[(self.at + i) % self.n][0] for i in range(reach))
        high = min(self.edges[(self.at + i) % self.n][1] for i in range(reach))
        return (low, high) if low < high else ((low + high) / 2,) * 2

    def ahead(self, metres, lane=0.0):
        i = self.at
        while metres > self.gap[i]:
            metres -= self.gap[i]
            i = (i + 1) % self.n
        a, b, h = self.points[i], self.points[(i + 1) % self.n], metres / self.gap[i]
        lane /= math.dist(a, b)
        return a[0] + (b[0] - a[0]) * h - (b[1] - a[1]) * lane, a[1] + (b[1] - a[1]) * h + (b[0] - a[0]) * lane

    def limit(self, brake=6.0, reach=400):
        best, gone, i = 99.0, 0.0, self.at
        while gone < reach:
            best = min(best, math.sqrt(self.top[i] ** 2 + 2 * brake * max(0.0, gone - 10)))
            gone += self.gap[i]
            i = (i + 1) % self.n
        return best


def find_cars(hook, me):
    """The address of the first of six car records, or None in an event without opponents."""
    import numpy as np
    memory = np.frombuffer(hook.read(0, 32 << 20), "<f4")
    step = CAR_SIZE // 4
    for at in np.flatnonzero(np.abs(memory[:-step * CARS] - me[0]) < 0.02):
        spots = [memory[at + k * step:at + k * step + 3] for k in range(CARS)]
        if abs(spots[0][2] - me[2]) < 0.02 and all(1.5 < math.dist(spots[0][::2], q[::2]) < 150 for q in spots[1:]):
            return int(at) * 4
    return None


def race(hook, folder, path, lateral=8, tight=0):
    """The stick ignores about 34 units, then turns the car about half a second later. So aim from where the car will be."""
    line, last, yaw, rate, stuck, back, held, moved = Line(path, float(lateral), int(tight)), None, None, 0.0, 0, 0, None, False
    cars, tries, lane, others = None, 0, 0.0, {}
    with open(folder / "inputs.txt", "w") as inputs, open(folder / "pilot.txt", "w") as out:
        while (frame := hook.frame()) is not None:
            x, height, z = struct.unpack("<3f", hook.read(CAR, 12))
            me = x, z
            v = min(math.dist(me, last) * 60, 120) if last else 0.0
            heading = math.atan2(z - last[1], x - last[0]) if last and v > 3 else yaw
            if yaw is not None and heading is not None:
                rate += 0.25 * (max(-1, min(1, math.remainder(heading - yaw, math.tau) * 60)) - rate)
            yaw, last = heading, me
            side, limit, stick = line.locate(me), line.limit(), 128
            if cars is None and v > 5 and tries < 5 and frame % 60 == 0:
                cars, tries, lane = find_cars(hook, (x, height, z)), tries + 1, side
                out.write(f"{frame} cars at {cars and hex(cars)}\n")
            if cars:
                block, seen = hook.read(cars, CAR_SIZE * CARS), []
                for k in range(1, CARS):
                    spot = struct.unpack_from("<3f", block, k * CAR_SIZE)[::2]
                    before, others[k] = others.get(k, spot), spot
                    if math.dist(spot, me) < 70:
                        gap, across = line.place(spot, me)
                        if -8 < gap < 60:
                            seen.append((gap, across, min(90, math.dist(spot, before) * 60)))
                low, high = line.room()
                choices = [low + (high - low) * c / 16 for c in range(17)]
                want = min(choices, key=lambda c: 0.3 * abs(c) + 0.5 * abs(c - lane) + sum(
                    (2.5 - abs(c - across)) * (6 if gap < 25 else 2) for gap, across, _ in seen if abs(c - across) < 2.5))
                lane = max(low, min(high, lane + max(-0.04, min(0.04, want - lane))))
                for gap, across, speed in seen:
                    if gap > 0 and abs(side - across) < 2.1:
                        limit = min(limit, max(3.0, speed + 0.5 * (gap - 9)))
            if yaw is not None:
                delay = 0.35
                px, pz = x + v * delay * math.cos(yaw + rate * delay / 2), z + v * delay * math.sin(yaw + rate * delay / 2)
                tx, tz = line.ahead(v * delay + 10 + 0.6 * v, lane)
                error = math.remainder(math.atan2(tz - pz, tx - px) - yaw - rate * delay, math.tau)
                wish = 2 * v * math.sin(max(-1.5, min(1.5, error))) / max(8.0, math.hypot(tx - px, tz - pz))
                wish += 0.4 * (wish - rate)
                amount = abs(wish) / (0.14 / max(v, 10.0))
                if amount >= 1:
                    stick = round(128 + math.copysign(min(127, 34 + amount), wish))
            buttons = SQUARE if v > limit + 2 else CROSS if v < limit else 0
            moved = moved or v > 8
            stuck = stuck + 1 if moved and v < 4 else 0
            if stuck > 90:
                stuck, back = 0, 90
            if back:
                back -= 1
                buttons, stick = TRIANGLE, 255 - stick
            hook.pad(buttons, max(0, min(255, stick)))
            if (buttons, stick) != held:
                held = buttons, stick
                inputs.write(f"{frame} {buttons} {stick}\n")
            if frame % 30 == 0:
                out.write(f"{frame} at {line.at}/{line.n} v {v * 3.6:.0f} limit {limit * 3.6:.0f} side {side:.1f} "
                          f"rate {rate:.3f} stick {stick} buttons {buttons:04x} lane {lane:.1f}\n")
                out.flush()


if __name__ == "__main__":
    folder, mode, *rest = sys.argv[1:]
    try:
        {"snap": snap, "step": step, "race": race}[mode](Hook(Path(folder)), Path(folder), *(int(v) if v.isdigit() else v for v in rest))
    except (BrokenPipeError, ConnectionResetError):
        pass
