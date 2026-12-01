"""Audience-controlled phase slalom."""
import math
import pygame

from .. import resources, theme
from ..i18n import t
from ..physics.slalom import GROWTH, KICKS, SlalomRun, new_course, point
from ..ui.plot import Axes, boxed_text, curve_line
from ..ui.widgets import Button, draw_text, fit_text
from .base import Screen


CHOICES = ("slalom_coast", "slalom_weak", "slalom_strong")
KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
        pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2}


class SlalomScreen(Screen):
    # Give the audience time to see the outcome before arriving at the next vote.
    RATE = math.pi / 2.4

    def __init__(self, app):
        super().__init__(app)
        self.moves = [Button(lambda i=i: self._move_label(i), lambda i=i: self.choose(i))
                      for i in range(len(KICKS))]
        self.again = Button(lambda: t("slalom_restart"), self.enter)
        self.back = Button(lambda: t("back"), lambda: app.show("games"))
        self.widgets = [*self.moves, self.again, self.back]
        self.run = None

    @staticmethod
    def _move_label(i):
        label = f"{i + 1}   {t(CHOICES[i])}"
        if i:
            label += f"   (−{theme.sig2(KICKS[i].h)})"
        return label

    def enter(self):
        previous = self.run.course if self.run else ()
        self.run = SlalomRun(new_course(previous))
        self._sync_buttons()

    def _sync_buttons(self):
        for i, button in enumerate(self.moves):
            button.visible = self.run.state != "finished"
            button.enabled = self.run.state == "vote"
            button.selected = (not button.enabled and bool(self.run.choices) and i == self.run.choices[-1])

    def choose(self, index):
        self.run.choose(index)
        self._sync_buttons()

    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in KEYS:
            if not getattr(event, "repeat", False):
                self.choose(KEYS[event.key])
            return True
        return super().handle(event)

    def update(self, dt):
        self.run.advance(self.RATE * dt)
        self._sync_buttons()

    def layout(self, w, h):
        self.u = theme.unit(h)
        self.plot = pygame.Rect(int(w * .075), int(h * .215), int(w * .52), int(h * .55))
        self.side = pygame.Rect(int(w * .655), int(h * .19), int(w * .29), int(h * .63))
        self.footer_y = int(h * .86)
        for i, button in enumerate(self.moves):
            button.rect = pygame.Rect(self.side.x, int(h * (.435 + i * .087)), self.side.width, int(h * .072))
            button.font_size = int(self.u * 1.68)
        bw = (self.side.width - self.u) // 2
        self.again.rect = pygame.Rect(self.side.x, self.footer_y, bw, int(h * .07))
        self.back.rect = self.again.rect.move(bw + self.u, 0)
        self.again.font_size = self.back.font_size = int(self.u * 1.25)

    def _axes(self):
        run = self.run
        # Give both dimensionless coordinates the same graphical scale on resize.
        aspect = self.plot.width / self.plot.height
        arc_limit = max(1.65, *(abs(y) for y in run.legs)) * GROWTH * max(1, 1 / aspect)
        gate_limit = max(max(abs(v), abs(x) / aspect) for x, v in run.gate.ends)
        ylim = max(arc_limit, gate_limit) * 1.10
        xlim = ylim * aspect
        return Axes(self.plot, (-xlim, xlim), (-ylim, ylim))

    def _arc(self, ax, launch, phase):
        count = max(1, math.ceil(phase * 22))
        return [ax.point(*point(launch, phase * i / count)) for i in range(count + 1)]

    def _draw_gate(self, surf, ax):
        gate = self.run.gate
        a, b = [pygame.Vector2(ax.point(*p)) for p in gate.ends]
        along = (b - a).normalize()
        normal = pygame.Vector2(-along.y, along.x)
        u = self.u
        upcoming = len(self.run.results) == self.run.gate_index
        on_target_arc = self.run.flight_arc in (None, gate.arc)
        color = theme.POSITIVE if upcoming and on_target_arc else theme.MUTED
        for pos, outward in ((a, -along), (b, along)):
            top = pos + normal * u * 1.1
            pygame.draw.line(surf, theme.FG, pos - normal * u * .38, top, max(2, u // 5))
            pygame.draw.polygon(surf, color, [top, top + outward * u, pos + normal * u * .4])
        label = t("slalom_gate", n=self.run.gate_index + 1)
        mid = (a + b) / 2
        # Keep the label outside the opening between the posts.
        anchor = "midleft" if mid.x >= ax.px(0) else "midright"
        dx = u * 2.4 if anchor == "midleft" else -u * 2.4
        font = resources.font(int(u * 1.12), bold=True)
        box = pygame.Rect((0, 0), font.size(label))
        setattr(box, anchor, (mid.x + dx, mid.y - u))
        box.clamp_ip(ax.rect.inflate(-8, -8))
        boxed_text(surf, label, font, theme.FG, topleft=box.topleft)

    def _draw_phase(self, surf, ax):
        u, run = self.u, self.run
        fs = int(u * 1.02)
        ax.frame(surf, fs, xticks=7, yticks=5, xlabel="x")
        pygame.draw.line(surf, theme.AXIS, (ax.px(0), ax.rect.top), (ax.px(0), ax.rect.bottom))
        draw_text(surf, "v", (ax.px(0) + 5, ax.rect.top), fs, bold=True)
        old_clip = surf.get_clip()
        surf.set_clip(ax.rect)
        last = len(run.legs) - 1
        for index, launch in enumerate(run.legs):
            end = run.phase if index == last else math.pi
            color = theme.PROCESS if index == last else theme.GRID
            curve_line(surf, color, False, self._arc(ax, launch, end))
            if index and launch != -GROWTH * run.legs[index - 1]:
                before = ax.point(0, -GROWTH * run.legs[index - 1])
                pygame.draw.line(surf, theme.NEGATIVE, before, ax.point(0, launch), max(2, u // 4))
        self._draw_gate(surf, ax)
        here = ax.point(*run.position)
        pygame.draw.circle(surf, theme.BG, here, int(u * .72))
        pygame.draw.circle(surf, theme.PROCESS, here, int(u * .56))
        surf.set_clip(old_clip)

    def _draw_spring(self, surf, ax):
        u, r = self.u, self.side
        y = r.y + int(1.8 * u)
        left, right = r.left + u, r.right - u
        x = r.centerx + self.run.position[0] / ax.x1 * (right - left) * .5
        pygame.draw.line(surf, theme.GRID, (left, y + u), (right, y + u), 2)
        pygame.draw.line(surf, theme.AXIS, (r.centerx, y + u * .8), (r.centerx, y + u * 1.4), 2)
        draw_text(surf, "x = 0", (r.centerx, y + u * 1.4), int(.94 * u), theme.MUTED, anchor="midtop")
        end = x - u
        coil = [(left, y)] + [(left + (end - left) * i / 16, y + (-1) ** i * u * .36)
                              for i in range(1, 16)] + [(end, y)]
        pygame.draw.lines(surf, theme.AXIS, False, coil, 2)
        pygame.draw.line(surf, theme.AXIS, (left, y - u * .8), (left, y + u * .8), 3)
        pygame.draw.circle(surf, theme.PROCESS, (x, y), int(u * .76))

    def draw(self, surf):
        w, h = surf.get_size()
        u, run, side = self.u, self.run, self.side
        left = int(w * .047)
        draw_text(surf, t("slalom_title"), (left, int(h * .033)), int(u * 2.65), bold=True)
        score = t("slalom_score", hits=sum(run.results), total=len(run.course))
        draw_text(surf, score, (side.right, int(h * .055)), int(u * 1.5), anchor="topright", bold=True)
        hint = t(f"slalom_goal_{run.gate.arc}")
        draw_text(surf, hint, (left, int(h * .125)), fit_text(hint, int(u * 1.28), w * .91))
        ax = self._axes()
        self._draw_phase(surf, ax)
        self._draw_spring(surf, ax)
        if run.state == "vote":
            title, description = t("slalom_vote"), t("slalom_raise")
        elif run.state == "finished":
            title, description = t("slalom_finish"), t("slalom_recap")
        else:
            title = t("slalom_moving")
            if run.flight_arc is not None:
                description = t("slalom_progress", current=run.flight_arc, target=run.gate.arc)
            else:
                description = t("slalom_next" if run.results else "slalom_approach")
        for msg, y, size, bold in ((title, .315, 1.75, True), (description, .377, 1.16, False)):
            draw_text(surf, msg, (side.left, int(h * y)), fit_text(msg, int(u * size), side.width, bold=bold), bold=bold)
        if run.state == "finished":
            for n, (choice, hit) in enumerate(zip(run.choices, run.results)):
                text = t("slalom_outcome", n=n + 1, choice=t(CHOICES[choice]),
                         result=t("slalom_yes" if hit else "slalom_no"))
                draw_text(surf, text, self.moves[n].rect.midleft, fit_text(text, int(u * 1.45), side.width),
                          theme.POSITIVE if hit else theme.NEGATIVE, anchor="midleft")
        x, v = run.position
        draw_text(surf, f"x = {theme.sig2(x)}     v = {theme.sig2(v)}", (side.left, int(h * .73)),
                  int(u * 1.2))
        if run.results:
            result = t("slalom_hit" if run.results[-1] else "slalom_miss", n=len(run.results))
            draw_text(surf, result, (left, self.footer_y), int(u * 1.6), bold=True,
                      color=theme.POSITIVE if run.results[-1] else theme.NEGATIVE)
        else:
            msg = t("slalom_controls")
            draw_text(surf, msg, (left, self.footer_y), fit_text(msg, int(u * 1.15), w * .55), theme.MUTED)
        super().draw(surf)
