---
category: python
cover: /static/images/covers/python-xlsxwriter.png
date: 2025-10-21
hatena_path: /entry/2025/10/21/101204
slug: excel自動化の魔法-python-xlsxwriter入門
summary: XlsxWriterは、Pythonで新しいExcelファイルを作るライブラリです。表、書式、グラフ、入力の選択肢、pandasとの使い方を、動かしたコードで説明します。
title: Python XlsxWriterの使い方｜Excelの作成・書式・グラフを自動化
description: Python XlsxWriterの使い方を、実際に動かしたコードで解説。Excelの作成、日付とお金の書式、計算式、グラフ、条件付き書式、選択リスト、pandasとの連携、openpyxlとの違いまで説明します。
seo_title: Python XlsxWriterの使い方｜Excelの作成・書式・グラフを自動化
seo_description: Python XlsxWriterの使い方を、実際に動かしたコードで解説。Excelの作成、日付とお金の書式、計算式、グラフ、条件付き書式、選択リスト、pandasとの連携、openpyxlとの違いまで説明します。
---

XlsxWriterは、**新しいExcelファイルを、書式やグラフ付きで作る**ためのPythonライブラリです。毎月同じ形の報告書を作る仕事に向いています。

ただし、**今あるExcelファイルを読んだり変えたりすることはできません**。その場合は[openpyxl](/blog/python-excel-automation-with-openpyxl)を使いましょう。

## XlsxWriterとopenpyxlの違い

| 作業 | XlsxWriter | openpyxl |
| :--- | :--- | :--- |
| 新しく作る | できる | できる |
| 今あるファイルを変える | できない | できる |
| 書式やグラフ | とても多い | 基本的なもの |

## インストール

```sh
pip install xlsxwriter
```

この記事では、XlsxWriter 3.3.7で確認しました。

## 売上の報告書を作る

表、計算式、書式、グラフを1つのファイルに入れます。

```python
from datetime import date
import xlsxwriter

rows = [
    (date(2026, 12, 1), "ノート", 200, 15),
    (date(2026, 12, 2), "ペン", 120, 30),
    (date(2026, 12, 3), "ファイル", 350, 8),
]

with xlsxwriter.Workbook("report.xlsx") as book:
    sheet = book.add_worksheet("売上")

    head = book.add_format({"bold": True, "bg_color": "#4F6D5A", "font_color": "white", "align": "center"})
    yen = book.add_format({"num_format": "¥#,##0"})
    day = book.add_format({"num_format": "yyyy/mm/dd"})

    sheet.write_row(0, 0, ["日付", "商品", "単価", "個数", "合計"], head)
    for r, (d, name, price, count) in enumerate(rows, start=1):
        sheet.write_datetime(r, 0, d, day)
        sheet.write_string(r, 1, name)
        sheet.write_number(r, 2, price, yen)
        sheet.write_number(r, 3, count)
        sheet.write_formula(r, 4, f"=C{r + 1}*D{r + 1}", yen, price * count)

    last = len(rows)
    sheet.set_column("A:A", 12)
    sheet.set_column("B:B", 14)
    sheet.freeze_panes(1, 0)
    sheet.autofilter(0, 0, last, 4)

    chart = book.add_chart({"type": "column"})
    chart.add_series({
        "name": "合計",
        "categories": ["売上", 1, 1, last, 1],
        "values": ["売上", 1, 4, last, 4],
    })
    chart.set_title({"name": "商品の売上"})
    chart.set_legend({"none": True})
    sheet.insert_chart("G2", chart)

print("report.xlsxを作りました")
```

同じフォルダに `report.xlsx` ができます。`with` を使うと、最後に自動で保存されます。

### 大切なところ

- **行と列は0から数える**：`sheet.write(0, 0, ...)` はA1です
- **計算式の中は1から数える**：Excelの書き方なので `=C2*D2` となります
- **書式は先に作る**：`add_format()` で作り、書くときに渡します
- **日付は日付として書く**：`write_datetime()` と日付の書式を一緒に使います

### 計算式の最後にある `price * count` は何？

XlsxWriterは、Excelの計算をしません。Excelで開くと、ふつうは自動で計算されます。

しかし、スマートフォンの表示アプリなどでは、答えが0に見えることがあります。Pythonで計算した答えを一緒に入れておくと、その場合も表示しやすくなります。

## 色のルールと、選ぶだけの欄を作る

```python
with xlsxwriter.Workbook("rules.xlsx") as book:
    sheet = book.add_worksheet()
    red = book.add_format({"bg_color": "#F8CBAD"})

    sheet.write_column("A1", [5, 12, 8, 20])
    sheet.conditional_format("A1:A4", {"type": "cell", "criteria": "<", "value": 10, "format": red})
    sheet.data_validation("C1", {"validate": "list", "source": ["未対応", "対応中", "完了"]})
```

A列では、10より小さい数に色が付きます。C1では、3つの中から選べます。

## pandasの表をきれいに保存する

```python
import pandas as pd

df = pd.DataFrame({"商品": ["ノート", "ペン"], "売上": [3000, 3600]})

with pd.ExcelWriter("from_pandas.xlsx", engine="xlsxwriter") as writer:
    df.to_excel(writer, sheet_name="売上", index=False)
    yen = writer.book.add_format({"num_format": "¥#,##0"})
    writer.sheets["売上"].set_column("B:B", 12, yen)
```

集計はpandas、見た目はXlsxWriter、という分け方です。`pip install pandas` も必要です。

## よくある問題

### ファイルができない、壊れている

`with` を使わない場合は、最後に `book.close()` が必要です。忘れると、ファイルが正しく保存されません。

### 保存するときにエラーが出る

Windowsでは、同じ名前のファイルをExcelで開いていることが多いです。Excelを閉じてから、もう一度動かします。

### 列に「#####」と出る

列の幅が足りません。`set_column()` で広げます。`sheet.autofit()` を使うと、中身からだいたいの幅を決めてくれます。

### `001` が `1` になる

番号や郵便番号は、`write_string()` で文字として書きます。

### お客様が入力した文字を書くとき

`=` で始まる文字を `write()` で書くと、計算式になります。外から来た文字は、`write_string()` で書くと安全です。

## よくある質問

### Excelがなくても使えますか？

作るだけなら、Excelは必要ありません。

### とても大きな表も作れますか？

`Workbook("big.xlsx", {"constant_memory": True})` にすると、メモリを減らせます。この場合は、上の行から順番に書く必要があります。

### 画像を入れられますか？

`sheet.insert_image("A1", "logo.png")` で入れられます。

### マクロを作れますか？

新しくマクロを書くことはできません。別のファイルから取り出したマクロを付ける方法はありますが、最初は使わないほうが簡単です。

## まとめ

**新しい報告書を作るならXlsxWriter、今あるファイルを直すならopenpyxl**です。まず上のコードの `rows` を自分のデータに変え、Excelで開いて確かめましょう。

## 参考にした資料

- [XlsxWriter公式：はじめ方（英語）](https://xlsxwriter.readthedocs.io/getting_started.html)
- [XlsxWriter公式：計算式の扱い（英語）](https://xlsxwriter.readthedocs.io/working_with_formulas.html)
- [XlsxWriter公式：pandasとの使い方（英語）](https://xlsxwriter.readthedocs.io/working_with_pandas.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
