---
category: python
cover: /static/images/covers/xlwt-xls.png
date: 2025-03-28
hatena_path: /entry/2025/03/28/090040
slug: xlwt-ライブラリの基本的な使い方と書式設定
summary: Python の xlwt ライブラリは、Excel 2003 形式（.xls）のファイルを書き込むための専用ライブラリです。openpyxl が
  .xlsx に対応しているのに対し、xlwt は .xls を対象としています。本記事では xlwt の基本的な使い方と書式設定の方法などを紹介します。
title: xlwt ライブラリの基本的な使い方と書式設定
---

xlwtは、**古いExcelの形（`.xls`）を作る**Pythonライブラリです。

今のExcelの形（`.xlsx`）は作れません。最後の版は2017年のものです。**新しく作るなら、openpyxlを使ってください。** この記事では、`.xls` がどうしても必要な人の書き方と、`.xlsx` に変える方法を説明します。

## どれを使う？

| したいこと | 使うもの |
| :--- | :--- |
| `.xlsx` を読む、書く | openpyxl |
| 飾りやグラフの多い `.xlsx` を新しく作る | XlsxWriter |
| 表のデータを `.xlsx` にする | pandas |
| 古いシステムに `.xls` を渡す | xlwt |
| `.xls` を読む | python-calamine、xlrd |

## xlwtで .xls を作る

```sh
pip install xlwt
```

```python
from datetime import date

import xlwt

book = xlwt.Workbook(encoding="utf-8")
sheet = book.add_sheet("売上")

header = xlwt.easyxf(
    "font: bold on, colour white;"
    "pattern: pattern solid, fore_colour dark_blue;"
    "align: horiz center;"
    "borders: bottom thin"
)
money = xlwt.easyxf(num_format_str="#,##0")
day = xlwt.easyxf(num_format_str="YYYY-MM-DD")

for column, name in enumerate(["日付", "品名", "金額"]):
    sheet.write(0, column, name, header)

rows = [(date(2026, 12, 1), "りんご", 1200), (date(2026, 12, 2), "みかん", 800)]
for number, (when, item, price) in enumerate(rows, start=1):
    sheet.write(number, 0, when, day)
    sheet.write(number, 1, item)
    sheet.write(number, 2, price, money)

sheet.write(3, 1, "合計")
sheet.write(3, 2, xlwt.Formula("SUM(C2:C3)"), money)

sheet.col(0).width = 256 * 14
sheet.col(1).width = 256 * 16
sheet.set_panes_frozen(True)
sheet.set_horz_split_pos(1)

book.save("sales.xls")
```

| 書き方 | すること |
| :--- | :--- |
| `add_sheet` | シートを作る |
| `write(行, 列, 値, 形)` | 値を入れる。番号は0から |
| `easyxf` | 太字、色、線などを決める |
| `num_format_str` | 数字や日付の見せ方 |
| `Formula` | 計算の式を入れる |
| `col(0).width` | 列の幅。1文字が約256 |

形（`easyxf`）は、**先に1回だけ作り、何度も使います。** 1つのセルごとに作ると、多くなりすぎて `More than 4094 XFs (styles)` というエラーになります。

## openpyxlで同じ .xlsx を作る

```sh
pip install openpyxl
```

```python
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

book = Workbook()
sheet = book.active
sheet.title = "売上"

sheet.append(["日付", "品名", "金額"])
sheet.append([date(2026, 12, 1), "りんご", 1200])
sheet.append([date(2026, 12, 2), "みかん", 800])
sheet.append([None, "合計", "=SUM(C2:C3)"])

for cell in sheet[1]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F3864")
    cell.alignment = Alignment(horizontal="center")

for row in range(2, 5):
    sheet.cell(row, 1).number_format = "yyyy-mm-dd"
    sheet.cell(row, 3).number_format = "#,##0"

sheet.column_dimensions["A"].width = 14
sheet.column_dimensions["B"].width = 16
sheet.freeze_panes = "A2"

book.save("sales.xlsx")
```

番号の数え方が違います。**xlwtは0から、openpyxlは1から**です。書き換えるときに間違えやすい所です。

## .xls を .xlsx に変える

値だけでよいなら、pandasで変えられます。

```sh
pip install pandas openpyxl python-calamine
```

```python
import pandas as pd

sheets = pd.read_excel("sales.xls", sheet_name=None, engine="calamine")

with pd.ExcelWriter("converted.xlsx", engine="openpyxl") as writer:
    for name, frame in sheets.items():
        frame.to_excel(writer, sheet_name=name, index=False)

print(sheets["売上"])
```

```text
          日付   品名      金額
0 2026-12-01  りんご  1200.0
1 2026-12-02  みかん   800.0
2        NaT   合計     NaN
```

**合計が `NaN` になりました。** xlwtは式を書くだけで、計算の答えは入れないからです。Excelで一度開いて保存すると、答えも入ります。

この方法では、色、線、列の幅、式はなくなります。見た目も残したいなら、ExcelかLibreOfficeで開き、`.xlsx` で保存し直します。

pandas 3では、`engine="xlrd"` に「これからなくなる」という注意が出ます。今から書くなら `calamine` を使いましょう。

## .xls の限界

- 1つのシートは65,536行、256列まで
- 形の種類は約4,000まで
- 同じセルに2回書くと、エラーになる

65,537行目に書くと、`row index was 65536, not allowed by .xls format` と出ます。

同じセルに書き直したいときは、`add_sheet("売上", cell_overwrite_ok=True)` にします。でも、間違いに気づきにくくなるので、値を先に決めてから書くほうが安全です。

## よくあるエラー

| 困ったこと | 直し方 |
| :--- | :--- |
| `.xlsx` で保存したら開けない | 名前を変えても中は `.xls`。openpyxlで作る |
| `Attempt to overwrite cell` | 同じ場所に2回書いていないか見る |
| 日付が数字に見える | `num_format_str="YYYY-MM-DD"` を付ける |
| 今あるファイルを直したい | xlwtではできない。openpyxlを使う |

## よくある質問

### xlwtはPython 3.14で動きますか？

この記事の例は動きました。でも、更新は止まっているので、これからのPythonで動くとは限りません。

### グラフや写真を入れられますか？

グラフは作れません。写真もBMPだけです。グラフが必要ならXlsxWriterかopenpyxlを使います。

### マクロは残りますか？

xlwtは新しいファイルを作るだけなので、マクロは扱えません。

## まとめ

- xlwtは、古い `.xls` を作るためのもの
- 新しく作るなら、openpyxlで `.xlsx` にする
- 番号は、xlwtが0から、openpyxlが1から
- 式の答えは、Excelで開くまで入らない

## 参考にした資料

- [xlwt公式ドキュメント](https://xlwt.readthedocs.io/)
- [openpyxl公式ドキュメント](https://openpyxl.readthedocs.io/)
- [Microsoft公式：Excelの上限](https://support.microsoft.com/ja-jp/office/excel-specifications-and-limits-1672b34d-7043-467e-8e27-269d656771c3)

※2026年12月に、Python 3.14で例を動かして確認しました。
