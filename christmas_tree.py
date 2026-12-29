#!/usr/bin/env python3
"""
ASCII Christmas Tree - terminal version.

A little animated Christmas tree made only from text characters.
The tree grows step by step: trunk, green branches, snow, string
lights, ornaments and finally a glowing star on top.

Run it:
    python3 christmas_tree.py
    python3 christmas_tree.py --seed 7
    python3 christmas_tree.py --no-animate   (print the final tree once)

Only the Python standard library is used. No internet, no files.
"""

import argparse
import math
import random
import sys
import time

# Tree size. Width must be odd so the star sits in the exact middle.
ROWS = 18          # foliage rows
WIDTH = 41         # total columns
CENTER = WIDTH // 2

LEAF_CHARS = "*#%@&"
LIGHT_CHARS = "•✦"
ORNAMENT_CHAR = "o"
SNOW_CHAR = "^"
STAR_CHAR = "★"
TRUNK_CHAR = "█"

# ANSI 256-colour codes, grouped by cell kind.
COLOURS = {
    "leaf_dark": "\033[38;5;22m",
    "leaf": "\033[38;5;34m",
    "leaf_light": "\033[38;5;46m",
    "snow": "\033[38;5;255m",
    "trunk": "\033[38;5;130m",
    "star": "\033[38;5;226m",
    "ornament_red": "\033[38;5;196m",
    "ornament_gold": "\033[38;5;220m",
}
LIGHT_COLOURS = [
    "\033[38;5;196m",   # red
    "\033[38;5;226m",   # yellow
    "\033[38;5;51m",    # cyan
    "\033[38;5;201m",   # pink
    "\033[38;5;208m",   # orange
]
RESET = "\033[0m"


def row_half_width(row):
    """Half width of a foliage row. Three tiers make the pine shape."""
    tier = row // 6
    step = row % 6
    return 1 + step * 2 + tier * 3


def make_tree(seed=42):
    """
    Build the full tree as a list of rows.
    Each cell is a dict: {"ch": character, "kind": what it is}.
    Empty places are None. The same seed always makes the same tree.
    """
    rng = random.Random(seed)
    grid = []

    # Star row (row 0 of the picture) plus a small glow cross.
    star_row = [None] * WIDTH
    star_row[CENTER] = {"ch": STAR_CHAR, "kind": "star"}
    grid.append(star_row)

    for row in range(ROWS):
        cells = [None] * WIDTH
        half = row_half_width(row)
        for x in range(CENTER - half, CENTER + half + 1):
            edge = abs(x - CENTER) >= half - 1
            roll = rng.random()
            if edge and roll < 0.30:
                # Snow resting on the branch tips.
                cells[x] = {"ch": SNOW_CHAR, "kind": "snow"}
            elif roll < 0.055:
                kind = "ornament_red" if rng.random() < 0.6 else "ornament_gold"
                cells[x] = {"ch": ORNAMENT_CHAR, "kind": kind}
            elif roll < 0.14:
                cells[x] = {"ch": rng.choice(LIGHT_CHARS), "kind": "light",
                            "phase": rng.randrange(len(LIGHT_COLOURS))}
            else:
                kind = rng.choice(["leaf_dark", "leaf", "leaf", "leaf_light"])
                cells[x] = {"ch": rng.choice(LEAF_CHARS), "kind": kind}
        grid.append(cells)

    # Trunk: three rows, three characters wide.
    for _ in range(3):
        cells = [None] * WIDTH
        for x in range(CENTER - 1, CENTER + 2):
            cells[x] = {"ch": TRUNK_CHAR, "kind": "trunk"}
        grid.append(cells)

    # Ground line of snow.
    ground = [None] * WIDTH
    for x in range(CENTER - 14, CENTER + 15):
        ground[x] = {"ch": "~", "kind": "snow"}
    grid.append(ground)
    return grid


def clean_progress(progress):
    if isinstance(progress, bool) or not isinstance(progress, (int, float)):
        return 0.0
    if math.isnan(progress):
        return 0.0
    return max(0.0, min(1.0, progress))


def visible_kinds(progress):
    """
    Which parts are shown at a growth progress from 0.0 to 1.0.
    Order: trunk -> foliage -> snow -> lights -> ornaments -> star.
    Foliage also grows row by row, handled in render().
    """
    progress = clean_progress(progress)
    kinds = set()
    if progress > 0.02:
        kinds.add("trunk")
    if progress > 0.10:
        kinds.update(["leaf_dark", "leaf", "leaf_light"])
    if progress > 0.55:
        kinds.add("snow")
    if progress > 0.65:
        kinds.add("light")
    if progress > 0.80:
        kinds.update(["ornament_red", "ornament_gold"])
    if progress > 0.90:
        kinds.add("star")
    return kinds


def foliage_rows_shown(progress):
    """How many foliage rows have grown (from the bottom up)."""
    progress = clean_progress(progress)
    if progress <= 0.10:
        return 0
    part = min(1.0, (progress - 0.10) / 0.45)
    return int(part * ROWS + 0.999)


def cell_colour(cell, tick):
    """ANSI colour for one cell. Lights change colour every tick."""
    if cell["kind"] == "light":
        return LIGHT_COLOURS[(cell.get("phase", 0) + tick) % len(LIGHT_COLOURS)]
    return COLOURS[cell["kind"]]


def render(grid, progress=1.0, tick=0, colour=True):
    """Turn the grid into one text frame (a string with new lines)."""
    kinds = visible_kinds(progress)
    shown = foliage_rows_shown(progress)
    lines = []
    for r, cells in enumerate(grid):
        # Foliage rows are grid rows 1..ROWS; they grow bottom first.
        if 1 <= r <= ROWS and (ROWS - r) >= shown:
            lines.append("")
            continue
        parts = []
        for cell in cells:
            if cell is None or cell["kind"] not in kinds:
                parts.append(" ")
            elif colour:
                parts.append(cell_colour(cell, tick) + cell["ch"] + RESET)
            else:
                parts.append(cell["ch"])
        lines.append("".join(parts).rstrip())
    return "\n".join(lines)


def animate(grid, seconds=6.0):
    """Play the growing animation, then twinkle until Ctrl+C."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float)):
        raise ValueError("seconds must be a positive number")
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError("seconds must be a positive number")
    start = time.time()
    tick = 0
    try:
        while True:
            progress = min(1.0, (time.time() - start) / seconds)
            frame = render(grid, progress, tick)
            sys.stdout.write("\033[H\033[2J" + frame + "\n")
            sys.stdout.write("\n  Merry Christmas!  (Ctrl+C to stop)\n")
            sys.stdout.flush()
            tick += 1
            time.sleep(0.35 if progress < 1.0 else 0.5)
    except KeyboardInterrupt:
        print("\nBye! Happy holidays.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Animated ASCII Christmas tree")
    parser.add_argument("--seed", type=int, default=42,
                        help="seed for the decorations (default 42)")
    parser.add_argument("--no-animate", action="store_true",
                        help="print the finished tree once and exit")
    parser.add_argument("--no-colour", action="store_true",
                        help="print without ANSI colours")
    args = parser.parse_args(argv)

    grid = make_tree(args.seed)
    # Animate only in a real terminal; pipes get one clean frame.
    if args.no_animate or not sys.stdout.isatty():
        print(render(grid, 1.0, 0, colour=not args.no_colour))
        print("\n  Merry Christmas!")
        return 0
    animate(grid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
