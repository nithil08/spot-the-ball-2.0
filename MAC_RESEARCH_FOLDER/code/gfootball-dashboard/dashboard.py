"""
gfootball occlusion dashboard — bot vs bot, top-down view.

Hide individual players and/or the ball for fixed time windows, then let them
reappear. Occlusion is purely visual: the simulation never knows, so physics
stays consistent. Use this to probe what visual cues a vision model relies on
for team / agent inference.

The realistic 3D camera frame can't be masked reliably (the engine doesn't
expose its moving-camera projection), so we render our own exact top-down pitch
from the raw player/ball positions and simply skip drawing whatever is hidden.

Run:
    py -3.9 dashboard.py

Live controls (focus the view window first):
    TAB        switch the ACTIVE team (LEFT <-> RIGHT) that number keys target
    0-9        toggle hide/show that player number on the ACTIVE team
    t          toggle player #10 on the ACTIVE team
    g          toggle the goalkeeper (#0) on the ACTIVE team
    b          toggle the ball
    r          reset: show everything again
    q          quit

The SCHEDULE below still applies on top of manual toggles, so an entity is
hidden if EITHER a schedule window is active OR you've toggled it off by hand.
Leave SCHEDULE empty ([]) if you only want to drive it by keyboard.
"""

import numpy as np
import cv2
from gfootball.env import football_env, config as gfconfig
from gfootball.env import football_action_set as fas

# --------------------------------------------------------------------------
# CONFIG — edit this and re-run.
# --------------------------------------------------------------------------

# Each entry hides one entity during step window [start, end) (end exclusive).
#   entity: 'left' | 'right' | 'ball'
#   idx:    player index 0..10 (ignored for 'ball'; index 0 is the goalkeeper)
#   start, end: env step numbers
# The match runs at ~10 steps/sec wall-clock, so 30 steps ~= 3 seconds.
SCHEDULE = []   # empty -> drive purely by keyboard. Example timed schedule:
# SCHEDULE = [
#     {"entity": "left",  "idx": 7, "start": 100, "end": 250},
#     {"entity": "ball",            "start": 400, "end": 450},
#     {"entity": "right", "idx": 0, "start": 500, "end": 650},  # their keeper
# ]

MAX_STEPS   = 3001     # one full episode; env auto-resets after this
WRITE_VIDEO = False    # set True to also save out.mp4 of the (occluded) view
VIDEO_PATH  = "C:\\Users\\nithi\\gfootball-dashboard\\out.mp4"

# Entities hidden by live keypress. Keys are ("left", idx) / ("right", idx) /
# ("ball", None). Mutated by the keyboard handler in main().
MANUAL_HIDDEN = set()

# --------------------------------------------------------------------------
# Pitch rendering
# --------------------------------------------------------------------------

W, H = 960, 540                 # view size in pixels
MARGIN = 40
# gfootball field coords: x in [-1, 1], y in [-0.42, 0.42] (1/2.25).
X_MIN, X_MAX = -1.0, 1.0
Y_MIN, Y_MAX = -1.0 / 2.25, 1.0 / 2.25

PITCH_GREEN = (40, 120, 40)     # BGR
LINE_COLOR  = (200, 200, 200)
LEFT_COLOR  = (230, 120, 40)    # blue-ish team (BGR)
RIGHT_COLOR = (40, 40, 230)     # red team
GK_RING     = (0, 255, 255)     # yellow ring marks goalkeepers
BALL_COLOR  = (255, 255, 255)


def field_to_px(x, y):
    px = MARGIN + (x - X_MIN) / (X_MAX - X_MIN) * (W - 2 * MARGIN)
    py = MARGIN + (y - Y_MIN) / (Y_MAX - Y_MIN) * (H - 2 * MARGIN)
    return int(px), int(py)


def draw_pitch():
    img = np.full((H, W, 3), PITCH_GREEN, dtype=np.uint8)
    tl = field_to_px(X_MIN, Y_MIN)
    br = field_to_px(X_MAX, Y_MAX)
    cv2.rectangle(img, tl, br, LINE_COLOR, 2)
    mid_top = field_to_px(0.0, Y_MIN)
    mid_bot = field_to_px(0.0, Y_MAX)
    cv2.line(img, mid_top, mid_bot, LINE_COLOR, 2)
    cv2.circle(img, field_to_px(0.0, 0.0), 50, LINE_COLOR, 2)
    # goal boxes
    for sign in (-1, 1):
        gx = X_MAX * sign
        c1 = field_to_px(gx, -0.2)
        c2 = field_to_px(gx - sign * 0.15, 0.2)
        cv2.rectangle(img, c1, c2, LINE_COLOR, 1)
    return img


