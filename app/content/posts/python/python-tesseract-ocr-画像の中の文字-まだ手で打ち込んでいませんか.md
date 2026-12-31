---
category: python
cover: /static/images/covers/python-tesseract.png
date: 2025-12-26
hatena_path: /entry/2025/12/26/090000
slug: python-tesseract-ocr-画像の中の文字-まだ手で打ち込んでいませんか
summary: pytesseractは、無料の文字読み取りソフトTesseractをPythonから使うライブラリです。日本語の画像で実際に動かし、読み間違いの見つけ方と直し方を説明します。
title: pytesseractの使い方｜Pythonで日本語の画像を文字にする
description: pytesseractで日本語の画像を文字にする方法を、実際に動かしたコードで解説。Tesseractと日本語データの入れ方、読み間違いの見つけ方、画像を大きくして直す方法、よくあるエラーまで説明します。
seo_title: pytesseractの使い方｜Pythonで日本語の画像を文字にする
seo_description: pytesseractで日本語の画像を文字にする方法を、実際に動かしたコードで解説。Tesseractと日本語データの入れ方、読み間違いの見つけ方、画像を大きくして直す方法、よくあるエラーまで説明します。
---

pytesseractは、**無料の文字読み取りソフト「Tesseract」をPythonから使う**ライブラリです。画像の中の日本語や英語を、文字のデータに変えられます。

気をつけることは2つです。

- `pip` だけでは動きません。**Tesseract本体**と**日本語データ**も入れます。
- 読み間違いはあります。金額や名前は、人が確かめましょう。

## 準備する

### Mac

```sh
brew install tesseract tesseract-lang
pip install pytesseract pillow
```

### Ubuntu、Debian

```sh
sudo apt install tesseract-ocr tesseract-ocr-jpn
pip install pytesseract pillow
```

### Windows

[UB Mannheimの配布ページ](https://github.com/UB-Mannheim/tesseract/wiki)からインストーラーを入れます。途中の画面で、日本語（Japanese）のデータも選びます。その後で、次を動かします。

```sh
pip install pytesseract pillow
```

### 日本語が入ったか確かめる

```sh
tesseract --list-langs
```

一覧に `jpn` があれば準備は終わりです。

## 画像の文字を読む

次の4行を書いた画像 `sample.png` を用意しました。

```text
東京駅前カフェ
2026年12月31日
コーヒー 450円
Thank you
```

```python
from PIL import Image
import pytesseract

image = Image.open("sample.png")
text = pytesseract.image_to_string(image, lang="jpn+eng")
print(text)
```

`lang="jpn+eng"` は、日本語と英語の両方を読むという意味です。Tesseract 5.5.6での結果は次のとおりです。

```text
東京駅前カフェ
2026年12月31日
コーヒー 450%
Thank you
```

3行目の「450円」が「**450%**」になりました。このような間違いがあるので、金額はそのまま使わないでください。

## 画像を大きくして直す

小さい文字は、大きくすると正しく読めることがあります。

```python
from PIL import ImageOps

big = ImageOps.exif_transpose(image).convert("L")
big = big.resize((big.width * 2, big.height * 2))
print(pytesseract.image_to_string(big, lang="jpn+eng"))
```

```text
東京駅前カフェ
2026年12月31日
コーヒー 450円
Thank you
```

縦と横を2倍にしたら、「450円」と読めました。どの画像でも直るわけではないので、結果を見比べて決めましょう。

## 自信がない文字を見つける

`image_to_data()` を使うと、文字ごとの信頼度が分かります。100に近いほど、自信があります。

```python
from pytesseract import Output

data = pytesseract.image_to_data(
    image, lang="jpn+eng", output_type=Output.DICT
)

for word, score in zip(data["text"], data["conf"]):
    if word.strip():
        mark = " ← 目で確認" if float(score) < 80 else ""
        print(f"{float(score):.0f} {word}{mark}")
```

結果の一部です。

```text
96 コー
96 ヒー
73 450% ← 目で確認
92 Thank
93 you
```

間違えた「450%」だけ、信頼度が低くなりました。80は例です。信頼度が高くても間違うことはあるので、大事な数字は必ず見ましょう。

## 数字だけを読む

電話番号のように使う文字が決まっているなら、先に教えます。

```python
number = Image.open("number.png")
config = "--psm 7 -c tessedit_char_whitelist=0123456789-"
print(pytesseract.image_to_string(number, config=config).strip())
```

```text
03-1234-5678
```

`--psm` は、文字の並び方を伝える設定です。

| 設定 | 使う画像 |
| :--- | :--- |
| `--psm 3` | 普通のページ（最初の設定） |
| `--psm 6` | 1つのまとまった文章 |
| `--psm 7` | 1行だけ |
| `--psm 11` | 文字があちこちにある |

## たくさんの画像を読む

`images` フォルダのPNG画像を読み、同じ名前のテキストファイルに保存します。

```python
from pathlib import Path

for path in sorted(Path("images").glob("*.png")):
    with Image.open(path) as page:
        result = pytesseract.image_to_string(page, lang="jpn+eng")
    path.with_suffix(".txt").write_text(result, encoding="utf-8")
    print(path.name, "を読みました")
```

同じ名前の `.txt` があると上書きします。大事なファイルがないフォルダで試してください。

## よくあるエラー

### TesseractNotFoundError

Tesseract本体が見つかりません。インストールしたか確かめます。Windowsでは、場所を書くと動くことがあります。

```python
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
```

### Error opening data file

使いたい言語のデータがありません。`tesseract --list-langs` に `jpn` があるか確かめます。

### 文字がほとんど読めない

- 影や傾きが少ない写真に撮り直す
- 文字の部分だけを切り取る
- 画像を大きくする
- `--psm` を画像に合わせる

## EasyOCRとどちらを選ぶ？

| 項目 | pytesseract | EasyOCR |
| :--- | :--- | :--- |
| 準備 | 本体を別に入れる | pipで入る |
| 大きさ | 軽い | PyTorchが必要 |
| 同じ画像での間違い | 「円」を「%」 | 「カ」を漢字の「力」 |

どちらも1か所ずつ間違えました。1枚の結果だけでは、どちらが正確とは言えません。自分の画像で両方を試しましょう。使い方は[EasyOCRの記事](/blog/python-easyocr-画像の文字起こし-まだ手作業で消耗してる)で説明しています。

## よくある質問

### 手書きの文字も読めますか？

手書きには向いていません。印刷された文字に使いましょう。

### 縦書きも読めますか？

縦書き用の `jpn_vert` があります。`lang="jpn_vert"` と `--psm 5` を試してください。

### PDFも読めますか？

直接は読めません。先にページを画像に変えます。文字を選べるPDFなら、OCRを使わずに取り出すほうが正確です。

### 料金はかかりますか？

どちらも無料です。画像は自分のパソコンの中で読みます。

## まとめ

- Tesseract本体と日本語データを入れる
- 読めないときは、まず画像を大きくする
- 信頼度と人の目で、大事な文字を確かめる

## 参考にした資料

- [Tesseract（GitHub）](https://github.com/tesseract-ocr/tesseract)
- [pytesseract（GitHub）](https://github.com/madmaze/pytesseract)
- [Tesseract公式：きれいに読むための方法](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
