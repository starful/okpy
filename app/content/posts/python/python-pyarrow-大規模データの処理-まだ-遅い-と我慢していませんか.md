---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20260214114259.png
date: 2026-02-24
hatena_path: /entry/2026/02/24/090000
slug: python-pyarrow-大規模データの処理-まだ-遅い-と我慢していませんか
summary: PyArrowとは何か、pandasとの違いを整理し、CSVの高速読み込み、Parquetで必要な列・行だけ読む方法、集計、パーティション分けしたデータセットまでコード付きで解説。
title: PyArrowとは？pandasとの違いとParquet・CSV高速化の使い方
description: 遅いデータ処理を高速化するPyArrow。実装例・最適化テクニックで、ビッグデータ処理を劇的改善。
seo_title: PyArrowとは？pandasとの違いとParquet・CSV高速化の使い方
seo_description: PyArrowとは何かをpandasとの違いから解説。read_csvの高速化、Parquetの列・行の絞り込み、集計、Hive形式のデータセットまで動くコード付き。
---

PyArrow は、列指向のデータ形式「Apache Arrow」を Python から使うためのライブラリです。名前は聞いたことがあっても、「pandas と何が違うの？」「いつ使えばいいの？」が分かりにくいライブラリでもあります。

この記事では、PyArrow が**何をするものか**を最初に整理したうえで、CSV や Parquet の高速な読み書き、必要な列・行だけを読む方法、集計、pandas との組み合わせ方を、そのまま動くコードで説明します。

## PyArrow とは：一言でいうと

PyArrow は、**大きな表データを、速く・少ないメモリで読み書きし、ほかのツールと受け渡すための土台**です。pandas、Polars、DuckDB、Spark など多くのツールが、内部やデータの受け渡しに Arrow 形式を使っています。

| | pandas | PyArrow |
| :--- | :--- | :--- |
| 主な役割 | データの加工・分析 | データの読み書き・受け渡し・基本的な計算 |
| データの持ち方 | 列ごとの NumPy 配列（文字列は Python オブジェクト） | Arrow の列指向形式（文字列も効率よく保持） |
| 得意なこと | 細かい加工、豊富な関数 | Parquet の読み書き、大きなファイル、型の厳密さ |
| よくある使い方 | 分析の本体 | pandas の読み込みを速くする、Parquet で保存する |

つまり、PyArrow は pandas の代わりというより、**pandas などの下で働く部品**です。直接使う場面は、主に次の 3 つです。

1. CSV を速く読み込みたい
2. Parquet 形式でデータを保存・読み込みしたい（必要な列だけ読む、条件で絞って読む）
3. メモリに乗りきらないほど大きなデータを、ファイルを分けて扱いたい

## インストール

```bash
pip install pyarrow pandas
```

pandas 2.x では、PyArrow が入っていると `engine="pyarrow"` や Arrow 型を使えるようになります。

## 1. まずは pandas の読み込みを速くする

いちばん手軽な使い方は、pandas の CSV 読み込みに PyArrow を使わせることです。コードは 1 行変わるだけです。

```python
import pandas as pd

# 通常の読み込み
df = pd.read_csv("sales.csv")

# PyArrow エンジンで読み込む（マルチスレッドで高速）
df = pd.read_csv("sales.csv", engine="pyarrow")

# 列の型も Arrow 型にする（文字列のメモリが減る）
df = pd.read_csv("sales.csv", engine="pyarrow", dtype_backend="pyarrow")
print(df.dtypes)
# date     timestamp[s][pyarrow]
# store          string[pyarrow]
# sales           int64[pyarrow]
```

数百 MB 以上の CSV では、読み込み時間がはっきり短くなることが多いです。どのくらい速くなるかは、ファイルの中身（文字列の多さ、列数）と CPU のコア数で変わるので、自分のデータで一度測ってみるのが確実です。

## 2. PyArrow で直接 CSV を読む

pandas を通さずに、PyArrow の `Table` として読むこともできます。

```python
import pyarrow.csv as pacsv

table = pacsv.read_csv("sales.csv")
print(table.num_rows)
print(table.schema)
```

`Table` は Arrow 形式の表です。pandas に変換したいときは `table.to_pandas()`、逆は `pa.Table.from_pandas(df)` です。

## 3. Parquet で保存して、必要な分だけ読む

