---
title: Python datatableは今も使える？PolarsとDuckDBへの移し方
date: 2026-04-28
category: python
slug: python-datatable完全攻略ガイド-pandasを超える高速処理と大規模データ操作の極意
summary: datatableは2023年から新しい版がなく、すぐ入るのはPython 3.12までです。同じ集計をPolarsとDuckDBで書く方法を説明します。
hatena_path: '/entry/2026/03/18/090000'
cover: /static/images/covers/datatable-polars.png
seo_title: Python datatableは今も使える？PolarsとDuckDBへの移し方
description: Pythonのdatatableは、2023年12月の1.1.0が最後の版で、Python 3.13以上にはすぐ入る形がありません。fread、f式、byの書き方を、PolarsとDuckDBに移す方法を、100万行のCSVで動かしたコードで説明します。
seo_description: Pythonのdatatableは、2023年12月の1.1.0が最後の版で、Python 3.13以上にはすぐ入る形がありません。fread、f式、byの書き方を、PolarsとDuckDBに移す方法を、100万行のCSVで動かしたコードで説明します。
---

datatable（データテーブル）は、大きな表を速く計算するPythonライブラリです。R言語の `data.table` をもとに作られました。

でも、**今から新しく始めるなら、PolarsかDuckDBをおすすめします。** datatableの最後の版は、2023年12月の1.1.0だからです。

## 今の状態

| 見ること | 2026年12月の様子 |
| :--- | :--- |
| 最後の版 | 1.1.0（2023年12月） |
| すぐ入るPython | 3.8から3.12 |
| GitHub | 2026年9月にも変更がある |

終わったと発表されたわけではありません。でも、Python 3.13以上では、すぐ使える形（wheel）がありません。Python 3.14で入れようとすると、次のように出ました。

```text
ERROR: No matching distribution found for datatable
```

これは、wheelだけを探したときの表示です。元のコードから作る方法もありますが、C++の準備が必要です。

## どれに移す？

| 場合 | 合うもの |
| :--- | :--- |
| Pythonの書き方が好き | Polars |
| SQLが書ける | DuckDB |
| 小さな表、情報の多さが大事 | pandas |
| 今のコードが動いていて、変える時間がない | Python 3.12でdatatableを続ける |

## 書き方を比べる

| datatable | Polars |
| :--- | :--- |
| `dt.fread(...)` | `pl.read_csv(...)` |
| `f.price` | `pl.col("price")` |
| `DT[f.price > 5, :]` | `.filter(...)` |
| `by(f.shop)` | `.group_by("shop")` |
| `to_jay(...)` | `.write_parquet(...)` |

上から順に、CSVを読む、列を選ぶ、行を選ぶ、種類ごとに分ける、保存する、です。

datatableは `DT[行, 列, by(...)]` と、1つのかっこに全部書きます。Polarsは、することを順番につなぎます。

## 同じ集計を動かす

```sh
pip install polars duckdb numpy
```

先に、100万行のCSVを作ります。

```python
import numpy as np
import polars as pl

rng = np.random.default_rng(42)
size = 1_000_000
frame = pl.DataFrame(
    {
        "shop": rng.integers(0, 3, size),
        "price": rng.integers(100, 1000, size),
        "count": rng.integers(1, 5, size),
    }
)
frame.write_csv("sales.csv")
print(frame.shape)
```

500円以上のものを選び、店ごとに合計します。

### 前のコード（datatable）

```python
import datatable as dt
from datatable import by, f

DT = dt.fread("sales.csv")
result = DT[
    f.price >= 500,
    {"total": dt.sum(f.price * f["count"]), "rows": dt.count()},
    by(f.shop),
]
```

このコードは、公式の書き方をもとにしたものです。私たちのPython 3.14には入らないので、動かしていません。

### Polars

```python
import polars as pl

result = (
    pl.scan_csv("sales.csv")
    .filter(pl.col("price") >= 500)
    .with_columns((pl.col("price") * pl.col("count")).alias("total"))
    .group_by("shop")
    .agg(pl.col("total").sum(), pl.len().alias("rows"))
    .sort("shop")
    .collect()
)
print(result)
result.write_parquet("summary.parquet")
```

### DuckDB

```python
import duckdb

duckdb.sql("SET threads = 2")
print(
    duckdb.sql(
        """
        SELECT shop, SUM(price * count) AS total, COUNT(*) AS rows
        FROM 'sales.csv'
        WHERE price >= 500
        GROUP BY shop
        ORDER BY shop
        """
    )
)
```

2つとも、同じ答えになりました。

| 店 | 合計 | 行の数 |
| :--- | :--- | :--- |
| 0 | 348,158,802 | 185,827 |
| 1 | 347,196,321 | 185,105 |
| 2 | 346,361,343 | 184,790 |

Polarsの `scan_csv` とDuckDBは、必要な所だけを読みながら計算します。DuckDBは、CSVに直接SQLを書けるのが便利です。

Polarsをもっと知りたい人は、[Polarsの使い方](/blog/高速なデータ処理を可能にするpythonのpolarsライブラリガイド)を見てください。

## Jayファイルを残している人へ

Jayは、datatableだけの保存の形です。**ほかのツールでは、普通は読めません。**

datatableが動くPython 3.12の環境があるうちに、ほかの形に変えておきましょう。

```python
import datatable as dt

dt.fread("old.jay").to_csv("old.csv")
```

このコードも、私たちの環境では動かしていません。変えた後は、行の数、合計、値がない所の数を、元と比べてください。CSVにすると、列の型の情報はなくなります。

そのあと、Polarsの `read_csv` で読み、`write_parquet` で保存すると、小さくて速い形になります。

## 移すときの順番

1. 今の結果（行の数と合計）を保存する
2. 1つの集計だけをPolarsかDuckDBで書く
3. 結果が同じか比べる
4. 値がない所の扱いを確かめる
5. 残りを少しずつ変える

一度に全部を変えると、どこで答えが変わったか分からなくなります。

## よくある質問

### datatableのほうが速いことはありますか？

データと計算によります。昔の比較の記事は、古い版どうしの結果です。自分のデータの一部で測って決めてください。

### Rのdata.tableも終わりますか？

いいえ。Rの `data.table` は別のプロジェクトです。

### pandasに移してもよいですか？

メモリに楽に入る大きさなら、大丈夫です。`DT.to_pandas()` で変えられます。

## まとめ

- datatableの最後の版は、2023年12月
- Python 3.13以上には、すぐ入る形がない
- 新しく作るなら、PolarsかDuckDB
- Jayファイルは、早めに別の形へ変える

## 参考にした資料

- [datatable（PyPI）](https://pypi.org/project/datatable/)
- [datatable（GitHub）](https://github.com/h2oai/datatable)
- [Polars公式ガイド](https://docs.pola.rs/)
- [DuckDB公式：CSVを読む](https://duckdb.org/docs/stable/data/csv/overview)

※2026年12月に確認しました。PolarsとDuckDBの例は、Python 3.14で動かしました。datatableのコードは動かしていません。
