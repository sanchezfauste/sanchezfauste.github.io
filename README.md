<p align="center">
  <img src="site/favicon.svg" alt="" width="96" height="96">
</p>

<h1 align="center">sanchezfauste.com</h1>

<p align="center"><strong>The page that presents the projects of Marc Sánchez Fauste.</strong></p>

<p align="center">
  <a href="https://github.com/sanchezfauste/sanchezfauste.github.io/actions/workflows/pages.yml"><img alt="Website" src="https://github.com/sanchezfauste/sanchezfauste.github.io/actions/workflows/pages.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="Licence: GPL-3.0-or-later" src="https://img.shields.io/badge/licence-GPL--3.0--or--later-blue.svg"></a>
</p>

<p align="center">
  <a href="https://sanchezfauste.com/"><strong>Website</strong></a>
</p>

One static page in eleven languages, with no dependencies, no trackers and
nothing loaded from other sites. Each application has its own website on the
same domain, made in its own repository: this page links them and shows their
icon and their picture from there, so they are always the current ones.

> The translations are made with AI and may contain errors. Corrections are
> welcome as issues or pull requests.

## Contents

[Develop](#develop) · [Add a project](#add-a-project) · [How it is published](#how-it-is-published) · [Working with AI agents](#working-with-ai-agents) · [The Fauste family](#the-fauste-family) · [Licence](#licence)

## Develop

It needs Python 3.11 or later, and Node.js for one of the tests.

```sh
scripts/build.py target/site                    # the site, in a new or empty folder
scripts/build.py --live                         # whether every address that it links answers
python3 -m unittest discover -s scripts/tests   # tests
node --test 'scripts/tests/*.test.js'           # tests of the choice of language
git config core.hooksPath .githooks             # checks the subject of the commits
```

| Path | Content |
|---|---|
| `site/index.html` | The template of the page |
| `site/locales` | Its texts: `en.toml` is the source, the others are translations with the same keys |
| `site/style.css` | The look, with the colours of the websites of the applications |
| `site/site-language.js`, `site/landing-language.js` | The language of the visitor |
| `scripts/build.py` | Makes the site and checks its texts |

Seen from a local folder, the pictures of the applications are missing: they are
on the domain.

## Add a project

An application with a website of its own is a line in `PROJECTS`, in
`scripts/build.py`, and a text in every file of `site/locales`. Its website must
have `favicon.svg`, `images/main-screen.png` and `guide/`. Any other project is
an entry in `site/index.html`.

## How it is published

A push to `master` publishes it with GitHub Actions (`pages.yml`). Every week
`links.yml` looks at the addresses that it links.

The custom domain is in *Settings*, *Pages* of this repository. The websites of
the other repositories are under it, so changing it there moves them all.

## Working with AI agents

[`CLAUDE.md`](CLAUDE.md) is the guide for agents. [`AGENTS.md`](AGENTS.md) points
other agents to it.

## The Fauste family

- [**Fauste Player**](https://github.com/sanchezfauste/fauste-player): radio playout for the desktop.
- [**Fauste Keys**](https://github.com/sanchezfauste/fauste-keys): an arranger keyboard for the desktop.
- [**Fauste Live**](https://github.com/sanchezfauste/fauste-live): sound cues for theatre, dance and events (no release yet).
- [**Fauste Audio Inspector**](https://github.com/sanchezfauste/fauste-audio-inspector): what an audio file really holds, explained (no release yet).
- [**Fauste Core**](https://github.com/sanchezfauste/fauste-core): the audio libraries they share.

## Licence

`GPL-3.0-or-later`: see [LICENSE](LICENSE). Copyright (C) 2026 Marc Sánchez Fauste.
