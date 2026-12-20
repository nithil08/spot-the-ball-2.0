"""Turn Gemini's free-text reasoning into a ball trace and compare it to ground truth.

Inputs (all in data/, copied from cicl-stanford/soccer, see data/SOURCE_COMMIT):
  gemini/*.csv                       one row per (clip, fps, iteration) model call
  gen3_hard_two_ball_by_frame.csv    exact per-frame ball pixel for all 24 clips

A reasoning is turned into waypoints (time, x_px, y_px):
  * every grid cell named in the text ("B8", "B7/B8" -> midpoint of the two);
  * the time is the nearest timestamp in the same sentence ("00:03.200", "3 s");
  * sentences about the final frame are skipped (they list player positions, not
    the ball's path) and replaced by the model's answer, Point if given else Cell,
    pinned at the last frame;
  * untimed waypoints are spread evenly between the timed ones around them.
Cells are screen cells on a panning camera, which is also what the ground truth is.

Outputs (out/):
  traces.csv     every waypoint of every trace
  scores.csv     one row per model call: traceability + error vs ground truth
  summary.csv    per model file
  plots/<file>/clip_XX.png  ground-truth path vs every trace for that clip
"""
import csv
import math
import re
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA, OUT = HERE / "data", HERE / "out"
COLS, ROWS, CELL = 16, 6, 80.0          # 1280 x 480 frame, 80 px cells
T_HIDE, T_END = 1.0, 4.96               # ball removed at 1.0 s; last frame 4.96 s

CELL_RE = re.compile(r"\b([A-F])\s?(1[0-6]|[1-9])(?:\s?/\s?([A-F])?\s?(1[0-6]|[1-9]))?\b")
TIME_RE = re.compile(r"\b(\d{1,2}):(\d{2}(?:\.\d+)?)\b|\b(\d(?:\.\d+)?)\s?(?:s|sec|secs|seconds?)\b")
FINAL_RE = re.compile(r"final frame|last frame|by the end|end of the clip|at the end", re.I)


def cell_xy(row, col):
    return (col + 0.5) * CELL, (row + 0.5) * CELL


def parse_cell(m):
    r1, c1 = ord(m.group(1)) - 65, int(m.group(2)) - 1
    x, y = cell_xy(r1, c1)
    if m.group(4):                       # "B7/B8" or "B7/C7"
        r2 = ord(m.group(3)) - 65 if m.group(3) else r1
        x2, y2 = cell_xy(r2, int(m.group(4)) - 1)
        x, y = (x + x2) / 2, (y + y2) / 2
    return x, y


def parse_time(m):
    if m.group(1) is not None:
        return int(m.group(1)) * 60 + float(m.group(2))
    return float(m.group(3))


def waypoints(reasoning):
    """[(t or None, x, y)] in text order, final-frame sentences dropped."""
    pts = []
    for sent in re.split(r"(?<=[.!?])\s+", reasoning):
        if FINAL_RE.search(sent):
            continue
        times = [(m.start(), parse_time(m)) for m in TIME_RE.finditer(sent)]
        times = [(p, t) for p, t in times if 0 <= t <= 5.5]
        for m in CELL_RE.finditer(sent):
            t = min(times, key=lambda pt: abs(pt[0] - m.start()))[1] if times else None
            pts.append((t, *parse_cell(m)))
    return pts


def build_trace(reasoning, answer_xy):
    pts = waypoints(reasoning)
    if answer_xy:
        pts.append((T_END, *answer_xy))
    # keep timestamps monotone: a stated time earlier than the last one is dropped
    last = -1.0
    for i, (t, x, y) in enumerate(pts):
        if t is not None:
            if t < last:
                pts[i] = (None, x, y)
            else:
                last = t
    # spread untimed waypoints between timed neighbours
    anchors = [i for i, p in enumerate(pts) if p[0] is not None]
    out = []
    for i, (t, x, y) in enumerate(pts):
        if t is None:
            lo = max([a for a in anchors if a < i], default=None)
            hi = min([a for a in anchors if a > i], default=None)
            t0 = pts[lo][0] if lo is not None else 0.0
            t1 = pts[hi][0] if hi is not None else T_END
            i0 = lo if lo is not None else -1
            i1 = hi if hi is not None else len(pts)
            t = t0 + (t1 - t0) * (i - i0) / (i1 - i0)
        out.append((round(t, 3), x, y))
    return out, sum(p[0] is not None for p in pts)


def at(trace, t):
    """Linear interpolation of a [(t, x, y)] trace, clamped at the ends."""
    if t <= trace[0][0]:
        return trace[0][1:]
    for (t0, x0, y0), (t1, x1, y1) in zip(trace, trace[1:]):
        if t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            return x0 + f * (x1 - x0), y0 + f * (y1 - y0)
    return trace[-1][1:]


def load_gt():
    gt = defaultdict(list)
    with open(DATA / "gen3_hard_two_ball_by_frame.csv") as f:
        for r in csv.DictReader(f):
            gt[r["clip"]].append((float(r["time_s"]), float(r["x_px"]), float(r["y_px"])))
    return gt


def score(trace, gt):
    hidden = [g for g in gt if g[0] >= T_HIDE]
    err = [math.dist(at(trace, t), (x, y)) / CELL for t, x, y in hidden]
    # timing-free: how far is each waypoint from anywhere on the true hidden path
    path = [min(math.dist((x, y), (gx, gy)) for _, gx, gy in hidden) / CELL for _, x, y in trace]
    return sum(err) / len(err), max(err), sum(path) / len(path)


