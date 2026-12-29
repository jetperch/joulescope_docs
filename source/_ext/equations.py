# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""Equations as images that the site search can still find.

sphinx.ext.imgmath renders each equation to an SVG image whose alt text is
its LaTeX source.  This extension adds what the image lacks: search words
for the symbols, and the image size, so the page does not move when the
image loads.  See doc/architecture.md, "Equations".
"""

import re
from pathlib import Path

from docutils import nodes

# \text{mAh} and \mathrm{mV} are words; keep only what is in the braces.
_TEXT = re.compile(r'\\(?:text|mathrm|mathit|mathbf|operatorname)\s*\{([^{}]*)\}')
# A subscripted symbol, such as t_{LIFE} or f_c, but not \sum_{n = 0}.
_SYMBOL = re.compile(r'(?<![\\A-Za-z])([A-Za-z]+)_(?:\{([A-Za-z0-9]+)\}|([A-Za-z0-9]))')
_IMG = re.compile(r'<img (?:class="math" )?src="[^"]*/math/([0-9a-f]+\.svg)"')
_SIZE = re.compile(r"<svg[^>]*?\swidth='([0-9.]+)pt' height='([0-9.]+)pt'")
PX_PER_PT = 96 / 72


def search_words(latex):
    """The words a reader may type to find the symbols of an equation.

    The search index splits t_{LIFE} into "t_" and "LIFE".  A reader types
    "t_life" or "tlife", so index both.  Joined one-character subscripts
    are left out: "nm" and "tr" would match unrelated searches.
    """
    words = set()
    for m in _SYMBOL.finditer(_TEXT.sub(r'\1', latex)):
        name, sub = m.group(1), m.group(2) or m.group(3)
        words.add(f'{name}_{sub}')
        if len(sub) > 1:
            words.add(name + sub)
    return sorted(words)


def _doctree_resolved(app, doctree, docname):
    if app.builder.format != 'html':
        return
    words = set()
    for node in doctree.findall(lambda n: isinstance(n, (nodes.math, nodes.math_block))):
        words.update(search_words(node.astext()))
    if words:
        # The search index reads the keywords of a page (sphinx.search).
        doctree += nodes.meta(name='keywords', content=', '.join(sorted(words)))


def image_size(svg):
    """The (width, height) in CSS pixels of a dvisvgm image, or None."""
    m = _SIZE.search(svg)
    return m and tuple(round(float(v) * PX_PER_PT, 2) for v in m.groups())


def add_sizes(body, read_svg):
    """Give each equation image in an HTML body its width and height."""
    def repl(m):
        size = image_size(read_svg(m.group(1)))
        return m.group(0) + (' width="%g" height="%g"' % size if size else '')
    return _IMG.sub(repl, body)


def _page_context(app, pagename, templatename, context, doctree):
    if doctree is not None and '/math/' in context.get('body', ''):
        math_dir = Path(app.builder.outdir) / app.builder.imagedir / 'math'
        context['body'] = add_sizes(
            context['body'], lambda name: (math_dir / name).read_text(encoding='utf-8'))


def setup(app):
    app.setup_extension('sphinx.ext.imgmath')
    app.connect('doctree-resolved', _doctree_resolved)
    app.connect('html-page-context', _page_context)
    app.add_css_file('equations.css')
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
