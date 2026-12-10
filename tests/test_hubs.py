import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))

import hubs  # noqa: E402
from app import CACHED_POSTS, app  # noqa: E402


def test_most_prefixes_resolve():
    prefixes = list(hubs.all_prefixes())
    missing = [p for p in prefixes if not hubs.resolve([p], CACHED_POSTS)]
    assert len(missing) <= 6, missing


def test_hub_pages_render_with_working_links():
    client = app.test_client()
    for path in ("/cloud-map", "/python-libraries"):
        res = client.get(path)
        assert res.status_code == 200
        html = res.get_data(as_text=True)
        assert f'rel="canonical" href="https://okpy.net{path}"' in html or "canonical" in html
        links = set(re.findall(r'href="(/blog/[^"]+)"', html))
        assert len(links) > 40
        for link in list(links)[:20]:
            assert client.get(link).status_code == 200, link


def test_sitemap_lists_hubs():
    xml = app.test_client().get("/sitemap.xml").get_data(as_text=True)
    assert "/cloud-map</loc>" in xml and "/python-libraries</loc>" in xml