def is_hidden(entity, idx, step):
    key = (entity, None) if entity == "ball" else (entity, idx)
    if key in MANUAL_HIDDEN:
        return True
    for rule in SCHEDULE:
        if rule["entity"] != entity:
            continue
        if entity != "ball" and rule.get("idx") != idx:
            continue
        if rule["start"] <= step < rule["end"]:
            return True
    return False


def _label(entity, idx):
    return "ball" if entity == "ball" else f"{entity}#{idx}"


def active_hides(step):
    out = {_label(e, i) for (e, i) in MANUAL_HIDDEN}
    for rule in SCHEDULE:
        if rule["start"] <= step < rule["end"]:
            out.add(_label(rule["entity"], rule.get("idx")))
    return sorted(out)


def draw_team(img, coords, roles, color, team_name, step):
    for i, (x, y) in enumerate(coords):
        if is_hidden(team_name, i, step):
            continue
        p = field_to_px(x, y)
        cv2.circle(img, p, 9, color, -1)
        cv2.circle(img, p, 9, (0, 0, 0), 1)
        if roles is not None and roles[i] == 0:   # e_PlayerRole_GK == 0
            cv2.circle(img, p, 13, GK_RING, 2)
        cv2.putText(img, str(i), (p[0] - 4, p[1] + 4),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 0), 1, cv2.LINE_AA)


def main():
    print("Creating bot-vs-bot environment...", flush=True)
    # Build the base FootballEnv directly. create_environment() wraps it in gym
    # 0.26 wrappers that expect a 5-tuple step() while gfootball returns 4, which
    # crashes. The base env returns 4-tuples and exposes full raw observations.
    # We "control" one left player but feed it the built-in-AI action every step,
    # so the match is effectively bot-vs-bot while all 22 positions stay visible.
    c = gfconfig.Config({
        "level": "11_vs_11_stochastic",
        "action_set": "full",
        "players": ["agent:left_players=1,right_players=0"],
        "real_time": False,
    })
    env = football_env.FootballEnv(c)
    action_set = fas.get_action_set({"action_set": "full"})
    builtin_ai = [i for i, a in enumerate(action_set) if "builtin" in str(a)][0]
    env.reset()

    writer = None
    if WRITE_VIDEO:
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(VIDEO_PATH, fourcc, 20.0, (W, H))

    print("Running. Focus the window. TAB=team  0-9/t/g=player  b=ball  "
          "r=reset  q=quit", flush=True)
    win = "gfootball occlusion view"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, W, H)

    active_team = "left"

    def toggle(key_tuple):
        if key_tuple in MANUAL_HIDDEN:
            MANUAL_HIDDEN.discard(key_tuple)
        else:
            MANUAL_HIDDEN.add(key_tuple)

    step = 0
    while step < MAX_STEPS:
        o = env.observation()[0]
        img = draw_pitch()

        draw_team(img, o["left_team"],  o.get("left_team_roles"),
                  LEFT_COLOR, "left", step)
        draw_team(img, o["right_team"], o.get("right_team_roles"),
                  RIGHT_COLOR, "right", step)

        if not is_hidden("ball", None, step):
            bx, by = o["ball"][0], o["ball"][1]
            cv2.circle(img, field_to_px(bx, by), 6, BALL_COLOR, -1)
            cv2.circle(img, field_to_px(bx, by), 6, (0, 0, 0), 1)

        score = o.get("score", [0, 0])
        hidden = active_hides(step)
        hud = (f"step {step}  score {score[0]}-{score[1]}  "
               f"ACTIVE:{active_team.upper()}")
        if hidden:
            hud += "   HIDDEN: " + ", ".join(hidden)
        cv2.putText(img, hud, (10, H - 12), cv2.FONT_HERSHEY_SIMPLEX,
                    0.55, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(img, "TAB team  0-9/t/g player  b ball  r reset  q quit",
                    (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                    (230, 230, 230), 1, cv2.LINE_AA)

        cv2.imshow(win, img)
        if writer is not None:
            writer.write(img)

        key = cv2.waitKey(1) & 0xFF
        if key in (ord("q"), ord("Q")):
            break
        elif key == 9:                       # TAB — switch active team
            active_team = "right" if active_team == "left" else "left"
        elif key == ord("b"):
            toggle(("ball", None))
        elif key == ord("r"):
            MANUAL_HIDDEN.clear()
        elif key == ord("g"):                # goalkeeper = player 0
            toggle((active_team, 0))
        elif key == ord("t"):                # the 11th player, #10
            toggle((active_team, 10))
        elif ord("0") <= key <= ord("9"):
            toggle((active_team, key - ord("0")))

        _, _, done, _ = env.step([builtin_ai])
        step += 1
        if done:
            env.reset()

    if writer is not None:
        writer.release()
    cv2.destroyAllWindows()
    env.close()
    print("Done.", flush=True)


if __name__ == "__main__":
    main()
