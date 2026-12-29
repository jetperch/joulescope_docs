# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""An Atom feed of the newsletter issues and the articles: feed.xml.

Each entry holds the whole page, converted as the newsletter emails are
(newsletter_email.fragment): absolute links, inline styles and images at
permanent URLs, because a feed reader keeps an entry for years.  The images
of the articles and their equations are published in feed/media/.  See
doc/architecture.md, "Feed".
"""

import re
import shutil
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

import imagesize
from sphinx.util import logging

import equations
import newsletter_email
import site_index

logger = logging.getLogger(__name__)

FEED = 'feed.xml'
MEDIA = 'feed/media'  # in the site
WIDTH_MAX = 720  # pixels: the article width of the site
# A white plate: the figures and equations are dark on transparent, and a
# feed reader with a dark theme applies none of the site's CSS.
_IMAGE_STYLE = ('max-width:100%;height:auto;background-color:#ffffff;padding:4px;'
                'box-sizing:border-box')
_DOWNLOAD = re.compile(r'_downloads/[0-9a-f]+/([^"/]+)')


def is_entry(doc, sections):
    """True for the pages of a feed section, but not its table of contents."""
    parts = doc.split('/')
    return len(parts) == 2 and parts[0] in sections and parts[1] != 'index'


def entry_title(title, category):
    """'Theory: Noise': an article title alone does not say what it is."""
    return title if category.lower() in title.lower() else f'{category}: {title}'


def locator(doc, srcdir, outdir, base_url, files):
    """The locate() of newsletter_email.fragment for one page.

    files collects {name in feed/media: the file to publish there}.
    """
    section, page = doc.split('/')
    newsletter = Path(srcdir) / newsletter_email.MEDIA
    numbers = {}  # equation image: its number in the page

    def locate(name):
        if name.startswith('math/'):
            # Named by page and order, so an edited equation keeps its URL.
            n = numbers.setdefault(name, len(numbers) + 1)
            path, name = Path(outdir) / '_images' / name, f'{section}_{page}_eq{n}.svg'
            size = equations.image_size(path.read_text(encoding='utf-8')) if path.is_file() \
                else None
            if size is None:
                return None
            width = round(size[0])
        elif '/' in name:
            return None
        elif (newsletter / name).is_file():  # already permanent, for the emails
            width = imagesize.get(newsletter / name)[0]
            return f'{base_url}{newsletter_email.MEDIA}/{name}', int(width)
        else:
            path = Path(srcdir) / section / 'media' / name
            if not path.is_file():
                return None
            width = int(imagesize.get(path)[0])
        files[name] = path
        return f'{base_url}{MEDIA}/{name}', width

    return locate


def content(body, doc, srcdir, outdir, base_url, files):
    """The HTML of one entry.  Raises newsletter_email.EmailError."""
    html = newsletter_email.fragment(
        body, site_index.page_url(base_url, doc), base_url + newsletter_email.IMAGES,
        None, None, locate=locator(doc, srcdir, outdir, base_url, files),
        heading_style={}, image_style=_IMAGE_STYLE, width_max=WIDTH_MAX)

    def download(m):  # _downloads/<hash>/ is not a permanent URL either
        files[m.group(1)] = Path(outdir) / m.group(0)
        return f'{MEDIA}/{m.group(1)}'
    return _DOWNLOAD.sub(download, html)


def _time(date):
    return f'{date}T00:00:00Z'


def atom(title, subtitle, feed_url, home_url, entries):
    """The Atom document.  entries: dicts with url, title, summary, category,
    published, updated (YYYY-MM-DD) and content (HTML), newest first."""
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">',
           f'  <title>{escape(title)}</title>',
           f'  <subtitle>{escape(subtitle)}</subtitle>',
           f'  <id>{escape(feed_url)}</id>',
           f'  <link rel="self" type="application/atom+xml" href={quoteattr(feed_url)}/>',
           f'  <link rel="alternate" type="text/html" href={quoteattr(home_url)}/>',
           f'  <updated>{_time(max((e["updated"] for e in entries), default="1970-01-01"))}'
           '</updated>',
           f'  <author><name>{escape(title)}</name></author>']
    for e in entries:
        out += ['  <entry>',
                f'    <title>{escape(e["title"])}</title>',
                f'    <id>{escape(e["url"])}</id>',
                f'    <link rel="alternate" type="text/html" href={quoteattr(e["url"])}/>',
                f'    <published>{_time(e["published"])}</published>',
                f'    <updated>{_time(e["updated"])}</updated>',
                f'    <category term={quoteattr(e["category"])}/>']
        if e.get('summary'):
            out.append(f'    <summary>{escape(e["summary"])}</summary>')
        out += [f'    <content type="html">{escape(e["content"])}</content>',
                '  </entry>']
    return '\n'.join(out + ['</feed>', ''])


def newest(entries, limit):
    """The newest entries first.  entries is in table-of-contents order,
    which orders the pages published on one day."""
    return sorted(entries, key=lambda e: e['published'], reverse=True)[:limit]


def _page_context(app, pagename, templatename, context, doctree):
    if doctree is None or app.builder.name != 'html' or not app.config.feed_sections:
        return
    base = app.config.site_index_base_url
    context['metatags'] = context.get('metatags', '') + (
        f'\n<link rel="alternate" type="application/atom+xml" '
        f'title={quoteattr(app.config.feed_title)} href="{base}{FEED}">')
    sections = app.config.feed_sections
    if not is_entry(pagename, sections):
        return
    state = app.builder.__dict__.setdefault('feed_state', {'entries': {}, 'files': {}})
    created, updated = site_index.page_dates(app.env, pagename, site_index._git(app))
    if not created:
        logger.warning('feed: no published date', location=pagename)
        return
    try:
        html = content(context['body'], pagename, app.srcdir, app.outdir, base, state['files'])
    except newsletter_email.EmailError as ex:
        logger.warning('feed: %s', ex, location=pagename)
        return
    if site_index._DATE_NAME.match(pagename.split('/')[1]):
        updated = created  # a newsletter issue: later corrections are not news
    category = sections[pagename.split('/')[0]]
    state['entries'][pagename] = {
        'url': site_index.page_url(base, pagename),
        'title': entry_title(site_index._title(app.env, pagename), category),
        'summary': app.env.metadata.get(pagename, {}).get('description'),
        'category': category, 'published': created, 'updated': updated or created,
        'content': html,
    }


def _build_finished(app, exception):
    state = getattr(app.builder, 'feed_state', None)
    if exception or state is None:
        return
    config, out = app.config, Path(app.outdir)
    pages = [doc for _, doc in site_index.toc(app.env, config.root_doc)]
    entries = [state['entries'][doc] for doc in pages if doc in state['entries']]
    base = config.site_index_base_url
    (out / FEED).write_text(
        atom(config.feed_title, config.feed_subtitle, base + FEED, base,
             newest(entries, config.feed_limit)), encoding='utf-8')
    (out / MEDIA).mkdir(parents=True, exist_ok=True)
    # Every image, also of the entries the feed no longer lists: readers keep them.
    for name, path in sorted(state['files'].items()):
        shutil.copyfile(path, out / MEDIA / name)


def setup(app):
    app.setup_extension('site_index')  # its base URL, titles and dates
    app.add_config_value('feed_sections', {}, 'html')  # {top-level directory: category}
    app.add_config_value('feed_title', '', 'html')
    app.add_config_value('feed_subtitle', '', 'html')
    app.add_config_value('feed_limit', 20, 'html')  # entries
    app.connect('html-page-context', _page_context)
    app.connect('build-finished', _build_finished)
    # The entries are collected in the main process.
    return {'parallel_read_safe': True, 'parallel_write_safe': False}
