---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250909185612.png
date: 2025-10-20
hatena_path: /entry/2025/10/20/104658
slug: python-excel-automation-with-openpyxl
summary: openpyxlは、PythonでExcelファイルを読み書きするライブラリです。表の作成、変更、色、グラフ、複数ファイルのまとめ方を、動かしたコードで説明します。
title: openpyxlの使い方｜PythonでExcelを読み書き・書式設定・グラフ作成
description: openpyxlの使い方を、実際に動かしたPythonコードで解説。Excelの作成、読み込み、変更、書式、グラフ、条件付き書式、複数ファイルの集計、計算式がNoneになる理由まで説明します。
seo_description: openpyxlの使い方を、実際に動かしたPythonコードで解説。Excelの作成、読み込み、変更、書式、グラフ、条件付き書式、複数ファイルの集計、計算式がNoneになる理由まで説明します。
seo_title: openpyxlの使い方｜PythonでExcelを読み書き・書式設定・グラフ作成
---

openpyxlは、**PythonでExcelファイル（.xlsx）を読み、書き、変える**ためのライブラリです。Excelがないパソコンでも使えます。

初めて使うときは、**元のファイルに上書きせず、別の名前で保存**しましょう。openpyxlで開いて保存すると、図形などが消えることがあるからです。

## できること・できないこと

| 作業 | openpyxl |
| :--- | :--- |
| 表を作る、値を変える | できる |
| 色、幅、グラフを付ける | できる |
| 計算式を書く | できる |
| 計算式の答えを計算する | できない（Excelで開くと計算される） |
| 古い `.xls` を開く | できない |
| マクロを動かす | できない |

## インストール

```sh
pip install openpyxl
```

この記事では、openpyxl 3.1.5で確認しました。

## 新しいExcelファイルを作る

```python
from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.title = "売上"

ws.append(["商品", "単価", "個数", "合計"])
ws.append(["ノート", 200, 15, "=B2*C2"])
ws.append(["ペン", 120, 30, "=B3*C3"])
ws.append(["ファイル", 350, 8, "=B4*C4"])

wb.save("sales.xlsx")
```

同じフォルダに `sales.xlsx` ができます。`append()` は、一番下に1行を足します。

## ファイルを読む

```python
from openpyxl import load_workbook

wb = load_workbook("sales.xlsx")
ws = wb["売上"]

for name, price, count in ws.iter_rows(min_row=2, max_col=3, values_only=True):
    print(name, price * count)
```

```text
ノート 3000
ペン 3600
ファイル 2800
```

`min_row=2` で見出しを飛ばし、`values_only=True` で値だけを取ります。

## 値を変えて、別の名前で保存する

```python
ws["C2"] = 20                      # セルの値を変える
ws.append(["消しゴム", 100, 25, "=B5*C5"])  # 最後に1行足す

wb.save("sales_new.xlsx")          # 別の名前で保存する
```

次の例は、この `wb` と `ws` を続けて使います。

## 見やすい表にする

```python
from openpyxl.styles import Alignment, Font, PatternFill

for cell in ws[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="4F6D5A")
    cell.alignment = Alignment(horizontal="center")

for row in ws["B2:D5"]:
    for cell in row:
        cell.number_format = "#,##0"

ws.column_dimensions["A"].width = 16
ws.freeze_panes = "A2"             # 1行目を固定する
wb.save("sales_new.xlsx")
```

`#,##0` は、1000を「1,000」と見せる設定です。値そのものは変わりません。

## 棒グラフを付ける

```python
from openpyxl.chart import BarChart, Reference

chart = BarChart()
chart.title = "商品の個数"
chart.add_data(Reference(ws, min_col=3, min_row=1, max_row=5), titles_from_data=True)
chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=5))
ws.add_chart(chart, "F2")
wb.save("sales_new.xlsx")
```

`F2` は、グラフを置く場所です。`max_row=5` は、データの最後の行に合わせて変えましょう。

## 10より小さい数に色を付ける

```python
from openpyxl.formatting.rule import CellIsRule

red = PatternFill("solid", bgColor="F8CBAD")
ws.conditional_formatting.add("C2:C5", CellIsRule(operator="lessThan", formula=["10"], fill=red))
wb.save("sales_new.xlsx")
```

後でExcelの値を変えると、色も自動で変わります。

## 複数のExcelを1つにまとめる

毎月のファイルを集める作業は、自動にすると便利です。次のコードは、練習用のファイルも作るので、そのまま動きます。

```python
from pathlib import Path
from openpyxl import Workbook, load_workbook

# 練習用のファイルを2つ作る
folder = Path("reports")
folder.mkdir(exist_ok=True)
for month, amount in [("01", 5000), ("02", 7200)]:
    sample = Workbook()
    sample.active.append(["月", "売上"])
    sample.active.append([month, amount])
    sample.save(folder / f"2026-{month}.xlsx")

# 全部のファイルを1つにまとめる
result = Workbook()
out = result.active
out.append(["ファイル", "月", "売上"])
for path in sorted(folder.glob("*.xlsx")):
    book = load_workbook(path, read_only=True, data_only=True)
    for row in book.active.iter_rows(min_row=2, values_only=True):
        out.append([path.name, *row])
    book.close()
result.save("summary.xlsx")
print(out.max_row - 1, "行をまとめました")
```

```text
2 行をまとめました
```

自分のファイルで使うときは、「練習用のファイルを作る」部分を消し、フォルダの名前を変えます。**列の順番が全部同じか**を先に確かめてください。

## よくある問題

### 計算式の答えが `None` になる

openpyxlは計算をしません。`data_only=True` で読めるのは、**Excelが最後に保存した答え**です。openpyxlで作っただけのファイルには答えがないので、`None` になります。

Excelで一度開いて保存するか、Pythonで計算しましょう。また、`data_only=True` で開いたファイルを保存すると、計算式が消えます。上書きしないでください。

### 保存すると `PermissionError` が出る

Windowsでは、同じファイルをExcelで開いていることが多いです。Excelを閉じて、もう一度動かしましょう。

### マクロのあるファイルを保存したい

`.xlsm` は、`load_workbook("file.xlsm", keep_vba=True)` で開き、同じ `.xlsm` で保存します。マクロを残すだけで、中身を変えたり動かしたりはできません。

### 図形が消えた

openpyxlは、Excelの中の全部を読めるわけではありません。図形があるファイルは、必ずコピーで試してください。

### 大きなファイルが遅い

読むだけなら `read_only=True`、新しく書くだけなら `Workbook(write_only=True)` を使うと、メモリを減らせます。

## よくある質問

### pandasとどちらを使いますか？

数字の集計が中心ならpandas、色や列の幅など見た目も変えるならopenpyxlが便利です。pandasで集計し、openpyxlで整えることもできます。

### XlsxWriterとの違いは？

[XlsxWriter](/blog/excel自動化の魔法-python-xlsxwriter入門)は、新しいファイルを作るためのライブラリです。今あるファイルを読んで変えるなら、openpyxlを使います。

## まとめ

**開く、変える、別の名前で保存する**が基本です。まずコピーしたファイルで1つの作業を自動にし、結果をExcelで開いて確かめましょう。

## 参考にした資料

- [openpyxl公式：チュートリアル（英語）](https://openpyxl.readthedocs.io/en/stable/tutorial.html)
- [openpyxl公式：トップページ（英語）](https://openpyxl.readthedocs.io/en/stable/)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
