import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import _clean_title  # noqa: E402


def test_brand_suffix_removed():
    assert _clean_title("RDS徹底比較 — OKPy") == "RDS徹底比較"
    assert _clean_title("比較 | OKPy") == "比較"
    assert _clean_title("ロードマップ｜OKPy") == "ロードマップ"
    assert _clean_title("'完全ガイド｜OKPy'") == "完全ガイド"


def test_other_titles_untouched():
    assert _clean_title("Python 3 - Overview") == "Python 3 - Overview"
    assert _clean_title("OKPy の使い方") == "OKPy の使い方"


def test_removed_posts_return_410():
    from app import app

    client = app.test_client()
    res = client.get("/blog/resting-pancake-batter")
    assert res.status_code == 410
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "resting-pancake-batter" not in xml
