---
category: python
date: 2026-04-28
hatena_path: /entry/2026/03/31/090000
slug: 保存版-pythonのデータ可視化を自動化-luxによるeda-探索的データ分析-効率化の完全ガイド
summary: Luxは2022年から新しい版がなく、pandas 3では動きませんでした。代わりに使えるツールと、自分で作る短いコードを紹介します。
title: Luxは今も使える？pandasのデータを自動でグラフにする方法
cover: /static/images/covers/pandas-eda.png
seo_title: Luxは今も使える？pandasのデータを自動でグラフにする方法
description: pandasのデータを自動でグラフにするLuxは、2022年の版が最後で、pandas 3ではエラーになりました。fg-data-profiling、Sweetviz、PyGWalkerなどの代わりと、pandas 3で動く短いコードを説明します。
seo_description: pandasのデータを自動でグラフにするLuxは、2022年の版が最後で、pandas 3ではエラーになりました。fg-data-profiling、Sweetviz、PyGWalkerなどの代わりと、pandas 3で動く短いコードを説明します。
---

Lux（ルクス）は、pandasの表を見せるだけで、おすすめのグラフを出してくれるライブラリです。

でも、**今から新しく使うのは、おすすめしません。** 最後の版は2022年2月の0.5.1です。私たちが試すと、pandas 3ではエラーになりました。

```text
AttributeError: module 'pandas.io' has no attribute 'gbq'
```

この記事では、代わりのツールと、自分で作れる短いコードを紹介します。

## 代わりに使うもの

| したいこと | 使うもの |
| :--- | :--- |
| 表の全体をレポートにしたい | fg-data-profiling |
| 2つの表を比べたい | Sweetviz |
| マウスでグラフを作りたい | PyGWalker |
| 必要なグラフだけ見たい | 自分の短いコード |

どれも、最初にデータの様子を見るためのものです。この作業を「EDA（探索的データ分析）」といいます。

## 短いコードで自動のグラフを作る

pandas 3で動きます。

```sh
pip install pandas matplotlib
```

```python
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
data = pd.DataFrame(
    {
        "price": rng.normal(1000, 200, 300).round(),
        "count": rng.integers(1, 10, 300),
        "shop": rng.choice(["Tokyo", "Osaka", "Nagoya"], 300),
    }
)
data.loc[:9, "price"] = None


def explore(frame, folder="charts", max_kinds=20):
    out = Path(folder)
    out.mkdir(exist_ok=True)

    summary = pd.DataFrame(
        {"type": frame.dtypes.astype(str), "missing": frame.isna().sum(), "kinds": frame.nunique()}
    )
    print(summary)
    print("同じ行:", frame.duplicated().sum())

    for name in frame.columns:
        column = frame[name].dropna()
        if pd.api.types.is_numeric_dtype(column) and column.nunique() > max_kinds:
            axis = column.plot.hist(bins=30, title=name)
        elif column.nunique() <= max_kinds:
            axis = column.value_counts().sort_index().plot.bar(title=name)
        else:
            continue
        axis.figure.tight_layout()
        axis.figure.savefig(out / f"{name}.png")
        plt.close(axis.figure)

    numbers = frame.select_dtypes("number")
    if numbers.shape[1] > 1:
        print(numbers.corr().round(2))


explore(data)
```

```text
          type  missing  kinds
price  float64       10    235
count    int64        0      9
shop       str        0      3
同じ行: 4
       price  count
price   1.00  -0.06
count  -0.06   1.00
```

`charts` フォルダに、3つのグラフができます。

![自動で作った3つのグラフ。値段の山、数の棒、店の棒](/static/images/covers/eda-charts.png)

| 列 | 作るグラフ |
| :--- | :--- |
| 数字で、種類が多い | ヒストグラム |
| 種類が20まで | 棒グラフ |
| 名前やIDなど、種類が多い文字 | 作らない |

自分のデータで使うときは、`data = pd.read_csv("your.csv")` に変えます。

グラフに日本語の列名を使うと、文字が四角になることがあります。そのときは、`plt.rcParams["font.family"]` に日本語のフォントを決めます。

## fg-data-profilingでレポートを作る

前は `pandas-profiling`、その後 `ydata-profiling` という名前でした。**今は `fg-data-profiling` です。** 古い名前のほうは、もう更新されません。

2026年12月の版は、pandas 3ではなく2を使います。別の環境を作ってください。

```sh
python -m venv profile-env
source profile-env/bin/activate
pip install fg-data-profiling
```

```python
import pandas as pd
from data_profiling import ProfileReport

data = pd.read_csv("your.csv")
ProfileReport(data, minimal=True).to_file("report.html")
```

`minimal=True` は、重い計算を減らします。大きな表では、最初にこれを付けましょう。

## Sweetvizで見る

```python
import pandas as pd
import sweetviz

data = pd.read_csv("your.csv")
sweetviz.analyze(data).show_html("sweetviz.html", open_browser=False)
```

私たちが試すと、pandas 3.1で動きました。学習用とテスト用など、2つの表を比べるときは `sweetviz.compare(train, test)` を使います。

## 自動のグラフで気をつけること

- **個人の名前やメールの列は、先に消す。** HTMLのレポートに、値がそのまま入ることがある
- 大きな表は `data.sample(10_000, random_state=42)` で小さくしてから試す
- IDは数字でも、平均に意味がない
- 相関が高くても、原因とは限らない
- 値がない行を、理由を見ずに消さない

自動のグラフは「次に何を調べるか」を見つけるためのものです。答えそのものではありません。

## 今もLuxを使っているなら

pandas 2.3.3とPython 3.14では、Luxを読み込み、おすすめのグラフの一覧を作るところまで動きました。Jupyterの画面での表示は、確かめていません。

続けて使うなら、版を決めておきます。

```sh
pip install "lux-api==0.5.1" "pandas<3"
```

新しい分析からは、少しずつほかのツールに変えるのが安心です。

## よくある質問

### Luxは無料ですか？

はい。Apache License 2.0のオープンソースです。

### どれから始めるのがよいですか？

初めてなら、上の短いコードか `data.describe()` からがおすすめです。何を計算しているか分かるからです。

### レポートを会社の人に送ってもよいですか？

送る前に、HTMLの中を見てください。元のデータの一部が入っていることがあります。

## まとめ

- Luxは2022年の版が最後で、pandas 3では動かなかった
- レポートなら `fg-data-profiling`、比べるなら Sweetviz
- 短いコードでも、列ごとのグラフを自動で作れる
- 個人の情報は、レポートを作る前に消す

## 参考にした資料

- [Lux（GitHub）](https://github.com/lux-org/lux)
- [fg-data-profiling（PyPI）](https://pypi.org/project/fg-data-profiling/)
- [Sweetviz（PyPI）](https://pypi.org/project/sweetviz/)
- [pandas公式：グラフ](https://pandas.pydata.org/docs/user_guide/visualization.html)

※2026年12月に、Python 3.14で例を動かして確認しました。
