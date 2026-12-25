"""Numbered card scenes from #821 on. One module per range; each scene is one decorated function.

A scene receives a `Scene`: the studio plus short names for its parts. Units, materials and
the light are the studio's own (see scripts/art_studio.py).
"""
from importlib import import_module
from math import cos, sin
from pathlib import Path
from types import SimpleNamespace
import re

import numpy as np

from art_studio import MATERIALS, O, TAU, X, Y, Z, Studio, basis, unit

EDITIONS = {}
LABEL = re.compile(r'[A-Z0-9][A-Z0-9 ]{2,25}')


def orbit(count, radius=1., axis=Z, offset=0):
    """Points spaced evenly around a circle."""
    u, v, _ = basis(axis)
    return [radius * (u * cos(a) + v * sin(a)) for a in (offset + TAU * i / count for i in range(count))]


class Scene(Studio):
    """The studio with the short part names that the card scenes use."""

    def __init__(self, *args):
        super().__init__(*args)
        self.ball, self.bar, self.box = self.bead, self.rod, self.block
        self.ring, self.disc = self.hoop, self.drum

    def chain(self, points, radius=.042, mat='brass'):
        for a, b in zip(points, points[1:]):
            self.rod(a, b, radius, mat)

    def ticks(self, centre, radius, count, axis=Z, depth=.1, mat='gold'):
        for i, d in enumerate(orbit(count, 1, axis)):
            self.rod(centre + d * radius, centre + d * (radius + depth * (2 if i % 5 == 0 else 1)), .016, mat)

    def curve(self, function, radius=.05, mat='brass', samples=80):
        """A tube along function(t) for t from 0 to 1."""
        self.tube([function(t) for t in np.linspace(0, 1, samples)], radius, mat)


def edition(index, source, label, concept, bearing, elevation, cast):
    """Register one scene: number, source id, caption, visual idea, camera and light pigment."""
    if index in EDITIONS or not LABEL.fullmatch(label) or cast not in MATERIALS:
        raise ValueError(f'Card #{index}: number taken, caption not plain capitals, or unknown pigment')

    def register(build):
        EDITIONS[index] = SimpleNamespace(source=source, label=label, concept=concept,
                                          bearing=bearing, elevation=elevation, cast=cast, build=build)
        return build
    return register


def load():
    """Import every range module so that its scenes register themselves."""
    for path in sorted(Path(__file__).parent.glob('cards_*.py')):
        import_module(f'covers.{path.stem}')
    return EDITIONS


def sculpture(index):
    """Build the scene for a number; the caller renders it."""
    spec = EDITIONS[index]
    scene = Scene(spec.bearing, spec.elevation, spec.cast)
    spec.build(scene)
    return scene
