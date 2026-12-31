---
title: FastAI入門｜Pythonで画像を見分けるAIを作る（動くコード付き）
date: 2026-04-28
category: python
slug: fastai入門-python数行でディープラーニングを実現-初心者でもプロ級のaiモデルを構築する完全ガイド
summary: fastaiで、数字の3と7を見分けるAIを作ります。学習、保存、予測、自分の写真で試す方法まで、動かしたコードで説明します。
hatena_path: '/entry/2025/08/08/121518'
seo_title: FastAI入門｜Pythonで画像を見分けるAIを作る（動くコード付き）
description: FastAI入門。インストールから、画像分類の学習、混同行列での確認、保存と予測、自分の写真を使う方法、よくあるエラーまで。Python 3.14とfastai 2.9.13で動かした結果も載せています。
seo_description: FastAI入門。インストールから、画像分類の学習、混同行列での確認、保存と予測、自分の写真を使う方法、よくあるエラーまで。Python 3.14とfastai 2.9.13で動かした結果も載せています。
cover: /static/images/covers/fastai-intro.png
---

fastai（ファストエーアイ）は、少ないコードでAIを学習させるPythonライブラリです。中ではPyTorchが動きます。

この記事では、手で書いた数字の「3」と「7」を見分けるAIを作ります。Apple SiliconのMacで動かしたところ、2つの学習が合わせて15秒ほどで終わり、**2,038枚のうち2,020枚に正しく答えました。**

## fastaiが向いている人

| したいこと | 合うもの |
| :--- | :--- |
| 自分の写真を、いくつかの種類に分けたい | fastai |
| まずAIを動かし、後から仕組みを学びたい | fastai |
| 学習の動きを細かく変えたい | PyTorch |
| 文章を作るAIを使いたい | Hugging Faceなど |
| 普通の表のデータを予測したい | まずscikit-learn |

## インストール

Python 3.11以上を使います。

```sh
python -m venv .venv
source .venv/bin/activate
pip install fastai
```

Windowsでは、2行目を `.venv\Scripts\activate` にします。

