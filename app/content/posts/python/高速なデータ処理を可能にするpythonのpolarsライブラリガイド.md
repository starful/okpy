---
category: python
cover: /static/images/covers/polars-guide.png
date: 2025-03-30
hatena_path: /entry/2025/03/30/070329
slug: 高速なデータ処理を可能にするpythonのpolarsライブラリガイド
summary: Python の polars ライブラリは、高速かつメモリ効率の良いデータフレーム操作を可能にする次世代のデータ分析ツールです。特に大規模データの処理において優れたパフォーマンスを発揮します。本記事では
  polars の主要機能と使い方を、コピー機能付きコードブロックで紹介します。
title: 高速なデータ処理を可能にするPythonのpolarsライブラリガイド
---

Polars（ポーラーズ）は、表のデータを扱うPythonライブラリです。いくつかのCPUを自動で使い、必要な所だけを読んで計算できます。

**大きなCSVやParquetを集計する仕事**に向いています。小さなデータで、今のpandasに困っていないなら、急いで変える必要はありません。どちらにするか迷う人は、[pandasとPolarsの比較](/blog/pandas-vs-polars)も見てください。

この記事では、Polars 2.2を使います。

## pandasとの違い

| 比べること | pandas | Polars |
| :--- | :--- | :--- |
| 行の番号（index） | ある | ない |
| CPU | 多くの処理は1つ | いくつか使う |
| 書き方 | `df["a"]` | `pl.col("a")` |
| 後でまとめて計算 | できない | できる（Lazy） |
| 情報の多さ | とても多い | 増えている |

## インストール

```sh
pip install polars
```

Python 3.11以上が必要です。

## 表を作り、集計する

```python
from datetime import date

import polars as pl

sales = pl.DataFrame(
    {
        "day": [date(2026, 12, 1), date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 2)],
        "item": ["apple", "banana", "apple", "banana"],
        "price": [120, 80, 120, None],
        "count": [3, 5, 2, 4],
    }
)

result = (
    sales.with_columns(pl.col("price").fill_null(80))
    .with_columns((pl.col("price") * pl.col("count")).alias("total"))
    .group_by("item")
    .agg(pl.col("total").sum(), pl.len().alias("rows"))
    .sort("total", descending=True)
)
print(result)
sales.write_csv("sales.csv")
```

```text
shape: (2, 3)
┌────────┬───────┬──────┐
│ item   ┆ total ┆ rows │
│ ---    ┆ ---   ┆ ---  │
│ str    ┆ i64   ┆ u32  │
╞════════╪═══════╪══════╡
│ banana ┆ 720   ┆ 2    │
│ apple  ┆ 600   ┆ 2    │
└────────┴───────┴──────┘
```

| 書き方 | すること |
| :--- | :--- |
| `pl.col("price")` | 列を選ぶ |
| `with_columns` | 列を足す、変える |
| `fill_null` | 値がない所を埋める |
| `group_by` と `agg` | 種類ごとに計算する |
| `sort` | 並べ替える |

古い記事の `groupby` は、今は `group_by` と書きます。

`with_columns` を2回に分けたのは、理由があります。**同じ `with_columns` の中では、変えた後の値を使えません。** 先に `price` を埋めてから、`total` を計算します。

## 必要な行を選ぶ

```python
sales.filter((pl.col("price") >= 100) & (pl.col("count") >= 3))
```

条件ごとに、かっこを付けます。`and` ではなく `&`、`or` ではなく `|` を使います。

## 大きなファイルはLazyで読む

```python
import polars as pl

query = (
    pl.scan_csv("sales.csv", try_parse_dates=True)
    .filter(pl.col("count") >= 3)
    .group_by("item")
    .agg(pl.col("count").sum())
    .sort("item")
)

print(query.explain())
print(query.collect())
```

