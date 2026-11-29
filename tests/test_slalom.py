import itertools
import math
import os
import random
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

from ncorr.app import App
from ncorr.physics import neimark as nm
from ncorr.physics.slalom import KICKS, PHASE_TENTHS, GatePlan, SlalomRun, new_course
from tests.test_ui_smoke import click


class SlalomTest(unittest.TestCase):
    def test_rematches_change_every_gate_and_at_least_two_answers(self):
        rng = random.Random(18)
        previous = new_course(rng=rng)
        choices = set()
        for _ in range(180):
            course = new_course(previous, rng=rng)
            self.assertGreaterEqual(sum(a.move != b.move for a, b in zip(course, previous)), 2)
            self.assertTrue(all(abs(a.phase_tenth - b.phase_tenth) >= 2 for a, b in zip(course, previous)))
            self.assertTrue(all(g.phase_tenth in PHASE_TENTHS for g in course))
            choices.add(tuple(g.move for g in course))
            previous = course
        self.assertTrue(any(a == b for a, b, c in choices))
        self.assertTrue(all(len(set(row)) > 1 for row in choices))
        self.assertTrue(all(set(col) == {0, 1, 2} for col in zip(*choices)))

    def test_every_ballot_path_has_three_legal_stops_and_scores_physical_passages(self):
        for angle, move, votes in itertools.product(PHASE_TENTHS, range(3), itertools.product(range(3), repeat=3)):
            course = tuple(GatePlan(angle, (move + i) % 3) for i in range(3))
            with self.subTest(angle=angle, course=course, votes=votes):
                game = SlalomRun(course)
                for n, vote in enumerate(votes):
                    game.advance(100)
                    self.assertEqual(game.state, "vote")
                    x, before = game.position
                    self.assertEqual(x, 0)
                    self.assertGreaterEqual(before, nm.A)
                    self.assertEqual(game.gate_index, n)
                    reference = nm.Motion(KICKS[vote], game.legs[-1])
                    reference.advance(math.pi)
                    reference.p = KICKS[0]  # only the voted crossing may deliver a kick
                    game.advance(100)  # voting lasts as long as the lecturer needs
                    self.assertEqual(game.position, (x, before))
                    game.choose(vote)
                    self.assertAlmostEqual(game.position[1], reference.current.y)
                    game.choose((vote + 1) % 3)
                    self.assertEqual(len(game.choices), n + 1)
                    self.assertEqual(game.gate.arc, n + 1)
                    for arc in range(1, game.gate.arc):
                        self.assertEqual(game.flight_arc, arc)
                        game.advance(math.pi)
                        reference.advance(math.pi)
                        self.assertEqual(game.state, "flight")
                        self.assertEqual(len(game.results), n)
                    game.advance(game.gate.phase)
                    reference.advance(game.gate.phase)
                    for actual, expected in zip(game.position, reference.state()):
                        self.assertAlmostEqual(actual, expected)
                    self.assertEqual(game.results[-1], vote == course[n].move)
                self.assertEqual(game.state, "finished")
                self.assertEqual(game.choices, list(votes))
                game.advance(200)
                self.assertEqual(len(game.results), 3)

    def test_partitioning_frames_preserves_checkpoints(self):
        course = new_course(rng=random.Random(7))
        def play(dt):
            game = SlalomRun(course)
            checkpoints = []
            for vote in (2, 0, 1):
                while game.state == "flight":
                    game.advance(dt)
                checkpoints.append(game.position)
                game.choose(vote)
            while game.state == "flight":
                game.advance(dt)
            return checkpoints, game.position, game.results
        self.assertEqual(play(.013), play(7))

    def test_opening_vote_draws_no_future_paths(self):
        app = App(size=(1280, 720))
        self.addCleanup(pygame.quit)
        app.show("slalom")
        slalom = app.screens["slalom"]

        def plot_pixels():
            app.screen.fill("white")
            slalom.draw(app.screen)
            return pygame.image.tobytes(app.screen.subsurface(slalom.plot), "RGB")

        # At the first checkpoint, opening the ballot should only change the
        # controls. The mass and its incoming arc are at the same screen pixels.
        slalom.run.advance(math.nextafter(math.pi, 0.0))
        incoming = plot_pixels()
        slalom.update(.01)
        self.assertEqual(slalom.run.state, "vote")
        self.assertTrue(incoming == plot_pixels())
        slalom.update(30)
        self.assertTrue(incoming == plot_pixels())
        slalom.choose(1)
        slalom.update(.5)
        self.assertTrue(incoming != plot_pixels())

    def test_classroom_controls_replay_and_return(self):
        app = App(size=(1024, 640))
        self.addCleanup(pygame.quit)
        click(app, app.screens["menu"].buttons[5].rect.center)
        click(app, app.screens["games"].slalom.rect.center)
        self.assertEqual(app.active, "slalom")
        slalom = app.screens["slalom"]
        course = slalom.run.course
        for n, gate in enumerate(course):
            keys = (pygame.K_KP1, pygame.K_KP2, pygame.K_KP3) if n == 2 else (pygame.K_1, pygame.K_2, pygame.K_3)
            slalom.update(60)
            slalom.draw(app.screen)
            self.assertTrue(all(b.enabled for b in slalom.moves))
            if n == 1:
                click(app, slalom.moves[gate.move].rect.center)
            else:
                app._handle(pygame.event.Event(pygame.KEYDOWN, key=keys[gate.move]))
            self.assertFalse(any(b.enabled for b in slalom.moves))
            slalom.update(60)
        self.assertEqual(slalom.run.results, [True, True, True])
        slalom.draw(app.screen)
        click(app, slalom.again.rect.center)
        self.assertEqual(slalom.run.choices, [])
        self.assertNotEqual(slalom.run.course, course)
        next_course = slalom.run.course
        click(app, slalom.back.rect.center)
        self.assertEqual(app.active, "games")
        click(app, app.screens["games"].slalom.rect.center)
        self.assertNotEqual(slalom.run.course, next_course)
