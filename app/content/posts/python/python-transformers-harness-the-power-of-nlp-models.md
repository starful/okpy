---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250725153049.png
date: 2025-08-06
hatena_path: /entry/2025/08/06/100603
slug: python-transformers-harness-the-power-of-nlp-models
summary: Transformersは、公開されているAIモデルをPythonで使うためのライブラリです。日本語の感情分析、文章の要約、保存を、バージョン5で動かしたコードで説明します。
title: Hugging Face Transformersの使い方｜日本語の感情分析と文章作成を試す
description: Hugging Face Transformersの使い方を、バージョン5で動かしたコードで解説。日本語の感情分析、文章の要約、モデルの保存、古いコードが動かない理由、モデルの選び方まで説明します。
seo_description: Hugging Face Transformersの使い方を、バージョン5で動かしたコードで解説。日本語の感情分析、文章の要約、モデルの保存、古いコードが動かない理由、モデルの選び方まで説明します。
seo_title: Hugging Face Transformersの使い方｜日本語の感情分析と文章作成を試す
---

Transformersは、**公開されているAIモデルを、自分のパソコンで使う**ためのPythonライブラリです。Hugging Faceという会社が中心になって作っています。

まず `pipeline()` を使えば、数行で試せます。ただし、**バージョン5では、昔の記事にある要約や翻訳の書き方が動きません**。この記事は新しい書き方で説明します。

## できること

| やりたいこと | `pipeline` の名前 |
| :--- | :--- |
| 文章が良い内容か悪い内容かを分ける | `text-classification` |
| 文章を作る、短くする、訳す | `text-generation` |
| 人や場所の名前を見つける | `token-classification` |
| 写真に何があるかを分ける | `image-classification` |
| 声を文字にする | `automatic-speech-recognition` |

## インストール

```sh
pip install transformers torch
```

公式の案内では、Python 3.11以上とPyTorch 2.6以上で確認されています。この記事では、Transformers 5.27.1とPyTorch 2.16.0を使いました。

初めて動かすときは、モデルをダウンロードします。下の2つのモデルで、**合わせて約1.4GB**使いました。2回目からは、保存したものを使います。

## 日本語の感情分析

```python
from transformers import pipeline

classifier = pipeline(
    "text-classification",
    model="lxyuan/distilbert-base-multilingual-cased-sentiments-student",
)

texts = [
    "このカフェはとても居心地がよくて、また行きたいです。",
    "注文した商品が壊れていて、がっかりしました。",
]
for text, result in zip(texts, classifier(texts)):
    print(result["label"], round(result["score"], 3), text)
```

```text
positive 0.704 このカフェはとても居心地がよくて、また行きたいです。
negative 0.771 注文した商品が壊れていて、がっかりしました。
```

`positive` は良い、`negative` は悪いという意味です。数字は、モデルがその答えに付けた点数です。**0.704は「70%正しい」という保証ではありません。**

`model=` には、使う言葉に合うモデルを必ず書きましょう。何も書かないと、英語用のモデルが選ばれることがあります。

### 間違えることもある

同じモデルに「この本はとても面白いです。」と入れると、次の結果でした。

```text
positive 0.121
neutral 0.465
negative 0.414
```

人が読めば良い内容ですが、モデルは「どちらでもない」に一番高い点を付けました。大切な仕事で使う前に、**自分の文章を50から100件ほど試し、人の答えと比べて**ください。

## 文章を短くする

バージョン5では、文章を作るモデルに「短くして」と頼みます。

```python
from transformers import pipeline

generator = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-0.5B-Instruct",
)

messages = [
    {"role": "user", "content": "次の文章を日本語で1文に短くしてください。\n\n図書館は来月から、平日の閉館時間を19時から21時に延ばします。仕事の後にも本を借りられるようにするためです。土日の閉館時間は変わりません。"},
]
output = generator(messages, max_new_tokens=100, do_sample=False)
print(output[0]["generated_text"][-1]["content"])
```

```text
図書館は来月から、平日の閉館時間を19時から21時に延ばします。土日の閉館時間は変わりません。
```