def label(n_way, n_timed):
    if n_way >= 3 and n_timed >= 2:
        return "full"
    if n_way >= 2:
        return "partial"
    return "endpoint"


def plot_clip(path, clip, gt, traces):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for c in range(COLS + 1):
        ax.axvline(c * CELL, color="#ddd", lw=0.6, zorder=0)
    for r in range(ROWS + 1):
        ax.axhline(r * CELL, color="#ddd", lw=0.6, zorder=0)
    vis = [g for g in gt if g[0] < T_HIDE]
    hid = [g for g in gt if g[0] >= T_HIDE - 0.04]
    ax.plot([g[1] for g in vis], [g[2] for g in vis], color="black", lw=2.5, label="truth (visible)")
    ax.plot([g[1] for g in hid], [g[2] for g in hid], color="black", lw=2.5, ls="--", label="truth (hidden)")
    ax.scatter(*gt[-1][1:], s=160, marker="*", color="gold", edgecolor="black", zorder=5, label="truth final")
    cmap = plt.get_cmap("tab10")
    for i, (name, tr) in enumerate(traces):
        ax.plot([p[1] for p in tr], [p[2] for p in tr], "-o", ms=3, lw=1.2, alpha=0.75,
                color=cmap(i % 10), label=name)
        ax.scatter(*tr[-1][1:], s=40, marker="x", color=cmap(i % 10), zorder=4)
    ax.set_xlim(0, COLS * CELL)
    ax.set_ylim(ROWS * CELL, 0)
    ax.set_xticks([(c + 0.5) * CELL for c in range(COLS)], [str(c + 1) for c in range(COLS)])
    ax.set_yticks([(r + 0.5) * CELL for r in range(ROWS)], list("ABCDEF"))
    ax.xaxis.tick_top()
    ax.set_aspect("equal")
    ax.set_title(clip, loc="left")
    ax.legend(fontsize=6, loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    gt = load_gt()
    OUT.mkdir(exist_ok=True)
    trace_rows, score_rows = [], []
    for f in sorted((DATA / "gemini").glob("*.csv")):
        by_clip = defaultdict(list)
        with open(f) as fh:
            for r in csv.DictReader(fh):
                clip = r["video"].replace(".mp4", "")
                if r.get("x") and r.get("y"):
                    ans = float(r["x"]) / 1000 * COLS * CELL, float(r["y"]) / 1000 * ROWS * CELL
                elif r.get("row") and r.get("col"):
                    ans = cell_xy(int(r["row"]), int(r["col"]))
                else:
                    ans = None
                trace, n_timed = build_trace(r["reasoning"], ans)
                if not trace:
                    continue
                n_way = len(trace) - (ans is not None)
                mean_e, max_e, path_e = score(trace, gt[clip])
                # baseline: straight line from where the ball vanished to the model's answer
                handoff = [g for g in gt[clip] if g[0] < T_HIDE][-1]
                line_e = score([handoff, (T_END, *trace[-1][1:])], gt[clip])[0]
                tag = f"fps{r.get('fps', '')}-it{r.get('iteration', '')}"
                score_rows.append({
                    "file": f.stem, "clip": clip, "fps": r.get("fps", ""), "iteration": r.get("iteration", ""),
                    "n_waypoints": n_way, "n_timed": n_timed, "traceable": label(n_way, n_timed),
                    "mean_err_cells": round(mean_e, 2), "max_err_cells": round(max_e, 2),
                    "waypoint_to_path_cells": round(path_e, 2),
                    "straight_line_err_cells": round(line_e, 2),
                    "final_err_cells": round(math.dist(trace[-1][1:], gt[clip][-1][1:]) / CELL, 2),
                })
                for t, x, y in trace:
                    trace_rows.append({"file": f.stem, "clip": clip, "call": tag,
                                       "t": t, "x_px": round(x, 1), "y_px": round(y, 1)})
                by_clip[clip].append((tag, trace))
        for clip, traces in sorted(by_clip.items()):
            plot_clip(OUT / "plots" / f.stem / f"{clip}.png", clip, gt[clip], traces)

    def write(name, rows):
        with open(OUT / name, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    write("traces.csv", trace_rows)
    write("scores.csv", score_rows)
    summary = []
    for stem in sorted({s["file"] for s in score_rows}):
        rows = [s for s in score_rows if s["file"] == stem]
        full = [s for s in rows if s["traceable"] == "full"]
        mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else ""
        summary.append({
            "file": stem, "calls": len(rows),
            "full": len(full), "partial": sum(s["traceable"] == "partial" for s in rows),
            "endpoint_only": sum(s["traceable"] == "endpoint" for s in rows),
            "median_waypoints": sorted(s["n_waypoints"] for s in rows)[len(rows) // 2],
            "mean_err_cells": mean([s["mean_err_cells"] for s in rows]),
            "straight_line_err_cells": mean([s["straight_line_err_cells"] for s in rows]),
            "full_mean_err_cells": mean([s["mean_err_cells"] for s in full]),
            "full_straight_line_err_cells": mean([s["straight_line_err_cells"] for s in full]),
            "full_waypoint_to_path_cells": mean([s["waypoint_to_path_cells"] for s in full]),
            "final_err_cells": mean([s["final_err_cells"] for s in rows]),
        })
    write("summary.csv", summary)
    for s in summary:
        print(s)


if __name__ == "__main__":
    main()
