# CLAUDE.md

The guide for AI agents and people working on sanchezfauste.com, the page that
presents the projects of Marc Sánchez Fauste. The [README](README.md) says how it
is made, how to add a project and how it is published.

## Rules

1. **Language.** Code, comments, docs and commits are in **English**. Answer the
   maintainer in the language they write in (usually Spanish).
2. **Product names.** Never name a third-party product, in any file, commit or
   pull request. Describe it in its own terms. Dependencies, standards, operating
   systems, development tools and legal notices are the exceptions.
3. **Every text in every language**, in the same pull request. `en.toml` is the
   source.
4. **Only what is true today.** What an application does and whether it can be
   downloaded is said on its own website. This page does not repeat what changes.
5. **Nothing from other sites:** no trackers, fonts, scripts or pictures. No
   dependencies.
6. **No private data.** The email address of the maintainer is not published.
7. **The look is that of the Fauste websites:** the colours and the header of
   `site/style.css` are those of Fauste Player.
8. **The custom domain is not touched.** The websites of all the projects are
   under it.

## Commands

```sh
scripts/build.py target/site
scripts/build.py --live
python3 -m unittest discover -s scripts/tests
node --test 'scripts/tests/*.test.js'
scripts/check-commits.sh origin/master
```

## Pull requests

Every change reaches `master` through a pull request with a Conventional Commit
title, and merging it publishes the page. Look at it on a wide and a narrow screen
first. A red check is fixed on the branch, never bypassed.
