#!/usr/bin/env python3
"""Place one day's Morning Brief pages into this GitHub Pages site.

Usage:
  python3 scripts/publish.py YYYY-MM-DD SUMMARY.html FULL.html

Writes:
  index.html                       latest one-page summary
  full/index.html                  latest full report
  archive/YYYY-MM-DD/index.html    that day's summary
  archive/YYYY-MM-DD/full/index.html that day's full report
  archive/index.html               list of all archived days (newest first)

Links inside the pages must be relative to the site:
  summary -> full report:  href="full/"
  full report -> summary:  href="../"
  either -> archive list:  href="{{ARCHIVE}}"  (this script fills in the right path)
"""
import datetime
import html
import pathlib
import re
import sys

MONTHS = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.",
          "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
DAYS = ["จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส.", "อา."]


def thai_date(d: datetime.date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def set_title(page: str, title: str) -> str:
    return re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", page, count=1, flags=re.S)


def write(path: pathlib.Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    day = datetime.date.fromisoformat(sys.argv[1])
    summary = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")
    full = pathlib.Path(sys.argv[3]).read_text(encoding="utf-8")
    root = pathlib.Path(__file__).resolve().parent.parent
    iso = day.isoformat()

    # Latest pages
    write(root / "index.html", set_title(summary.replace("{{ARCHIVE}}", "archive/"), "ตลาดวันนี้ ล่าสุด"))
    write(root / "full" / "index.html", set_title(full.replace("{{ARCHIVE}}", "../archive/"), "รายงานตลาดฉบับเต็ม ล่าสุด"))

    # Dated archive copies (same relative links work one level down)
    arch = root / "archive" / iso
    write(arch / "index.html", set_title(summary.replace("{{ARCHIVE}}", "../"), f"ตลาดวันนี้ {thai_date(day)}"))
    write(arch / "full" / "index.html", set_title(full.replace("{{ARCHIVE}}", "../../"), f"รายงานฉบับเต็ม {thai_date(day)}"))

    # Archive list
    days = sorted((p.name for p in (root / "archive").iterdir()
                   if p.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.name)), reverse=True)
    rows = []
    for name in days:
        d = datetime.date.fromisoformat(name)
        rows.append(f'<li><span class="d">{DAYS[d.weekday()]} {thai_date(d)}</span>'
                    f'<a href="{name}/">สรุป 1 หน้า</a><a href="{name}/full/">ฉบับเต็ม</a></li>')
    write(root / "archive" / "index.html", ARCHIVE_PAGE.replace("{{ROWS}}", "\n".join(rows)))
    (root / ".nojekyll").touch()
    print(f"published {iso}: {len(days)} day(s) in archive")


ARCHIVE_PAGE = """<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ตลาดวันนี้ ฉบับย้อนหลัง</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anuphan:wght@600;700&family=IBM+Plex+Sans+Thai:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0d1416);--ink:light-dark(#14161a,#e6ecec);--mute:light-dark(#5a6168,#9aa7aa);--rule:light-dark(#dfe3e6,#24343a);--teal:light-dark(#0b5d63,#4fb7bd);--soft:light-dark(#eef5f5,#13232a)}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:17px/1.8 "IBM Plex Sans Thai",system-ui,sans-serif;margin:0}
.wrap{max-width:760px;margin:0 auto;padding:clamp(28px,5vw,56px) max(5vw,16px)}
h1{font-family:Anuphan,system-ui,sans-serif;font-size:clamp(28px,4vw,40px);line-height:1.3;margin:0 0 6px}
p{color:var(--mute);margin:0 0 24px}
a{color:var(--teal)}
ul{list-style:none;padding:0;margin:0;border-top:2px solid var(--ink)}
li{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:baseline;padding:12px 0;border-bottom:1px solid var(--rule)}
li .d{font-weight:600;min-width:11em}
</style>
</head>
<body>
<div class="wrap">
<h1>ตลาดวันนี้ ฉบับย้อนหลัง</h1>
<p><a href="../">← ฉบับล่าสุด</a></p>
<ul>
{{ROWS}}
</ul>
</div>
</body>
</html>
"""

if __name__ == "__main__":
    main()
