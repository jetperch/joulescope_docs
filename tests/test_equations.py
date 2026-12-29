# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

import pytest

import equations


@pytest.mark.parametrize('latex, expected', [
    (r't_{LIFE} = \frac{C_{Ah}}{I_{AVG}}',
     ['CAh', 'C_Ah', 'IAVG', 'I_AVG', 'tLIFE', 't_LIFE']),
    (r't_r \approx \frac{0.35}{BW}', ['t_r']),
    (r'V_{burden} \approx \frac{I}{I_{range}} \times 20\ \mathrm{mV}',
     ['I_range', 'Irange', 'V_burden', 'Vburden']),
    (r'I_{\mathrm{max}}', ['I_max', 'Imax']),
    (r'f = \frac{1}{2\pi R_{2}C}', ['R_2']),
    # Commands and their limits are not symbols.
    (r'Q = \int_{t = 0}^{T} I \, dt \approx \sum_{n}^{N} I \Delta t', []),
    (r'\tau = R \, C', []),
])
def test_search_words(latex, expected):
    assert equations.search_words(latex) == sorted(expected)


SVG = ("<?xml version='1.0' encoding='UTF-8'?>\n<svg version='1.1' "
       "xmlns='http://www.w3.org/2000/svg' width='75pt' height='12.3pt' "
       "viewBox='0 -9 75 12.3'>\n</svg>")


def test_image_size():
    assert equations.image_size(SVG) == (100, 16.4)
    assert equations.image_size('<svg></svg>') is None


def test_add_sizes():
    body = ('<p><img src="../_images/math/0a1b.svg" alt="x"/></p>'
            '<img class="math" src="_images/math/2c3d.svg" alt="y" style="a"/>'
            '<img src="media/photo.svg" alt="z"/>')
    assert equations.add_sizes(body, lambda name: SVG) == (
        '<p><img src="../_images/math/0a1b.svg" width="100" height="16.4" alt="x"/></p>'
        '<img class="math" src="_images/math/2c3d.svg" width="100" height="16.4" alt="y"'
        ' style="a"/><img src="media/photo.svg" alt="z"/>')
