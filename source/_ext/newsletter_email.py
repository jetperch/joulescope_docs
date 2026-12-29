# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""The email body of each newsletter issue, next to its web page.

The HTML build writes newsletter/<YYYY-MM-DD>.email.json from the rendered
page, so one Markdown source gives the web page and the email, and publishes
newsletter/media/ unchanged, because an email needs image URLs that never
change.  The system that sends the email adds the envelope.  See
doc/architecture.md, "Newsletter archive".
"""

import json
import re
import shutil
from pathlib import Path
from urllib.parse import urljoin

import imagesize
from bs4 import BeautifulSoup, NavigableString, Tag
from sphinx.util import logging

import site_index

logger = logging.getLogger(__name__)

ISSUE = re.compile(r'newsletter/(\d{4}-\d{2}-\d{2})')  # docname
MEDIA = 'newsletter/media'  # in the source and in the site
IMAGES = '_images/'  # where Sphinx puts the images of the web pages
WIDTH_MAX = 564  # pixels: the content width of a 600 pixel email
_SENT = re.compile(r'Sent by email on [^.]+\.')
_WIDTH = re.compile(r'(?:^|;)\s*width:\s*(\d+)px', re.I)
_VERTICAL_ALIGN = re.compile(r'vertical-align:\s*-?[\d.]+px', re.I)  # an inline equation
_IMAGE_STYLE = 'max-width:100%;height:auto'
_HEADINGS = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']
_ADMONITION_STYLE = 'border:1px solid #999999;padding:0 12px;margin:16px 0'
# Section titles: the Joulescope navy and teal.  Mail clients need inline styles.
_HEADING_STYLE = {
    'h2': ('background-color:#001435;color:#ffffff;font-size:22px;line-height:1.3;'
           'margin:32px 0 16px 0;padding:10px 14px;border-left:8px solid #08829f'),
    'h3': ('color:#001435;font-size:18px;line-height:1.3;margin:24px 0 8px 0;'
           'padding-bottom:4px;border-bottom:1px solid #cccccc'),
}
_CAPTION_STYLE = 'margin:-8px 0 16px 0;font-size:14px;color:#666666;text-align:center'
# The attributes an email needs.  Classes, ids and titles are dropped.
_KEEP = {'a': {'href'}, 'td': {'colspan', 'rowspan'}, 'th': {'colspan', 'rowspan'},
         'ol': {'start'}}
_INLINE_PARENTS = {'p', 'li', 'td', 'th', 'dt', 'dd', 'figure', 'figcaption', *_HEADINGS}
_TEXT_BLOCKS = {'p', 'div', 'blockquote', 'pre', 'ul', 'ol', 'table', 'thead', 'tbody', 'tr',
                'figure', 'figcaption', 'dl', 'dt', 'dd', 'hr', *_HEADINGS}


class EmailError(ValueError):
    """The page has something that an email cannot show."""


def _replace_with_children(tag, name, soup):
    new = soup.new_tag(name)
    new.extend(list(tag.contents))
    tag.replace_with(new)
    return new


def _only_child(tag, name):
    """True when tag holds one element, named name, and no text of its own."""
    children = [c for c in tag.contents if getattr(c, 'name', None) or str(c).strip()]
    return len(children) == 1 and getattr(children[0], 'name', None) == name


def fragment(body, page_url, images_url, media_url, natural_width, *, locate=None,
             heading_style=None, image_style=_IMAGE_STYLE, width_max=WIDTH_MAX):
    """Convert the rendered body of an issue page to the HTML of its email.

    The feed (feed.py) converts its pages the same way, with other images
    and styles.

    :param body: The HTML of the page content, from Sphinx.
    :param page_url: The absolute URL of the page, which resolves its links.
    :param images_url: The absolute URL of the Sphinx image directory.
    :param media_url: The absolute, permanent URL of the image directory.
    :param natural_width: natural_width(name) is the width of a media image
        in pixels, or None when there is no such image.
    :param locate: locate(name) is the (permanent URL, width in pixels) of a
        Sphinx image, or None.  The default is the image of that name in the
        media directory.
    :param heading_style: {tag: inline style}, by default the email's.
    :param image_style: The inline style of every image.
    :param width_max: The largest image width, in pixels.
    :raise EmailError: on an image that has no permanent URL or no alt text.
    """
    if locate is None:
        def locate(name):
            width = natural_width(name)
            return None if width is None else (media_url + name, width)
    heading_style = _HEADING_STYLE if heading_style is None else heading_style
    widths = {}  # permanent image URL: width
    soup = BeautifulSoup(body, 'html.parser')
    for tag in soup.select('script, style, a.headerlink'):
        tag.decompose()
    # The sender adds its own header: drop the title and the sent line.
    title = soup.find('h1')
    if title is not None:
        title.decompose()
    first = soup.find('p')
    if first is not None and _SENT.fullmatch(first.get_text(' ', strip=True)):
        first.decompose()
    present = [h for h in _HEADINGS if soup.find(h)]
    if present and present[0] != 'h2':  # the first heading level becomes h2
        shift = 1 - _HEADINGS.index(present[0])
        for h in present[::-1 if shift > 0 else 1]:
            for tag in soup.find_all(h):
                tag.name = _HEADINGS[min(_HEADINGS.index(h) + shift, 5)]

    for tag in soup.find_all('div', class_=re.compile(r'^highlight-|^literal-block')):
        pre = soup.new_tag('pre')
        pre.string = tag.get_text().rstrip('\n')
        tag.replace_with(pre)
    for tag in soup.find_all('pre'):
        tag.string = tag.get_text()
    admonitions = []
    for tag in soup.find_all(['div', 'aside'], class_='admonition'):
        for p in tag.find_all('p', class_='admonition-title'):
            strong = soup.new_tag('strong')
            strong.extend(list(p.contents))
            p.append(strong)
        admonitions.append(_replace_with_children(tag, 'div', soup))

    def permanent(url):
        url = urljoin(page_url, url)
        if url.startswith(images_url):
            name = url[len(images_url):]
            found = locate(name)
            if found is None:
                raise EmailError(f'image {name} is not in {MEDIA}/')
            url = found[0]
            widths[url] = found[1]
        return url

    images = []
    for img in soup.find_all('img'):
        src, alt = permanent(img.get('src', '')), ' '.join(img.get('alt', '').split())
        if src not in widths:
            raise EmailError(f'image {src} is not in {MEDIA}/')
        if not alt:
            raise EmailError(f'image {src} has no alt text')
        style = img.get('style', '')
        m = _WIDTH.search(style)
        width = int(m.group(1)) if m else img.get('width', '')
        if not str(width).isdigit():  # no {image} :width: in pixels
            width = widths[src]
        m = _VERTICAL_ALIGN.search(style)
        images.append((img, {'src': src, 'alt': alt, 'width': str(min(int(width), width_max)),
                             'style': image_style + (f';{m.group(0)}' if m else '')}))
    for a in soup.find_all('a', href=True):
        a['href'] = permanent(a['href'])
        inside = {id(img) for img in a.find_all('img')}
        if [a['href']] == [attrs['src'] for img, attrs in images if id(img) in inside]:
            a.unwrap()  # Sphinx links a scaled image to itself

    for tag in soup.find_all(['section', 'span', 'div']):
        if not any(tag is a for a in admonitions):
            tag.unwrap()
    aligned = [(tag, a) for tag in soup.find_all(['td', 'th']) for a in ('right', 'center')
               if f'text-{a}' in tag.get('class', ())]  # a table column's alignment
    for tag in soup.find_all(True):
        keep = _KEEP.get(tag.name, ())
        tag.attrs = {k: v for k, v in tag.attrs.items() if k in keep}
    for tag, align in aligned:
        tag['style'] = f'text-align:{align}'
    for img, attrs in images:
        img.attrs = attrs
        block = img.parent if img.parent.name == 'a' else img
        if block.parent.name not in _INLINE_PARENTS:  # an {image} directive
            block.wrap(soup.new_tag('p'))
    for tag in admonitions:
        tag['style'] = _ADMONITION_STYLE
    for name, style in heading_style.items():
        for tag in soup.find_all(name):
            tag['style'] = style
    for li in soup.find_all('li'):  # mail clients space the paragraphs of a list
        paragraphs = li.find_all('p', recursive=False)
        if len(paragraphs) == 1:
            paragraphs[0].unwrap()
    for p in soup.find_all('p'):  # an all-italic paragraph after an image is its caption
        prev = p.find_previous_sibling(True)
        if _only_child(p, 'em') and prev is not None and prev.name == 'p' and (
                _only_child(prev, 'img') or _only_child(prev, 'a') and prev.a.find('img')):
            p['style'] = _CAPTION_STYLE
    return re.sub(r'\n{2,}', '\n', str(soup)).strip() + '\n'


def _inline(node):
    if isinstance(node, NavigableString):
        return re.sub(r'\s+', ' ', str(node))
    if node.name == 'br':
        return '\n'
    if node.name == 'img':
        return f'[{node["alt"]}]' if node.get('alt') else ''
    text = ''.join(_inline(c) for c in node.children)
    href = node.get('href') if node.name == 'a' else None
    if href:
        label = text.strip()
        if label in ('', href, href.rstrip('/'), href.removeprefix('mailto:')):
            return href.removeprefix('mailto:')
        return f'{label} ({href})'
    return text


def _blocks(node, out):
    run = []

    def flush():
        text = re.sub(r' *\n *', '\n', ''.join(run)).strip()
        run.clear()
        if text:
            out.append(text)

    for child in node.children:
        name = child.name if isinstance(child, Tag) else None
        if name not in _TEXT_BLOCKS:
            run.append(_inline(child))
            continue
        flush()
        if name == 'pre':
            out.append(child.get_text().rstrip('\n'))
        elif name in ('ul', 'ol'):
            items = []
            for k, li in enumerate(child.find_all('li', recursive=False), int(child.get('start', 1))):
                sub = []
                _blocks(li, sub)
                marker = '* ' if name == 'ul' else f'{k}. '
                items.append(marker + '\n'.join(sub).replace('\n', '\n' + ' ' * len(marker)))
            out.append('\n'.join(items))
        elif name == 'tr':
            cells = [_inline(c).strip() for c in child.find_all(['td', 'th'], recursive=False)]
            out.append(' | '.join(cells))
        else:
            _blocks(child, out)
    flush()


def text(html):
    """The plain-text alternative of an email HTML fragment: blocks separated
    by blank lines, links as "text (URL)" and images as "[alt text]"."""
    out = []
    _blocks(BeautifulSoup(html, 'html.parser'), out)
    return '\n\n'.join(out) + '\n'


def preheader(meta):
    """The inbox preview text: "preheader", else the description after its
    "The Joulescope newsletter of <date>: " lead-in."""
    if meta.get('preheader'):
        return ' '.join(str(meta['preheader']).split())
    return meta.get('description', '').partition(': ')[2].strip()


def email(date, title, meta, body, base_url, natural_width):
    """The published email of one issue, as a dict in its key order."""
    url = site_index.page_url(base_url, f'newsletter/{date}')
    html = fragment(body, url, base_url + IMAGES, f'{base_url}{MEDIA}/', natural_width)
    return {
        'id': date,
        'date': date,
        'subject': ' '.join(str(meta.get('subject') or title).split()),
        'preheader': preheader(meta),
        'url': url,
        'html': html,
        'text': text(html),
    }


def _natural_width(media):
    def width(name):
        path = media / name
        if '/' in name or not path.is_file():
            return None
        return imagesize.get(path)[0]
    return width


def _page_context(app, pagename, templatename, context, doctree):
    m = ISSUE.fullmatch(pagename)
    if m is None or doctree is None or app.builder.name != 'html':
        return
    try:
        data = email(m.group(1), site_index._title(app.env, pagename),
                     app.env.metadata.get(pagename, {}), context['body'],
                     app.config.site_index_base_url,
                     _natural_width(Path(app.srcdir) / MEDIA))
    except EmailError as ex:
        logger.warning('newsletter email: %s', ex, location=pagename)
        return
    path = Path(app.outdir) / f'{pagename}.email.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def _publish_media(app, exception):
    """Publish the images unchanged, as the datasheet extension does its YAML."""
    src = Path(app.srcdir) / MEDIA
    if exception or app.builder.name != 'html' or not src.is_dir():
        return
    dst = Path(app.outdir) / MEDIA
    dst.mkdir(parents=True, exist_ok=True)
    for path in sorted(src.iterdir()):
        shutil.copyfile(path, dst / path.name)


def setup(app):
    app.setup_extension('site_index')  # its base URL, titles and descriptions
    app.connect('html-page-context', _page_context)
    app.connect('build-finished', _publish_media)
    return {'parallel_read_safe': True, 'parallel_write_safe': True}
