# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""Import newsletter issues from their hosted web copies, once.

The newsletters of 2019 to 2026 were written in a hosted email service.  This
script turns the public web copy of each issue into a MyST page under
source/newsletter/ and saves its images in source/newsletter/media/.  The
pages are then edited by hand, so running it again overwrites those edits:
use it only to import an issue for the first time.  See doc/authoring.md,
"Newsletter".

    python scripts/newsletter_import.py import/newsletter/issues.tsv [DATE ...]

issues.tsv has one issue per line: the send date (YYYY-MM-DD), a tab, and the
URL of the web copy.  Downloads are cached beside it in cache/.
"""

import argparse
import collections
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import textwrap
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from bs4 import BeautifulSoup, NavigableString, Tag

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'source' / 'newsletter'
MEDIA = OUT / 'media'
SIGNUP = 'https://www.joulescope.com/pages/newsletter'
USER_AGENT = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) '
              'Chrome/126.0 Safari/537.36')
# Hosts of the email service: links there are redirects or list management.
SERVICE = re.compile(r'(^|\.)(list-manage\.com|eepurl\.com|mailchi\.mp|mailchimp\.com|'
                     r'campaign-archive\.com|mcusercontent\.com)$')
CAMPAIGN = re.compile(r'campaign-archive\.com(?:/|%2F)(?:\?|%3F)u(?:=|%3D)\w+(?:&|%26)'
                      r'id(?:=|%3D)(\w+)')
TRACKING_PARAMS = re.compile(r'^(utm_.*|mc_cid|mc_eid|e)$')
CONTENT = ['mcnTextContent', 'mceText']                 # old and new editor text blocks
BUTTON = ['mcnButton', 'mceButtonLink']
SKIP_CLASS = ['mcnPreviewText', 'mceFooterSection', 'mcnFollowBlock', 'mceLogo',
              'mceSocialFollowBlock', 'mcnShareBlock']
SKIP_ID = ['awesomewrap', 'templatePreheader', 'templateFooter']
# Page furniture, by alt text: the header logo and the social icons.
SKIP_ALT = re.compile(r'^((joulescope )?logo|\w+ icon)$', re.I)
SKIP_LINK_TEXT = re.compile(r'view this email in your browser', re.I)
# One image on a line, optionally linked.
IMAGE = re.compile(r'\[?!\[(?P<alt>[^\]]*)\]\(media/(?P<name>[^)]+)\)(\]\((?P<href>[^)]+)\))?')
FULL_WIDTH = 564    # the width of the email body, pixels
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
          'September', 'October', 'November', 'December']


def long_date(date):
    year, month, day = (int(x) for x in date.split('-'))
    return f'{MONTHS[month - 1]} {day}, {year}'


class Cache:
    """Downloaded files and resolved redirects, kept beside issues.tsv."""

    def __init__(self, path):
        self.path = path
        path.mkdir(parents=True, exist_ok=True)
        self._redirects_path = path / 'redirects.json'
        self.redirects = (json.loads(self._redirects_path.read_text())
                          if self._redirects_path.exists() else {})

    def _curl(self, *args):
        # -g: URLs are literal, so "[" in a query string is not a range.
        return subprocess.run(['curl', '-s', '-g', '-A', USER_AGENT, '--max-time', '60', *args],
                              capture_output=True, text=True).stdout

    def fetch(self, url, follow=True):
        name = hashlib.sha256(url.encode()).hexdigest()[:20]
        dst = self.path / name
        if not dst.exists():
            self._curl(*(['-L'] if follow else []), '-o', str(dst), url)
        return dst

    def campaign(self, url):
        """The campaign id named in the web copy of an issue, or None."""
        m = CAMPAIGN.search(self.fetch(url).read_text(errors='replace'))
        return m.group(1) if m else None

    def redirect(self, url):
        """The target of one redirect, or None when the URL does not redirect."""
        if url not in self.redirects:
            out = self._curl('-o', '/dev/null', '-w', '%{redirect_url}', url)
            self.redirects[url] = out.strip() or None
            self._redirects_path.write_text(json.dumps(self.redirects, indent=1, sort_keys=True))
        return self.redirects[url]


def clean_url(url):
    """Remove the email service's tracking parameters."""
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not TRACKING_PARAMS.match(k)]
    return urlunsplit(parts._replace(query=urlencode(query)))


