---
category: python
cover: /static/images/covers/python-easyocr.png
date: 2025-12-29
hatena_path: /entry/2025/12/29/090000_1
slug: python-easyocr-画像の文字起こし-まだ手作業で消耗してる
summary: EasyOCRは、画像の中の文字を取り出せるPythonライブラリです。日本語の画像で実際に動かし、読み間違いの見つけ方とCSVへの保存まで説明します。
title: EasyOCRの使い方｜Pythonで日本語の画像から文字を読み取る
description: EasyOCRで日本語の画像から文字を読み取る方法を、実際に動かしたコードで解説。インストール、信頼度の見方、複数の画像をCSVに保存する例、読み間違いを減らす方法、手書き文字の注意まで説明します。
seo_title: EasyOCRの使い方｜Pythonで日本語の画像から文字を読み取る
seo_description: EasyOCRで日本語の画像から文字を読み取る方法を、実際に動かしたコードで解説。インストール、信頼度の見方、複数の画像をCSVに保存する例、読み間違いを減らす方法、手書き文字の注意まで説明します。
---

EasyOCRは、**画像の中の文字を取り出す**Pythonライブラリです。日本語と英語が混ざった画像も読めます。

印刷された文字や画面の文字に向いています。ただし、**読み間違いはあります**。金額や名前は、人が確かめる前提で使いましょう。

## EasyOCRでできること

| 項目 | 内容 |
| :--- | :--- |
| 言語 | 日本語、英語など80以上 |
| 取り出せるもの | 文字、場所、信頼度 |
| GPU | なくても動く |
| 手書き | 公式の説明では、まだこれからの機能 |

「手書きも読める」と書いた記事もありますが、公式ページでは手書きへの対応は今後の予定になっています。手書きの書類には、別のサービスも試してください。

## インストール

```sh
pip install easyocr
```

PyTorchなどの大きなライブラリも一緒に入ります。専用の仮想環境を作ると、ほかのプログラムに影響しません。

初めて動かすときは、文字を読むためのモデルも自動でダウンロードします。日本語と英語では、合わせて約100MBでした。2回目からは、保存したモデルを使います。

## 画像の文字を読む

次の4行を書いた画像 `sample.png` を用意しました。

```text
東京駅前カフェ
2026年12月31日
コーヒー 450円
Thank you
```

```python
import easyocr

reader = easyocr.Reader(["ja", "en"], gpu=False)
results = reader.readtext("sample.png")

for box, text, score in results:
    print(f"{score:.2f} {text}")
```

結果は次のとおりです。

```text
0.61 東京駅前力フェ
0.99 2026年12月31日
0.95 コーヒー 450円
0.95 Thank you
```

左の数字は**信頼度**です。1に近いほど、EasyOCRが自信を持っています。

よく見ると、1行目の「カフェ」の「カ」が、漢字の「力（ちから）」になっています。形がほとんど同じなので、間違えました。信頼度も0.61と低めです。

`Reader` を作るときにモデルを読み込むので、時間がかかります。画像ごとに作らず、**1回だけ作って使い回しましょう**。

## 自信がない文字に印を付ける

信頼度が低い行だけ、人が確かめる方法です。

```python
MIN_SCORE = 0.7

for box, text, score in results:
    mark = "" if score >= MIN_SCORE else " ← 目で確認"
    print(text + mark)
```

```text
東京駅前力フェ ← 目で確認
2026年12月31日
コーヒー 450円
Thank you
```

信頼度が高くても、間違うことはあります。0.7は例です。自分の画像を何枚か試して、ちょうどよい数字を決めてください。

## 文字だけ取り出す

場所や信頼度がいらないなら、`detail=0` を付けます。

```python
lines = reader.readtext("sample.png", detail=0)
print("\n".join(lines))
```

## 複数の画像をCSVに保存する

`images` フォルダにあるPNG画像をすべて読み、Excelで開けるCSVにします。

```python
import csv
from pathlib import Path

with open("result.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["ファイル", "文字", "信頼度"])
    for path in sorted(Path("images").glob("*.png")):
        for box, text, score in reader.readtext(str(path)):
            writer.writerow([path.name, text, round(float(score), 2)])

print("result.csvを作りました")
```

`utf-8-sig` にすると、Excelで日本語が文字化けしにくくなります。

## うまく読めないとき

### 画像を大きくして、白黒にする

小さい文字は、大きくすると読めることがあります。スマートフォンの写真は、向きも直します。

```python
from PIL import Image, ImageOps

image = ImageOps.exif_transpose(Image.open("sample.png"))
image = image.convert("L")
image = image.resize((image.width * 2, image.height * 2))
image.save("sample_big.png")

print(reader.readtext("sample_big.png", detail=0))
```

いつも良くなるとは限りません。今回の画像では「カ」の間違いは直りませんでした。元の画像と結果を比べてください。

### 使う文字を決める

電話番号や数字だけの画像なら、`allowlist` で使う文字を決められます。

```python
digits = reader.readtext("number.png", detail=0, allowlist="0123456789-")
print(digits)
```

```text
['03-1234-5678']
```

### 写真を撮り直す

- 書類を真上から撮る
- 影と光の反射を減らす
- 文字にピントを合わせる
- いらない部分を切り取る

プログラムで直すより、撮り直すほうが早いことも多いです。

## よくある質問

### GPUは必要ですか？

いいえ。`gpu=False` で動きます。画像がとても多いときは、GPUがあると速くなります。

### PDFも読めますか？

直接は読めません。先にPDFのページを画像に変えます。文字を選べるPDFなら、OCRを使わずに文字を取り出すほうが正確です。

### 画像は外に送られますか？

文字を読む処理は、自分のパソコンの中で行います。最初のモデルのダウンロードにはインターネットが必要です。

### 料金はかかりますか？

ライブラリは無料で使えます。ライセンスはApache License 2.0です。

## まとめ

- 印刷された日本語と英語を読むときに便利
- `Reader` は1回だけ作る
- 信頼度が低い行と、大事な数字は人が確かめる
- 手書きにはまだ向いていない

## 参考にした資料

- [EasyOCR（GitHub）](https://github.com/JaidedAI/EasyOCR)
- [EasyOCR公式の説明](https://www.jaided.ai/easyocr/documentation/)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
