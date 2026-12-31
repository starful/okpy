---
category: python
cover: /static/images/covers/python-nltk.png
date: 2025-11-25
hatena_path: /entry/2025/11/25/090000_1
slug: pythonでテキスト分析-まだ正規表現と格闘していませんか-nltkがその悩みを解決します
summary: NLTKは、英語の文章を分けたり数えたりするPythonライブラリです。必要なデータの入れ方、よく出る言葉、品詞、日本語で使うときの方法を、動かしたコードで説明します。
title: Pythonでテキスト分析、まだ正規表現と格闘していませんか？NLTKがその悩みを解決します！
description: NLTKの使い方を、実際に動かしたPythonコードで解説。必要なデータのダウンロード、単語の分割、出現回数、品詞、語の形をそろえる方法、LookupErrorの直し方、日本語の扱いまで説明します。
seo_description: NLTKの使い方を、実際に動かしたPythonコードで解説。必要なデータのダウンロード、単語の分割、出現回数、品詞、語の形をそろえる方法、LookupErrorの直し方、日本語の扱いまで説明します。
---

NLTKは、**文章を単語に分け、数えたり調べたりする**ためのPythonライブラリです。言葉の分析を学ぶ人に向いています。

中心は英語です。**日本語はそのままではうまく単語に分けられない**ので、Janomeなど日本語用の道具を一緒に使いましょう。

## NLTKでできること

- 文や単語に分ける
- `the` や `is` など、分析で外したい言葉を除く
- よく出る言葉を数える
- 名詞や動詞などの種類を調べる
- `studies` を `study` のような元の形にする

メールアドレスのように、形が決まったものを探すなら、正規表現のほうが簡単です。NLTKは、正規表現の代わりではなく、**単語の意味や種類を見る**ときに使います。

## インストール

```sh
pip install nltk
```

この記事では、NLTK 3.10.4で確認しました。本体のほかに、辞書などのデータも必要です。最初に1回だけ、次のコードを動かします。

```python
import nltk

for name in [
    "punkt_tab",
    "stopwords",
    "averaged_perceptron_tagger_eng",
    "wordnet",
]:
    nltk.download(name, quiet=True)
```

## 文と単語に分ける

```python
from nltk.tokenize import sent_tokenize, word_tokenize

text = "The students are reading books. They enjoy reading new stories, and books help them learn."

print(sent_tokenize(text))
words = word_tokenize(text.lower())
print(words[:8])
```

```text
['The students are reading books.', 'They enjoy reading new stories, and books help them learn.']
['the', 'students', 'are', 'reading', 'books', '.', 'they', 'enjoy']
```

`lower()` で小文字にすると、`The` と `the` を同じ言葉として数えられます。

## 分析に使わない言葉を外す

```python
from nltk.corpus import stopwords

stop_words = set(stopwords.words("english"))
content = [w for w in words if w.isalpha() and w not in stop_words]
print(content)
```

```text
['students', 'reading', 'books', 'enjoy', 'reading', 'new', 'stories', 'books', 'help', 'learn']
```

この一覧には `not` も入っています。「良い」と「良くない」を分けたいときは、`not` を外さないようにしましょう。

## よく出る言葉を数える

```python
from nltk import FreqDist

freq = FreqDist(content)
print(freq.most_common(3))
```

```text
[('reading', 2), ('books', 2), ('students', 1)]
```

## 単語の種類を調べる

```python
print(nltk.pos_tag(word_tokenize("The students are reading books.")))
```

```text
[('The', 'DT'), ('students', 'NNS'), ('are', 'VBP'), ('reading', 'VBG'), ('books', 'NNS'), ('.', '.')]
```

`NNS` は複数の名詞、`VBG` は `-ing` の形の動詞です。前後の言葉も見て決めるので、**いらない言葉を外す前の文**を入れましょう。

## 単語の形をそろえる

```python
from nltk.stem import PorterStemmer, WordNetLemmatizer

stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()
for w, pos in [("studies", "n"), ("reading", "v"), ("better", "a")]:
    print(w, "|", stemmer.stem(w), "|", lemmatizer.lemmatize(w, pos=pos))
```

```text
studies | studi | study
reading | read | read
better | better | good
```

| 方法 | 特徴 |
| :--- | :--- |
| `PorterStemmer` | 決まりで後ろを切る。辞書にない形になることがある |
| `WordNetLemmatizer` | 辞書の形にする。単語の種類を教えると正しくなりやすい |

`pos="v"` は動詞、`"n"` は名詞、`"a"` は形容詞です。

## となり合う言葉を取り出す

```python
from nltk.util import ngrams

print(list(ngrams(["python", "text", "analysis", "guide"], 2)))
```

```text
[('python', 'text'), ('text', 'analysis'), ('analysis', 'guide')]
```

「text analysis」のように、2つで意味がある言葉を探すときに使います。

## 日本語の文章を調べる

日本語は単語の間に空白がないので、Janomeで分けます。

```sh
pip install janome
```

```python
from collections import Counter
from janome.tokenizer import Tokenizer

text = "東京でおいしいラーメンを食べた。ラーメンの店は駅の近くにある。"
t = Tokenizer()
nouns = [
    token.surface
    for token in t.tokenize(text)
    if token.part_of_speech.startswith("名詞,一般")
]
print(nouns)
print(Counter(nouns).most_common(1))
```

```text
['ラーメン', 'ラーメン', '店', '駅']
[('ラーメン', 2)]
```

「東京」は場所の名前として別の種類になるので、この例には入りません。`startswith("名詞")` に変えると、名詞を広く取れます。

## よくあるエラー

### `LookupError: Resource ... not found`

必要なデータが入っていません。エラーの中に出ている名前を使い、`nltk.download("名前")` を動かします。

昔の記事では `punkt` や `averaged_perceptron_tagger` と書かれていますが、今のバージョンでは **`punkt_tab`** と **`averaged_perceptron_tagger_eng`** を使います。

### 会社のネットワークでダウンロードできない

公式ページに、手でデータを置く方法があります。会社のルールも確認してください。

## よくある質問

### spaCyとどちらが良いですか？

基本を学び、いろいろな方法を試すならNLTKが向いています。たくさんの文章から人名や地名を見つける仕事なら、[spaCy](/blog/python-spacy-大量のテキストデータ-まだ手作業で読んでいませんか)も試しましょう。

### 文章の気持ちも調べられますか？

英語なら、VADERという方法が入っています。日本語の感情分析なら、[Transformers](/blog/python-transformers-harness-the-power-of-nlp-models)で日本語に対応したモデルを使えます。

### 仕事で使えますか？

ライブラリ本体は使えますが、辞書や文章のデータは、それぞれ使う条件が違います。仕事で使うデータの条件を確かめてください。

## まとめ

**分ける、いらない言葉を外す、数える**が文章の分析の基本です。まず英語の短い文で試し、日本語ではJanomeなどと組み合わせましょう。

## 参考にした資料

- [NLTK公式：トップページ（英語）](https://www.nltk.org/)
- [NLTK公式：データの入れ方（英語）](https://www.nltk.org/data.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
