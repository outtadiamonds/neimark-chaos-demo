"""A three-gate course on the Neimark phase plane, advanced exactly between events."""
import math
import random
from dataclasses import dataclass
from itertools import product

from . import neimark as nm


GROWTH = 1.35  # gain per half-period
KICKS = tuple(nm.Params(GROWTH ** 2, h) for h in (0.0, 0.70, 2.55))
DELTA = KICKS[0].delta
START = -1.20
GATE_COUNT = 3
PHASE_TENTHS = range(2, 9)


@dataclass(frozen=True)
class GatePlan:
    phase_tenth: int  # tenths of a half-period on the scoring arc
    move: int


def new_course(previous=(), *, rng=random):
    """Change every gate angle and at least two winning moves on a rematch."""
    options = [moves for moves in product(range(len(KICKS)), repeat=GATE_COUNT)
               if len(set(moves)) > 1]
    if previous:
        options = [moves for moves in options
                   if sum(move != old.move for move, old in zip(moves, previous)) >= 2]
    plans = []
    for i, move in enumerate(rng.choice(options)):
        angles = [angle for angle in PHASE_TENTHS
                  if not previous or abs(angle - previous[i].phase_tenth) >= 2]
        plans.append(GatePlan(rng.choice(angles), move))
    return tuple(plans)


def point(launch, phase):
    if phase == math.pi:
        return 0.0, -GROWTH * launch
    return launch * nm.position(phase, DELTA), launch * nm.shape(phase, DELTA)


@dataclass(frozen=True)
class Gate:
    arc: int  # one-based free arc after the vote
    phase: float
    center: tuple
    ends: tuple

    @classmethod
    def for_checkpoint(cls, plan, arc, launch):
        phase = math.pi * plan.phase_tenth / 10
        # Place the opening on a reachable arc from the actual vote. Each
        # intervening free half-period reverses and amplifies the velocity.
        factor = (-GROWTH) ** (arc - 1)
        target = nm.step(launch, KICKS[plan.move]) * factor
        half_gap = 0.23 * abs(factor)
        return cls(arc, phase, point(target, phase),
                   (point(target - half_gap, phase), point(target + half_gap, phase)))

    def contains_at_passage(self, position):
        # At this phase all free arcs intersect the same radial line. The gate
        # segment spans the two posts; a crossing on the opposite ray is a miss.
        return math.dist(position, self.center) <= math.dist(self.ends[0], self.ends[1]) / 2


class SlalomRun:
    def __init__(self, course=None):
        self.course = new_course() if course is None else course
        self.legs = [START]  # post-kick velocity at the start of every free arc
        self.phase = 0.0
        self.state = "flight"
        self.gate_index = 0
        self.gate = Gate.for_checkpoint(self.course[0], 1, START)
        self.scoring_leg = None  # absolute index in legs, set only after a vote
        self.choices = []
        self.results = []

    @property
    def position(self):
        return point(self.legs[-1], self.phase)

    @property
    def flight_arc(self):
        if self.scoring_leg is None:
            return None
        return self.gate.arc - (self.scoring_leg - (len(self.legs) - 1))

    def choose(self, index):
        if self.state != "vote" or index not in range(len(KICKS)):
            return
        self.choices.append(index)
        self.scoring_leg = len(self.legs) + self.gate.arc - 1
        self.legs.append(nm.step(self.legs[-1], KICKS[index]))
        self.phase = 0.0
        self.state = "flight"

    def advance(self, dt):
        while self.state == "flight" and dt > 0:
            at_gate_leg = self.scoring_leg == len(self.legs) - 1
            stop = self.gate.phase if at_gate_leg else math.pi
            remaining = stop - self.phase
            if dt < remaining:
                self.phase += dt
                return
            self.phase = stop
            dt -= remaining
            if at_gate_leg:
                self.results.append(self.gate.contains_at_passage(self.position))
                self.scoring_leg = None
                if len(self.results) == len(self.course):
                    self.state = "finished"
            else:
                incoming = self.position[1]
                if self.scoring_leg is None and incoming >= nm.A:
                    self.gate_index = len(self.choices)
                    self.gate = Gate.for_checkpoint(self.course[self.gate_index], self.gate_index + 1, self.legs[-1])
                    self.state = "vote"
                else:
                    self.legs.append(incoming)
                    self.phase = 0.0
