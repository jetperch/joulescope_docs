# Architecture

`joulescope_docs` builds and publishes https://docs.joulescope.com: the
Joulescope instrument user's guides, the datasheets, the Joulescope UI user's
guide, and the documentation of the software projects.  The implementation
plan with the audit behind these decisions is in
[plans/completed/implementation.md](plans/completed/implementation.md).


## Overview

```
joulescope_docs/                          external/ (one per software project)
├── source/                              ├── joulescope_driver/doc/sphinx/
│   ├── conf.py, index.md                ├── pyjoulescope/docs/
│   ├── introduction.md                  └── jls/doc/sphinx/
│   ├── getting_started/                          ▲
│   ├── products/  js320/ (guide/, datasheet) ... │ symlinks
│   └── software/  joulescope_ui/ ────────────────┘
│                  joulescope_driver -> ../../external/joulescope_driver/doc/sphinx
└── joulescope_docs/  (build tooling)
        │
        ▼  one sphinx-build
build/site/en/  ──▶ S3 + CloudFront (ci.yml, every green push to main)
build/pdf/en/    (LaTeX builder, same sources; merged into build/site/)
```

The main top-level sections are Introduction, Getting Started, Products
(`/en/products/<model>/`: each instrument's guide, datasheet and PDFs) and
Software (`/en/software/`: the UI guide and the mounted projects).  Theory,
Low-power design and the Newsletter archive follow them.


## Decisions

### One Sphinx build with one configuration

All current documentation is one Sphinx project with one global search
index.  `source/conf.py` is the only configuration used.  The projects'
own `conf.py` files keep working for their standalone and Read the Docs
builds, but the unified build ignores them.

### The projects own their sources; this repository mounts them

Each project keeps its documentation in its own repository.  This repository
holds them as git submodules in `external/` (during initial development,
plain clones) and symlinks each project's Sphinx directory to
`source/software/<project>/`.  Nothing is copied into Git.

Symlinking, rather than copying, keeps the projects' existing relative
`{include}` and `literalinclude` paths working (`../../README.md`,
`../js320.json`), because the operating system resolves `..` from the real
location.  Copying would need path rewriting.

Sphinx resolves symlinks in `BuildEnvironment.relfn2path`, which breaks
relative Markdown links between pages of a mounted project.
`joulescope_docs.mount.patch_relfn2path` maps those paths back through the
mount.  `tests/test_mount.py` builds a fixture both with and without the
patch, so a Sphinx change that makes it unnecessary is noticed.

Each project is served under `/software/<project>/` with its pages at the
same relative paths as on Read the Docs, so old URLs map to new ones by
prefix.

A project can also lend single documents without becoming a site section.
Its `include_dir` (in `projects.toml`) is linked at `source/_include/<name>`,
which Sphinx does not build, and owned pages `{include}` files from it.  The
UI guide's Plugin Support chapter includes `pyjoulescope_ui/docs/plugin.md`
this way, so the plugin documentation stays next to the plugin code.

### C API documentation

Doxygen XML is generated from each project's own `doc/doxygen/Doxyfile.in`.
`joulescope_docs.doxygen` substitutes the four CMake variables instead of
running CMake, which would also build the C library.  Breathe renders it.

### Python API documentation

autodoc imports the documented packages.  CI builds them from the submodule
sources (`python -m joulescope_docs deps`), so the API pages match the
sources.  All build tooling clears `PYTHONPATH`, so a developer setting
cannot make autodoc document another checkout.

### MyST for owned content

The guides and datasheets are MyST Markdown.  The projects' existing
reStructuredText is unchanged.  Conventions: [authoring.md](authoring.md).

### Datasheets from YAML

Specification values live once, in `source/products/<model>/<model>_datasheet.yaml`
([datasheet_format.md](datasheet_format.md)).  The `datasheet` directive
(`source/_ext/datasheet.py`, the only custom Sphinx extension) renders the
tables in the user's guide, the datasheet page and the PDFs.  The YAML is
published unchanged at the same path under `/en/` and listed in `/llms.txt`
for tools and LLMs.  The JS220+ file inherits from the JS220 file.

### PDFs from the same sources

The Sphinx LaTeX builder produces one PDF per user's guide and per
datasheet (`latex_documents` in `conf.py`), with XeLaTeX for Unicode.  The
software projects' API references are not built as PDFs (decision D6).
PDF builds are reproducible: `SOURCE_DATE_EPOCH` defaults to the last
commit time.

### Versions

The current site always documents the latest sources.  Release archives are
standalone builds of one project tag, made with the same configuration in
"archive mode" and published under `/en/archive/<project>/<tag>/`.  Each is
built once and kept: on a push to `main`, CI's `archive` job builds and
uploads only the `archives.toml` entries missing from S3, and the site
deploy never touches `/archive/` except the version lists.
Each archive has its own search index, so searching an archive searches only
that version.  A per-project version switcher
(`/en/archive/<project>/versions.json`, generated from `archives.toml`) links
the current site, the archives, and Read the Docs, which remains the
reference for releases made before this site (decision D3).

### URL structure

URLs are permanent once published (rules in `CLAUDE.md`).  `urls.txt` lists
them and a test compares every build with it.  The structure, decided
2026-10-26 before the site was announced:

| URL | Content |
|---|---|
| `/` | Redirects (302) to `/en/` |
| `/en/`, `/en/introduction.html`, ... | Site-wide pages |
| `/en/getting_started/<page>.html` | Getting Started |
| `/en/theory/<topic>.html` | Theory pages common to all instruments |
| `/en/low_power/<page>.html` | Low-power design articles, from the EOC 2020 talk; added 2026-11-28 |
| `/en/newsletter/`, `/en/newsletter/<YYYY-MM-DD>.html` | Newsletter archive, one page per issue named by its send date; added 2026-12-02 |
| `/en/newsletter/<YYYY-MM-DD>.email.json` | The email body of an issue, for the system that sends it; added 2026-12-03 |
| `/en/newsletter/media/<name>` | Newsletter images, published unchanged for the emails; added 2026-12-03 |
| `/en/feed.xml` | The Atom feed of the newsletter issues and the articles; added 2026-12-29 |
| `/en/feed/media/<name>` | The images and downloads of the feed's articles; added 2026-12-29 |
| `/en/products/<model>/` | Product page |
| `/en/products/<model>/guide/<chapter>.html` | User's guide |
| `/en/products/<model>/datasheet.html` | Datasheet |
| `/en/products/<model>/<model>_datasheet.yaml` | Datasheet values |
| `/en/products/<model>/<model>_users_guide.pdf`, `<model>_datasheet.pdf` | PDFs |
| `/en/software/host_configuration/<os>.html` | Host computer configuration, added 2026-11-12 |
| `/en/software/<project>/<path>.html` | UI guide and project docs; `<path>` is the page's path in the project's own docs, so Read the Docs URLs map by prefix |
| `/en/software/pyjoulescope_examples/index.html` | The Python examples, by task; owned here, links the GitHub repository; added 2026-11-27 |
| `/en/products/<model>/llms-full.txt`, `/en/software/<project>/llms-full.txt` | Section bundles for agents, added 2026-11-27 |
| `/en/archive/<project>/<tag>/` | Release archives, never rebuilt |
| `/llms.txt`, `/llms-full.txt`, `/sitemap.xml`, `/robots.txt`, `/404.html` | Site-wide files |

* **Language prefix.**  Each language has its own tree, so translations can
  be added as `/zh/` and so on without moving anything.  The root redirect
  is a 302, not a 301, so browsers do not cache it and it can later choose
  a language.  The CloudFront Function redirects; `/index.html` also has a
  meta refresh for local previews.
* **One directory per product.**  Everything about a product lives under
  `/en/products/<model>/`, so new material, such as application notes, goes
  beside `guide/` without moving anything.
* Names are lowercase with underscores, matching the repository and package
  names.  Pages end in `.html` (the Sphinx default, as on Read the Docs),
  and directory URLs serve `index.html`.

### Newsletter archive

The newsletter issues are pages of this site, so they share its search,
analytics, Markdown copies and deploy, and joulescope.com gains nothing from
hosting them elsewhere.  They were moved here from the email service's
hosted copies on 2026-12-02; the plan is in the `erp` repository,
`doc/plans/newsletter.md`.  Issues are historical: they are in the search
index and in `llms.txt` like any page, and each states the date it was sent.
They are not part of any PDF.  Conventions:
[authoring.md](authoring.md), "Newsletter".

The December 2026 issue was published as `2026-12-17` and renamed to
`2026-12-18`, its send date, within the hour on 2026-12-17.  Nothing linked
to it and no email had gone out, so the old URLs were removed without
redirects.

One Markdown source gives both the web page and the email (added
2026-12-03).  The ERP sends each issue and owns the envelope: layout,
header, footer, unsubscribe link and tracking parameters.  It fetches the
body from this site.  `source/_ext/newsletter_email.py` writes
`/en/newsletter/<YYYY-MM-DD>.email.json` in the HTML build, from the
rendered page, as a JSON object with these keys, in this order:

| Key | Content |
|---|---|
| `id`, `date` | `YYYY-MM-DD`, the page name |
| `subject` | The `subject` front matter, else the page title |
| `preheader` | The `preheader` front matter, else the `description` after its first ": ", else empty |
| `url` | The absolute URL of the web page |
| `html` | The body as an HTML fragment, described below |
| `text` | The plain-text alternative, made from `html` |

* `html` has no title and no "Sent by email on" line, since the envelope has
  its own header.  Headings start at `h2`.  It has no classes, ids, scripts
  or heading anchors, and every link is absolute.  Code blocks are `<pre>`,
  and an admonition is a `<div>` with an inline border.
* Every image has `alt`, a `width` in pixels of at most 564 (the `:width:`
  of an `{image}` directive, else the smaller of 564 and the width of the
  file) and the inline style `max-width:100%;height:auto`.  An image that
  links somewhere stays linked.
* `text` separates blocks with blank lines, writes a link as `text (URL)`
  and an image as `[alt text]`.
* **Permanent image URLs.**  An email sits in an inbox for years, and
  `_images/` is not a permanent URL.  So the build also publishes every file
  of `source/newsletter/media/` unchanged at `/en/newsletter/media/<name>`,
  as the datasheet YAML is, and `html` uses those URLs.  The web pages keep
  using `_images/`.  `urls.txt` lists the media files and the JSON files.
* An image from anywhere else, or one without alt text, fails the build.
* The JSON files repeat the pages, so they are not in `sitemap.xml` or
  `llms.txt`.

### Feed

Decision of 2026-12-29: `/en/feed.xml` is an Atom feed for readers who
follow neither the newsletter emails nor the forum.  `source/_ext/feed.py`
writes it in the HTML build.

* **Entries** are the pages of the sections in `feed_sections` (`conf.py`):
  the newsletter issues, and the Theory and Low-power design articles, but
  not the section index pages.  The feed lists the 20 newest by published
  date; see "Page dates".  A new page in one of these sections is a new
  entry, with nothing else to do.
* **Each entry is the whole page**, so it reads in the feed reader.  It is
  converted as the newsletter emails are, by `newsletter_email.fragment`:
  no scripts, classes or style sheets, since readers strip them, and every
  link absolute.  The entry id is the page URL.
* **Permanent image URLs.**  A reader keeps an entry for years.  Newsletter
  entries use `/en/newsletter/media/`.  The build publishes the images of
  the articles at `/en/feed/media/<name>`, with the files they offer for
  download.  An equation is `<section>_<page>_eq<n>.svg`, numbered in page
  order, so an edited equation keeps its URL; adding one before others
  renumbers them, which old copies of the entry then show.  `urls.txt`
  lists these files.
* **Images have a white plate**, as an inline style.  The figures and
  equations are dark on transparent, and a reader with a dark theme applies
  none of the site's CSS.
* **Dates.**  `published` is the page's published date and orders the feed.
  `updated` is its updated date, except for a newsletter issue, where a
  later correction is not news.  Most readers do not show an entry again
  when only `updated` changes, so small fixes stay quiet.
* Every page names the feed with
  `<link rel="alternate" type="application/atom+xml">`.  The feed is not in
  `sitemap.xml` or `llms.txt`, because it repeats the pages.


### Equations

Decision of 2026-12-29: equations are SVG images built with the site, not
typeset in the browser.  The site used MathJax from a CDN until then, which
showed raw LaTeX to every reader without JavaScript or without access to
the CDN: text browsers, reader modes, saved pages, and the feed readers and
email clients that a feed of this site's articles must reach.

* `sphinx.ext.imgmath` runs `latex` and `dvisvgm` in the HTML build and
  writes `/en/_images/math/<hash>.svg`, with glyphs as paths.  The hash is
  of the LaTeX source, so an edited equation gets a new file.  Like the rest
  of `_images/`, these are not permanent URLs.
* The alt text of each image is its LaTeX source, for screen readers, text
  browsers and search engines.
* `source/_ext/equations.py` adds the `width` and `height` of each image, so
  the page does not move when it loads, and `_static/equations.css` inverts
  the images in the dark theme.
* Site search: Sphinx already indexes the LaTeX source of each equation,
  but it splits `t_{LIFE}` into `t_` and `LIFE`.  `equations.py` adds each
  subscripted symbol to the page's `<meta name="keywords">`, which the
  search index reads, as `t_LIFE` and `tLIFE`.  The browser's find-in-page
  cannot see inside an image, so the prose names every symbol.
* The Markdown pages keep the LaTeX source in `$$` blocks, and the PDFs
  typeset it directly.
* Archive builds use the same configuration, so an archived release with
  equations needs the same packages; CI's `archive` job installs them.


### Page dates

Decision of 2026-12-29: every page shows when it was published and last
updated, under the article.  The same dates are the `created` and
`last_updated` front matter of the Markdown copy, `<lastmod>` in
`sitemap.xml`, and the `article:published_time` and `article:modified_time`
meta tags.  `source/_ext/site_index.py`, `page_dates`, finds them:

* **Updated** is the newest commit of the page source and the files it
  includes, such as the datasheet YAML.  Autodoc pages count only their
  `.rst`, so a page of a mounted project also names the documented package
  and version.
* **Published** is the `created` front matter of the page, else the name of
  a page named by its date (a newsletter issue), else the first commit of
  the page source.  Renames are followed.  The mounted projects have their
  own history, so their pages need no front matter.
* The user's guides were converted from Word on 2026-10-25, so the first
  commit of their pages is not when they were written.  Each converted page
  has `created` from the guide's change log: the date of the revision that
  added the chapter when the change log names it, else of the guide's first
  revision.  A guide page also shows the guide and its revision, which the
  change log explains.
* A commit that only reformats pages, such as the one that added `created`,
  must not make every page look updated.  List its hash in
  `.git-blame-ignore-revs`; `page_dates` skips those commits, and so does
  `git blame` on GitHub.
* A newsletter issue shows no dates under the article: it states when it
  was sent, and later corrections are not news.


### Indexes for agents

`source/_ext/site_index.py` publishes, for search engines and LLM agents:

* `<page>.md` next to every `<page>.html`: the rendered page as Markdown
  (`sphinx-markdown-builder`), with includes and datasheet tables expanded
  and every link absolute.  Each HTML page names it with
  `<link rel="alternate" type="text/markdown">`.
* `/llms.txt` ([llmstxt.org](https://llmstxt.org)), described below.
* `/llms-full.txt`: every Markdown page in one file, in reading order.
* `/en/products/<model>/llms-full.txt` and `/en/software/<project>/llms-full.txt`:
  the same for one product or software section (added 2026-11-27).
* `<meta name="description">` on every HTML page.
* `/sitemap.xml`, with the `<lastmod>` of each page, and `/robots.txt`.

The raw MyST sources (`_sources/`) are not published: they contain
unexpanded includes and directives that agents cannot follow.

Decisions of 2026-11-27, from a review of how well LLM agents can use the
site:

* **Front matter on every Markdown page.**  An agent often fetches one page
  without the site around it, and a page titled "Fuse" or "Specifications"
  exists for several instruments.  Each `<page>.md`, and each page in the
  `llms-full.txt` files, starts with YAML front matter: `title`,
  `description`, `breadcrumb` (the toctree ancestors), `document` (the guide
  and its revision, from the guide's `index.md` front matter), `product` and
  `product_status` (from `products/<model>/index.md`), `software` (the
  documented package and version, for mounted projects), `url` (the HTML
  page), and `created` and `last_updated` (see "Page dates").  Values are
  JSON strings, which are valid YAML.
* **One description per page, from one source.**  The description is the
  `description` front matter of an owned page, else an entry in
  `site_index_descriptions` in `conf.py` for a mounted project page, else
  the first sentences of the page's introduction, else the names of the API
  objects it documents.  The same text is used in the front matter, in
  `llms.txt` and in the HTML meta description.
* **llms.txt follows llmstxt.org.**  The H1 and blockquote summary are
  followed by notes without headings: the recommended Python package
  (`pyjoulescope_driver`, see `software/index.md`), how the site is laid
  out, and the bundles.  Then H2 sections that are lists of
  `[title](url): description`: Start here (`site_index_start` in
  `conf.py`), Bundles with approximate token counts, Datasheets (YAML), the
  table of contents with one section per top-level section, Where to buy, and
  Optional (PDFs and release archives, which repeat other content).
  Every page stays listed, as `tests/test_site.py` checks.
* **Bundles per section, not a smaller llms-full.txt.**  `/llms-full.txt` is
  about 290k tokens, more than most agents can read at once.  llmstxt.org
  defines only `/llms.txt`; `llms-full.txt` is a convention without a
  standard for splitting.  Agents find files by following links from
  `/llms.txt`, so each product and software project gets its own
  `llms-full.txt`, linked from the Bundles section with its size.
  `/llms-full.txt` keeps every page, so its meaning does not change.
* **Authoring noise is removed from the Markdown.**  HTML comments (SPDX
  headers, include-fragment notes, the Sphinx quickstart comment) and
  download and CI badges carry nothing for a reader and are removed from
  the Markdown pages, except inside code blocks.  The HTML pages are
  unchanged.  The `<a id>` anchors stay, since links target them.
* **Text files are served as UTF-8.**  The deploy job sets
  `text/plain; charset=utf-8` on `.txt` files, as it does for `.md` and
  `.yaml`, so ±, µ and Ω survive in `llms.txt`.
* **|version| in mounted projects** is the project's package version
  (`_source_read` in `conf.py`), because the site has no single version.

### Navigation

The PyData theme is used with one override.  The header bar links the four
top-level sections.  The left sidebar shows the whole site tree from the root
on every page (`source/_templates/sidebar-nav-full.html`,
`html_sidebars` in `conf.py`).  PyData's own sidebar starts below the current
top-level section, which leaves the home page and single-page sections such
as the Introduction without a sidebar.  sphinx-book-theme was considered: it
has the same full-tree sidebar but pins an older PyData release and drops the
header section links.

### Hosting

Static files in a private S3 bucket behind CloudFront with Origin Access
Control, like download.joulescope.com.  A CloudFront Function
(`infra/cloudfront-index.js`) serves `index.html` for directory URLs.  There
are no servers, external search services, or hosting subscriptions.
Deployment is a manual GitHub Actions workflow that needs a reviewer's
approval: [deploy.md](deploy.md).

### Analytics

Every HTML page loads [Fathom](https://usefathom.com) (`html_js_files` in
`conf.py`), which counts page views without cookies, so the site needs no
consent banner.  Added 2026-11-07.  It does not count the PDFs, the
Markdown copies, `llms.txt` or `llms-full.txt`, or visitors who block the
script.  Archived releases built before that date have no tracking, because
archives are never rebuilt.
