---
category: python
date: 2025-04-08
hatena_path: /entry/2025/04/08/062047
slug: ディープラーニングライブラリpytorchの基本的な使い方
summary: PyTorchの基本を、MNISTの手書き数字分類を最後まで動かしながら解説。テンソル、GPU、自動微分、DataLoader、モデル定義、学習ループ、保存と推論、よくあるエラーまで。
title: PyTorchの使い方入門｜テンソルから学習ループ・保存までMNISTで最後まで動かす
description: PyTorchの使い方を初心者向けに解説。テンソル・GPU・自動微分・学習ループ・保存までをMNISTで最後まで動かします。
seo_title: PyTorchの使い方入門｜テンソル・学習ループ・保存をMNISTで解説
seo_description: PyTorch入門。テンソル、GPU、自動微分、DataLoader、学習ループ、モデルの保存と推論を、MNISTで最後まで動くコードで解説。よくあるエラーと対処も。
---

PyTorch（パイトーチ）は、Meta が開発し、現在は Linux Foundation 傘下の PyTorch Foundation が運営しているディープラーニングのライブラリです。Python らしい書き方でモデルを組み立てられ、研究から実務まで広く使われています。

この記事では、PyTorch を初めて使う人向けに、**テンソルの基本 → GPU の使い方 → モデルの定義 → 学習ループ → 評価と保存**までを、手書き数字（MNIST）の分類を例に、最初から最後まで動くコードで説明します。

## この記事でできるようになること

| ステップ | 内容 | 使うもの |
| :--- | :--- | :--- |
| 1 | インストールと動作確認 | `pip install torch torchvision` |
| 2 | テンソルを作って計算する | `torch.tensor`、`@`、`.to(device)` |
| 3 | 自動微分のしくみを知る | `requires_grad`、`backward()` |
| 4 | データを読み込む | `torchvision.datasets`、`DataLoader` |
| 5 | モデルを定義する | `nn.Sequential` / `nn.Module` |
| 6 | 学習・評価する | 損失関数、オプティマイザ、学習ループ |
| 7 | 保存して推論に使う | `state_dict`、`torch.no_grad()` |

## 1. インストール

CPU で試すだけなら、次の 1 行で入ります。

```bash
pip install torch torchvision
```

