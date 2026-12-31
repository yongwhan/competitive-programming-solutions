#!/usr/bin/env python3
"""Check that sources and problem metadata agree across the archive indexes."""

from collections import Counter
import csv
from html import unescape
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("atcoder", "codeforces", "jungol", "timus", "uva")
MARKDOWN_SOURCE = re.compile(r"\]\(\.\./([^\s)]+\.cpp)\)")
MARKDOWN_LINK = re.compile(r"\[(.*?)\]\((https://[^\s)]+)\)")


def main():
    archived = {
        path.relative_to(ROOT).as_posix()
        for platform in PLATFORMS
        for path in (ROOT / platform).rglob("*.cpp")
    }
    catalog = Counter()
    metadata = {}
    errors = []
    with (ROOT / "index" / "problems.csv").open(encoding="utf-8", newline="") as file:
        for line, row in enumerate(csv.DictReader(file), start=2):
            path = row["path"]
            catalog[path] += 1
            metadata[path] = row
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
        for line in markdown.splitlines():
            source = MARKDOWN_SOURCE.search(line)
            if source is None:
                continue
            path = unquote(source[1])
            row = metadata.get(path)
            if row is None:
                continue
            fields = [field.strip() for field in line.strip().strip("|").split("|")]
            expected_columns = {"jungol": 2, "codeforces": 5}.get(platform, 3)
            if len(fields) != expected_columns:
                errors.append(f"{platform} index has an invalid row for {path}")
                continue
            if fields[0] != row["archive_id"]:
                errors.append(f"{platform} index has an incorrect archive ID for {path}")
            if platform == "jungol":
                continue
            problem = MARKDOWN_LINK.fullmatch(fields[2])
            displayed_url = problem[2] if problem else ""
            if displayed_url != row["problem_url"] or (problem is None and fields[2]):
                errors.append(f"{platform} index problem URL differs from CSV for {path}")
            if problem:
                title = unescape(re.sub(r"\\([*\\])", r"\1", problem[1]))
                expected_title = row["problem_title"]
                if platform == "codeforces":
                    if expected_title:
                        expected_title = f"{expected_title} ({row['archive_id']})"
                    else:
                        expected_title = f"Codeforces {row['archive_id']}"
                elif platform == "uva" and not expected_title:
                    expected_title = f"UVa {row['archive_id']}"
                if title != expected_title:
                    errors.append(f"{platform} index problem title differs from CSV for {path}")
            if platform == "codeforces":
                if fields[3] != row["judge_rating"] or fields[4] != row["judge_tags"]:
                    errors.append(f"{platform} index rating or tags differ from CSV for {path}")
        errors.extend(f"{platform} index missing {path}" for path in sorted(expected - listed))
        errors.extend(f"{platform} index has an extra entry for {path}" for path in sorted(listed - expected))

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Verified {len(archived):,} archive entries in the CSV and judge indexes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
