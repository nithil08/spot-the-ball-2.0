"""
Resize THE ball in the real gfootball 3D game by scaling its mesh.

The ball's shape is a sphere mesh in the engine asset
  .../gfootball_engine/data/media/objects/balls/generic.ase
(default radius 0.11). Ball *physics* uses separate code constants, so shrinking
the visual mesh makes the ball tiny-but-present without breaking gameplay.

A one-time backup (generic.ase.bak) is created so this is fully reversible.

Usage:
    py -3.9 set_ball_size.py 0.08     # scale to 8% of normal -> a tiny dot
    py -3.9 set_ball_size.py restore  # put the original ball back
    py -3.9 set_ball_size.py status   # show current scale vs original

Note: this is a global, before-launch change (one ball in the game), not a live
in-match toggle. Restart the game after changing it.
"""

import os
import re
import shutil
import sys

ASE = (r"C:\Users\nithi\AppData\Local\Programs\Python\Python39\Lib"
       r"\site-packages\gfootball_engine\data\media\objects\balls\generic.ase")
BAK = ASE + ".bak"

VERT_RE = re.compile(
    r"(\*MESH_VERTEX\s+\d+\s+)(-?[\d.]+)(\s+)(-?[\d.]+)(\s+)(-?[\d.]+)")


def ensure_backup():
    if not os.path.exists(BAK):
        shutil.copy2(ASE, BAK)
        print(f"Backup created: {BAK}")


def current_radius(path):
    t = open(path).read()
    xs = [abs(float(m.group(2))) for m in VERT_RE.finditer(t)]
    return max(xs) if xs else 0.0


def set_scale(scale):
    ensure_backup()
    # Always scale relative to the ORIGINAL mesh so repeated runs are absolute,
    # not compounding.
    src = open(BAK).read()

    def repl(m):
        x = float(m.group(2)) * scale
        y = float(m.group(4)) * scale
        z = float(m.group(6)) * scale
        return f"{m.group(1)}{x:.6f}{m.group(3)}{y:.6f}{m.group(5)}{z:.6f}"

    out = VERT_RE.sub(repl, src)
    with open(ASE, "w") as f:
        f.write(out)
    print(f"Ball scaled to {scale:.3f}x  "
          f"(radius {current_radius(BAK):.4f} -> {current_radius(ASE):.4f}). "
          f"Restart the game to see it.")


def restore():
    if not os.path.exists(BAK):
        print("No backup found; nothing to restore.")
        return
    shutil.copy2(BAK, ASE)
    print(f"Original ball restored (radius {current_radius(ASE):.4f}).")


def status():
    orig = current_radius(BAK) if os.path.exists(BAK) else None
    cur = current_radius(ASE)
    print(f"current ball radius: {cur:.4f}")
    if orig is not None:
        print(f"original ball radius: {orig:.4f}  ->  {cur / orig:.3f}x")
    else:
        print("no backup yet (ball is at original size)")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return
    arg = sys.argv[1].lower()
    if arg == "restore":
        restore()
    elif arg == "status":
        status()
    else:
        try:
            scale = float(arg)
        except ValueError:
            print(f"Unrecognized argument: {arg!r}")
            print(__doc__)
            return
        if not (0.001 <= scale <= 2.0):
            print("Pick a scale between 0.001 and 2.0 (e.g. 0.08).")
            return
        set_scale(scale)


if __name__ == "__main__":
    main()
