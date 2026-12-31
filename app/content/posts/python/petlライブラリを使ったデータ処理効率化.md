---
category: python
cover: /static/images/covers/petl-etl.png
date: 2025-09-24
hatena_path: /entry/2025/09/24/120132
slug: petlライブラリを使ったデータ処理効率化
summary: "こんにちは、皆さん！Pythonの魅力に取り憑かれている人気ブロガーの〇〇です。\U0001F60A"
title: Petlライブラリを使ったデータ処理効率化
---

petl（ペトル）は、CSVやデータベースの表を読み、直し、別の所に入れるためのPythonライブラリです。

**行を1つずつ流して処理する**ので、計算よりも「形を直して移す」仕事に向いています。グラフや難しい分析なら、pandasを使いましょう。

## petlが合うとき

| 仕事 | 合うもの |
| :--- | :--- |
| CSVを直して、別のCSVやDBに入れる | petl |
| 使うメモリを少なくしたい | petl |
| 平均、グラフ、細かい分析 | pandas |
| 大きなデータを速く集計したい | PolarsかDuckDB |

## インストール

```sh
pip install petl
```

CSVとSQLiteだけなら、これで使えます。Excelなどは、別のライブラリも必要です。

## CSVを直して集計する

余分な空白と、値がない行があるCSVを直します。

```python
import petl as etl

rows = [
    ["date", "item", "price", "count"],
    ["2026-12-01", " apple ", "120", "3"],
    ["2026-12-01", "banana", "80", "5"],
    ["2026-12-02", "apple", "120", "2"],
    ["2026-12-02", "banana", "", "4"],
]
etl.tocsv(rows, "sales.csv", encoding="utf-8")

table = (
    etl.fromcsv("sales.csv", encoding="utf-8")
    .convert("item", "strip")
    .select(lambda row: row.price != "")
    .convert(("price", "count"), int)
    .addfield("total", lambda row: row.price * row["count"])
)

print(table.look())

summary = table.aggregate("item", sum, "total")
summary.tocsv("summary.csv", encoding="utf-8")
print(summary.look())
```

```text
+--------------+----------+-------+-------+-------+
| date         | item     | price | count | total |
+==============+==========+=======+=======+=======+
| '2026-12-01' | 'apple'  |   120 |     3 |   360 |
+--------------+----------+-------+-------+-------+
| '2026-12-01' | 'banana' |    80 |     5 |   400 |
+--------------+----------+-------+-------+-------+
| '2026-12-02' | 'apple'  |   120 |     2 |   240 |
+--------------+----------+-------+-------+-------+

+----------+-------+
| item     | value |
+==========+=======+
| 'apple'  |   600 |
+----------+-------+
| 'banana' |   400 |
+----------+-------+
```

| 部分 | すること |
| :--- | :--- |
| `fromcsv` | CSVを読む準備をする |
| `convert` | 値を変える |
| `select` | 必要な行だけ残す |
| `addfield` | 新しい列を足す |
| `aggregate` | 種類ごとに計算する |
| `tocsv` | CSVに書く |

**CSVから読んだ値は、最初は全部文字です。** 数字として計算する前に、`int` などに変えます。

`row.price` と書けますが、`count` だけは `row["count"]` と書きました。`count` は、行がもともと持つ機能の名前と同じだからです。

## まだ何も読んでいない？

`fromcsv` や `convert` を書いただけでは、処理は始まりません。`look()` や `tocsv()` で結果が必要になったとき、初めて動きます。

よい点は、大きなファイルでもメモリをあまり使わないことです。

注意する点もあります。**`look()` を何回も呼ぶと、毎回最初から読み直します。** 何度も使う小さな表は、`table = etl.wrap(list(table))` でメモリに入れておけます。

並べ替えや集計では、データを一度ためる必要があります。いつもメモリが少ないわけではありません。

## データベースに入れる

前の例で作った `summary.csv` を、SQLiteに入れます。

```python
import sqlite3

import petl as etl

table = etl.fromcsv("summary.csv", encoding="utf-8").convert("value", int)

with sqlite3.connect("shop.db") as connection:
    connection.execute("DROP TABLE IF EXISTS summary")
    connection.execute("CREATE TABLE summary (item TEXT, value INTEGER)")
    etl.todb(table, connection, "summary")
    print(connection.execute("SELECT * FROM summary").fetchall())
```

```text
[('apple', 600), ('banana', 400)]
```

`todb` は、**入れる前に、表の中の行を全部消します。** 今ある行を残して足したいときは、`appenddb` を使います。本番の表では、間違えないように気をつけてください。

## 2つの表をつなぎ、間違いを探す

```python
import petl as etl

items = [["id", "name"], [1, "apple"], [2, "banana"]]
orders = [["id", "count"], [1, 3], [1, 2], [3, 9]]

print(etl.join(orders, items, key="id"))
print(etl.antijoin(orders, items, key="id"))

problems = etl.validate(
    [["id", "price"], ["1", "120"], ["2", "abc"]],
    constraints=[dict(name="price_int", field="price", test=int)],
    header=("id", "price"),
)
print(problems.look())
```

```text
+----+-------+-------+
| id | count | name  |
+====+=======+=======+
|  1 |     3 | apple |
+----+-------+-------+
|  1 |     2 | apple |
+----+-------+-------+

+----+-------+
| id | count |
+====+=======+
|  3 |     9 |
+----+-------+

+-------------+-----+---------+-------+--------------+
| name        | row | field   | value | error        |
+=============+=====+=========+=======+==============+
| 'price_int' |   2 | 'price' | 'abc' | 'ValueError' |
+-------------+-----+---------+-------+--------------+
```

- `join`：同じ `id` の行をつなぐ
- `antijoin`：相手がいない行を探す
- `validate`：決まりに合わない値を探す

`antijoin` で出た `id` 3は、商品の表にない注文です。**移す前に、このような行がないか見る**と、後の失敗を減らせます。

`join` で文字の `"1"` と数字の `1` は、同じになりません。先に形をそろえます。

## よくある失敗

| 困ったこと | 見る所 |
| :--- | :--- |
| 足し算が文字のつながりになる | `convert("price", int)` を忘れていないか |
| `int` でエラー | 空の値や「1,200」のコンマ |
| 日本語が読めない | `encoding="cp932"` を試す |
| とても遅い | 同じ表を何度も読み直していないか |

「1,200」のような値は、`lambda v: int(v.replace(",", ""))` で直せます。

## よくある質問

### pandasの表に変えられますか？

`etl.todataframe(table)` で変えられます。直す所までpetlで行い、分析はpandasでする使い方もできます。

### 毎日自動で動かせますか？

petlに時間を決める機能はありません。cronやGitHub Actionsなどから、Pythonのファイルを動かします。

### 大きなデータでも使えますか？

メモリは助かりますが、1行ずつPythonで動かすので、速くはありません。急ぐならPolarsやDuckDBも試してください。

## まとめ

- petlは、表を直して移す仕事に向いている
- CSVの値は文字なので、数字に変える
- `todb` は、前の行を消してから入れる
- 移す前に `antijoin` と `validate` で確かめる

## 参考にした資料

- [petl公式ドキュメント](https://petl.readthedocs.io/)
- [petl（PyPI）](https://pypi.org/project/petl/)

※2026年12月に、Python 3.14で例を動かして確認しました。時間は、CPUを2つだけ使った私たちのMacでの結果です。
