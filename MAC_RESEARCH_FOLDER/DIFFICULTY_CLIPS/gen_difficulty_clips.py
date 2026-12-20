"""gen_difficulty_clips.py — 9 five-second clips, one per difficulty pairing.

A quick look at what the engine's own skill levels look like when they play each
other. BLUE is the left team, RED is the right team, and every combination of
{easy, medium, hard} x {easy, medium, hard} gets one clip:

    blue_easy_vs_red_easy      ... blue_hard_vs_red_hard      (9 total)

The difficulty numbers are gfootball's own presets, taken straight from the stock
scenarios so "medium" here means exactly what `11_vs_11_stochastic` means:

    easy 0.05   (11_vs_11_easy_stochastic)
    medium 0.60 (11_vs_11_stochastic)
    hard 0.95   (11_vs_11_hard_stochastic)

Everything else is held constant across the nine — same formation, same seed, same
camera, offsides on — so the only thing that differs between two clips is how good
the two sides are. This is a look-at-it batch, not a benchmark: no grid, no hidden
ball, no ground truth.

Each clip is one continuous passage of play: no goal, no restart awarded mid-clip,
and moderate ball movement, found by playing the match once for the observations
only and then replaying it to render the chosen window.

    python3 gen_difficulty_clips.py            # all nine
    LABEL=0 python3 gen_difficulty_clips.py    # no burnt-in corner caption

Output: clips/<name>.mov + manifest.json
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "clips"
WORK = HERE / "_work"

# The engine and the shared stimulus helpers live in the research repo next door.
SRC = Path.home() / "gfootball_src"
REPO = HERE.parent / "spot-the-ball-2.0"
for _p in (SRC, SRC / "third_party", REPO / "experiments"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

# ── format ──────────────────────────────────────────────────────────────────────
PSF = 4                     # physics steps per frame -> 100/4 = 25 observations/s
FPS = 25
CLIP_FRAMES = 125           # 5.0 s
WARMUP = 50                 # 2 s, so we never open on the static kick-off formation
LOG_STEPS = 400             # 16 s of match to choose a window from
STRIDE = 25                 # candidate windows start every 1 s
HUD_TOP, HUD_BOT, FRAME_H = 60, 180, 720   # crop the score strip and the radar panel
BUNDLE = "gen3"             # blue/red kits, per-team keeper kits, no player names
LABEL = os.environ.get("LABEL", "1") != "0"

# Ball path length over the window, in normalised pitch units. Same band the earlier
# batches used: below this the play is static, above it the ball is just pinging around.
PATH_MIN, PATH_MAX = 0.25, 1.30

DIFFICULTY = {"easy": 0.05, "medium": 0.60, "hard": 0.95}
ORDER = ["easy", "medium", "hard"]
SEEDS = [42, 7, 11, 23, 3]   # first seed that yields a clean window wins


# ── scenario ────────────────────────────────────────────────────────────────────
def eleven():
    """The 4-3-3-ish starting eleven every recent batch uses. Slot 0 is the keeper."""
    from scenario_factory import PlayerSpec as P
    return [
        P(-1.000, 0.000, "GK"),
        P(-0.010, 0.020, "RM"),
        P(-0.010, -0.020, "CF"),
        P(-0.422, -0.196, "LB"),
        P(-0.500, -0.064, "CB"),
        P(-0.500, 0.064, "CB"),
        P(-0.422, 0.196, "RB"),
        P(-0.184, -0.106, "CM"),
        P(-0.268, 0.000, "CM"),
        P(-0.184, 0.106, "CM"),
        P(-0.010, -0.216, "LM"),
    ]


def write_level(blue, red):
    """Emit the scenario for one pairing and return its level name.

    `deterministic=False` is deliberate: with it True the engine ignores the seed and
    every seed replays one identical match. With it False a given seed still replays
    bit-identically, which is all the log-then-render split needs.
    """
    from scenario_factory import ScenarioSpec, write_scenario
    name = f"dm_{blue}_vs_{red}"
    return write_scenario(ScenarioSpec(
        name=name, ball=(0.0, 0.0), left=eleven(), right=eleven(),
        game_duration=3000, deterministic=False, offsides=True,
        end_on_score=False, end_on_out=False, end_on_possession_change=False,
        left_difficulty=DIFFICULTY[blue], right_difficulty=DIFFICULTY[red],
    ), force=True)


# ── engine passes ───────────────────────────────────────────────────────────────
def _prep():
    """State the engine reads from the environment, set the same way on every pass.

    The bundle swap misses a second font handle, so GFOOTBALL_FONT is pointed at the
    bundle's blanked font or player-name captions leak back in.
    """
    from lib import use_bundle
    bundle = use_bundle(BUNDLE)
    blank = bundle / "media/fonts/alegreya/AlegreyaSansSC-ExtraBold.ttf"
    if blank.exists():
        os.environ["GFOOTBALL_FONT"] = str(blank)
    os.environ["GFOOTBALL_TEAM_GK_KITS"] = "1"   # keeper kit follows its own team's colour
    os.environ["GFOOTBALL_HIDE_SLOTS"] = ""


def _env(level, seed):
    from gfootball.env import config as cfg, football_env
    WORK.mkdir(parents=True, exist_ok=True)
    return football_env.FootballEnv(cfg.Config({
        "level": level, "players": [], "action_set": "full",
        "write_video": False, "dump_full_episodes": False, "dump_scores": False,
        "tracesdir": str(WORK), "real_time": False,
        "game_engine_random_seed": seed, "video_quality_level": 2,
        "display_game_stats": False, "physics_steps_per_frame": PSF,
    }))


def run_log(level, seed, steps):
    """Play the match once keeping observations only — no frames, so it is cheap.

    render() is called once up front so the sim advances on the same timing as the
    render pass; without it the logged play and the rendered play can drift apart.
    """
    _prep()
    env = _env(level, seed)
    env.render("rgb_array")
    env.reset()
    ball, gm, score = [], [], []
    for _ in range(steps):
        obs, _r, done, _i = env.step([])
        o = obs[0] if isinstance(obs, list) else obs
        ball.append(np.asarray(o["ball"], dtype=np.float32))
        gm.append(int(o["game_mode"]))
        score.append(list(map(int, o["score"])))
        if done:
            break
    env.close()
    return {"ball": np.array(ball), "game_mode": np.array(gm), "score": np.array(score)}


def render_window(level, seed, start, end):
    """Replay the same match and keep the HUD-cropped frames in [start, end)."""
    _prep()
    env = _env(level, seed)
    env.render("rgb_array")
    env.reset()
    frames = []
    for i in range(end):
        _obs, _r, done, _i = env.step([])
        if i >= start:
            frames.append(np.asarray(env.render("rgb_array"))[HUD_TOP:FRAME_H - HUD_BOT, :])
        if done:
            break
    env.close()
    return frames


# ── window choice ───────────────────────────────────────────────────────────────
SETPIECE = (1, 2, 3, 4, 5, 6)   # everything except GM_NORMAL (engine src/defines.hpp)


def continuous(balls):
    """No goal and no respot inside the window.

    A single-frame ball jump means the ENGINE moved the ball — a goal returning it to
    the centre spot, or a set piece being spotted — rather than the players moving it.
    The goal test needs |y| < 0.05 as well: a corner is taken from x = 1.011, past the
    goal line by definition, so |x| > 1.0 on its own rejects every real corner.
    """
    if len(balls) < 3:
        return False
    if float(np.linalg.norm(np.diff(balls[:, :2], axis=0), axis=1).max()) >= 0.35:
        return False
    return not bool(((np.abs(balls[:, 0]) > 1.0) & (np.abs(balls[:, 1]) < 0.05)).any())


def pick_window(log):
    """First continuous, moderate-movement window; falls back to the calmest one."""
    n = len(log["ball"])
    best = None
    for s in range(WARMUP, n - CLIP_FRAMES + 1, STRIDE):
        e = s + CLIP_FRAMES
        balls = log["ball"][s:e]
        gm = log["game_mode"][s:e]
        if not continuous(balls):
            continue
        # a restart AWARDED mid-window splits the clip into two unrelated passages;
        # one already pending when the window opens is just play resuming
        if any(gm[i] in SETPIECE and gm[i] != gm[i - 1] for i in range(1, len(gm))):
            continue
        if (log["score"][e - 1] != log["score"][s]).any():
            continue
        path = float(np.linalg.norm(np.diff(balls[:, :2], axis=0), axis=1).sum())
        if PATH_MIN <= path <= PATH_MAX:
            return s, path
        if best is None or abs(path - 0.6) < abs(best[1] - 0.6):
            best = (s, path)
    return best if best else (None, None)


# ── output ──────────────────────────────────────────────────────────────────────
def caption(frames, text):
    """Burn a small caption into the top-left corner of every frame."""
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 20)
    except OSError:
        font = ImageFont.load_default()
    out = []
    for f in frames:
        img = Image.fromarray(f)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 330, 30], fill=(0, 0, 0))
        d.text((8, 5), text, fill=(255, 255, 255), font=font)
        out.append(np.asarray(img))
    return out


def to_mov(frames, path):
    h, w = frames[0].shape[:2]
    p = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "pipe:0",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path),
    ], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {path}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = HERE / "manifest.json"
    done = {}
    if manifest_path.exists():
        done = {m["clip"]: m for m in json.loads(manifest_path.read_text())}

    for blue in ORDER:
        for red in ORDER:
            name = f"blue_{blue}_vs_red_{red}"
            if name in done and (OUT / f"{name}.mov").exists():
                print(f"{name}: already built, skipping")
                continue
            level = write_level(blue, red)
            for seed in SEEDS:
                log = run_log(level, seed, LOG_STEPS)
                start, path = pick_window(log)
                if start is not None:
                    break
                print(f"  {name}: seed {seed} gave no clean window, trying next")
            if start is None:
                print(f"{name}: NO WINDOW FOUND, skipped")
                continue
            frames = render_window(level, seed, start, start + CLIP_FRAMES)
            if LABEL:
                frames = caption(frames, f"BLUE {blue}  vs  RED {red}")
            to_mov(frames, OUT / f"{name}.mov")
            done[name] = {
                "clip": name, "file": f"clips/{name}.mov",
                "blue_team": blue, "blue_difficulty": DIFFICULTY[blue],
                "red_team": red, "red_difficulty": DIFFICULTY[red],
                "level": level, "seed": seed, "window_start": start,
                "frames": CLIP_FRAMES, "fps": FPS, "ball_path": round(path, 3),
            }
            manifest_path.write_text(json.dumps(list(done.values()), indent=2))
            print(f"{name}: seed={seed} start={start} path={path:.2f} -> clips/{name}.mov")

    print(f"\n{len(done)}/9 clips in {OUT}")


if __name__ == "__main__":
    main()
