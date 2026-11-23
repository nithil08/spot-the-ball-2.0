"""Generate extra 0s-visible / 5s-hidden clips from scenarios with more players.

Same pipeline as gen_visibility_variants.py (noname_ball_invisible bundle, HUD
cropped, 32x12 grid, title bar, no names), but with 5v5 and 11v11 scenarios
instead of academy_3_vs_1_with_keeper.

Full-match scenarios start at kickoff, where the ball sits on the centre spot.
A 0s-visible clip starting there would give the answer away, so each render
runs WARMUP steps first and only the last 50 frames are kept.

For each clip we also render the ball-visible (noname) version of the same
frames as a reference, so the hidden ball's location can be checked.

Output: results/0s_vis_more_players/
"""

import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from gen_visibility_variants import WORKER, crop_frame, burn_grid, burn_title  # noqa: E402
from lib import frames_to_mov  # noqa: E402

OUT = Path(__file__).parent / "results" / "0s_vis_more_players"

STEPS = 50     # 5 seconds @ 10 fps
WARMUP = 100   # 10 s of play before the clip starts, to get off the kickoff

# (level, seed, short name)
CLIPS = [
    ("5_vs_5",              23, "5v5"),
    ("11_vs_11_stochastic", 23, "11v11"),
    ("11_vs_11_stochastic", 42, "11v11"),
]


def render_bundle(level: str, seed: int, bundle: str, work_dir: Path) -> list:
    """Render WARMUP+STEPS frames in a fresh subprocess; return the last STEPS."""
    work_dir.mkdir(parents=True, exist_ok=True)
    out_npy = work_dir / f"{bundle}.npy"
    result = subprocess.run(
        [sys.executable, str(WORKER), level, str(seed), bundle,
         str(WARMUP + STEPS), str(out_npy)],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"  Worker stderr:\n{result.stderr[-800:]}")
        raise RuntimeError(f"Worker failed (exit {result.returncode})")
    frames_arr = np.load(str(out_npy))
    print(f"  rendered {bundle}: {len(frames_arr)} frames")
    return [frames_arr[i] for i in range(len(frames_arr) - STEPS, len(frames_arr))]


def write_clip(frames: list, title: str, subtitle: str, out_path: Path) -> float:
    processed = [burn_title(burn_grid(crop_frame(f)), title, subtitle) for f in frames]
    frames_to_mov(processed, out_path, crop_hud=False)
    return out_path.stat().st_size / 1_048_576


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    for level, seed, short in CLIPS:
        stem = f"{short}_seed{seed}"
        print(f"\n{stem} ({level})")
        work = OUT / "_work" / stem
        frames_hid = render_bundle(level, seed, "noname_ball_invisible", work)
        frames_vis = render_bundle(level, seed, "noname", work)

        subtitle = f"{level} | seed={seed} | 32x12 grid | no player names"
        hid_path = OUT / f"{stem}_0s_vis_5s_hid.mov"
        size_mb = write_clip(frames_hid, "VISIBLE: 0s  →  HIDDEN: 5s   (total: 5s)",
                             subtitle, hid_path)
        ref_path = OUT / f"{stem}_REFERENCE_ball_visible.mov"
        write_clip(frames_vis, "REFERENCE — ball visible (answer key)", subtitle, ref_path)
        print(f"  {hid_path.name}  {size_mb:.1f} MB  (+ {ref_path.name})")
        results.append((hid_path.name, level, seed, size_mb))

    print(f"\ndone -> {OUT}")

    from log_entry import log
    log(
        "Generated 0s-visible clips with more players (gen_0s_vis_more_players.py)",
        f"5s clips, ball hidden throughout, after {WARMUP // 10}s warmup off the kickoff",
        *[f"{name}: {level}, seed={seed}, {sm:.1f} MB" for name, level, seed, sm in results],
        "Each has a *_REFERENCE_ball_visible.mov answer key rendered with the same seed",
        "Output: experiments/nithil_work/results/0s_vis_more_players/",
    )


if __name__ == "__main__":
    main()
