"""Предсказание удара при следующем прохождении равновесия."""
from fractions import Fraction
import math
import random

import pygame

from .. import theme
from ..i18n import t
from ..physics import neimark as nm
from ..ui.plot import Axes, curve_line, dashed_polyline, point_marker
from ..ui.widgets import Button, draw_text, fit_text
from .base import Screen


class GamesMenu(Screen):
    def __init__(self, app):
        super().__init__(app)
        self.slalom = Button(lambda: t("slalom_title"), lambda: app.show("slalom"))
        self.quiz = Button(lambda: t("game_title"), lambda: app.show("game"))
        self.back = Button(lambda: t("back"), lambda: app.show("menu"))
        self.widgets = [self.slalom, self.quiz, self.back]

    def layout(self, w, h):
        u = theme.unit(h)
        for i, button in enumerate((self.slalom, self.quiz)):
            button.rect = pygame.Rect(int(w * .23), int(h * (.29 + .23 * i)), int(w * .54), int(h * .10))
            button.font_size = int(2 * u)
        self.back.rect = pygame.Rect(int(w * .76), int(h * .86), int(w * .17), int(h * .07))
        self.back.font_size = int(1.4 * u)

    def draw(self, surf):
        w, h = surf.get_size()
        u = theme.unit(h)
        draw_text(surf, t("games"), (w // 2, int(.10 * h)), 3 * u, bold=True, anchor="midtop")
        for btn, key in ((self.slalom, "slalom_menu_hint"), (self.quiz, "quiz_menu_hint")):
            draw_text(surf, t(key), (btn.rect.centerx, btn.rect.bottom + u // 2),
                      fit_text(t(key), int(1.3 * u), w * .8), theme.MUTED, anchor="midtop")
        super().draw(surf)


class KickGame(Screen):
    # Simple factors for mental arithmetic, including a round exactly at the threshold.
    params = nm.Params(1.25 ** 2, 1.0)
    starts = (-0.64, -0.96, 0.96, -0.80, -0.40, -1.12)

    def __init__(self, app):
        super().__init__(app)
        self.yes = Button(lambda: t("game_yes"), lambda: self.answer(True))
        self.no = Button(lambda: t("game_no"), lambda: self.answer(False))
        self.next = Button(lambda: t("game_again" if self.last_round else "game_next"), self.advance)
        self.back = Button(lambda: t("back"), lambda: app.show("games"))
        self.widgets = [self.yes, self.no, self.next, self.back]
        self.enter()

    def enter(self):
        self.trials = random.sample(self.starts, len(self.starts))
        self.index = self.score = 0
        self._start_trial()

    @property
    def last_round(self):
        return self.index == len(self.trials) - 1

    def _start_trial(self):
        self.motion = nm.Motion(self.params, self.trials[self.index])
        self.correct = None
        self.yes.visible = self.no.visible = True
        self.next.visible = False

    def answer(self, prediction):
        if self.correct is not None:
            return
        self.motion.advance(math.pi)
        self.correct = prediction == self.motion.halves[0].hit
        self.score += int(self.correct)
        self.yes.visible = self.no.visible = False
        self.next.visible = True

    def advance(self):
        if self.last_round:
            self.enter()
        else:
            self.index += 1
            self._start_trial()

    def layout(self, w, h):
        u = theme.unit(h)
        self.fs = int(1.35 * u)
        self.left = int(w * 0.09)
        self.width = w - 2 * self.left
        self.ax = Axes((self.left, int(h * 0.34), self.width, int(h * 0.35)), (-0.03, 1.13), (-1.65, 1.65))
        bw, bh = int(w * 0.19), int(h * 0.06)
        for idx, btn in enumerate((self.yes, self.no)):
            btn.rect = pygame.Rect(self.left + idx * (bw + u), int(h * 0.85), bw, bh)
        self.next.rect = self.yes.rect.union(self.no.rect)
        self.back.rect = pygame.Rect(w - self.left - bw, int(h * 0.85), bw, bh)
        for btn in self.widgets:
            btn.font_size = self.fs

    def draw(self, surf):
        h = surf.get_height()
        def line(text, height, size, **style):
            fs = fit_text(text, size, self.width, bold=style.get("bold", False))
            draw_text(surf, text, (self.left, int(h * height)), fs, **style)

        half = self.motion.halves[0]
        finished = self.last_round and self.correct is not None
        line(t("game_title"), 0.04, self.fs * 2, bold=True)
        line(t("game_score" if finished else "game_round", n=self.index + 1,
               total=len(self.trials), score=self.score), 0.12, self.fs, color=theme.MUTED)
        line(t("game_question", y=theme.sig2(half.y)), 0.19, self.fs, bold=True)
        line(t("game_rule", s=str(Fraction(self.params.s).limit_denominator()), a=theme.sig2(nm.A)), 0.25, self.fs)
        ax = self.ax
        ax.frame(surf, self.fs, xticks=5, yticks=4, xlabel="t / π")
        draw_text(surf, "v", (ax.rect.left + 4, ax.rect.top + 2), self.fs)
        dashed_polyline(surf, theme.MUTED, [ax.point(0, nm.A), ax.point(1, nm.A)], width=1)
        draw_text(surf, "a = 1", (ax.px(1) - 6, ax.py(nm.A) - 2), self.fs, theme.MUTED, anchor="bottomright")
        samples = 80
        end = samples if self.correct is not None else samples // 2
        points = [ax.point(i / samples, half.y * nm.shape(math.pi * i / samples, self.params.delta))
                  for i in range(end + 1)]
        curve_line(surf, theme.PROCESS, False, points)
        point_marker(surf, theme.PROCESS, points[0], 5)
        if self.correct is not None:
            before, after = ax.point(1, half.before), ax.point(1, half.after)
            if half.hit:
                pygame.draw.line(surf, theme.NEGATIVE, before, after, 3)
            point_marker(surf, theme.PROCESS, before, 5)
            if half.hit:
                point_marker(surf, theme.NEGATIVE, after, 5)
            outcome = t("game_hit", h=theme.sig2(self.params.h)) if half.hit else t("game_miss")
            line(t("game_result", feedback=t("game_correct" if self.correct else "game_wrong"),
                   before=theme.sig2(half.before), compare="≥" if half.hit else "<", a=theme.sig2(nm.A),
                   outcome=outcome, after=theme.sig2(half.after)), 0.76, self.fs, bold=True)
        super().draw(surf)
