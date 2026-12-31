---
category: python
cover: /static/images/covers/streamlit-app.png
date: 2025-12-12
hatena_path: /entry/2025/12/12/Python%E3%81%A7%E4%BD%9C%E3%81%A3%E3%81%9F%E5%88%86%E6%9E%90%E7%B5%90%E6%9E%9C%E3%80%81%E3%81%BE%E3%81%95%E3%81%8BJupyter_Notebook%E3%81%AE%E3%82%B9%E3%82%AF%E3%82%B7%E3%83%A7%E3%81%A7%E5%85%B1%E6%9C%89%E3%81%97
slug: pythonで作った分析結果-まさかjupyter-notebookのスクショで共有してませんか
summary: Streamlitで、CSVを選び、店でしぼり込み、グラフを見るWebアプリを作ります。テスト、公開、パスワードの注意も説明します。
title: Streamlitの使い方｜Pythonの分析結果をWebアプリにして共有
seo_title: Streamlitの使い方｜Pythonの分析結果をWebアプリにして共有
description: Streamlitの使い方を、動かしたコードで説明します。CSVのアップロード、しぼり込み、グラフ、ダウンロードができる売上アプリを作り、キャッシュ、自動テスト、公開の方法、秘密の値の守り方まで分かります。
seo_description: Streamlitの使い方を、動かしたコードで説明します。CSVのアップロード、しぼり込み、グラフ、ダウンロードができる売上アプリを作り、キャッシュ、自動テスト、公開の方法、秘密の値の守り方まで分かります。
---

Streamlit（ストリームリット）は、PythonだけでWebアプリを作れるライブラリです。HTMLやJavaScriptを書かずに、分析の結果をほかの人に見せられます。

スクリーンショットとの違いは、**見る人が自分で条件を変えられる**ことです。

## 向いている仕事

| 作りたいもの | 向いているもの |
| :--- | :--- |
| 会社の中で使うデータの画面 | Streamlit |
| AIや分析のデモ | Streamlit |
| 一度だけ見せるグラフ | 画像かPDF |
| たくさんの人が使うWebサービス | FastAPIやDjangoなど |

## インストール

Python 3.11以上が必要です。

```sh
pip install streamlit
```

## 売上を見るアプリを作る

`app.py` に保存します。

```python
import pandas as pd
import streamlit as st

st.set_page_config(page_title="売上を見る", layout="wide")
st.title("売上を見る")


@st.cache_data
def load(file):
    return pd.read_csv(file, parse_dates=["date"])


file = st.file_uploader("CSVを選ぶ", type="csv")
if file:
    data = load(file)
else:
    data = pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-12-01", "2026-12-01", "2026-12-02", "2026-12-02"]),
            "shop": ["東京", "大阪", "東京", "大阪"],
            "total": [1200, 800, 1500, 700],
        }
    )

missing = {"date", "shop", "total"} - set(data.columns)
if missing:
    st.error(f"足りない列: {', '.join(sorted(missing))}")
    st.stop()

shops = st.sidebar.multiselect("店", sorted(data["shop"].unique()), default=sorted(data["shop"].unique()))
selected = data[data["shop"].isin(shops)]

left, right = st.columns(2)
left.metric("合計", f"{selected['total'].sum():,}円")
right.metric("行の数", len(selected))

st.line_chart(selected.pivot_table(index="date", columns="shop", values="total", aggfunc="sum"))
st.dataframe(selected, hide_index=True)
st.download_button("CSVを保存", selected.to_csv(index=False).encode("utf-8-sig"), "selected.csv", "text/csv")
```

```sh
streamlit run app.py
```

`python app.py` ではありません。ブラウザで `http://localhost:8501` が開きます。

ファイルを選ばなくても、練習用のデータが出ます。自分のCSVを使うときは、`date`、`shop`、`total` の列を用意します。

![Streamlitで作った売上の画面。左で店を選び、右に合計とグラフが出る](/static/images/covers/streamlit-app-result.png)

## コードの意味

