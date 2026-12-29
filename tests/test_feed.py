# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""The Atom feed.  The site checks need "python -m joulescope_docs html" first.
See doc/architecture.md, "Feed"."""

import re
import xml.etree.ElementTree as ET

import pytest

import feed
import newsletter_email
from joulescope_docs import SITE, SITE_LANGUAGE, SOURCE

BASE = 'https://docs.example.com/en/'
SECTIONS = {'newsletter': 'Newsletter', 'theory': 'Theory'}
ATOM = {'a': 'http://www.w3.org/2005/Atom'}
SVG = "<svg xmlns='http://www.w3.org/2000/svg' width='75pt' height='12pt' viewBox='0 0 75 12'/>"
FEED = SITE_LANGUAGE / 'feed.xml'
_needs_site = pytest.mark.skipif(not FEED.exists(), reason='site not built')


@pytest.mark.parametrize('doc, expected', [
    ('theory/noise', True), ('newsletter/2026-12-18', True),
    ('theory/index', False), ('theory', False), ('products/js320/index', False),
    ('theory/deep/page', False),
])
def test_is_entry(doc, expected):
    assert feed.is_entry(doc, SECTIONS) is expected


def test_entry_title():
    assert feed.entry_title('Noise', 'Theory') == 'Theory: Noise'
    assert feed.entry_title('Joulescope Newsletter: Dec 2026', 'Newsletter') == \
        'Joulescope Newsletter: Dec 2026'


@pytest.fixture
def tree(tmp_path):
    src, out = tmp_path / 'source', tmp_path / 'out'
    for path, text in [(src / 'theory/media/plot.svg', SVG.replace('pt', '')),
                       (src / 'newsletter/media/photo.svg', SVG.replace('pt', '')),
                       (out / '_images/math/0a1b.svg', SVG),
                       (out / '_images/math/2c3d.svg', SVG)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    return src, out


def test_locator(tree):
    src, out = tree
    files = {}
    locate = feed.locator('theory/noise', src, out, BASE, files)
    assert locate('plot.svg') == (BASE + 'feed/media/plot.svg', 75)
    assert locate('photo.svg') == (BASE + 'newsletter/media/photo.svg', 75)
    # Equations are numbered in page order, and a repeat keeps its number.
    assert locate('math/2c3d.svg') == (BASE + 'feed/media/theory_noise_eq1.svg', 100)
    assert locate('math/0a1b.svg') == (BASE + 'feed/media/theory_noise_eq2.svg', 100)
    assert locate('math/2c3d.svg') == (BASE + 'feed/media/theory_noise_eq1.svg', 100)
    assert locate('missing.svg') is None
    assert locate('math/missing.svg') is None
    assert files == {'plot.svg': src / 'theory/media/plot.svg',
                     'theory_noise_eq1.svg': out / '_images/math/2c3d.svg',
                     'theory_noise_eq2.svg': out / '_images/math/0a1b.svg'}


BODY = """<section id="noise"><h1>Noise<a class="headerlink" href="#noise">#</a></h1>
<p>See <a class="reference internal" href="../products/js320/index.html">the JS320</a> and
<img class="math" src="../_images/math/0a1b.svg" width="100" height="16" alt="f_c"
style="vertical-align: -4px"/>.</p>
<div class="math"><p><img src="../_images/math/2c3d.svg" width="100" height="16" alt="E = P t"/></p></div>
<figure class="align-default" id="fig"><img alt="A plot" src="../_images/plot.svg" />
<figcaption><p>Fig. 1 The plot.</p></figcaption></figure>
<table><tr><th class="head text-right"><p>mA</p></th></tr></table>
<p><a class="reference download internal" download=""
href="../_downloads/0123abcd/budget.xlsx">the spreadsheet</a></p>
<section id="more"><h2>More</h2><script>alert(1)</script></section></section>"""


def test_content(tree):
    src, out = tree
    files = {}
    html = feed.content(BODY, 'theory/noise', src, out, BASE, files)
    assert '<h1' not in html and '<script' not in html and 'class=' not in html
    assert '<h2>More</h2>' in html  # plain headings, not the email's
    assert f'<a href="{BASE}products/js320/index.html">the JS320</a>' in html
    plate = 'background-color:#ffffff'
    assert re.search(rf'<img alt="f_c" src="{BASE}feed/media/theory_noise_eq1.svg" '
                     rf'style="[^"]*{plate}[^"]*;vertical-align: -4px" width="100"/>', html)
    assert f'src="{BASE}feed/media/theory_noise_eq2.svg"' in html
    assert re.search(rf'<figure><img alt="A plot" src="{BASE}feed/media/plot.svg" '
                     rf'style="[^"]*{plate}[^"]*" width="75"/>', html)
    assert '<th style="text-align:right">' in html
    assert f'<a href="{BASE}feed/media/budget.xlsx">the spreadsheet</a>' in html
    assert files['budget.xlsx'] == out / '_downloads/0123abcd/budget.xlsx'
    assert set(files) == {'plot.svg', 'theory_noise_eq1.svg', 'theory_noise_eq2.svg',
                          'budget.xlsx'}


def test_content_rejects_an_image_without_a_permanent_url(tree):
    src, out = tree
    body = '<p><img alt="x" src="../_images/elsewhere.png"/></p>'
    with pytest.raises(newsletter_email.EmailError):
        feed.content(body, 'theory/noise', src, out, BASE, {})


def _entry(name, published, updated=None, **kwargs):
    return {'url': f'{BASE}{name}.html', 'title': name, 'summary': None, 'category': 'Theory',
            'published': published, 'updated': updated or published, 'content': '<p>x</p>',
            **kwargs}


def test_newest_orders_by_published_then_toc_and_limits():
    entries = [_entry('a', '2026-11-09'), _entry('b', '2026-11-28'), _entry('c', '2026-11-28'),
               _entry('d', '2019-06-11')]
    assert [e['title'] for e in feed.newest(entries, 3)] == ['b', 'c', 'a']


def test_atom():
    entries = [_entry('theory/a&b', '2026-11-28', '2026-12-03', title='Theory: A & B',
                      summary='About <A>.', content='<p>1 &lt; 2 &amp; <em>x</em></p>'),
               _entry('theory/c', '2026-11-09')]
    xml = feed.atom('Joulescope', 'News & articles.', BASE + 'feed.xml', BASE, entries)
    root = ET.fromstring(xml)
    assert root.tag == '{http://www.w3.org/2005/Atom}feed'
    assert root.findtext('a:title', None, ATOM) == 'Joulescope'
    assert root.findtext('a:subtitle', None, ATOM) == 'News & articles.'
    assert root.findtext('a:id', None, ATOM) == BASE + 'feed.xml'
    assert root.findtext('a:updated', None, ATOM) == '2026-12-03T00:00:00Z'
    links = {x.get('rel'): x.get('href') for x in root.findall('a:link', ATOM)}
    assert links == {'self': BASE + 'feed.xml', 'alternate': BASE}
    first, second = root.findall('a:entry', ATOM)
    assert first.findtext('a:title', None, ATOM) == 'Theory: A & B'
    assert first.findtext('a:id', None, ATOM) == BASE + 'theory/a&b.html'
    assert first.find('a:link', ATOM).get('href') == BASE + 'theory/a&b.html'
    assert first.findtext('a:published', None, ATOM) == '2026-11-28T00:00:00Z'
    assert first.findtext('a:updated', None, ATOM) == '2026-12-03T00:00:00Z'
    assert first.find('a:category', ATOM).get('term') == 'Theory'
    assert first.findtext('a:summary', None, ATOM) == 'About <A>.'
    content = first.find('a:content', ATOM)
    assert content.get('type') == 'html'
    assert content.text == '<p>1 &lt; 2 &amp; <em>x</em></p>'
    assert second.find('a:summary', ATOM) is None


def _site_entries():
    return ET.parse(FEED).getroot().findall('a:entry', ATOM)


@_needs_site
def test_site_feed():
    root = ET.parse(FEED).getroot()
    assert root.findtext('a:id', None, ATOM) == 'https://docs.joulescope.com/en/feed.xml'
    entries = _site_entries()
    assert len(entries) == 20
    published = [e.findtext('a:published', None, ATOM) for e in entries]
    assert published == sorted(published, reverse=True)
    titles = [e.findtext('a:title', None, ATOM) for e in entries]
    assert 'Theory: Noise' in titles and 'Theory: Theory' not in titles
    assert any('Newsletter' in t for t in titles)
    for e in entries:
        url = e.findtext('a:id', None, ATOM)
        assert url.startswith('https://docs.joulescope.com/en/') and url.endswith('.html')
        assert (SITE / url.removeprefix('https://docs.joulescope.com/')).is_file(), url
        assert e.findtext('a:summary', None, ATOM), url
        assert e.findtext('a:updated', None, ATOM) >= e.findtext('a:published', None, ATOM)
        if '/newsletter/' in url:  # an issue is not updated
            assert e.findtext('a:updated', None, ATOM) == e.findtext('a:published', None, ATOM)


@_needs_site
def test_site_feed_content_is_self_contained():
    """Readers strip scripts and styles and keep entries for years: absolute
    links, and every image at a permanent URL that the site publishes."""
    for e in _site_entries():
        url, html = e.findtext('a:id', None, ATOM), e.findtext('a:content', None, ATOM)
        assert len(html) > 1000, url
        assert not re.search(r'<script|<style|class="|_images/|_downloads/|_static/', html), url
        for link in re.findall(r'(?:href|src)="([^"]*)"', html):
            assert link.startswith(('https://', 'http://', 'mailto:')), (url, link)
        for src in re.findall(r'<img [^>]*src="([^"]*)"', html):
            path = src.removeprefix('https://docs.joulescope.com/')
            assert path.startswith(('en/feed/media/', 'en/newsletter/media/')), (url, src)
            assert (SITE / path).is_file(), (url, src)
        assert all('alt="' in img for img in re.findall(r'<img [^>]*>', html)), url


@_needs_site
def test_site_feed_media():
    """Every image of every article, also of those the feed no longer lists."""
    media = SITE_LANGUAGE / 'feed' / 'media'
    for section in ('theory', 'low_power'):
        for path in (SOURCE / section / 'media').iterdir():
            assert (media / path.name).read_bytes() == path.read_bytes()
    assert (media / 'theory_bandwidth_eq1.svg').read_text().startswith('<?xml')


@_needs_site
def test_site_pages_name_the_feed():
    link = ('<link rel="alternate" type="application/atom+xml" title="Joulescope" '
            'href="https://docs.joulescope.com/en/feed.xml">')
    for page in ('index.html', 'theory/noise.html', 'products/js320/guide/fuse.html'):
        assert link in (SITE_LANGUAGE / page).read_text(), page
    assert 'href="/en/feed.xml"' in (SITE_LANGUAGE / 'theory/index.html').read_text()
    assert 'feed.xml' not in (SITE / 'sitemap.xml').read_text()