PyTorchも一緒に入るので、少し時間がかかります。NVIDIAのGPUを使う人は、先に[PyTorchの公式ページ](https://pytorch.org/get-started/locally/)で、自分に合う入れ方を見てください。

GPUがない人は、Google Colabでも試せます。

## 3と7を見分けるAIを作る

次のコードを `train.py` に保存します。

```python
from fastai.vision.all import *

set_seed(42, reproducible=True)

path = untar_data(URLs.MNIST_SAMPLE)

dls = ImageDataLoaders.from_folder(
    path, train="train", valid="valid", bs=64, num_workers=0
)

learn = vision_learner(dls, resnet18, metrics=accuracy)
learn.fine_tune(1)
learn.export("digit.pkl")
```

初めて動かすときは、画像と、学習済みのモデルをインターネットから取ってきます。

実際の結果です。

```text
epoch     train_loss  valid_loss  accuracy
0         0.292594    0.161639    0.937193

epoch     train_loss  valid_loss  accuracy
0         0.042575    0.029428    0.991168
```

`accuracy` は、正しく答えた割合です。0.991なので、約99.1%です。数字は、パソコンやバージョンで少し変わります。

### コードの意味

| 部分 | していること |
| :--- | :--- |
| `untar_data` | 練習用の画像を取ってくる |
| `ImageDataLoaders` | 画像を、学習用と確認用に分けて読む |
| `vision_learner` | 学習済みのモデルを、この問題用に変える |
| `fine_tune(1)` | 学習する |
| `export` | 後で使えるように保存する |

`fine_tune(1)` なのに、結果が2つ出ました。最初に新しく付けた部分だけを学び、次に全体を学ぶからです。

`num_workers=0` は、画像を読む仕事を1つにする設定です。MacやWindowsで、`train.py` のようなファイルから動かすときに、エラーを減らせます。

## 転移学習とは？

`resnet18` は、たくさんの写真をすでに見たモデルです。線や形の見方を知っています。

それを使って、新しい問題だけを教えるのが転移学習です。最初から全部を学ぶより、少ない画像と短い時間で済みます。

## どこを間違えたか見る

`train.py` の最後に足します。

```python
interp = ClassificationInterpretation.from_learner(learn)
print(dls.vocab)
print(interp.confusion_matrix())
```

```text
['3', '7']
[[1002    8]
 [  10 1018]]
```

これは「混同行列」といいます。行が本当の答え、列がAIの答えです。

- 本当は3なのに、7と答えた：8枚
- 本当は7なのに、3と答えた：10枚

**正解の割合だけでなく、どちらを間違えるかを見ることが大切です。** 病気や不良品を探すときは、見逃しの数のほうが大事なことがあります。

間違えた画像は、`interp.plot_top_losses(9)` で見られます。ノートブックで使うと便利です。

## 保存したAIで予測する

```python
from pathlib import Path

from fastai.vision.all import load_learner, untar_data, URLs

data = untar_data(URLs.MNIST_SAMPLE)
learn = load_learner(data / "digit.pkl")
image = sorted((data / "valid" / "7").glob("*.png"))[0]

label, index, probs = learn.predict(image)
print("答え:", label)
print("自信:", round(float(probs[index]), 3))
```

```text
答え: 7
自信: 1.0
```

`自信` が1.0でも、いつも正しいわけではありません。数字ではない犬の写真を入れても、このAIは3か7のどちらかを答えます。

### pklファイルに注意

`load_learner` を使うと、注意の文が出ます。**`.pkl` のファイルは、開くだけで悪いプログラムが動くことがあります。** 自分で作ったものか、信じられる人のものだけを開いてください。

## 自分の写真で試す

種類ごとにフォルダを作り、写真を入れます。

```text
photos/
  cat/
    001.jpg
    002.jpg
  dog/
    001.jpg
    002.jpg
```

フォルダの名前が、そのまま答えになります。

```python
from fastai.vision.all import *

set_seed(42, reproducible=True)

path = Path("photos")
print("開けない画像:", verify_images(get_image_files(path)))

dls = ImageDataLoaders.from_folder(
    path,
    valid_pct=0.2,
    seed=42,
    item_tfms=Resize(224),
    batch_tfms=aug_transforms(do_flip=False),
    bs=16,
    num_workers=0,
)

learn = vision_learner(dls, resnet18, metrics=accuracy)
learn.fine_tune(3)

interp = ClassificationInterpretation.from_learner(learn)
print(dls.vocab)
print(interp.confusion_matrix())
```

- `verify_images`：壊れて開けない画像を探す
- `valid_pct=0.2`：20%を確認用に分ける
- `Resize(224)`：写真の大きさをそろえる
- `aug_transforms`：少し回すなどして、写真の種類を増やす
- `do_flip=False`：左右を逆にしない

猫や犬なら、左右が逆でも意味は同じなので、`do_flip=True` にできます。文字や数字は意味が変わるので、`False` にします。

このコードは、2種類を60枚ずつ入れて動くことを確かめました。最初は1種類に50〜100枚くらいで試し、間違いを見て増やしましょう。

## うまくいかないとき

| 困ったこと | すること |
| :--- | :--- |
| `CUDA out of memory` | `bs=64` を32や16にする |
| 途中で止まる、`RuntimeError` が出る | `num_workers=0` にする |
| とても遅い | GPUが使われているか見る。写真を小さくする |
| 学習用だけよくなる | 写真を増やす。回数を減らす |
| いつも同じ答えになる | 種類ごとの枚数をそろえる |

GPUが使われているかは、`print(default_device())` で分かります。`cuda` や `mps` ならGPU、`cpu` なら普通のCPUです。

### 確認用の写真に、同じものを入れない

同じ猫を続けて撮った写真が、学習用と確認用の両方に入ると、成績がよく見えます。**撮った日や場所で分ける**と、本当の力に近くなります。

## よくある質問

### 仕事で使えますか？

fastaiはApache License 2.0なので、仕事でも使えます。使う写真と、学習済みのモデルの決まりは、別に確かめてください。

### 数学は必要ですか？

動かすだけなら、ほとんどいりません。結果がよくない理由を考えるころに、少しずつ学べば大丈夫です。

### PyTorchと、どちらから始めますか？

早く動くものを作りたいならfastaiです。中のしくみを自分で変えたくなったら、PyTorchを学びます。fastaiのモデルはPyTorchのモデルなので、覚えたことは続けて使えます。

## まとめ

- fastaiは、少ないコードで画像を分けるAIを作れる
- 学習済みのモデルを使うので、短い時間で学べる
- 正解の割合だけでなく、間違え方も見る
- `.pkl` は、信じられるものだけを開く

## 参考にした資料

- [fastai公式ドキュメント](https://docs.fast.ai/)
- [fastai（PyPI）](https://pypi.org/project/fastai/)
- [PyTorch公式：インストール](https://pytorch.org/get-started/locally/)

※2026年12月に、Python 3.14、fastai 2.9.13、PyTorch 2.16.0で動かしました。
