import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

from ncorr import config, resources, theme
from ncorr.app import App
from tests.test_ui_smoke import click


class FinalLectureTest(unittest.TestCase):
    def test_step_button_and_arrow_add_one_lag_in_each_view(self):
        app = App(size=(1280, 720))
        self.addCleanup(pygame.quit)
        self.addCleanup(resources.clear_cache)
        arrow = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)
        for lecture, mode, fast in ((True, "d", False), (False, "d", False),
                                    (False, "d", True), (False, "c", True)):
            with self.subTest(lecture=lecture, mode=mode, fast=fast):
                app.open_experiment(lecture)
                click(app, app.tabs.buttons[1].rect.center)
                s = app.screens["demo"]
                click(app, s.preset_sel.buttons[1].rect.center)
                if not lecture:
                    click(app, s.mode_sel.buttons[int(mode == "c")].rect.center)
                    click(app, s.explain_sel.buttons[int(fast)].rect.center)
                s.speed = 4
                app.readouts[lecture] = False
                click(app, s.b_reset.rect.center)
                self.assertEqual(s.current_lag(), (0, 1.0))
                for index, lag in enumerate(s.lags[1:], 1):
                    if index % 2:
                        click(app, s.b_step.rect.center)
                    else:
                        app._handle(arrow)
                    self.assertEqual(s.built, index + 1)
                    self.assertEqual(s.shift, lag)
                    self.assertEqual(s.current_lag(), (lag, 1.0))
                    self.assertIsNone(s.phase)
                    self.assertFalse(s.running or s.filling)
                self.assertFalse(s.b_step.enabled)
                app._handle(arrow)
                self.assertEqual(s.built, len(s.lags))
                click(app, s.b_reset.rect.center)
                self.assertTrue(s.b_step.enabled)

    def test_run_draws_the_next_bar_as_soon_as_the_series_has_shifted(self):
        app = App(size=(1280, 720))
        self.addCleanup(pygame.quit)
        self.addCleanup(resources.clear_cache)
        app.open_experiment(True)
        click(app, app.tabs.buttons[1].rect.center)
        screen = app.screens["demo"]
        axis = screen.axes[3]

        def painted_height(lag):
            app.screen.fill(theme.BG)
            screen.draw(app.screen)
            # Сбоку от курсора сдвига, чтобы измерять только столбик.
            x = round(axis.px(lag)) + 2
            return sum(app.screen.get_at((x, y))[:3] == theme.BAR_CURRENT
                       for y in range(axis.rect.top, axis.rect.bottom))

        for readouts in (False, True):
            with self.subTest(readouts=readouts):
                if screen.readouts != readouts:
                    click(app, screen.b_values.rect.center)
                click(app, screen.b_reset.rect.center)
                click(app, screen.b_run.rect.center)
                for lag in (1, 2):
                    screen.update(0)
                    screen.update(config.demo.explain_shift / screen.speed)
                    self.assertAlmostEqual(screen.shift, lag)
                    self.assertEqual(painted_height(lag), 0)
                    screen.update(0.5)
                    first = painted_height(lag)
                    self.assertGreater(first, 0)
                    click(app, screen.b_run.rect.center)
                    screen.update(2)
                    self.assertEqual(painted_height(lag), first)
                    click(app, screen.b_run.rect.center)
                    screen.update(2)
                    self.assertGreater(painted_height(lag), first)
                    for _ in range(200):
                        if screen.built > lag:
                            break
                        screen.update(.1)
                    self.assertEqual(screen.built, lag + 1)
                    self.assertAlmostEqual(screen._value(lag), screen.est.normalized(lag))

    def test_significant_figures(self):
        examples = [(2.056, "2.1"), (.438, "0.44"), (-.008027, "−0.0080"),
                    (9.99, "10"), (2.55, "2.6"), (1, "1.0"), (-0.0, "0"),
                    (1e-8, "1.0×10⁻⁸"), (1450, "1.5×10³")]
        for value, label in examples:
            with self.subTest(value=value):
                self.assertEqual(theme.sig2(value), label)

    def test_lecturer_walkthrough(self):
        app = App(size=(1024, 640))
        self.addCleanup(pygame.quit)
        def press(widget):
            click(app, widget.rect.center)
        press(app.screens["menu"].buttons[0])
        m = app.screens["motion"]
        self.assertFalse(m.running or m.readouts)
        self.assertEqual(m.speed, .5)
        press(m.twin_sel.buttons[1])
        press(m.b_reset)
        for _ in range(4):
            press(m.b_step)
        press(m.b_values)
        self.assertTrue(m.readouts)
        self.assertEqual(m.motion.crossings, 4)
        last = m.motion.halves[-2]
        self.assertEqual((theme.sig2(last.before), theme.sig2(last.after)), ("2.1", "0.44"))
        press(m.b_values)
        press(m.b_run)
        for _ in range(3020):
            m.update(1/60)
        self.assertEqual(m.split_n, 12)
        press(m.b_run)
        press(app.tabs.buttons[1])
        d = app.screens["demo"]
        self.assertFalse(d.readouts)
        self.assertEqual(d.speed, .5)
        self.assertTrue(d.axes[0].rect.top == d.axes[1].rect.top < d.axes[2].rect.top)
        self.assertGreater(d.axes[2].rect.height, app.screen.get_height() / 4)
        for control in ("explain_sel", "b_loupe", "b_view"):
            self.assertFalse(hasattr(d, control))
        press(d.b_reset)
        self.assertEqual(d.built, 1)
        self.assertAlmostEqual(d._value(0), 1)
        press(d.b_values)
        press(d.b_step)
        self.assertEqual((d.built, d.current_lag()), (2, (1, 1.0)))
        press(d.b_run)
        d.update(0)
        d.update(.25)
        press(d.b_run)
        phase = d.phase
        d.update(10)
        self.assertEqual(d.phase, phase)
        self.assertEqual(len(d.data)-1, 49999)
        press(app.panel_toggle)
        app._handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_v))
        self.assertFalse(d.readouts)
        self.assertEqual((d.current_lag()[0], d._stage().name), (2, "shift"))
        press(app.panel_toggle)
        press(d.b_all)
        for _ in range(200):
            d.update(1/60)
            if not d.filling:
                break
        self.assertEqual(d.built, len(d.lags))
        self.assertEqual(theme.sig2(d._value(1)), "−0.81")
        app.open_experiment(False)
        self.assertTrue(app.screens["motion"].readouts)

    def test_menu_opens_theory_in_both_languages(self):
        for lang in ("ru", "en"):
            app = App(size=(1024, 640), lang=lang)
            self.assertNotIn("guide", app.screens)
            self.assertEqual(len(app.screens["menu"].buttons), 6)
            click(app, app.screens["menu"].buttons[1].rect.center)
            self.assertEqual(app.active, "theory")
            theory = app.screens["theory"]
            theory.draw(app.screen)
            self.assertEqual(len(theory._pages), 4)
            for _ in range(5):
                app._handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_PAGEDOWN))
            self.assertGreater(theory.scroll, 640)
            click(app, theory.back.rect.center)
            self.assertEqual(app.active, "menu")
            pygame.quit()
