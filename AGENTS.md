# AGENTS.md — reading-pipeline

A personal reading pipeline: an article URL sent from a phone or a browser becomes an EPUB on
GitHub Actions, then lands on Koofr (plain, over WebDAV) and/or an encrypted OPDS library served
by GitHub Pages and read on a Kobo through KOReader. Single user, public repository, no server.

## Non-negotiable

- **Nothing readable reaches the repository.** It is public, and GitHub Pages serves it: an EPUB,
  `library/index.tsv` or `catalog.xml` committed in the clear stays readable in the history even
  once encrypted. Only `Salted__`-prefixed EPUBs, `index.tsv.enc` and `catalog.xml.enc` are
  committed. The workflows fail rather than commit plaintext; keep that guard step in front of
  every `git add -A`.
- **Readable EPUBs are built outside the checkout** (`$RUNNER_TEMP`), because the workflows stage
  with `git add -A`. Never write a working file inside the repo tree in CI.
- **A push to `main` is a release**: Pages republishes the site within a minute, and installed
  PWAs pick up the new pages. It needs the user's GO like any publication.
- **Secrets stay in GitHub Secrets** (`EPUB_ENCRYPT_KEY`, `KOOFR_USER`, `KOOFR_APP_PASSWORD`). Pass
  them to tools through files or env, never on a command line (`curl -u`, `openssl -k` in new
  code), and never echo them.

## 1. Organisation

| Path | Role |
| --- | --- |
| `index.html`, `save.html`, `manage.html` | PWA served by Pages: home, save an article (choose destinations), list/delete the encrypted library |
| `sw.js`, `manifest.json`, `icons/` | PWA shell; `sw.js` serves cached pages first |
| `scripts/fetch.py` | URL → EPUB (trafilatura + pandoc), readable name; `--library` adds a UUID copy to `library/` |
| `scripts/update_catalog.py` | Rebuilds the OPDS catalog and index, encrypting both when a key is set |
| `.github/workflows/article.yml` | `repository_dispatch` `fetch-article`: build, send to `koofr` and/or `github-pages` |
| `.github/workflows/catalog.yml` | On a push touching `library/*.epub` (e.g. a deletion from `manage.html`): rename, encrypt, rebuild catalog |
| `library/`, `catalog.xml.enc` | Published, encrypted content. Written by CI only |

Single branch, `main`. No build step, no package manager: the workflows install `trafilatura` and
`pandoc` themselves.

## 2. Workflow

- **Start**: read `ROADMAP.md` for what is open, and `docs/dev/PITFALLS.md` before touching a
  workflow, the encryption or `sw.js`.
- **During**: changing a page cached by `sw.js` (`ASSETS`) → bump `CACHE` in the same change.
  Changing the `repository_dispatch` payload → update `save.html`, `README.md` (curl and
  destinations) and `SETUP.md` together.
- **Before "done"**, in order:
  ```bash
  actionlint                          # both workflows; silent when clean
  python3 -m py_compile scripts/*.py  # no automated tests yet (see ROADMAP)
  node --check sw.js
  ```
  A visible change: open the page in a browser, narrow (~400 px) and wide, light and dark. Headless
  Chrome screenshots crop the right edge at narrow widths: not a layout bug.
- **What cannot be checked locally**: Koofr uploads, the Pages deployment and KOReader. Say so,
  and tell the user what to run (a dispatch, then the Actions tab).
- **End**: move finished items out of `ROADMAP.md`; add a pitfall when a bug could come back.

## 3. Commands

```bash
# Generate an EPUB locally (needs pandoc and trafilatura, e.g. in a throwaway venv)
python scripts/fetch.py "<url>" --out /tmp/out [--library /tmp/library]

# Trigger the pipeline (needs a fine-grained token; publishes, so only with a GO)
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"event_type":"fetch-article","client_payload":{"url":"<url>","destinations":["koofr"]}}' \
  https://api.github.com/repos/t2ym5u/reading-pipeline/dispatches
```

## 4. Project rules

- **Language**: code, comments and agent docs in English; `SETUP.md` and the web pages' UI in
  French.
- **Destinations**: `client_payload.destinations` is `koofr`, `github-pages` or both; absent means
  `koofr` only. An unknown or empty list fails the run instead of guessing.
- **Encryption format** is `openssl enc -aes-256-cbc -pbkdf2` (the `Salted__` header). The opdsdir
  KOReader plugin and `manage.html` (WebCrypto) both decrypt it: changing it breaks the reader.
- **Detect encryption by the 8-byte `Salted__` header**, never with `file(1)` (see PITFALLS).
- **Comments explain why**: the workflows carry the reason for each guard; keep it when editing.

## 5. Documentation map

| File | When to read it |
| --- | --- |
| `README.md` | Architecture, payload format, encryption model |
| `SETUP.md` | Installing a new instance: Pages, token, secrets, Koofr, KOReader |
| `ROADMAP.md` | Start of a session: what is open and in which order |
| `docs/dev/PITFALLS.md` | Before touching a workflow, the encryption or `sw.js` |