| 部分 | すること |
| :--- | :--- |
| `file_uploader` | CSVを選ぶ |
| `sidebar.multiselect` | 左の画面で店を選ぶ |
| `metric` | 大きな数字を見せる |
| `line_chart` | 線のグラフを出す |
| `download_button` | 選んだ結果を保存する |

列が足りないときは、`st.error` で伝え、`st.stop` で止めます。長いエラーをそのまま見せるより、使う人に分かりやすくなります。

## 一番大切な動き：上から全部やり直す

ボタンを押したり、店を選んだりすると、**`app.py` が最初から全部動きます。** これを知らないと、次のことで困ります。

### 毎回ファイルを読んで遅い

`@st.cache_data` を付けると、同じファイルなら前の結果を使います。

- 表や計算の結果：`@st.cache_data`
- データベースの接続やAIのモデル：`@st.cache_resource`

新しいデータを見たいときは、`@st.cache_data(ttl=600)` のように、覚える時間（秒）を決めます。

### 値が消える

普通の変数は、毎回最初の値に戻ります。残したい値は `st.session_state` に入れます。

```python
if "count" not in st.session_state:
    st.session_state.count = 0

if st.button("足す"):
    st.session_state.count += 1

st.write(st.session_state.count)
```

## 自動でテストする

Streamlitには、画面を開かずに試す機能があります。`test_app.py` に保存します。

```python
from streamlit.testing.v1 import AppTest


def test_shop_filter():
    app = AppTest.from_file("app.py").run()
    assert not app.exception
    assert app.metric[0].value == "4,200円"

    app.multiselect[0].set_value(["東京"]).run()
    assert app.metric[0].value == "2,700円"
```

```sh
pip install pytest
pytest -q
```

店を東京だけにすると、合計が4,200円から2,700円に変わることを確かめています。

## ほかの人に見せる

| 方法 | 合う場合 |
| :--- | :--- |
| Streamlit Community Cloud | 公開してよいデモ |
| 会社のサーバー | 会社の中だけで使う |
| Cloud Runなど | 自分で権限を決めたい |

**会社のデータを使うアプリを、だれでも開けるURLに置かないでください。** 先に、だれが見られるかを決めます。Streamlitには、GoogleなどのOIDCでログインする `st.login` もあります。

パスワードやAPIキーは、`.streamlit/secrets.toml` に書き、`st.secrets` で読みます。このファイルは `.gitignore` に入れ、Gitには入れません。

## よくある困りごと

| 困ったこと | 見る所 |
| :--- | :--- |
| 何も出ない | `streamlit run` で動かしたか |
| 選ぶたびに遅い | `cache_data` を付けたか |
| 値が戻る | `session_state` を使ったか |
| 同じ部品が2つあるエラー | `key="名前"` を付ける |
| 日本語のCSVが読めない | `encoding="cp932"` を試す |

## よくある質問

### Jupyter Notebookは、もういりませんか？

いいえ。自分で調べるときはJupyter、ほかの人が使う画面はStreamlit、と分けるのがよいです。

### たくさんの人が同時に使えますか？

使えますが、1人が選ぶたびにコードが動きます。人が多いなら、重い計算を先に終わらせておきます。

### 見た目を変えられますか？

`.streamlit/config.toml` で色や文字を変えられます。細かいデザインが必要なら、普通のWebの作り方のほうが向いています。

## まとめ

- Streamlitなら、PythonだけでWebの画面を作れる
- 選ぶたびに、コードは上から全部動く
- 重い所は `cache_data`、残す値は `session_state`
- 公開する前に、だれが見られるかを決める

## 参考にした資料

- [Streamlit公式ドキュメント](https://docs.streamlit.io/)
- [Streamlit公式：キャッシュ](https://docs.streamlit.io/develop/concepts/architecture/caching)
- [Streamlit公式：アプリのテスト](https://docs.streamlit.io/develop/api-reference/app-testing)

※2026年12月に、Python 3.14で例を動かして確認しました。