PyArrow の本領は Parquet 形式です。Parquet は列ごとに圧縮して保存する形式で、CSV より**ファイルが小さく、読み込みが速く、型の情報も保存される**のが特長です。

```python
import pyarrow as pa
import pyarrow.parquet as pq

table = pa.Table.from_pandas(df, preserve_index=False)
pq.write_table(table, "sales.parquet", compression="zstd")
```

読み込みでは、**必要な列だけ**、**条件に合う行だけ**を指定できます。ファイル全体を読んでから絞るのではないので、大きなファイルほど効果があります。

```python
part = pq.read_table(
    "sales.parquet",
    columns=["store", "sales"],               # 必要な列だけ
    filters=[("store", "=", "tokyo")],        # 条件に合う行だけ
)
df_tokyo = part.to_pandas()
```

pandas からも同じように使えます。

```python
df = pd.read_parquet("sales.parquet", columns=["store", "sales"])
```

| 形式 | ファイルサイズ | 読み込み | 型の保存 | 向いている用途 |
| :--- | :--- | :--- | :--- | :--- |
| CSV | 大きい | 遅め（全体を読む） | されない | 人が読む、他システムとの受け渡し |
| Parquet | 小さい（列ごとに圧縮） | 速い（列・行を絞れる） | される | 分析用の保存、大きなデータ |

## 4. PyArrow で集計する

簡単な計算や集計なら、pandas に変換せずに PyArrow だけで済ませられます。

```python
import pyarrow.compute as pc

print(pc.sum(table["sales"]).as_py())
print(pc.mean(table["sales"]).as_py())

summary = table.group_by("store").aggregate([("sales", "sum"), ("sales", "mean")])
print(summary.to_pandas())
```

複雑な加工が多いなら、Arrow 形式のまま速く処理できる [Polars](/blog/pandas-vs-polars) や、SQL で書ける [DuckDB](/blog/pythonでduckdbを使いこなす-大規模csvをsqlで高速処理する方法とpandas連携を徹底解説) を組み合わせるのがおすすめです。どちらも Arrow の表をそのまま受け取れます。

## 5. 大きなデータは「データセット」として分けて保存する

1 つのファイルにしきれない大きなデータは、月や地域などの列でフォルダを分けて保存できます（Hive 形式のパーティション）。

```python
# 月ごとのフォルダに分けて保存
table = table.append_column("month", pc.strftime(table["date"], format="%Y-%m"))
pq.write_to_dataset(table, root_path="sales_ds", partition_cols=["month"])
# sales_ds/month=2026-01/xxxx.parquet のようなフォルダ構成になる
```

読み込むときは、フォルダ全体を 1 つの表として扱い、条件に合うフォルダだけを読みます。

```python
import pyarrow.dataset as ds

dataset = ds.dataset("sales_ds", format="parquet", partitioning="hive")
feb = dataset.to_table(
    columns=["store", "sales"],
    filter=ds.field("month") == "2026-02",   # 2026-02 のフォルダだけ読む
)
```

毎日・毎月データが増えていくログや売上データは、この形で保存しておくと、あとから必要な期間だけを速く読み出せます。

## よくあるつまずき

| 症状 | 原因 | 対処 |
| :--- | :--- | :--- |
| `to_pandas()` でメモリが急に増える | Arrow から pandas への変換でデータがコピーされる | 必要な列・行に絞ってから変換する |
| 日付が想定と違う型になる | CSV の日付の自動判定 | `pacsv.ConvertOptions(column_types=...)` で型を指定する |
| `ArrowInvalid` で読み込みが止まる | 列の中に型の違う値が混ざっている | 問題の列を文字列として読み、あとで変換する |
| pandas 2 で `engine="pyarrow"` が使えない | PyArrow が入っていない、古い | `pip install -U pyarrow` |

## まとめ：PyArrow をいつ使うか

- **CSV の読み込みが遅い** → `pd.read_csv(..., engine="pyarrow")` から試す
- **同じデータを何度も読む** → 一度 Parquet で保存し、必要な列だけ読む
- **データが大きくメモリに乗らない** → パーティション分けしたデータセット + DuckDB / Polars
- **pandas そのものが遅い** → [pandas と Polars の比較](/blog/pandas-vs-polars)を参考に置き換えを検討

表データを速く扱うためのライブラリの全体像は、[Python ライブラリの選び方](/python-libraries#dataframe)にまとめています。
