#!/usr/bin/env python3
"""Check that the CSV and judge indexes reference the archived C++ files."""

from collections import Counter
import csv
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("atcoder", "codeforces", "jungol", "timus", "uva")
MARKDOWN_SOURCE = re.compile(r"\]\(\.\./([^\s)]+\.cpp)\)")


def main():
    archived = {
        path.relative_to(ROOT).as_posix()
        for platform in PLATFORMS
        for path in (ROOT / platform).rglob("*.cpp")
    }
    catalog = Counter()
    errors = []
    with (ROOT / "index" / "problems.csv").open(encoding="utf-8", newline="") as file:
        for line, row in enumerate(csv.DictReader(file), start=2):
            path = row["path"]
            catalog[path] += 1
            if row["platform"] != path.split("/", 1)[0] or row["archive_id"] != Path(path).stem:
                errors.append(f"CSV row {line} disagrees with its source path: {path}")
            if row["problem_url"]:
                url = urlsplit(row["problem_url"])
                if url.scheme != "https" or not url.netloc:
                    errors.append(f"CSV row {line} has an invalid HTTPS problem URL: {path}")

    errors.extend(f"Missing from catalog: {path}" for path in sorted(archived - catalog.keys()))
    errors.extend(f"Missing from archive: {path}" for path in sorted(catalog.keys() - archived))
    errors.extend(f"Duplicate CSV rows: {path}" for path, count in sorted(catalog.items()) if count > 1)

    for platform in PLATFORMS:
        markdown = (ROOT / "index" / f"{platform}.md").read_text(encoding="utf-8")
        listed = Counter(unquote(path) for path in MARKDOWN_SOURCE.findall(markdown))
        expected = Counter(path for path in archived if path.startswith(f"{platform}/"))
        errors.extend(f"{platform} index missing {path}" for path in sorted(expected - listed))
        errors.extend(f"{platform} index has an extra entry for {path}" for path in sorted(listed - expected))

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Verified {len(archived):,} archive entries in the CSV and judge indexes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
