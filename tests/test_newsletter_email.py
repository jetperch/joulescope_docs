# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""The email body published beside each newsletter issue.  The site checks
need "python -m joulescope_docs html" first.  See doc/authoring.md."""

import json
import re

import pytest
from bs4 import BeautifulSoup

import newsletter_email as ne
from joulescope_docs import SITE, SITE_LANGUAGE, SOURCE
from test_newsletter import ISSUES, SERVICE_HOSTS

ROOT = 'https://docs.example.com/'
BASE = ROOT + 'en/'
PAGE = BASE + 'newsletter/2021-05-06.html'
MEDIA = BASE + 'newsletter/media/'
WIDTHS = {'wide.png': 1200, 'small.png': 200, 'logo.png': 800, 'self.png': 900}

BODY = '''<section id="joulescope-newsletter-may-2021">
<h1>Joulescope Newsletter - May 2021<a class="headerlink" href="#joulescope-newsletter-may-2021" title="Link to this heading">#</a></h1>
<p><em>Sent by email on May 6, 2021.</em></p>
<p>Welcome &amp; <strong>hello</strong>.<br />
See the <a class="reference internal" href="../products/js320/index.html"><span class="doc">JS320</span></a>,
<a class="reference external" href="https://www.joulescope.com/">https://www.joulescope.com/</a>
and <a class="reference internal" href="#software-update"><span class="std std-ref">below</span></a>.</p>
<img alt="A wide image" src="../_images/wide.png" />
<img alt="A small
image" src="../_images/small.png" />
<a class="reference external image-reference" href="https://youtu.be/abc"><img alt="Logo" src="../_images/logo.png" style="width: 223px;" /></a>
<a class="reference internal image-reference" href="../_images/self.png"><img alt="Scaled" src="../_images/self.png" style="width: 700px;" /></a>
<section id="software-update">
<h2>Software Update<a class="headerlink" href="#software-update" title="Link to this heading">#</a></h2>
<ul class="simple">
<li><p>One</p></li>
<li><p>Two <em>items</em></p>
<ul class="simple">
<li><p>Nested</p></li>
</ul>
</li>
</ul>
<div class="highlight-python notranslate"><div class="highlight"><pre><span></span><span class="n">a</span> <span class="o">&lt;</span> <span class="n">b</span>
<span class="n">c</span>
</pre></div>
</div>
<div class="admonition note">
<p class="admonition-title">Note</p>
<p>Take care.</p>
</div>
<script>alert(1)</script>
</section>
</section>
'''


def _fragment(body=BODY):
    return ne.fragment(body, PAGE, BASE + '_images/', MEDIA, WIDTHS.get)


def test_fragment_removes_title_sent_line_and_sphinx_markup():
    html = _fragment()
    soup = BeautifulSoup(html, 'html.parser')
    assert soup.find('h1') is None and 'Sent by email' not in html
    assert html.startswith('<p>Welcome &amp; <strong>hello</strong>.<br/>')
    assert [h.get_text() for h in soup.find_all(re.compile('^h[1-6]$'))] == ['Software Update']
    assert soup.find('h2') is not None
    for noise in ['headerlink', 'class=', ' id=', '<script', '<section', '<span', 'title=',
                  '_images/', 'alert']:
        assert noise not in html, noise


def test_fragment_links_are_absolute():
    soup = BeautifulSoup(_fragment(), 'html.parser')
    assert [a['href'] for a in soup.find_all('a')] == [
        BASE + 'products/js320/index.html', 'https://www.joulescope.com/',
        PAGE + '#software-update', 'https://youtu.be/abc']


def test_fragment_images():
    soup = BeautifulSoup(_fragment(), 'html.parser')
    images = [(i['src'], i['alt'], i['width']) for i in soup.find_all('img')]
    assert images == [
        (MEDIA + 'wide.png', 'A wide image', '564'),  # limited to the email width
        (MEDIA + 'small.png', 'A small image', '200'),  # its natural width
        (MEDIA + 'logo.png', 'Logo', '223'),  # :width:
        (MEDIA + 'self.png', 'Scaled', '564'),
    ]
    assert not [i for i in soup.find_all('img') if set(i.attrs) - {'src', 'alt', 'width', 'style'}]
    # A :target: stays; the link Sphinx adds from a scaled image to itself goes.
    assert [a['href'] for a in soup.find_all('a') if a.find('img')] == ['https://youtu.be/abc']
    # An {image} directive is not in a paragraph on the web page.
    assert [i.parent.name for i in soup.find_all('img')] == ['p', 'p', 'a', 'p']
    assert soup.find('a', href='https://youtu.be/abc').parent.name == 'p'


def test_fragment_code_and_admonition():
    html = _fragment()
    assert '<pre>a &lt; b\nc</pre>' in html
    assert re.search(r'<div style="border:[^"]+">\s*<p><strong>Note</strong></p>\s*'
                     r'<p>Take care.</p>\s*</div>', html)


@pytest.mark.parametrize('body, message', [
    ('<img alt="x" src="../_images/other.png" />', 'other.png is not in'),
    ('<img alt="x" src="https://img.example/a.png" />', 'a.png is not in'),
    ('<img alt="x" src="../_static/a.png" />', 'a.png is not in'),
    ('<img alt=" " src="../_images/wide.png" />', 'no alt text'),
])
def test_fragment_rejects_images_an_email_cannot_keep(body, message):
    with pytest.raises(ne.EmailError, match=message):
        _fragment(body)


def test_fragment_headings_start_at_h2():
    def plain(body):
        return re.sub(r' style="[^"]*"', '', _fragment(body))

    assert plain('<h1>Title</h1><h3>A</h3><h4>B</h4>') == '<h2>A</h2><h3>B</h3>\n'
    assert plain('<h1>Title</h1><h1>A</h1><h2>B</h2>') == '<h2>A</h2><h3>B</h3>\n'


def test_fragment_heading_styles():
    soup = BeautifulSoup(_fragment('<h1>T</h1><h2>A</h2><h3>B</h3><h4>C</h4>'), 'html.parser')
    assert 'background-color:#001435' in soup.h2['style']
    assert 'color:#001435' in soup.h3['style']
    assert 'style' not in soup.h4.attrs


def test_fragment_tight_list_items():
    assert _fragment('<ul><li><p>A</p></li><li><p>B</p><p>C</p></li></ul>') == \
        '<ul><li>A</li><li><p>B</p><p>C</p></li></ul>\n'
    assert _fragment('<ul><li><p>A</p><ul><li><p>B</p></li></ul></li></ul>') == \
        '<ul><li>A<ul><li>B</li></ul></li></ul>\n'


def test_fragment_image_caption():
    img = '<p><img alt="A wide image" src="../_images/wide.png" /></p>'
    soup = BeautifulSoup(_fragment(img + '<p><em>Credit: me</em></p><p><em>Aside</em></p>'),
                         'html.parser')
    caption, aside = soup.find_all('p')[1:]
    assert 'text-align:center' in caption['style'] and caption.em.get_text() == 'Credit: me'
    assert 'style' not in aside.attrs
    soup = BeautifulSoup(_fragment(img + '<p><em>Mostly</em> italic</p>'), 'html.parser')
    assert 'style' not in soup.find_all('p')[1].attrs


def test_fragment_keeps_a_first_paragraph_that_is_not_the_sent_line():
    assert _fragment('<h1>T</h1><p>Sent by email, with love.</p>') == \
        '<p>Sent by email, with love.</p>\n'


def test_text():
    assert ne.text(_fragment()) == f'''Welcome & hello.
See the JS320 ({BASE}products/js320/index.html), https://www.joulescope.com/ and below \
({PAGE}#software-update).

[A wide image]

[A small image]

[Logo] (https://youtu.be/abc)

[Scaled]

Software Update

* One
* Two items
  * Nested

a < b
c

Note

Take care.
'''


def test_text_ordered_list_table_and_mailto():
    html = ('<ol start="3"><li>a</li><li>b</li></ol><table><tr><th>x</th><td>y</td></tr></table>'
            '<p><a href="mailto:a@b.c">a@b.c</a> <a href="https://a.b/">https://a.b</a></p>')
    assert ne.text(html) == '3. a\n4. b\n\nx | y\n\na@b.c https://a.b/\n'


@pytest.mark.parametrize('meta, expected', [
    ({'description': 'The Joulescope newsletter of May 6, 2021: UI 1.0: more, and news!'},
     'UI 1.0: more, and news!'),
    ({'description': 'The newsletter: a', 'preheader': 'Read\n  this'}, 'Read this'),
    ({'description': 'No lead-in.'}, ''),
    ({}, ''),
])
def test_preheader(meta, expected):
    assert ne.preheader(meta) == expected


def test_email_keys_and_front_matter():
    meta = {'description': 'The Joulescope newsletter of May 6, 2021: News.'}
    data = ne.email('2021-05-06', 'Joulescope Newsletter - May 2021', meta, BODY, BASE,
                    WIDTHS.get)
    assert list(data) == KEYS
    assert (data['id'], data['date'], data['url']) == ('2021-05-06', '2021-05-06', PAGE)
    assert (data['subject'], data['preheader']) == ('Joulescope Newsletter - May 2021', 'News.')
    assert MEDIA + 'wide.png' in data['html'] and '[A wide image]' in data['text']
    data = ne.email('2021-05-06', 'Title', {**meta, 'subject': 'Hi', 'preheader': 'There'},
                    BODY, BASE, WIDTHS.get)
    assert (data['subject'], data['preheader']) == ('Hi', 'There')


# The built site

KEYS = ['id', 'date', 'subject', 'preheader', 'url', 'html', 'text']
EN = SITE_LANGUAGE
SITE_URL = 'https://docs.joulescope.com/'
_needs_site = pytest.mark.skipif(not (EN / 'index.html').exists(), reason='site not built')


def _published(url):
    assert url.startswith(SITE_URL), url
    return SITE / url[len(SITE_URL):]


@_needs_site
@pytest.mark.parametrize('date', [p.stem for p in ISSUES])
def test_site_email(date):
    raw = (EN / 'newsletter' / f'{date}.email.json').read_bytes()
    assert raw.endswith(b'}\n')
    data = json.loads(raw.decode('utf-8'), object_pairs_hook=list)
    assert [k for k, _ in data] == KEYS
    data = dict(data)
    assert all(isinstance(v, str) for v in data.values())
    assert data['id'] == data['date'] == date
    assert data['subject'].strip() and data['preheader'].strip()
    assert data['url'] == f'{SITE_URL}en/newsletter/{date}.html' and _published(data['url']).is_file()

    html, soup = data['html'], BeautifulSoup(data['html'], 'html.parser')
    for noise in ['_images/', 'headerlink', '<script', '<html', '<head', '<body', '<section',
                  'class=', ' id=', 'Sent by email on', '¶', ':::', '```', '{image}']:
        assert noise not in html, noise
    assert not SERVICE_HOSTS.search(raw.decode('utf-8'))
    assert soup.find('h1') is None
    urls = [a['href'] for a in soup.find_all('a')] + [i['src'] for i in soup.find_all('img')]
    assert len(urls) == len(re.findall(r'(?:href|src)=', html))
    assert not [u for u in urls if not re.match(r'https?://|mailto:', u)]
    for img in soup.find_all('img'):
        assert img['alt'].strip() and 0 < int(img['width']) <= ne.WIDTH_MAX, img
        assert img['src'].startswith(f'{SITE_URL}en/newsletter/media/newsletter_{date}_'), img
        assert _published(img['src']).is_file(), img
    source = (SOURCE / 'newsletter' / f'{date}.md').read_text(encoding='utf-8')
    assert len(soup.find_all('img')) == len(set(re.findall(r'media/([^)\s]+)', source)))

    text = data['text']
    assert text.strip() and not text.startswith('---') and '<' not in re.sub(r'<https?:', '', text)
    for heading in soup.find_all('h2'):
        assert heading.get_text().strip() in text.splitlines(), heading


@_needs_site
def test_site_media_published_unchanged():
    media = sorted((SOURCE / 'newsletter' / 'media').iterdir())
    assert media
    for path in media:
        assert (EN / 'newsletter' / 'media' / path.name).read_bytes() == path.read_bytes()
    assert len(list((EN / 'newsletter' / 'media').iterdir())) == len(media)


@_needs_site
def test_site_emails_are_not_indexed():
    """The emails repeat the pages, so search engines and agents are not sent to them."""
    for name in ['sitemap.xml', 'llms.txt', 'llms-full.txt']:
        assert '.email.json' not in (SITE / name).read_text(encoding='utf-8'), name
    assert len(list((EN / 'newsletter').glob('*.email.json'))) == len(ISSUES)
