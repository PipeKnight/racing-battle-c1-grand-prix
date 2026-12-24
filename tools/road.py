"""Read the course's centre line from a guest memory dump and write it as one lap: x z half-width, one point per line.

The course is stored as sections of 72-byte records at an even spacing (10 m on
the C1, 2.5 m on Tsukuba), each starting with the floats x, y, z, half-width.
"""
import argparse
from pathlib import Path

import numpy as np

STRIDE = 18  # floats


def sections(path, shortest):
    data = np.fromfile(path, "<f4")
    data = np.where(np.isfinite(data) & (np.abs(data) < 2e4), data, 1e9).astype("f4")
    step = np.hypot(data[STRIDE:-3] - data[:-STRIDE - 3], data[STRIDE + 2:-1] - data[2:-STRIDE - 1])
    width = data[3:-STRIDE]
    good = (step > 1.5) & (step < 25) & (width > 2) & (width < 40)
    for phase in range(STRIDE):
        column, length = good[phase::STRIDE], step[phase::STRIDE]
        column[1:] &= np.abs(length[1:] - length[:-1]) < 0.4 * length[1:]
        edge = np.diff(np.concatenate(([0], column.view("i1"), [0])))
        for a, b in zip(np.nonzero(edge == 1)[0], np.nonzero(edge == -1)[0]):
            if b - a >= shortest:
                first = phase + a * STRIDE
                records = data[first:first + (b - a + 1) * STRIDE].reshape(-1, STRIDE)
                if np.ptp(records[:, 0]) + np.ptp(records[:, 2]) > 20:
                    yield first * 4, records[:, [0, 2, 3]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("memory", type=Path)
    parser.add_argument("line", type=Path)
    parser.add_argument("--start", type=float, nargs=2, required=True, help="x z of the car in the dump")
    parser.add_argument("--gap", type=float, default=30, help="longest gap between two sections in m")
    parser.add_argument("--skip", type=lambda t: int(t, 16), nargs="*", default=[], help="sections to leave out")
    args = parser.parse_args()
    parts = {at: p for at, p in sections(args.memory, 5) if at not in args.skip}
    for at, p in sorted(parts.items()):
        print(f"{at:#x} {len(p):4d} {p[0, :2].round().tolist()} {p[-1, :2].round().tolist()}")
    here = np.array(args.start)
    first = min(parts, key=lambda at: np.hypot(*(parts[at][:, :2] - here).T).min())
    chain, at = [first], first
    while True:
        end = parts[at][-1, :2]
        distance = {k: float(np.hypot(*(p[0, :2] - end))) for k, p in parts.items() if k not in chain or k == first}
        at = min(distance, key=distance.get)
        print(f"-> {at:#x} after {distance[at]:.0f} m")
        if at == first or distance[at] > args.gap:
            break
        chain.append(at)
    points = np.concatenate([parts[k] for k in chain])
    np.savetxt(args.line, points, "%.2f")
    print(f"{len(points)} points, {np.hypot(*np.diff(points[:, :2], axis=0).T).sum():.0f} m")


if __name__ == "__main__":
    main()
