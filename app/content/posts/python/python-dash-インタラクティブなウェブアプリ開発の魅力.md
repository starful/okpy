---
category: python
cover: /static/images/covers/python-dash.png
date: 2025-11-07
hatena_path: /entry/2025/11/07/090000_1
slug: python-dash-インタラクティブなウェブアプリ開発の魅力
summary: Dashは、Pythonだけでグラフ付きのWebアプリを作れるライブラリです。店を選ぶとグラフが変わる例を動かし、run_serverのエラーも直します。
title: Python Dashの使い方｜グラフを選べるWebアプリを作る
description: Python Dashで、選ぶとグラフが変わるWebアプリを作る方法を解説。インストール、画面とコールバックの書き方、run_serverが使えないときの直し方、公開前の注意を、Dash 4で動かしたコードで説明します。
seo_description: Python Dashで、選ぶとグラフが変わるWebアプリを作る方法を解説。インストール、画面とコールバックの書き方、run_serverが使えないときの直し方、公開前の注意を、Dash 4で動かしたコードで説明します。
seo_title: Python Dashの使い方｜グラフを選べるWebアプリを作る
---

Dashは、**Pythonだけでグラフ付きのWebアプリを作る**ライブラリです。JavaScriptを書かなくても、選んだ内容でグラフが変わる画面を作れます。

古い記事の `app.run_server()` は、**Dash 3からなくなりました**。今は `app.run()` を使います。

## Dashが向いていること

| やりたいこと | 向いているか |
| :--- | :--- |
| 社内で数字を見る画面 | 向いている |
| グラフを選んで見比べる | 向いている |
| 計算やモデルを試す画面 | 向いている |
| ブログや会社のホームページ | 別の道具がよい |

## インストール

```sh
pip install dash pandas
```

グラフを作るPlotlyも一緒に入ります。

## 店を選ぶとグラフが変わるアプリ

次のコードを `app.py` に保存します。数字は練習用です。

```python
import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, callback, dcc, html

data = pd.DataFrame({
    "月": ["1月", "2月", "3月"] * 2,
    "店": ["駅前"] * 3 + ["公園"] * 3,
    "売上": [120, 150, 180, 90, 110, 160],
})

app = Dash(__name__)
app.title = "売上ダッシュボード"

app.layout = html.Main([
    html.H1("店ごとの売上"),
    html.Label("店を選ぶ", htmlFor="shop"),
    dcc.Dropdown(["駅前", "公園"], "駅前", id="shop", clearable=False),
    html.P(id="total"),
    dcc.Graph(id="graph"),
])


@callback(
    Output("total", "children"),
    Output("graph", "figure"),
    Input("shop", "value"),
)
def update(shop):
    rows = data[data["店"] == shop]
    figure = px.bar(rows, x="月", y="売上", title=f"{shop}店の売上")
    return f"合計: {rows['売上'].sum()}個", figure


if __name__ == "__main__":
    app.run(debug=True)
```

次の命令で動かします。

```sh
python app.py
```

ブラウザで `http://127.0.0.1:8050/` を開くと、次の画面が出ます。止めるときは、ターミナルで `Ctrl` + `C` を押します。

![店を選ぶ欄と、駅前店の月ごとの売上を表す棒グラフの画面](/static/images/covers/python-dash-example.png)

「公園」を選ぶと、合計が360個になり、グラフも変わります。

## コードの読み方

### 画面を作る：`app.layout`

`html` は見出しや文章、`dcc` は選ぶ欄やグラフです。後で使う部品には `id` を付けます。

### 動きを作る：`@callback`

- **`Input`**：変わったことに気づきたい部品
- **`Output`**：結果を出す部品
- **関数**：入力を受け取り、結果を返す

`Output` が2つあるので、関数も2つの値を返します。**順番も同じ**にしてください。

コールバックは、画面を開いたときにも1回動きます。

## よくあるエラー

### `run_server` が使えない

最後の行を次のように直します。

```python
# 古い書き方
# app.run_server(debug=True)

# 今の書き方
app.run(debug=True)
```

### 部品が見つからない

`id` の文字が、画面とコールバックで同じか確かめます。大文字と小文字も区別します。

### 8050番がもう使われている

前に動かしたアプリを止めるか、別の番号にします。

```python
app.run(debug=True, port=8051)
```

## 人に見せる前に

- `debug=True` を外す
- パスワードや接続の情報をコードに書かない
- 社内だけの数字なら、ログインを付ける
- 利用者ごとの値を、共通の変数に入れない

`app.run()` は手元で試すためのものです。公開するときは、公式の公開手順に合わせてサーバーを用意しましょう。

利用者ごとの値を共通の変数で書き換えると、ほかの人の画面に出ることがあります。値を残したいときは `dcc.Store` などを使います。

## よくある質問

### HTMLやCSSは必要ですか？

最初はいりません。見た目を細かく変えたいときは、CSSを少し知っていると便利です。

### Streamlitとどう違いますか？

Streamlitは、上から順に書くだけで小さな画面を早く作れます。Dashは、どの部品が何を変えるかを決めて書くので、動きが多い画面を整理しやすいです。

### 無料で使えますか？

Dashのライブラリは無料です。Plotlyには、有料の公開サービスや会社向けの製品もあります。

## まとめ

- 画面は `app.layout`、動きは `@callback` で作る
- 動かす命令は `app.run()`
- 公開するときは `debug=True` を外す

## 参考にした資料

- [Dash公式：最初のアプリ](https://dash.plotly.com/minimal-app)
- [Dash公式：Dash 3への移行](https://dash.plotly.com/dash-3-0-migration)
- [Dash公式：アプリの公開](https://dash.plotly.com/deployment)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
