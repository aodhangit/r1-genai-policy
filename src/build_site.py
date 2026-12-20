"""Build docs/index.html from src/site_template.html + docs/data.json (self-contained page).

Run from the repo root after build_site_data.py:  python src/build_site.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
html = (ROOT / "src" / "site_template.html").read_text(encoding="utf-8")
data = (ROOT / "docs" / "data.json").read_text(encoding="utf-8")
(ROOT / "docs" / "index.html").write_text(html.replace("/*DATA*/null", data), encoding="utf-8")
print(f"docs/index.html written ({len(html) / 1024 + len(data) / 1024:.0f} KB)")