class Issue:

    def __init__(self, date, url, cache, issues, skip_images=()):
        self.skip_images = skip_images  # image URLs that are page furniture, such as the logo
        self.date = date
        self.url = url
        self.cache = cache
        self.issues = issues    # {web copy URL or campaign id: date}, for links between issues
        self.images = 0
        self.widths = {}        # {image file name: display width in the email, pixels}
        self.unresolved = []

    def link(self, href):
        """The permanent target of a link, or None to drop the link."""
        href = (href or '').strip()
        if not href or href.startswith(('javascript:', '#', '*|')):
            return None
        if href.startswith('mailto:'):
            return href
        for _ in range(3):  # a redirect may point at another service URL
            href = clean_url(href)
            parts = urlsplit(href)
            if not SERVICE.search(parts.hostname or ''):
                return href
            campaign = dict(parse_qsl(parts.query)).get('id')
            if parts.hostname == 'mailchi.mp' and len(parts.path.strip('/').split('/')) == 2:
                campaign = self.cache.campaign(href)    # the web copy of another issue
            other = self.issues.get(href.rstrip('/')) or self.issues.get(campaign)
            if other:
                return f'{other}.md'
            if '/subscribe' in parts.path or '/profile' in parts.path:
                return SIGNUP
            target = self.cache.redirect(href)
            if not target:
                break
            href = target
        self.unresolved.append(href)
        return None

    def image(self, img):
        src = img.get('src', '')
        if not src or src.startswith('data:') or src in self.skip_images or \
                SKIP_ALT.match(img.get('alt') or ''):
            return ''
        ext = pathlib.PurePosixPath(urlsplit(src).path).suffix.lower() or '.png'
        self.images += 1
        name = f'newsletter_{self.date}_{self.images}{ext}'
        MEDIA.mkdir(parents=True, exist_ok=True)
        (MEDIA / name).write_bytes(self.cache.fetch(src).read_bytes())
        try:
            self.widths[name] = round(float(img.get('width')))
        except (TypeError, ValueError):
            pass
        alt = ' '.join((img.get('alt') or '').split()) or 'TODO alt text'
        return f'![{alt}](media/{name})'

    def inline(self, node):
        """Markdown for inline content, with "\\n" for line breaks."""
        if isinstance(node, NavigableString):
            return re.sub(r'\s+', ' ', str(node).replace('\xa0', ' '))
        if node.name == 'br':
            return '\n'
        if node.name == 'img':
            return self.image(node)
        text = ''.join(self.inline(c) for c in node.children)
        if node.name in ('strong', 'b'):
            return self.wrap(text, '**')
        if node.name in ('em', 'i'):
            return self.wrap(text, '*')
        if node.name == 'code':
            return self.wrap(text, '`')
        if node.name == 'a':
            href = self.link(node.get('href'))
            label = text.strip()
            if SKIP_LINK_TEXT.search(label):
                return ''
            if not href or not label:
                return text
            if label.rstrip('/') in (href.rstrip('/'), re.sub(r'^https?://', '', href).rstrip('/')):
                return f'<{href}>'
            return f'[{label}]({href})'
        return text

    @staticmethod
    def wrap(text, mark):
        """Emphasis marks must touch the text, so move outer spaces outside."""
        if not text.strip() or '\n' in text.strip():
            return text
        lead = text[:len(text) - len(text.lstrip())]
        trail = text[len(text.rstrip()):]
        return f'{lead}{mark}{text.strip()}{mark}{trail}'

    def paragraphs(self, node):
        """Paragraphs of an element with inline content: blank lines split them."""
        text = self.inline(node) if isinstance(node, Tag) else node
        text = re.sub(r'\s*<<[^<>]+>>', '', text)   # merge fields such as <<First Name>>
        result = []
        for para in re.split(r'\n\s*\n', text):
            lines = [' '.join(line.split()) for line in para.split('\n')]
            lines = [line for line in lines if line]
            if lines:
                result.append(lines)
        return result

    @staticmethod
    def fill(lines, indent=''):
        out = []
        for i, line in enumerate(lines):
            # Alt text stays on one line: a line break inside it is dropped in HTML.
            line = re.sub(r'!\[[^\]]*\]', lambda m: m.group(0).replace(' ', '\0'), line)
            wrapped = textwrap.fill(line, 80, initial_indent=indent, subsequent_indent=indent,
                                    break_long_words=False, break_on_hyphens=False)
            # A line that starts like a list item or heading is still plain text.
            wrapped = re.sub(r'^(\s*)([-+#>]|\d+[.)])(?= )', r'\1\\\2', wrapped, flags=re.M)
            wrapped = wrapped.replace('\0', ' ')
            out.append(wrapped + ('\\' if i + 1 < len(lines) else ''))
        return '\n'.join(out)

    def list_(self, node, depth=0):
        out = []
        for n, li in enumerate(node.find_all('li', recursive=False), 1):
            marker = f'{n}. ' if node.name == 'ol' else '* '
            pad = ' ' * len(marker)
            nested = [c for c in li.children if isinstance(c, Tag) and c.name in ('ul', 'ol')]
            for c in nested:
                c.extract()
            paras = self.paragraphs(li) or [['']]
            body = '\n\n'.join(self.fill(p, pad) for p in paras)
            item = marker + body[len(pad):]
            for c in nested:
                item += '\n' + self.list_(c, depth + 1)
            out.append(textwrap.indent(item, '  ' * depth))
        return '\n'.join(out)

    def block(self, node, out):
        """Append the Markdown blocks of a text container to out."""
        pending = []    # inline nodes between block elements

        def flush():
            if pending:
                holder = BeautifulSoup('', 'html.parser').new_tag('span')
                for p in pending:
                    holder.append(p.__copy__())
                out.extend(self.fill(p) for p in self.paragraphs(holder))
                pending.clear()

        for child in list(node.children):
            name = getattr(child, 'name', None)
            if name in ('h1', 'h2', 'h3', 'h4'):
                flush()
                text = ' '.join(' '.join(lines) for lines in self.paragraphs(child))
                text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
                if text:
                    out.append('#' * (int(name[1]) + 1) + ' ' + text)
            elif name in ('ul', 'ol'):
                flush()
                out.append(self.list_(child))
            elif name == 'p':
                flush()
                out.extend(self.fill(p) for p in self.paragraphs(child))
            elif name in ('div', 'table', 'tbody', 'tr', 'td', 'blockquote', 'center'):
                flush()
                self.block(child, out)
            else:
                pending.append(child)
        flush()

    def walk(self, node, out):
        for child in node.children:
            if not isinstance(child, Tag):
                continue
            classes = child.get('class') or []
            if child.get('id') in SKIP_ID or any(c in SKIP_CLASS for c in classes) or \
                    child.name in ('script', 'style', 'head'):
                continue
            if any(c in CONTENT for c in classes):
                self.block(child, out)
            elif any(c in BUTTON for c in classes):
                href, label = self.link(child.get('href')), ' '.join(child.get_text().split())
                if href and label:
                    out.append(f'[{label}]({href})')
            elif child.name == 'img':
                image = self.image(child)
                parent = child.find_parent('a')
                href = self.link(parent.get('href')) if parent else None
                if image:
                    out.append(f'[{image}]({href})' if href else image)
            else:
                self.walk(child, out)

    def figures(self, block):
        """Split a block of images into one block each; small images keep their width."""
        lines = block.replace('\\\n', '\n').split('\n')
        images = [IMAGE.fullmatch(line) for line in lines]
        if not all(images):
            return [block]
        result = []
        for line, m in zip(lines, images):
            alt, name, href = m.group('alt'), m.group('name'), m.group('href')
            width = self.widths.get(name, FULL_WIDTH)
            if width >= FULL_WIDTH * 0.8:
                result.append(line)
                continue
            options = [f':alt: {alt}', f':width: {width}px']
            options += [f':target: {href}'] if href else []
            result.append('\n'.join([f'```{{image}} media/{name}', *options, '```']))
        return result

    def convert(self):
        soup = BeautifulSoup(self.cache.fetch(self.url).read_text(errors='replace'),
                             'html.parser')
        title = ' '.join(soup.title.get_text().split())
        preview = soup.find(class_='mcnPreviewText')
        preview = ' '.join(preview.get_text().replace('͏', '').replace('\xad', '')
                           .split()) if preview else ''
        out = []
        self.walk(soup.body, out)
        if out and re.match(r'#+ .*Newsletter$', out[0]):
            del out[0]      # repeats the page title
        out = [b for block in out for b in self.figures(block)]
        levels = sorted({len(b.split(' ', 1)[0]) for b in out if re.match(r'#+ ', b)})
        for i, b in enumerate(out):     # headings start at level 2 without gaps
            if re.match(r'#+ ', b):
                marks, text = b.split(' ', 1)
                out[i] = '#' * (2 + levels.index(len(marks))) + ' ' + text
        summary = f': {preview}' if preview else ''
        summary = summary if summary.endswith(('.', '!', '?')) else summary + '.'
        description = textwrap.fill(
            f'The Joulescope newsletter of {long_date(self.date)}{summary}', 76,
            initial_indent='  ', subsequent_indent='  ')
        page = '\n\n'.join([
            f'---\ndescription: >-\n{description}\n---',
            f'# {title}',
            f'*Sent by email on {long_date(self.date)}.*',
            *out]) + '\n'
        page = re.sub(r'\n{3,}', '\n\n', page)
        (OUT / f'{self.date}.md').write_text(page, encoding='utf-8')
        return title


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('issues', type=pathlib.Path)
    p.add_argument('dates', nargs='*', help='Import only these issues.  Default: all.')
    args = p.parse_args(argv)
    cache = Cache(args.issues.parent / 'cache')
    rows = [line.split('\t') for line in args.issues.read_text().splitlines() if line.strip()]
    issues = {}
    for date, url in rows:
        issues[url.rstrip('/')] = date
        final = cache.redirect(url) or url  # short links redirect to the web copy
        issues[final.rstrip('/')] = date
        campaign = dict(parse_qsl(urlsplit(final).query)).get('id') or cache.campaign(url)
        if campaign:
            issues[campaign] = date
    OUT.mkdir(parents=True, exist_ok=True)
    seen = collections.Counter()
    for _, url in rows:     # an image used by many issues is the logo, not content
        soup = BeautifulSoup(cache.fetch(url).read_text(errors='replace'), 'html.parser')
        seen.update({img.get('src') for img in soup.find_all('img')})
    skip_images = {src for src, n in seen.items() if n > len(rows) / 3}
    for date, url in rows:
        if args.dates and date not in args.dates:
            continue
        issue = Issue(date, url, cache, issues, skip_images)
        title = issue.convert()
        print(f'{date}  {issue.images} images  {title}')
        for href in issue.unresolved:
            print(f'    dropped link: {href}', file=sys.stderr)


if __name__ == '__main__':
    main()
