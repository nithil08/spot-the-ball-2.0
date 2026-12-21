"""Second-by-second ball maps: truth (blue), Gemini's reasoning (red), and both overlaid.

Each PNG has five panels, one per second, drawn on that second's own last frame
(the camera pans, so one background for all five seconds would be misleading).

Inputs in data/ (local only): the per-frame truth (corrected by truth_fixes.json), the gemini-4-neon CSV, and
neon_ball_labels.json (hand-read ball positions; see its _note).
Outputs in out/by_second/: 1_ground_truth/, 2_gemini/, 3_overlay/, errors_by_second.csv
"""
import csv
import json
import math
import subprocess
import textwrap
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from trace_reasoning import CELL, CELL_RE, COLS, DATA, HERE, OUT, ROWS, T_END, at, load_gt, parse_cell

BLUE, RED, INK, MUTED = "#2a78d6", "#e34948", "#1f1f1e", "#6b6a66"
CLIPS = HERE.parent / "GEN3_HARD_TWO" / "clips" / "full_visibility"
DEST = OUT / "by_second"
W, H = int(COLS * CELL), int(ROWS * CELL)
NEON = "gemini-4-neon_video_12clips-worst8-easy4_fps5_thinking-medium_n5.csv"
plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]


def sec_of(t):
    return min(int(t + 1e-6), 4)


def span(s):
    """Time span drawn in panel s: from the previous second's last frame to its own."""
    return max(0.0, s - 0.04), s + 0.96


def frames(clip):
    """Last frame of each second, washed out to grey."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(CLIPS / f"{clip}.mp4"), "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
    assert len(v) == 125, (clip, len(v))
    return [255 - (255 - v[s * 25 + 24].astype(float)) * 0.45 for s in range(5)]


def build(labels, answer):
    """[(t, x, y, kind, cell as written)], kind = timed | untimed | answer."""
    pts = [[0.5 if t == "S" else t, *parse_cell(CELL_RE.search(c)), "timed" if isinstance(t, (int, float)) else "untimed", c]
           for t, c in labels] + [[T_END, *answer, "answer", ""]]
    for i, p in enumerate(pts):
        if p[0] is None:                                  # always preceded by a placed point
            j = next(k for k in range(i, len(pts)) if pts[k][0] is not None)
            p[0] = pts[i - 1][0] + (pts[j][0] - pts[i - 1][0]) / (j - i + 1)
    assert all(a[0] <= b[0] for a, b in zip(pts, pts[1:])), pts
    return pts


def name(x, y):
    return f"{'ABCDEF'[min(int(y // CELL), 5)]}{min(int(x // CELL), 15) + 1}"


def piece(pts, s):
    """Gemini's line inside second s (None if it has not named a position yet)."""
    a, b = span(s)
    a = max(a, pts[0][0])
    if a > b + 1e-6:
        return None
    tr = [p[:3] for p in pts]
    mid = [(p[1], p[2]) for p in pts if a < p[0] < b]
    return [at(tr, a), *mid, at(tr, b)]


def error(gt, pts, s):
    tr = [p[:3] for p in pts]
    e = [math.dist(at(tr, t), (x, y)) / CELL for t, x, y in gt if sec_of(t) == s and t >= pts[0][0] - 1e-6]
    return sum(e) / len(e) if e else None


