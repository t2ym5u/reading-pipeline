# Roadmap

Open work, most urgent first. Remove an item once it is shipped; its lasting rules go to
`AGENTS.md` or `docs/dev/PITFALLS.md`.

## Now

- **Try Koofr end to end** (needs the user: Koofr credentials, the Kobo). Create the
  `KOOFR_USER` and `KOOFR_APP_PASSWORD` secrets, save an article, check the Actions run, the file in
  `Articles/` and its opening in KOReader over WebDAV. Shipped in `75d9dc5`, never run for real.
- **Check the Freedium mirror** for Medium links (`fetch.py`): whether trafilatura extracts title and
  body from `freedium-mirror.cfd`, and what happens when the mirror moves or disappears.

## Next

- **Article URLs and titles are public in the Actions logs.** `fetch.py` prints them, and the logs of
  a public repo are readable by anyone, while `README.md` says URLs are not exposed. Either stop
  printing them (and mask them with `::add-mask::`) or correct the README.
- **`SETUP.md` is out of date** outside the Koofr section: the iOS and Android shortcuts still post to
  `/issues` instead of `/dispatches`, the token section asks for the Issues permission, and the
  KOReader catalog URL is `catalog.xml` instead of `catalog.xml.enc`.
- **Normalise EPUBs dropped on Koofr** (Calibre). A scheduled workflow fetches the files from a
  Koofr inbox folder over WebDAV, renames them `Author - Title.epub` (`ebook-meta`), applies a light
  `ebook-polish`, moves them to the library folder. Calibre is a new dependency (about one to two
  minutes per run): agree on it first. Could also polish the pandoc output of articles.

## Later

- **Automated tests**: `fetch.py` helpers (`readable_filename`, `add_to_library`, `set_output`) and
  the destination parsing in `article.yml`, run in a CI check. Tests were written once in a scratch
  directory on 2026-11-26 and not kept.
- **Plaintext EPUBs in the git history** (from before the key was set and from the former upload
  form). Removing them means rewriting history and force-pushing: the user's call only.