NVIDIA の GPU を使う場合は、CUDA のバージョンに合わせたコマンドが必要です。[PyTorch 公式サイト](https://pytorch.org/get-started/locally/)の「Start Locally」で OS・パッケージ・CUDA を選ぶと、そのまま使えるコマンドが表示されます。

インストールできたら、バージョンと使えるデバイスを確認しておきましょう。

```python
import torch

print(torch.__version__)

device = (
    "cuda" if torch.cuda.is_available()
    else "mps" if torch.backends.mps.is_available()  # Apple シリコンの Mac
    else "cpu"
)
print(device)
```

この `device` を、以降のコードで使います。GPU がない環境でも同じコードがそのまま CPU で動くので、最初からこの書き方にしておくのがおすすめです。

## 2. テンソルの基本

テンソルは、PyTorch で数値を扱うための多次元配列です。NumPy の配列とよく似ていますが、GPU で計算できることと、自動で微分できることが違います。

```python
x = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
y = torch.ones(2, 2)

print(x + y)       # 要素ごとの足し算
print(x @ y)       # 行列の積
print(x.shape)     # torch.Size([2, 2])
print(x.dtype)     # torch.float32
```

NumPy との行き来も簡単です。

```python
import numpy as np

a = np.array([1, 2, 3])
t = torch.from_numpy(a)   # NumPy → テンソル（メモリを共有）
print(t.numpy())          # テンソル → NumPy
```

GPU で計算するには、テンソルを `device` に移します。**計算に使うテンソルとモデルは、同じデバイスにある必要があります。** ここがずれていると `Expected all tensors to be on the same device` というエラーになります。

```python
x = x.to(device)
```

## 3. 自動微分（autograd）

ディープラーニングの学習は、「損失（間違いの大きさ）を小さくする方向にパラメータを少しずつ動かす」ことの繰り返しです。その方向を求めるのが微分で、PyTorch は `requires_grad=True` を付けたテンソルについて自動で計算してくれます。

```python
w = torch.tensor(3.0, requires_grad=True)
loss = (w * 2 - 4) ** 2   # w = 2 のとき 0 になる関数
loss.backward()           # 微分を計算
print(w.grad)             # tensor(8.)  ← d(loss)/dw = 4 * (2w - 4) = 8
```

実際の学習では、モデルの重みすべてに対してこれが自動で行われます。自分で微分の式を書く必要はありません。

## 4. データを読み込む

ここでは、0〜9 の手書き数字の画像（28×28 ピクセル）を集めた MNIST を使います。`torchvision` を使えば、ダウンロードからテンソルへの変換まで数行です。

```python
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

transform = transforms.ToTensor()  # 画像を 0〜1 のテンソルに変換

train_data = datasets.MNIST(root="data", train=True, download=True, transform=transform)
test_data = datasets.MNIST(root="data", train=False, download=True, transform=transform)

train_loader = DataLoader(train_data, batch_size=64, shuffle=True)
test_loader = DataLoader(test_data, batch_size=256)
```

`DataLoader` は、データを決まった数（バッチ）ずつ取り出してくれる道具です。学習用は `shuffle=True` にして、毎回順番を入れ替えます。

## 5. モデルを定義する

最初は、層を順番に並べるだけの `nn.Sequential` が分かりやすいです。28×28 の画像を 784 個の数値に平らにして、全結合層を 2 つ通し、10 クラス（0〜9）のスコアを出します。

```python
from torch import nn


def build_model():
    return nn.Sequential(
        nn.Flatten(),             # (1, 28, 28) → 784
        nn.Linear(28 * 28, 128),
        nn.ReLU(),
        nn.Linear(128, 10),       # 0〜9 の 10 クラス
    )


model = build_model().to(device)
```

あとで保存した重みを読み込むときに同じ形のモデルが必要になるので、モデルを作る処理を関数にしておくと便利です。

分岐や複数の入力があるモデルを作るときは、`nn.Module` を継承したクラスで書きます。中身は同じです。

```python
class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),
            nn.Linear(28 * 28, 128),
            nn.ReLU(),
            nn.Linear(128, 10),
        )

    def forward(self, x):
        return self.net(x)
```

## 6. 学習ループと評価

学習に必要なのは、**損失関数**（どれだけ間違っているか）と**オプティマイザ**（重みをどう更新するか）です。分類問題では `CrossEntropyLoss`、オプティマイザは迷ったら `Adam` で始めます。

```python
loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)


def train_one_epoch(model, loader):
    model.train()
    total = 0.0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)

        logits = model(images)            # 1. 予測
        loss = loss_fn(logits, labels)    # 2. 損失を計算

        optimizer.zero_grad()             # 3. 前回の勾配をリセット
        loss.backward()                   # 4. 勾配を計算
        optimizer.step()                  # 5. 重みを更新

        total += loss.item() * images.size(0)
    return total / len(loader.dataset)


@torch.no_grad()  # 評価では勾配を計算しない（速く、メモリも節約）
def evaluate(model, loader):
    model.eval()
    correct = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        pred = model(images).argmax(dim=1)
        correct += (pred == labels).sum().item()
    return correct / len(loader.dataset)


for epoch in range(1, 6):
    loss = train_one_epoch(model, train_loader)
    acc = evaluate(model, test_loader)
    print(f"epoch {epoch}: loss={loss:.4f} test_acc={acc:.3f}")
```

学習ループの中身は、どんなモデルでも基本的にこの 5 行（予測 → 損失 → リセット → 勾配 → 更新）です。このシンプルなモデルでも、数エポックでテスト精度はおおむね 97% 前後まで上がります（環境や乱数で多少変わります）。

`optimizer.zero_grad()` を忘れると、勾配が前のバッチの分まで足し込まれてしまい、学習がうまく進みません。初心者がつまずきやすいポイントです。

## 7. モデルを保存して推論に使う

保存するのは、モデルそのものではなく重み（`state_dict`）にするのが一般的です。

```python
torch.save(model.state_dict(), "mnist_mlp.pt")

# 読み込み：同じ形のモデルを作ってから重みを入れる
model = build_model().to(device)
model.load_state_dict(torch.load("mnist_mlp.pt", map_location=device))
```

`nn.Sequential` で学習した重みを `MLP` クラスに読み込むと、パラメータ名（`1.weight` と `net.1.weight` など）が合わずにエラーになります。**保存したときと同じ書き方でモデルを作ってから読み込む**のが確実です。

推論では、`model.eval()` と `torch.no_grad()` をセットで使います。

```python
model.eval()
with torch.no_grad():
    image, label = test_data[0]
    probs = torch.softmax(model(image.unsqueeze(0).to(device)), dim=1)
    print("予測:", probs.argmax(dim=1).item(), "正解:", label)
```

`unsqueeze(0)` は、1 枚の画像を「1 枚だけのバッチ」の形（`[1, 1, 28, 28]`）にするためのものです。

## よくあるエラーと対処

| エラー・症状 | 原因 | 対処 |
| :--- | :--- | :--- |
| `Expected all tensors to be on the same device` | モデルとデータのデバイスが違う | 両方に `.to(device)` を付ける |
| `mat1 and mat2 shapes cannot be multiplied` | 層の入出力のサイズが合っていない | `print(x.shape)` で形を確認し、`nn.Linear` の入力数を合わせる |
| `CUDA out of memory` | バッチサイズが大きすぎる | `batch_size` を小さくする、評価に `torch.no_grad()` を使う |
| 損失が下がらない | 学習率が合っていない、`zero_grad()` 忘れ | 学習率を 1e-3〜1e-4 で試す、ループの 5 行を確認 |
| 評価の精度が毎回ぶれる | `model.eval()` を呼んでいない | 評価前に `model.eval()`、学習前に `model.train()` |

## 次に学ぶこと

- **画像の精度を上げる**：全結合層の代わりに畳み込み層（`nn.Conv2d`）を使うと、MNIST では 99% 前後まで上がります。画像の前処理や学習済みモデルは [torchvision の解説](/blog/画像処理特化モジュール-pytorch-torchvisionの機能と使い方)を参考にしてください。
- **データ拡張**：学習用の画像を回転・反転させて水増しするなら [Albumentations](/blog/pythonの画像データ拡張-まだ手作業-albumentationsでプロ級の仕上がりを) が便利です。
- **もっと短く書く**：学習ループを自分で書かずに済ませたいなら、[fastai](/blog/fastai入門-python数行でディープラーニングを実現-初心者でもプロ級のaiモデルを構築する完全ガイド) のような高水準ライブラリもあります。

目的別のライブラリの選び方は、[Python ライブラリの選び方](/python-libraries#ml)にまとめています。
