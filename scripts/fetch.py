#!/usr/bin/env python3
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from urllib.parse import urlparse
import trafilatura


def medium_to_freedium(url):
    parsed = urlparse(url)
    if parsed.netloc == "medium.com" or parsed.netloc.endswith(".medium.com"):
        return f"https://freedium-mirror.cfd/{url}"
    return url


def fetch_article(url):
    fetch_url = medium_to_freedium(url)
    if fetch_url != url:
        print(f"Medium detected, using Freedium: {fetch_url}")
    raw = trafilatura.fetch_url(fetch_url)
    if not raw:
        sys.exit(f"Cannot fetch: {fetch_url}")

    meta = trafilatura.extract_metadata(raw)
    title = meta.title if (meta and meta.title) else urlparse(url).netloc

    content_html = trafilatura.extract(
        raw, output_format="html", include_images=False, no_fallback=False
    )
    if not content_html:
        sys.exit("Cannot extract article content")

    return title, content_html


def make_epub(title, content_html, url, output_path):
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="utf-8"><title>{title}</title></head>
<body>
<h1>{title}</h1>
<p><small>Source : <a href="{url}">{url}</a></small></p>
{content_html}
</body>
</html>"""

    with tempfile.NamedTemporaryFile(
        suffix=".html", mode="w", encoding="utf-8", delete=False
    ) as f:
        f.write(html)
        tmp = f.name

    try:
        subprocess.run(
            ["pandoc", tmp, "-o", output_path, "--metadata", f"title={title}"],
            check=True,
        )
    finally:
        os.unlink(tmp)


def readable_filename(title, url, max_len=120):
    """`Titre - site.epub`, safe on Koofr, KOReader and every usual filesystem."""
    site = urlparse(url).netloc.lower().removeprefix("www.")
    # Characters forbidden on Windows/FAT (Kobo storage) plus control chars.
    clean = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", title)
    clean = re.sub(r"\s+", " ", clean).strip(" .")
    stem = f"{clean} - {site}" if clean and clean != site else site
    if len(stem) > max_len:
        stem = stem[:max_len].rstrip(" .-")
    return f"{stem}.epub"


def add_to_library(epub_path, title, url, date, library):
    """Copy the EPUB into the published library under a UUID, and index it."""
    os.makedirs(library, exist_ok=True)
    filename = f"{uuid.uuid4()}.epub"
    shutil.copyfile(epub_path, os.path.join(library, filename))
    # Tabs or newlines in the title would break the TSV row.
    safe_title = re.sub(r"\s+", " ", title).strip()
    with open(os.path.join(library, "index.tsv"), "a", encoding="utf-8") as f:
        f.write(f"{filename}\t{safe_title}\t{url}\t{date.isoformat()}\n")
    return filename


def set_output(name, value):
    github_output = os.environ.get("GITHUB_OUTPUT", "")
    if github_output:
        # A newline in the value (a multi-line title) would start a bogus
        # output line, or let the page define outputs of its own.
        value = re.sub(r"[\r\n]+", " ", str(value))
        with open(github_output, "a") as f:
            f.write(f"{name}={value}\n")


def main():
    parser = argparse.ArgumentParser(description="Turn an article URL into an EPUB.")
    parser.add_argument("url")
    parser.add_argument("--out", default="out",
                        help="working directory for the readable EPUB (not committed)")
    parser.add_argument("--library",
                        help="also add the EPUB to this published library directory")
    args = parser.parse_args()

    url = args.url.strip()
    os.makedirs(args.out, exist_ok=True)

    print(f"Fetching: {url}")
    title, content_html = fetch_article(url)

    date = datetime.now(timezone.utc)
    epub_name = readable_filename(title, url)
    path = os.path.join(args.out, epub_name)

    print(f"Converting to EPUB: {title}")
    make_epub(title, content_html, url, path)
    print(f"Saved: {path}")
    set_output("epub_path", path)
    set_output("epub_name", epub_name)
    set_output("epub_title", title)

    if args.library:
        filename = add_to_library(path, title, url, date, args.library)
        print(f"Added to library: {filename}")
        set_output("epub_filename", filename)


if __name__ == "__main__":
    main()
