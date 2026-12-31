---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20251023174857.png
date: 2025-11-05
hatena_path: /entry/2025/11/05/090000_1
slug: グラフ作成の新時代-ggplotの魅力に迫る
summary: Pythonの古いggplotライブラリは2016年で更新が止まっています。今はplotnineを使います。日本語のグラフを作るコードを、実際に動かして説明します。
title: Pythonでggplotを使う方法｜plotnineで日本語のグラフを作る
description: Pythonでggplot2のようなグラフを作るなら、plotnineを使いましょう。古いggplotとの違い、散布図と棒グラフ、日本語の文字化けを直す方法、グラフを分ける方法を、実際に動かしたコードで解説します。
seo_description: Pythonでggplot2のようなグラフを作るなら、plotnineを使いましょう。古いggplotとの違い、散布図と棒グラフ、日本語の文字化けを直す方法、グラフを分ける方法を、実際に動かしたコードで解説します。
seo_title: Pythonでggplotを使う方法｜plotnineで日本語のグラフを作る
---

PythonでRのggplot2のようなグラフを作るなら、**plotnine**を使いましょう。

`pip install ggplot` で入る古いライブラリは、**2016年9月から更新されていません**。新しく使うのはおすすめしません。

## ggplotとplotnineの違い

| 項目 | ggplot | plotnine |
| :--- | :--- | :--- |
| 最後の更新 | 2016年9月 | 2026年11月 |
| 書き方 | ggplot2に近い | ggplot2に近い |
| 新しく使う | おすすめしない | おすすめ |

どちらも、データ、軸、点や棒などを `+` で足してグラフを作ります。この考え方を「グラフィックスの文法」と呼びます。

## インストール

```sh
pip install plotnine
```

pandasやmatplotlibも一緒に入ります。

## 散布図を作る

気温とアイスの売上の例です。数字は練習用に作ったものです。

```python
import pandas as pd
from plotnine import ggplot, aes, geom_point, labs, theme_minimal

data = pd.DataFrame({
    "気温": [22, 25, 28, 30, 33, 35],
    "売上": [120, 150, 210, 260, 330, 360],
    "店": ["駅前", "公園", "駅前", "公園", "駅前", "公園"],
})

plot = (
    ggplot(data, aes(x="気温", y="売上", color="店"))
    + geom_point(size=4)
    + labs(title="気温とアイスの売上", x="気温（℃）", y="売上（個）")
    + theme_minimal()
)
plot.save("point.png", width=7, height=4, dpi=150)
```

コードは、次の順に読めます。

- **`ggplot(data, aes(...))`**：使うデータと、横、縦、色に使う列を決める
- **`geom_point()`**：点で表す
- **`labs()`**：タイトルと軸の名前を付ける
- **`theme_minimal()`**：見た目をすっきりさせる

## 日本語が四角になるとき

上のコードをそのまま動かすと、このMacでは日本語が四角になりました。日本語の文字を持つフォントを選ぶと直ります。

```python
from plotnine import element_text, theme

plot = plot + theme(text=element_text(family="Hiragino Sans"))
plot.save("point_ja.png", width=7, height=4, dpi=150)
```

![気温とアイスの売上の散布図。気温が高いほど売上が多い](/static/images/covers/python-plotnine-example.png)

フォントの名前は、パソコンによって違います。

| 環境 | フォントの例 |
| :--- | :--- |
| Mac | `Hiragino Sans` |
| Windows | `Yu Gothic`、`Meiryo` |
| Linux | `Noto Sans CJK JP`（入れる必要がある場合あり） |

## 棒グラフを作る

店ごとに売上を足してから、棒にします。

```python
from plotnine import geom_col

total = data.groupby("店", as_index=False)["売上"].sum()

bar = (
    ggplot(total, aes(x="店", y="売上", fill="店"))
    + geom_col(show_legend=False)
    + theme_minimal()
    + theme(text=element_text(family="Hiragino Sans"))
)
bar.save("bar.png", width=6, height=4, dpi=150)
print(total)
```

```text
    店   売上
0  公園  770
1  駅前  660
```

`geom_col()` は、表にある数字をそのまま棒の高さにします。`geom_bar()` は、行の数を数えて棒にします。間違えやすいので注意しましょう。

## グラフを店ごとに分ける

`facet_wrap()` を足すと、同じ形のグラフを横に並べられます。

```python
from plotnine import facet_wrap, geom_smooth

split = plot + geom_smooth(method="lm", se=False) + facet_wrap("店")
split.save("split.png", width=8, height=4, dpi=150)
```

`geom_smooth(method="lm")` は、点の近くを通る直線を引きます。この例は点が少ないので、線だけで結論を出さないでください。

## 古いggplotから移すとき

- `from ggplot import *` を `from plotnine import ...` に変える
- グラフを保存する命令を `plot.save()` にする
- 使っていた機能が同じ名前であるか、公式の一覧で確かめる
- 前のグラフと見比べる

すべてのコードが、そのまま動くわけではありません。グラフを1つずつ移すと安全です。

## よくある質問

### matplotlibとどちらを選びますか？

グループごとの色分けや、同じ形のグラフを並べるなら、plotnineが短く書けます。細かい場所まで自由に動かしたいなら、[matplotlib](/blog/matplotlib-2)が向いています。

### マウスで動かせるグラフは作れますか？

plotnineのグラフは画像です。動かせるグラフには、[Plotly](/blog/python-plotly-visualizing-complex-data-with-ease)を使います。

### Rを知らなくても使えますか？

使えます。最初は `aes()` と `geom_point()`、`geom_col()` の3つを覚えれば十分です。

## まとめ

- 古い `ggplot` ではなく `plotnine` を入れる
- データ、軸、形を `+` で足す
- 日本語が四角になったら、フォントを指定する

## 参考にした資料

- [plotnine公式ガイド](https://plotnine.org/guide/)
- [plotnineの機能一覧](https://plotnine.org/reference/)
- [古いggplotの公開ページ（PyPI）](https://pypi.org/project/ggplot/)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
