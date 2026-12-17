# SPDX-FileCopyrightText: Copyright 2026 Jetperch LLC
# SPDX-License-Identifier: Apache-2.0

"""The newsletter archive and its one-time import script.  See doc/authoring.md."""

import calendar
import importlib.util
import re

import pytest
import yaml

from joulescope_docs import ROOT, SOURCE

NEWSLETTER = SOURCE / 'newsletter'
ISSUES = sorted(p for p in NEWSLETTER.glob('*.md') if p.name != 'index.md')
# The email service the newsletters were first sent with.  Its links are
# redirects that end when the account does, so none may be published.
SERVICE_HOSTS = re.compile(r'mailchi\.mp|eepurl\.com|list-manage\.com|campaign-archive\.com|'
                           r'mcusercontent\.com|mailchimp\.com', re.I)


def _import_script():
    spec = importlib.util.spec_from_file_location(
        'newsletter_import', ROOT / 'scripts' / 'newsletter_import.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ni = _import_script()


def test_issues_exist():
    assert len(ISSUES) >= 25


@pytest.mark.parametrize('path', ISSUES, ids=lambda p: p.stem)
def test_issue_page(path):
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}', path.stem), 'name issues by send date'
    text = path.read_text(encoding='utf-8')
    head, body = text[4:].split('\n---\n', 1)
    assert text.startswith('---\n') and 'description:' in head
    description = ' '.join(yaml.safe_load(head)['description'].split())
    assert ni.long_date(path.stem) in description and len(description) <= 240
    lines = [line for line in body.splitlines() if line]
    assert lines[0].startswith('# ')
    assert lines[1] == f'*Sent by email on {ni.long_date(path.stem)}.*'
    assert 'TODO' not in text and '<<' not in text
    assert not re.search(r'!\[\s*\]|:alt:\s*$', text, re.M), 'every image needs alt text'
    for name in re.findall(r'media/([^)\s]+)', text):
        assert name.startswith(f'newsletter_{path.stem}_'), name
        assert (NEWSLETTER / 'media' / name).is_file(), name


def test_no_email_service_links():
    for path in [*NEWSLETTER.glob('*.md')]:
        assert not SERVICE_HOSTS.search(path.read_text(encoding='utf-8')), path.name


def test_index_lists_every_issue_newest_first():
    index = (NEWSLETTER / 'index.md').read_text(encoding='utf-8')
    listed = re.findall(r'^(.*) <(\d{4}-\d{2}-\d{2})>$', index, re.M)
    dates = [date for _, date in listed]
    assert dates == sorted((p.stem for p in ISSUES), reverse=True)
    for title, date in listed:  # "Oct 2026", or "Oct 28, 2026" when a month has two
        year, month, day = (int(x) for x in date.split('-'))
        mon = calendar.month_abbr[month]
        assert title in (f'{mon} {year}', f'{mon} {day}, {year}'), date


SHARED_MEDIA = {'joulescope_logo.png', 'joulescope_logo_dark.png', 'joulescope_logo_plate.png'}  # the sender puts these in every email


def test_media_is_all_used():
    text = ''.join(p.read_text(encoding='utf-8') for p in ISSUES)
    unused = [p.name for p in (NEWSLETTER / 'media').iterdir()
              if p.name not in text and p.name not in SHARED_MEDIA]
    assert all((NEWSLETTER / 'media' / name).is_file() for name in SHARED_MEDIA)
    assert not unused


# The import script

def test_clean_url():
    assert ni.clean_url('https://a.example/p?utm_source=x&mc_cid=1&mc_eid=2&e=3&q=1') == \
        'https://a.example/p?q=1'
    assert ni.clean_url('https://a.example/p#frag') == 'https://a.example/p#frag'


def test_long_date():
    assert ni.long_date('2026-10-28') == 'October 28, 2026'
    assert ni.long_date('2019-06-01') == 'June 1, 2019'


class _Cache:
    """Stand in for the download cache: pages and redirects from dicts."""

    def __init__(self, tmp_path, pages=None, redirects=None):
        self.tmp_path, self.pages, self.redirects_ = tmp_path, pages or {}, redirects or {}
        self.fetched = []

    def fetch(self, url, follow=True):
        self.fetched.append(url)
        path = self.tmp_path / f'{len(self.fetched)}.bin'
        content = self.pages.get(url, b'image')
        path.write_bytes(content if isinstance(content, bytes) else content.encode())
        return path

    def redirect(self, url):
        return self.redirects_.get(url)

    def campaign(self, url):
        m = ni.CAMPAIGN.search(self.pages.get(url, ''))
        return m.group(1) if m else None


def _issue(tmp_path, **kwargs):
    issues = {'https://mailchi.mp/abc/other-issue': '2020-01-02', 'c0ffee': '2020-03-04'}
    return ni.Issue('2021-05-06', 'https://mailchi.mp/abc/this', _Cache(tmp_path, **kwargs), issues)


def test_link_passes_through_and_strips_tracking(tmp_path):
    issue = _issue(tmp_path)
    assert issue.link('https://www.joulescope.com/x?utm_medium=email&a=1') == \
        'https://www.joulescope.com/x?a=1'
    assert issue.link('mailto:someone@example.com') == 'mailto:someone@example.com'
    assert issue.link('javascript:;') is None and issue.link('') is None