def draw(path, title, sub, bg, gt=None, pts=None, text=None):
    fig = plt.figure(figsize=(17, 12.1), facecolor="white")
    fig.text(0.03, 0.972, title, fontsize=21, weight="bold", color=INK, va="center")
    fig.text(0.03, 0.946, sub, fontsize=13, color=MUTED, va="center")
    pw, ph = 0.455, 0.455 * 17 / 12.1 * H / W
    for s in range(5):
        ax = fig.add_axes([0.03 + (s % 2) * 0.49, 0.655 - (s // 2) * 0.308, pw, ph])
        ax.imshow(bg[s], cmap="gray", vmin=0, vmax=255, extent=(0, W, H, 0))
        for c in range(1, COLS):
            ax.axvline(c * CELL, color="#bbb9b2", lw=0.5)
        for r in range(1, ROWS):
            ax.axhline(r * CELL, color="#bbb9b2", lw=0.5)
        a, b = span(s)
        head = f"Second {s + 1}"
        notes = ["ball visible" if s == 0 else "ball hidden"]
        ends = {}
        if gt:
            g = [(x, y) for t, x, y in gt if a - 1e-6 <= t <= b + 1e-6]
            for col, lw in (("white", 6.5), (BLUE, 3.2)):
                ax.plot(*zip(*g), color=col, lw=lw, solid_capstyle="round", solid_joinstyle="round", zorder=4)
            ax.plot(*g[0], "o", ms=9, mfc="white", mec=BLUE, mew=2.4, zorder=6)
            ax.plot(*g[-1], "X" if s == 4 else "o", ms=14 if s == 4 else 10, color=BLUE, mec="white", mew=1.5, zorder=7)
            ends["truth"] = g[-1]
            if not pts:
                cells = []
                for x, y in g:
                    if not cells or cells[-1] != name(x, y):
                        cells.append(name(x, y))
                notes.append(" → ".join(cells))
        if pts:
            line = piece(pts, s)
            said = [p for p in pts if p[3] != "answer" and sec_of(p[0]) == s]
            if line:
                ax.plot(*zip(*line), color="white", lw=5.5, zorder=4.5)
                ax.plot(*zip(*line), color=RED, lw=2.6, ls=(0, (2.2, 1.1)), zorder=5)
                ends["Gemini"] = line[-1]
                if s < 4:
                    ax.plot(*line[-1], "o", ms=9, mfc="white", mec=RED, mew=2.4, zorder=7)
            for p in said:
                ax.plot(p[1], p[2], "o" if p[3] == "timed" else "D", ms=11 if p[3] == "timed" else 9,
                        color=RED, mec="white", mew=1.5, zorder=8)
            if s == 4:
                ax.plot(*line[-1], "X", ms=14, color=RED, mec="white", mew=1.5, zorder=9)
            if gt:
                e = error(gt, pts, s)
                notes.append("Gemini has not placed the ball yet" if e is None else f"{e:.1f} cells apart on average")
                if line and e is not None:
                    ax.plot(*zip(ends["truth"], ends["Gemini"]), color=INK, lw=1.1, ls=":", zorder=3.5)
            if not said and s < 4:
                notes.append("nothing said here" + (", line is a guess" if line else ""))
            elif not gt:
                notes.append("says " + ", ".join(
                    p[4] + (f" at {p[0]:.1f} s" if p[3] == "timed" else " (no time given)")
                    for p in said) if said else "only the final answer")
        # labels go outside everything drawn in this panel, never on top of the paths
        drawn = (g if gt else []) + ((line or []) + [(p[1], p[2]) for p in said] if pts else [])
        top, bot = min([y for _, y in drawn], default=0) - 34, max([y for _, y in drawn], default=0) + 34
        order = sorted(ends, key=lambda k: ends[k][1])
        slots = [top, bot] if top > 12 and bot < H - 12 else [bot, bot + 36] if top <= 12 else [top - 36, top]
        if len(order) == 1:
            slots = [top if top > 12 else bot]
        for k, yy in zip(order, slots):
            x, y = ends[k]
            ax.text(min(max(x, 60), W - 60), yy, f"{k} {name(x, y)}", ha="center", va="center", fontsize=11,
                    weight="bold", color=INK, zorder=10,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=BLUE if k == "truth" else RED, lw=1, alpha=0.92))
        ax.set(xlim=(0, W), ylim=(H, 0))
        ax.set_xticks([(c + 0.5) * CELL for c in range(COLS)], range(1, COLS + 1))
        ax.set_yticks([(r + 0.5) * CELL for r in range(ROWS)], list("ABCDEF"))
        ax.xaxis.tick_top()
        ax.tick_params(length=0, labelsize=9.5, colors=MUTED, pad=2)
        for sp in ax.spines.values():
            sp.set_visible(False)
        x0 = ax.get_position().x0
        y1 = ax.get_position().y1 + 0.027
        fig.text(x0, y1, head, fontsize=14.5, weight="bold", color=INK, va="center")
        fig.text(x0 + 0.073, y1, f"{s}.0–{s + 1}.0 s  ·  " + "  ·  ".join(notes), fontsize=11, color=MUTED, va="center")
    # sixth slot: key, then the reasoning itself
    ax = fig.add_axes([0.53, 0.039, 0.445, ph + 0.03])
    ax.set(xlim=(0, 100), ylim=(100, 0))
    ax.axis("off")
    y = 4
    ax.text(0, y, "How to read this", fontsize=14.5, weight="bold", color=INK, va="center")

    def key(txt, col, marker=None, line=None, hollow=False):
        nonlocal y
        y += 7
        if line:
            ax.plot([0.5, 5], [y, y], color=col, lw=3, ls=line)
        if marker:
            ax.plot(2.7, y, marker, ms=10, color=col, mfc="white" if hollow else col, mec=col if hollow else "white", mew=1.8)
        ax.text(7.5, y, txt, fontsize=11.5, color=INK, va="center")
    if gt:
        key("true ball path during that second only (every frame)", BLUE, line="-")
        key("where the second starts (hollow) and ends (filled, × = final frame)", BLUE, "o")
    if pts:
        key("Gemini names this cell and gives a time", RED, "o")
        if any(p[3] == "untimed" for p in pts):
            key("Gemini names this cell, no time given (placed by order)", RED, "D")
        key("straight line filled in by us between Gemini's statements", RED, line=(0, (4, 2)))
        key("hollow: where that line is when the second ends;  × = final answer", RED, "o", hollow=True)
    if text:
        y += 9
        wrapped = textwrap.wrap(text, 112)
        ax.text(0, y, "Gemini's reasoning", fontsize=12.5, weight="bold", color=INK, va="center")
        ax.text(0, y + 4, "\n".join(wrapped), fontsize=9.6, color=INK, va="top", linespacing=1.3)
    else:
        y += 9
        ax.text(0, y, "Background: the last frame of that second. The camera pans, so cells are\n"
                      "positions on screen, not fixed spots on the pitch.", fontsize=11.5, color=MUTED, va="top", linespacing=1.4)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def render(job):
    clip, gt, call = job
    bg, n = frames(clip), clip[-2:]
    truth = name(*gt[-1][1:])
    draw(DEST / "1_ground_truth" / f"{clip}.png", f"Clip {n}: where the ball really went, second by second",
         f"Ground truth. Final cell {truth}.", bg, gt=gt)
    if call:
        i, pts, text, cell = call
        src = f"gemini-4-neon, run {i} of 5 (the most detailed of the five)"
        draw(DEST / "2_gemini" / f"{clip}.png", f"Clip {n}: where Gemini's reasoning says the ball went",
             f"{src}. Final answer {cell}.", bg, pts=pts, text=text)
        draw(DEST / "3_overlay" / f"{clip}.png", f"Clip {n}: truth (blue) against Gemini's reasoning (red)",
             f"{src}. Final answer {cell}, truth {truth}. Dotted line: the gap when the second ends.",
             bg, gt=gt, pts=pts, text=text)


def fix_truth(gts):
    """Apply truth_fixes.json (see its _note)."""
    for clip, marks in json.loads((HERE / "truth_fixes.json").read_text(encoding="utf8")).items():
        if clip != "_note":
            f, x, y = zip(*marks)
            for n in range(f[0], f[-1] + 1):
                gts[clip][n - 1] = (gts[clip][n - 1][0], float(np.interp(n, f, x)), float(np.interp(n, f, y)))
    return gts


def main():
    gts = fix_truth(load_gt())
    labels = json.loads((DATA / "neon_ball_labels.json").read_text(encoding="utf8"))
    calls = defaultdict(dict)
    with open(DATA / "gemini" / NEON, encoding="utf8") as fh:
        for r in csv.DictReader(fh):
            ans = float(r["x"]) / 1000 * W, float(r["y"]) / 1000 * H
            clip = r["video"][:-4]
            calls[clip][r["iteration"]] = build(labels[clip][r["iteration"]], ans), r["reasoning"], r["cell"]
    rows, chosen = [], {}
    for clip, its in calls.items():
        # most detailed call, never the most accurate one: seconds covered, then cells named, then run order
        rank = lambda i: (len({sec_of(p[0]) for p in its[i][0] if p[3] == "timed"}), len(its[i][0]), -int(i))
        chosen[clip] = max(its, key=rank)
        for i, (pts, _, _) in its.items():
            for s in range(5):
                e = error(gts[clip], pts, s)
                rows.append({"clip": clip, "iteration": i, "drawn": i == chosen[clip], "second": s + 1,
                             "timed_statements": sum(p[3] == "timed" and sec_of(p[0]) == s for p in pts),
                             "mean_err_cells": "" if e is None else round(e, 2)})
    jobs = [(c, gt, (chosen[c], *calls[c][chosen[c]]) if c in calls else None) for c, gt in sorted(gts.items())]
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(render, jobs))
    with open(DEST / "errors_by_second.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("drawn:", chosen)
    for who, sel in (("drawn", [r for r in rows if r["drawn"]]), ("all 60", rows)):
        for s in range(1, 6):
            q = [r for r in sel if r["second"] == s]
            e = [r["mean_err_cells"] for r in q if r["mean_err_cells"] != ""]
            print(who, "second", s, "timed statement in", sum(r["timed_statements"] > 0 for r in q), "/", len(q),
                  "| placed", len(e), "| mean err", round(sum(e) / len(e), 2) if e else None)
    # error at the stated moments only, so nothing we filled in is counted
    d = [math.dist((p[1], p[2]), min(gts[c], key=lambda g: abs(g[0] - p[0]))[1:]) / CELL
         for c, its in calls.items() for pts, _, _ in its.values() for p in pts if p[3] == "timed"]
    print("timed statements:", len(d), "mean err", round(sum(d) / len(d), 2), "median", round(sorted(d)[len(d) // 2], 2))


if __name__ == "__main__":
    main()
