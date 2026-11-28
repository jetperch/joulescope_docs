# SPDX-FileCopyrightText: 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""Generate the figures for source/theory/loading.md.

Usage: python scripts/theory_loading_figures.py

Needs numpy and matplotlib, which are not docs build dependencies.  The
figures are committed, so run this only when they change.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from diagram_util import canvas, box, wire, save, THEORY_MEDIA as MEDIA, BLUE, RED, GREEN, GRAY


# Typical probe models: (label, R in Ω, C in F, color)
PROBES = [
    ('1x passive: 1 MΩ ∥ 100 pF', 1e6, 100e-12, RED),
    ('10x passive: 10 MΩ ∥ 10 pF', 10e6, 10e-12, BLUE),
    ('Active: 1 MΩ ∥ 1 pF', 1e6, 1e-12, GREEN),
    ('Z0 (low impedance): 500 Ω ∥ 0.2 pF', 500, 0.2e-12, GRAY),
]


def _resistor(ax, x, y0, y1, n=6, w=0.12):
    """Vertical zigzag resistor from y0 to y1, with straight leads."""
    lead = (y1 - y0) * 0.2
    ys = np.linspace(y0 + lead, y1 - lead, 2 * n + 1)
    xs = [x] + [x + (w if i % 2 else -w) for i in range(1, 2 * n)] + [x]
    wire(ax, [x, x], [y0, y0 + lead])
    wire(ax, xs, ys)
    wire(ax, [x, x], [y1 - lead, y1])


def _capacitor(ax, x, y0, y1, w=0.22):
    """Vertical capacitor from y0 to y1."""
    ym = (y0 + y1) / 2
    wire(ax, [x, x], [y0, ym - 0.07])
    wire(ax, [x, x], [ym + 0.07, y1])
    wire(ax, [x - w, x + w], [ym - 0.07] * 2)
    wire(ax, [x - w, x + w], [ym + 0.07] * 2)


def _inductor(ax, x0, x1, y, n=4):
    """Horizontal inductor (loops) from x0 to x1."""
    lead = (x1 - x0) * 0.15
    wire(ax, [x0, x0 + lead], [y, y])
    t = np.linspace(0, np.pi * n, 200)
    xs = np.linspace(x0 + lead, x1 - lead, t.size)
    ax.plot(xs, y + 0.12 * np.abs(np.sin(t)), color='k', linewidth=1.5)
    wire(ax, [x1 - lead, x1], [y, y])


def fig_model():
    fig, ax = canvas(7.0, 2.9, (0, 10), (-0.6, 3.6))
    box(ax, 0.2, 0.4, 2.2, 3.0, 'Circuit\nunder test')
    ax.text(2.35, 2.55, 'signal', fontsize=8)
    ax.text(2.35, 0.65, 'ground', fontsize=8)
    # signal to the probe tip
    wire(ax, [2.2, 4.6], [2.4, 2.4])
    ax.plot([4.6], [2.4], 'o', color=BLUE, markersize=5)
    ax.text(4.6, 2.6, 'probe tip', color=BLUE, ha='center', fontsize=8)
    # probe input: R parallel C
    wire(ax, [4.6, 6.8], [2.4, 2.4])
    _resistor(ax, 5.6, 0.8, 2.4)
    _capacitor(ax, 6.8, 0.8, 2.4)
    wire(ax, [5.6, 6.8], [0.8, 0.8])
    ax.text(5.35, 1.6, '$R_{IN}$', ha='right', va='center', fontsize=9)
    ax.text(7.1, 1.6, '$C_{IN}$', ha='left', va='center', fontsize=9)
    box(ax, 5.0, 0.3, 8.0, 3.2, '', color=BLUE)
    ax.text(7.9, 3.05, 'probe and\ninstrument', color=BLUE, ha='right', va='top', fontsize=8)
    # ground lead inductance back to the circuit ground
    wire(ax, [6.2, 6.2], [0.8, 0.3])
    wire(ax, [6.2, 6.2, 4.6], [0.3, 0.0, 0.0])
    _inductor(ax, 2.6, 4.6, 0.0)
    wire(ax, [2.2, 2.6, 2.6], [0.6, 0.6, 0.0])
    ax.text(3.6, -0.35, 'ground lead $L_{GND}$', ha='center', va='top', fontsize=8)
    save(fig, os.path.join(MEDIA, 'theory_loading_model.svg'))


def fig_impedance():
    f = np.logspace(2, 9, 400)
    plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False})
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    for label, r, c, color in PROBES:
        z = 1 / np.abs(1 / r + 1j * 2 * np.pi * f * c)
        ax.loglog(f, z, color=color, linewidth=2, label=label)
    ax.set_xlabel('Frequency (Hz)')
    ax.set_ylabel('Input impedance (Ω)')
    ax.set_xlim(f[0], f[-1])
    ax.set_ylim(10, 3e7)
    ax.grid(True, which='major', color='0.88', linewidth=0.8)
    ax.legend(fontsize=8, frameon=False, loc='upper right')
    fig.tight_layout()
    save(fig, os.path.join(MEDIA, 'theory_loading_impedance.svg'))


if __name__ == '__main__':
    fig_model()
    fig_impedance()
