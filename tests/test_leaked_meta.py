import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import _strip_leaked_meta_block, app  # noqa: E402


def test_strips_json_meta_block():
    body = '---json\n{\n "title": "x",\n "slug": "y"\n}\n---\n# Heading\n\nText'
    assert _strip_leaked_meta_block(body).startswith("# Heading")


def test_keeps_normal_body():
    body = "## Heading\n\n```json\n{\"a\": 1}\n```"
    assert _strip_leaked_meta_block(body) == body


def test_career_page_has_no_raw_json():
    client = app.test_client()
    html = client.get("/blog/agile_coach").get_data(as_text=True)
    assert "---json" not in html
