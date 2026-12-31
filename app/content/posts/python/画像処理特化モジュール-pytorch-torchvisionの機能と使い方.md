---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250725151924.png
date: 2025-07-30
hatena_path: /entry/2025/07/30/124357
slug: 画像処理特化モジュール-pytorch-torchvisionの機能と使い方
summary: torchvisionは、PyTorchで画像を扱うためのライブラリです。画像の準備、自分のフォルダの読み込み、学習済みモデルの使い方を、動かしたコードで説明します。
title: 画像処理特化モジュール：PyTorch torchvisionの機能と使い方
description: PyTorch torchvisionの使い方を、実際に動かしたコードで解説。transforms.v2による画像の準備、ImageFolder、学習済みモデルでの画像認識、少ない画像での学習、保存まで説明します。
seo_title: 画像処理特化モジュール：PyTorch torchvisionの機能と使い方
seo_description: PyTorch torchvisionの使い方を、実際に動かしたコードで解説。transforms.v2による画像の準備、ImageFolder、学習済みモデルでの画像認識、少ない画像での学習、保存まで説明します。
---

torchvisionは、**PyTorchで画像を扱うための道具**を集めたライブラリです。画像の大きさをそろえる、フォルダから読む、学習済みのモデルを使う、といった作業ができます。

写真に何があるかを試すだけなら、**学習済みモデル**を使いましょう。自分の種類に分けたいときは、最後の部分だけを学習し直す方法が始めやすいです。

## torchvisionでできること

| 部分 | できること |
| :--- | :--- |
| `transforms.v2` | 大きさを変える、切る、反転する |
| `datasets` | 練習用の画像や、自分のフォルダを読む |
| `models` | 学習済みのモデルを使う |
| `utils` | 画像を並べる、枠を描く |

## インストール

```sh
pip install torch torchvision
```