短くなりましたが、「1文で」という頼みは守れていません。これは練習用の小さなモデルだからです。事実を間違えることもあるので、**元の文章と必ず比べましょう**。

`max_new_tokens` は、作る文章の長さの上限です。`do_sample=False` にすると、毎回ほぼ同じ答えになります。

## 中で何をしているかを見る

`pipeline()` は、次の3つをまとめて行います。

1. 文章を小さな単位（トークン）に分ける
2. モデルで計算する
3. 点数を分かりやすい答えに変える

自分で書くと、次のようになります。

```python
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

name = "lxyuan/distilbert-base-multilingual-cased-sentiments-student"
tokenizer = AutoTokenizer.from_pretrained(name)
model = AutoModelForSequenceClassification.from_pretrained(name)

inputs = tokenizer("この本はとても面白いです。", return_tensors="pt")
with torch.no_grad():
    logits = model(**inputs).logits

probs = logits.softmax(dim=-1)[0]
for i, p in enumerate(probs):
    print(model.config.id2label[i], round(p.item(), 3))
```

モデルに長い文章を入れると、上限を超えてエラーになることがあります。そのときは、文章を分けるか、`truncation=True` で後ろを切ります。切った部分は読まれません。

## モデルを保存して使う

```python
model.save_pretrained("my_model")
tokenizer.save_pretrained("my_model")

local = pipeline("text-classification", model="./my_model")
print(local("駅から近くて便利です。")[0]["label"])
```

これは、上のコードの `model` と `tokenizer` を続けて使う例です。保存した後は、フォルダの名前で開けます。

## 昔のコードが動かないとき

バージョン5では、次の名前が `pipeline()` からなくなりました。

- `summarization`（要約）
- `translation`（翻訳）
- `question-answering`（質問に答える）
- `text2text-generation`

使うと、`has been removed from transformers` というエラーが出ます。新しいコードでは、`text-generation` と、頼みごとに答えるモデル（名前に `Instruct` と付くことが多いもの）を使いましょう。

## モデルの選び方

[Hugging Face Hub](https://huggingface.co/models)でモデルを探し、次のことを確かめます。

- **言葉**：日本語に対応しているか
- **仕事**：分類用か、文章を作る用か
- **大きさ**：自分のパソコンのメモリに入るか
- **使う条件**：仕事で使ってよいライセンスか
- **弱い所**：説明ページに注意が書かれているか

`trust_remote_code=True` が必要なモデルは、作った人のコードを自分のパソコンで動かします。信頼できるものだけにしましょう。

## よくある質問

### GPUは必要ですか？

この記事の小さなモデルは、GPUなしでも使えます。大きな文章作成モデルには、GPUか多くのメモリが必要です。

### 入力した文章は外に送られますか？

この記事の方法では、モデルをダウンロードした後、計算は自分のパソコンで行います。Hugging Faceのオンラインの計算サービスを使う場合は別です。

### 無料ですか？

ライブラリは無料です。モデルごとに使う条件が違うので、仕事で使う前に確かめてください。

### 似ている文章を探したいです

文章を数字に変えて比べるなら、SentenceTransformersが使いやすいです。日本語の単語や名前を調べるなら、[spaCy](/blog/python-spacy-大量のテキストデータ-まだ手作業で読んでいませんか)もあります。

## まとめ

**言葉に合うモデルを自分で選び、`pipeline()` で試し、人の答えと比べる**。この順番で始めましょう。昔の要約や翻訳のコードが動かないときは、`text-generation` に変えてください。

## 参考にした資料

- [Transformers公式：インストール（英語）](https://huggingface.co/docs/transformers/installation)
- [Transformers公式：pipelineの使い方（英語）](https://huggingface.co/docs/transformers/pipeline_tutorial)
- [Transformers公式：pipelineの一覧（英語）](https://huggingface.co/docs/transformers/main_classes/pipelines)
- [感情分析モデルの説明（英語）](https://huggingface.co/lxyuan/distilbert-base-multilingual-cased-sentiments-student)
- [Qwen2.5-0.5B-Instructの説明（英語）](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