def test_link_follows_one_service_redirect(tmp_path):
    click = 'https://x.us19.list-manage.com/track/click?u=1&id=2'
    issue = _issue(tmp_path, redirects={click: 'https://github.com/jetperch?utm_source=n'})
    assert issue.link(click + '&e=9') == 'https://github.com/jetperch'
    assert not issue.unresolved


def test_link_between_issues(tmp_path):
    other = 'https://us19.campaign-archive.com/?u=1&id=c0ffee'
    page = 'https://mailchi.mp/abc/unlisted'
    issue = _issue(tmp_path, pages={page: f'<a href="{other}">archive</a>'})
    assert issue.link('https://mailchi.mp/abc/other-issue?e=[UNIQID]') == '2020-01-02.md'
    assert issue.link(other) == '2020-03-04.md'
    assert issue.link(page) == '2020-03-04.md'


def test_link_to_list_management(tmp_path):
    issue = _issue(tmp_path)
    assert issue.link('https://x.us19.list-manage.com/subscribe?u=1&id=2') == ni.SIGNUP
    assert issue.link('https://x.us19.list-manage.com/unsubscribe?u=1&id=2') is None
    assert issue.unresolved == ['https://x.us19.list-manage.com/unsubscribe?u=1&id=2']


PAGE = '''<html><head><title>Joulescope Newsletter - May 2021</title></head><body>
<div id="awesomewrap"><a href="http://eepurl.com/subscribe">Subscribe</a></div>
<span class="mcnPreviewText">Software update and more</span>
<img alt="Logo" class="mceLogo" src="https://img.example/logo.png">
<table><tr><td class="mcnTextContent">
<h1>May 2021 Newsletter</h1>
Hi&nbsp;&lt;&lt;First Name&gt;&gt;! Welcome.<br><br>Second <strong>bold </strong>paragraph with a
<a href="https://x.us19.list-manage.com/track/click?u=1&id=2&e=3">tracked link</a>.
<h3>Software <strong>Update</strong></h3>
<ul><li>One</li><li>Two <em>items</em><ul><li>Nested</li></ul></li></ul>
<p>- Matt</p>
</td></tr></table>
<img class="mcnImage" width="564" src="https://img.example/wide.png">
<a href="https://youtu.be/abc"><img class="mcnImage" width="200" alt="A  small
image" src="https://img.example/small.jpg?w=200"></a>
<img alt="Twitter icon" src="https://img.example/twitter.png">
<a class="mcnButton" href="https://www.joulescope.com/pages/downloads">Download</a>
<div id="templateFooter"><td class="mcnTextContent">Copyright, unsubscribe</td></div>
</body></html>'''


def test_convert(tmp_path, monkeypatch):
    monkeypatch.setattr(ni, 'OUT', tmp_path / 'newsletter')
    monkeypatch.setattr(ni, 'MEDIA', tmp_path / 'newsletter' / 'media')
    ni.OUT.mkdir()
    click = 'https://x.us19.list-manage.com/track/click?u=1&id=2'
    issue = _issue(tmp_path, pages={'https://mailchi.mp/abc/this': PAGE},
                   redirects={click: 'https://docs.joulescope.com/'})
    assert issue.convert() == 'Joulescope Newsletter - May 2021'
    text = (ni.OUT / '2021-05-06.md').read_text(encoding='utf-8')
    assert text == '''---
description: >-
  The Joulescope newsletter of May 6, 2021: Software update and more.
---

# Joulescope Newsletter - May 2021

*Sent by email on May 6, 2021.*

Hi! Welcome.

Second **bold** paragraph with a [tracked link](https://docs.joulescope.com/).

## Software Update

* One
* Two *items*
  * Nested

\\- Matt

![TODO alt text](media/newsletter_2021-05-06_1.png)

```{image} media/newsletter_2021-05-06_2.jpg
:alt: A small image
:width: 200px
:target: https://youtu.be/abc
```

[Download](https://www.joulescope.com/pages/downloads)
'''
    assert sorted(p.name for p in ni.MEDIA.iterdir()) == [
        'newsletter_2021-05-06_1.png', 'newsletter_2021-05-06_2.jpg']
    assert not SERVICE_HOSTS.search(text)


def test_main_skips_images_shared_by_many_issues(tmp_path, monkeypatch):
    monkeypatch.setattr(ni, 'OUT', tmp_path / 'newsletter')
    monkeypatch.setattr(ni, 'MEDIA', tmp_path / 'newsletter' / 'media')
    cache = _Cache(tmp_path, pages={
        f'https://mailchi.mp/abc/{n}': f'<html><title>T{n}</title><body>'
        f'<img src="https://img.example/header.png"><img src="https://img.example/{n}.png">'
        f'</body></html>' for n in range(3)})
    monkeypatch.setattr(ni, 'Cache', lambda path: cache)
    tsv = tmp_path / 'issues.tsv'
    tsv.write_text(''.join(f'2021-01-0{n + 1}\thttps://mailchi.mp/abc/{n}\n' for n in range(3)))
    ni.main([str(tsv), '2021-01-02'])
    assert [p.name for p in ni.OUT.glob('*.md')] == ['2021-01-02.md']
    assert [p.name for p in ni.MEDIA.iterdir()] == ['newsletter_2021-01-02_1.png']