この記事では、PyTorch 2.16.0とtorchvision 0.29.2で確認しました。2つのバージョンは組み合わせが決まっているので、一緒に入れましょう。GPUを使う場合は、[PyTorch公式ページ](https://pytorch.org/get-started/locally/)で自分に合うコマンドを選びます。

## 写真に何があるかを調べる

`photo.jpg` は、自分の写真の名前に変えてください。

```python
import torch
from PIL import Image
from torchvision.models import ResNet18_Weights, resnet18

weights = ResNet18_Weights.DEFAULT
classifier = resnet18(weights=weights).eval()
prepare = weights.transforms()

photo = Image.open("photo.jpg").convert("RGB")
with torch.no_grad():
    probs = classifier(prepare(photo).unsqueeze(0)).softmax(dim=1)[0]

score, index = probs.max(dim=0)
print(weights.meta["categories"][index], round(score.item(), 2))
```

このモデルは、ImageNetという画像集の**1,000種類の中から**答えを選びます。その中にない物の写真でも、必ずどれかの名前を出します。数字が高くても、正しいとは限りません。

`weights.transforms()` を使うと、モデルが学習したときと同じ方法で画像を準備できます。ここを自分で適当に変えると、正しく答えにくくなります。

以前の `pretrained=True` は古い書き方です。今は `weights=` を使います。

## 画像を準備する

公式の説明では、新しい `transforms.v2` をすすめています。

```python
import torch
from torchvision.transforms import v2

train_transform = v2.Compose([
    v2.ToImage(),
    v2.RandomResizedCrop(224, antialias=True),
    v2.RandomHorizontalFlip(p=0.5),
    v2.ToDtype(torch.float32, scale=True),
    v2.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

test_transform = v2.Compose([
    v2.ToImage(),
    v2.Resize(256, antialias=True),
    v2.CenterCrop(224),
    v2.ToDtype(torch.float32, scale=True),
    v2.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])
```

- **学習用**：毎回少し違う場所を切り、左右を変えて、いろいろな見え方を作る
- **テスト用**：いつも同じ方法にして、正しく比べられるようにする

文字や左右に意味がある画像では、`RandomHorizontalFlip` を使わないでください。「右」の矢印が「左」になってしまうためです。

形を確かめます。

```python
from PIL import Image

image = Image.new("RGB", (400, 300), "orange")  # 練習用のオレンジ色の画像
print(train_transform(image).shape)
```

```text
torch.Size([3, 224, 224])
```

順番は「色、高さ、幅」です。多くの画像ライブラリの「高さ、幅、色」とは違います。

## 自分の画像をフォルダから読む

`ImageFolder` は、フォルダの名前を答えとして使います。

```text
shapes/
  train/
    circle/  0.png, 1.png ...
    square/  0.png, 1.png ...
  test/
    circle/
    square/
```

次のコードで、練習用の丸と四角の画像を作れます。

```python
from pathlib import Path
from PIL import Image, ImageDraw

for split, count in [("train", 40), ("test", 10)]:
    for label in ["circle", "square"]:
        folder = Path("shapes") / split / label
        folder.mkdir(parents=True, exist_ok=True)
        for i in range(count):
            img = Image.new("RGB", (240, 240), "white")
            draw = ImageDraw.Draw(img)
            x, y = 20 + i % 5 * 15, 20 + i % 7 * 10
            box = (x, y, x + 110, y + 110)
            color = ["red", "blue", "green", "orange"][i % 4]
            if label == "circle":
                draw.ellipse(box, fill=color)
            else:
                draw.rectangle(box, fill=color)
            img.save(folder / f"{i}.png")
```

フォルダを読み、16枚ずつ取り出します。図形が切れて分からなくならないように、この練習では学習用にも `test_transform` を使います。

```python
from torch.utils.data import DataLoader
from torchvision.datasets import ImageFolder

train_data = ImageFolder("shapes/train", transform=test_transform)
test_data = ImageFolder("shapes/test", transform=test_transform)
train_loader = DataLoader(train_data, batch_size=16, shuffle=True)
test_loader = DataLoader(test_data, batch_size=16)

print(train_data.classes, len(train_data), len(test_data))
images, labels = next(iter(train_loader))
print(images.shape, labels.shape)
```

```text
['circle', 'square'] 80 20
torch.Size([16, 3, 224, 224]) torch.Size([16])
```

## 少ない画像で学習する

学習済みモデルの最後だけを、丸と四角の2種類用に変えます。

```python
from torch import nn
from torchvision.models import ResNet18_Weights, resnet18

torch.manual_seed(42)
torch.set_num_threads(2)

model = resnet18(weights=ResNet18_Weights.DEFAULT)
for param in model.parameters():
    param.requires_grad = False                 # 学んだ部分は変えない
model.fc = nn.Linear(model.fc.in_features, 2)   # 最後だけ2種類用に変える

optimizer = torch.optim.Adam(model.fc.parameters(), lr=0.01)
loss_fn = nn.CrossEntropyLoss()

for epoch in range(3):
    model.eval()  # 固定した部分の統計も変えない
    total = 0
    for images, labels in train_loader:
        optimizer.zero_grad()
        loss = loss_fn(model(images), labels)
        loss.backward()
        optimizer.step()
        total += loss.item() * len(labels)
    print(epoch + 1, round(total / len(train_data), 3))
```

```python
model.eval()
correct = 0
with torch.no_grad():
    for images, labels in test_loader:
        correct += (model(images).argmax(dim=1) == labels).sum().item()
print("正解:", correct, "/", len(test_data))
```

```text
正解: 20 / 20
```

全部当たりましたが、これは**白い背景の、とても簡単な図形**だからです。学習用とテスト用もよく似ています。本物の写真では、暗い場所や違う角度の写真も入れて確かめましょう。

## モデルを保存する

```python
torch.save(model.state_dict(), "shapes.pt")

loaded = resnet18(weights=None)
loaded.fc = nn.Linear(loaded.fc.in_features, 2)
loaded.load_state_dict(torch.load("shapes.pt", weights_only=True))
loaded.eval()
```

保存するのは数字だけなので、読むときは同じ形のモデルを先に作ります。種類の順番（この例では `['circle', 'square']`）も一緒に記録してください。

知らない人が作ったモデルのファイルを読むときは、`weights_only=True` を付け、信頼できる場所のものだけを使いましょう。

## よくあるエラー

### `expected ... 3 channels, but got 4 channels`

透明な部分があるPNGなどで起こります。`Image.open("photo.png").convert("RGB")` にします。

### 画像の大きさが違うと言われる

まとめて計算する画像は、同じ大きさにする必要があります。`Resize(256)` は短い辺だけをそろえるので、その後に `CenterCrop(224)` も使います。

### `model.eval()` を忘れて、答えが変わる

予測の前には `model.eval()` と `torch.no_grad()` を使います。

### Windowsで `DataLoader` が止まる

`num_workers` を0にして試しましょう。1以上にするときは、実行する部分を `if __name__ == "__main__":` の中に入れます。

## よくある質問

### 1種類に何枚の画像が必要ですか？

決まった数はありません。まず1種類50から100枚ほどで試し、間違えた写真を見て、足りない場面を足す方法が分かりやすいです。

### OpenCVとの違いは？

OpenCVは、カメラの映像や、線と形を見つける処理が得意です。torchvisionは、PyTorchのモデルで学習や予測をするときに使います。一緒に使うこともできます。

### GPUがなくても使えますか？

予測や、この記事の小さな学習ならできます。たくさんの画像を最初から学習するには、GPUがあると速いです。

### 仕事で使えますか？

ライブラリと、画像データや学習済みモデルの使う条件は別です。使う前にそれぞれ確かめてください。

## まとめ

まず**学習済みモデルで1枚の写真を試し、次に自分のフォルダを読み、最後の部分だけを学習する**。この順番なら、少ない画像でも仕組みを理解できます。

## 参考にした資料

- [torchvision公式：画像の準備（英語）](https://docs.pytorch.org/vision/stable/transforms.html)
- [torchvision公式：学習済みモデル（英語）](https://docs.pytorch.org/vision/stable/models.html)
- [torchvision公式：データの読み込み（英語）](https://docs.pytorch.org/vision/stable/datasets.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
