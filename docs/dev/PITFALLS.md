# Pitfalls (each one broke for real)

## Encryption

- **Detect an encrypted EPUB by its `Salted__` header, never with `file(1)`.** Every manually
  uploaded book was committed and published in the clear (fixed 2026-10-02, `3a4d749`): the check
  asked `file(1)` for "Zip archive", and newer versions answer "EPUB document", so the encrypt
  branch never ran. Guard: `head -c 8 "$epub"` = `Salted__`. Detected by: the "Verify nothing
  plaintext" step now in both workflows.
- **Read an EPUB's title before encrypting it.** Uploaded books appeared in the catalog under their
  UUID (fixed 2026-10-02, `9a114ad`): `update_catalog.py` reads the title from the zip, which is
  gone once encrypted. Guard: `catalog.yml` writes the index entry (title and date) first. The date
  is pinned there too, otherwise the CI checkout mtime reshuffles the catalog on every run.
- **An EPUB uploaded through the Contents API is public before it is encrypted.** The former
  `save.html` upload committed the readable file; `catalog.yml` only encrypted it in a later commit,
  so the plaintext stays in the history (found 2026-11-26, upload removed in `75d9dc5`). Guard:
  never commit a readable file and fix it afterwards; encrypt before anything reaches the repo.

## GitHub Actions

- **Declare an env var at job level when a step's `if:` tests it.** A step's own `env:` is applied
  after its `if:` is evaluated, so `if: env.EPUB_ENCRYPT_KEY != ''` on a step defining it was a coin
  toss. Guard: `EPUB_ENCRYPT_KEY` sits in the job's `env:`.
- **Stage with `git add -A`, not named paths, and verify first.** Naming `catalog.xml` made runs die
  with "pathspec did not match any files" once `update_catalog.py` had deleted it (fixed 2026-10-02,
  `a1e418d`). `-A` also stages anything else in the tree, which is why the plaintext check runs
  right before it and why working files are built in `$RUNNER_TEMP`.
- **Strip newlines from values written to `$GITHUB_OUTPUT`.** A multi-line article title would start
  a bogus output line, and the page would then control the step outputs. Guard: `set_output()` in
  `fetch.py` (2026-11-26).

## PWA

- **Bump `CACHE` in `sw.js` whenever a cached page changes.** `sw.js` answers from cache first and
  only refetches when the worker itself changes, so installed apps kept the old `save.html`
  (2026-11-26, `rp-v1` → `rp-v2`).