```text
SORT BY [col("item")]
  AGGREGATE[maintain_order: false]
    [col("count").sum()] BY [col("item")]
    FROM
    Csv SCAN [sales.csv]
    PROJECT 2/4 COLUMNS
    SELECTION: col("count") >= 3
```

`scan_csv` は、まだ読みません。`collect()` で初めて動きます。

結果の `PROJECT 2/4 COLUMNS` は、4列のうち必要な2列だけを読むという意味です。`SELECTION` は、読むときにいらない行を外すことです。自分で細かく書かなくても、Polarsが考えてくれます。

**最初に `read_csv` で全部読むと、この良さが減ります。** 大きなファイルでは `scan_csv` か `scan_parquet` を使います。

## 表をつなぐ、条件で分ける

```python
import polars as pl

items = pl.DataFrame({"item": ["apple", "banana"], "color": ["red", "yellow"]})
sales = pl.read_csv("sales.csv", try_parse_dates=True)

print(sales.join(items, on="item", how="left").select("day", "item", "color"))
print(
    sales.with_columns(
        pl.when(pl.col("count") >= 4)
        .then(pl.lit("多い"))
        .otherwise(pl.lit("少ない"))
        .alias("size")
    ).select("item", "count", "size")
)
```

`when`、`then`、`otherwise` は、「もし、なら、そうでなければ」です。文字をそのまま入れるときは `pl.lit` を使います。書かないと、列の名前だと思われます。

## 保存する

```python
result.write_csv("result.csv")
result.write_parquet("result.parquet")
```

人が開くならCSV、もう一度Pythonで使うならParquetが便利です。Parquetは、数字や日付の種類も覚えています。

## 本当にpandasより速い？

場合によります。私たちがCPUを2つだけ使い、500万行を1,000の種類に分けて平均すると、pandasは0.032秒、Polarsは0.051秒でした。この簡単な計算では、pandasのほうが速かったです。

CPUが多いとき、必要な列だけ読むとき、いくつもの処理を続けるときは、Polarsの良さが出やすくなります。**自分のデータで、読む所から書く所まで測ってください。**

## 1から2にするとき

2025年ごろの記事のコードは、少し変える必要があるかもしれません。

- Lazyの `collect()` は、普通はデータを少しずつ流す方法で動く
- `LazyFrame.profile()` はなくなった
- 前から「なくなる」と言われていた書き方が、いくつもエラーになる

動かす前に、公式の移行の説明を見ましょう。流す方法では、行の順番が変わることがあります。順番が必要なら、最後に `sort` を書きます。

## よくあるエラー

| エラー、困ったこと | 直し方 |
| :--- | :--- |
| `ColumnNotFoundError` | 列の名前を見る。文字なら `pl.lit` |
| `groupby` がない | `group_by` と書く |
| 日付が文字のまま | `try_parse_dates=True` |
| CSVの途中で型のエラー | `schema_overrides` で型を決める |

## よくある質問

### pandasの表に変えられますか？

`result.to_pandas()` で変えられます。`pandas` と `pyarrow` も入れてください。反対は `pl.from_pandas(frame)` です。

### 1行ずつ関数を使えますか？

`map_elements` でできますが、遅くなります。まず `pl.col` を使う方法を探しましょう。

### DuckDBとの違いは？

SQLで書きたいならDuckDB、Pythonの形で書きたいならPolarsが使いやすいです。2つを一緒に使うこともできます。

## まとめ

- Polarsは、大きな表の集計に向いている
- 大きなファイルは `scan_csv`、`scan_parquet` で読む
- `groupby` ではなく `group_by`
- いつも速いとは限らないので、自分のデータで測る

## 参考にした資料

- [Polars公式ガイド](https://docs.pola.rs/)
- [Polars公式：2.0への移行](https://docs.pola.rs/releases/upgrade/2/)
- [Polars（PyPI）](https://pypi.org/project/polars/)

※2026年12月に、Python 3.14で例を動かして確認しました。時間は、CPUを2つだけ使った私たちのMacでの結果です。
