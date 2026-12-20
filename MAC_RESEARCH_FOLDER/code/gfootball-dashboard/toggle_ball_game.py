"""
Reload-based ball-size toggle for the REAL gfootball 3D game.

The engine reads the ball mesh size only when a match loads and exposes no
runtime resize hook, so a true in-match toggle is impossible. This wraps the
real game instead: a GLOBAL hotkey flips the ball between normal and tiny and
relaunches the real 3D window (~a few seconds).

The hotkeys are global, so they work even while the GAME window is focused --
you do NOT need to click back into the terminal.

Run it yourself in PowerShell:
    py -3.9 toggle_ball_game.py

Controls (work from any window):
    F8   toggle ball size (normal <-> tiny) and reload the game
    F9   quit (closes the game, restores the normal ball)

Edit TINY_SCALE below to change how small "tiny" is.
"""

import subprocess
import sys

import keyboard                     # global system-wide hotkeys
import set_ball_size as bs          # reuse the mesh-scaling helpers

TINY_SCALE = 0.06                   # "tiny" ball size (6% of normal)
GAME_DIR = r"C:\Users\nithi"
GAME_CMD = [sys.executable, "-m", "gfootball.play_game", "--action_set=full"]

_proc = {"p": None}                 # shared handle to the running game
_state = {"tiny": False}
_busy = {"v": False}


def apply_size(tiny):
    if tiny:
        bs.set_scale(TINY_SCALE)
    else:
        bs.restore()


def launch():
    return subprocess.Popen(GAME_CMD, cwd=GAME_DIR)


def stop(proc):
    if proc and proc.poll() is None:
        proc.kill()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            pass


def on_toggle():
    if _busy["v"]:
        print("   (reload already in progress, ignoring)", flush=True)
        return
    _busy["v"] = True
    try:
        _state["tiny"] = not _state["tiny"]
        label = "TINY" if _state["tiny"] else "NORMAL"
        print(f"\n>>> F8: switching ball to {label}, reloading game...",
              flush=True)
        stop(_proc["p"])
        apply_size(_state["tiny"])
        _proc["p"] = launch()
        print(f">>> Reloaded. Ball is now {label}.", flush=True)
    finally:
        _busy["v"] = False


def main():
    bs.ensure_backup()
    apply_size(False)                       # start with a normal ball
    print("Launching real 3D game with NORMAL ball...", flush=True)
    _proc["p"] = launch()

    keyboard.add_hotkey("f8", on_toggle)
    print("\nReady. These keys work from ANY window (incl. the game):",
          flush=True)
    print("   F8 = toggle ball size (normal <-> tiny)", flush=True)
    print("   F9 = quit", flush=True)

    keyboard.wait("f9")                     # block until F9

    print("\nF9: quitting, closing game...", flush=True)
    stop(_proc["p"])
    bs.restore()
    print("Done. Ball restored to normal size.", flush=True)


if __name__ == "__main__":
    main()
