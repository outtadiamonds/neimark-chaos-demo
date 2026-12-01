"""Reproduce the three interface views used in each lecturer's guide."""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pygame

from ncorr import theme
from ncorr.app import App


def capture(app, path):
    app.screen.fill(theme.BG)
    app.screens[app.active].draw(app.screen)
    app.panel_toggle.draw(app.screen)
    pygame.image.save(app.screen, str(path))


def build(lang, folder):
    app = App(size=(1280, 720), lang=lang)
    for level, lecture in (("lecture", True), ("advanced", False)):
        app.open_experiment(lecture)
        motion = app.screens["motion"]
        for _ in range(4):
            motion._step()
        motion.update(0)
        capture(app, folder / f"{lang}-{level}.png")
    app.open_experiment(True)
    app._switch_tab("demo")
    demo = app.screens["demo"]
    demo.toggle_values()
    demo._step_click()  # First nonzero lag and its pair contributions.
    capture(app, folder / f"{lang}-pair.png")
    pygame.quit()


if __name__ == "__main__":
    out = ROOT / "theory" / "guide-images"
    out.mkdir(exist_ok=True)
    for language in ("ru", "en"):
        build(language, out)
