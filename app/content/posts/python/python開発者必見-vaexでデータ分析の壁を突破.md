---
category: python
cover: /static/images/covers/vaex-guide.png
date: 2025-09-12
hatena_path: /entry/2025/09/12/091633
slug: python開発者必見-vaexでデータ分析の壁を突破
summary: Vaexは、メモリに全部を読まずに大きな表を集計するPythonライブラリです。100万行の例、使える場面、Polarsとの違いを説明します。
title: Vaexの使い方｜大きなデータをPythonで集計する方法とPolarsとの違い
seo_title: Vaexの使い方｜大きなデータをPythonで集計する方法とPolarsとの違い
description: Vaexの使い方を、動かしたコードで説明します。HDF5を開いて集計する方法、メモリを使わない仕組み、Python 3.14での状況、更新の少なさという注意点、PolarsやDuckDBとの選び方も分かります。
seo_description: Vaexの使い方を、動かしたコードで説明します。HDF5を開いて集計する方法、メモリを使わない仕組み、Python 3.14での状況、更新の少なさという注意点、PolarsやDuckDBとの選び方も分かります。
---

Vaex（ベックス）は、とても大きな表を、メモリに全部入れずに集計するPythonライブラリです。

ただし、**新しく始めるなら、PolarsかDuckDBをおすすめします。** Vaexは更新が少なく、情報も多くないからです。すでにVaexやHDF5のデータを使っている人には、今も役に立ちます。

## 今の状態

| 時期 | 出たもの |
| :--- | :--- |
| 2024年10月 | 4.18.1 |
| 2025年9月 | 4.19.0 |
| 2026年11月 | 4.20.0 |

止まってはいませんが、新しい版は1年に1回くらいです。4.20.0で、Python 3.13と3.14に対応しました。古い記事には「新しいPythonでは入らない」とありますが、今は違います。

## どれを選ぶ？

| 場合 | 合うもの |
| :--- | :--- |
| 新しく作る、Pythonで書きたい | Polars |
| 新しく作る、SQLで書きたい | DuckDB |
| 今あるVaexのコード、大きなHDF5 | Vaex |
| メモリに楽に入る | pandas |

## インストール

全部の機能を入れると、たくさんのライブラリが入ります。表の集計だけなら、次の2つで足ります。

```sh
pip install vaex-core vaex-hdf5
```

Python 3.14のMacで入れたとき、pandasは3ではなく2.3.3が入りました。今の環境を変えないように、新しい環境を作って試してください。

## 100万行のデータを作る

```python
import numpy as np
import vaex

rng = np.random.default_rng(42)
size = 1_000_000

frame = vaex.from_arrays(
    shop=rng.integers(0, 3, size),
    price=rng.integers(100, 1000, size),
    count=rng.integers(1, 5, size),
)
frame["total"] = frame.price * frame["count"]
frame.export_hdf5("sales.hdf5")
print(frame.get_column_names())
```

`frame["total"] = ...` と書いても、すぐには計算しません。計算の方法だけを覚えます。必要になったとき、少しずつ計算します。

`frame["count"]` は、`frame.count` と書かないでください。`count` は、Vaexがもともと持つ機能の名前だからです。

できた `sales.hdf5` は、約32MBでした。

## 開いて集計する

```python
import vaex

frame = vaex.open("sales.hdf5")

high = frame[frame.price >= 500]
print("全部:", len(frame), "500円以上:", len(high))
print("平均:", round(float(high.price.mean()), 2))

result = frame.groupby("shop", agg={"total": vaex.agg.sum("total"), "rows": vaex.agg.count()})
print(result.sort("shop").to_pandas_df())
```

```text
全部: 1000000 500円以上: 555722
平均: 749.3
   shop      total    rows
0     0  458976625  333685
1     1  458423608  333663
2     2  457180227  332652
```

- `vaex.open`：場所だけを開く。全部は読まない
- `frame[...]`：条件を覚える。コピーは作らない
- `groupby`：少しずつ読み、店ごとに足す

`to_pandas_df()` は、**小さくした結果だけ**に使います。大きな表に使うと、全部がメモリに入ります。

## なぜメモリが少なくて済む？

HDF5やArrowのファイルでは、必要な場所だけをディスクから読めます。これを「メモリマップ」といいます。

CSVは違います。どこに何があるか分からないので、全部を読む必要があります。大きなCSVは、最初に1回だけ変えます。

```python
frame = vaex.from_csv("big.csv", convert="big.hdf5", chunk_size=1_000_000)
```

2回目からは、`vaex.open("big.hdf5")` で開きます。変える間は、元のCSVと同じくらいの空き場所が必要です。

**ディスクが遅いと、集計も遅くなります。** ネットワークの向こうのファイルではなく、パソコンのSSDに置きましょう。

## Polarsで同じことをする

```python
import polars as pl

result = (
    pl.scan_parquet("sales.parquet")
    .group_by("shop")
    .agg(pl.col("total").sum(), pl.len().alias("rows"))
    .sort("shop")
    .collect()
)
print(result)
```

同じデータをParquetにして試すと、Vaexと同じ答えになりました。Polarsの `scan_parquet` も、必要な所だけを読みます。詳しくは[Polarsの使い方](/blog/高速なデータ処理を可能にするpythonのpolarsライブラリガイド)を見てください。

## 気をつけること

- 並べ替えや、大きな表どうしの `join` は、メモリを多く使うことがある
- 1行ずつの `apply` は遅い。できるだけ式で書く
- 古い記事の「何億行も1秒」は、データとパソコンで変わる
- pandasと名前が同じでも、動きが違う機能がある

## よくある質問

### 1TBのデータもパソコンで使えますか？

メモリに入らなくても開けます。でも、全部を読む集計なら、ディスクから1TBを読む時間がかかります。先に必要な期間と列だけにしましょう。

### グラフも作れますか？

`vaex-viz` を足すと作れます。または、小さく集計した結果をpandasに変え、Matplotlibで描きます。

### VaexからPolarsへ移せますか？

`frame.export_parquet("sales.parquet")` で書き出し、Polarsの `scan_parquet` で読みます。移した後は、行の数と合計を必ず比べます。

## まとめ

- Vaexは、大きな表をメモリに全部入れずに集計する
- 今もPython 3.14で動くが、更新は少ない
- CSVは、先にHDF5に変える
- 新しく始めるなら、PolarsかDuckDBがおすすめ

## 参考にした資料

- [Vaex公式ドキュメント](https://vaex.io/docs/index.html)
- [Vaexの変更の記録（GitHub）](https://github.com/vaexio/vaex/blob/master/CHANGELOG.md)
- [Polars公式ガイド](https://docs.pola.rs/)

※2026年12月に、Python 3.14で例を動かして確認しました。
