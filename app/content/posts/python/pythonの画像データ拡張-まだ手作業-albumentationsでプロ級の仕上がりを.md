---
category: python
cover: /static/images/covers/albumentations.png
date: 2025-12-25
hatena_path: /entry/2025/12/25/090000_1
slug: pythonの画像データ拡張-まだ手作業-albumentationsでプロ級の仕上がりを
summary: Albumentationsで、AIの学習用の画像を増やす方法を説明します。前の版と新しいAlbumentationsXの違い、枠やマスクの変え方も分かります。
title: Albumentationsの使い方｜画像データ拡張と、AlbumentationsXとの違い
seo_title: Albumentationsの使い方｜画像データ拡張と、AlbumentationsXとの違い
description: Albumentationsの使い方を、動かしたコードで説明します。更新が止まった前の版（MIT）と、新しいAlbumentationsX（AGPL）の違い、画像・枠・マスクの同時変換、学習で気をつけることも分かります。
seo_description: Albumentationsの使い方を、動かしたコードで説明します。更新が止まった前の版（MIT）と、新しいAlbumentationsX（AGPL）の違い、画像・枠・マスクの同時変換、学習で気をつけることも分かります。
---

Albumentations（アルバメンテーションズ）は、1枚の画像を回したり、明るさを変えたりして、AIの学習に使う画像を増やすPythonライブラリです。

使う前に、大事なことがあります。**前の `albumentations` は、2025年6月で更新が止まりました。** 今は `albumentationsx` という新しいライブラリに変わり、使うときの決まり（ライセンス）も違います。

## どちらを使う？

| 名前 | ライセンス | 今の状態 |
| :--- | :--- | :--- |
| `albumentations` | MIT | 更新は終わり。2.0.8が最後 |
| `albumentationsx` | AGPL-3.0、または有料 | 更新中 |

- **自分の勉強、コードを公開するもの**：`albumentationsx`
- **コードを公開しない会社の製品**：前の `albumentations` を使い続けるか、`albumentationsx` の有料の契約を考える

AGPLでは、作ったもののコードを公開する必要が出ることがあります。会社で使うときは、先に担当の人に聞いてください。

2つを同じ環境に入れないでください。どちらも `import albumentations` で使うので、ぶつかります。

## インストール

どちらか1つを入れます。

```sh
pip install albumentationsx opencv-python-headless
```

```sh
pip install albumentations==2.0.8
```

## 画像を4つの形に変える

練習用の画像も、コードの中で作ります。写真を用意しなくても試せます。

```python
import albumentations as A
import cv2
import numpy as np

# 練習用の画像を作る（青い四角と、白い丸）
image = np.full((240, 320, 3), 60, dtype=np.uint8)
cv2.rectangle(image, (40, 60), (140, 180), (40, 90, 220), -1)
cv2.circle(image, (230, 120), 45, (240, 240, 240), -1)

transform = A.Compose(
    [
        A.HorizontalFlip(p=0.5),
        A.RandomBrightnessContrast(p=0.5),
        A.Affine(rotate=(-15, 15), scale=(0.9, 1.1), p=0.7),
        A.GaussNoise(p=0.3),
    ],
    seed=42,
)

for number in range(4):
    result = transform(image=image)["image"]
    cv2.imwrite(f"out_{number}.png", cv2.cvtColor(result, cv2.COLOR_RGB2BGR))

print(result.shape, result.dtype)
```

できた画像です。

![青い四角と白い丸の画像を、左右の逆、傾き、ノイズで4つに変えた結果](/static/images/covers/albumentations-result.png)

| 変え方 | すること |
| :--- | :--- |
| `HorizontalFlip` | 左右を逆にする |
| `RandomBrightnessContrast` | 明るさなどを変える |
| `Affine` | 回す、大きさを変える |
| `GaussNoise` | ざらざらを足す |

`p=0.5` は、2回に1回くらい使うという意味です。`seed=42` を入れると、次に動かしたときも同じ順番の結果になります。

### 自分の写真を使う

OpenCVで読むと、色の順番が普通と逆（BGR）になります。RGBに直してから使います。

```python
image = cv2.imread("photo.jpg")
if image is None:
    raise FileNotFoundError("photo.jpg を読めません")
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
```

## 物の場所（枠）も一緒に変える

画像の中の物を探すAIでは、枠の位置も必要です。画像だけを逆にすると、枠がずれます。

```python
import albumentations as A
import numpy as np

image = np.zeros((240, 320, 3), dtype=np.uint8)

transform = A.Compose(
    [A.HorizontalFlip(p=1.0)],
    bbox_params=A.BboxParams(coord_format="pascal_voc", label_fields=["labels"]),
)

boxes = np.array([[40, 60, 140, 180]], dtype=np.float32)
result = transform(image=image, bboxes=boxes, labels=["box"])
print([[round(float(v)) for v in box] for box in result["bboxes"]])
print(result["labels"])
```

```text
[[180, 60, 280, 180]]
['box']
```

左にあった枠が、右に動きました。`pascal_voc` は、左上と右下の点を書く形です。

**ここは2つの版で違います。** 前の `albumentations` では、`coord_format` を `format` と書きます。新しい版で `format` と書くと、エラーになります。

## マスクも一緒に変える

どこが物かを、1つずつの点で教える画像を「マスク」といいます。

```python
import albumentations as A
import numpy as np
image = np.zeros((4, 4, 3), dtype=np.uint8)
mask = np.zeros((4, 4), dtype=np.uint8)
mask[:, 0] = 1

result = A.Compose([A.HorizontalFlip(p=1.0)])(image=image, mask=mask)
print(result["mask"])
```

```text
[[0 0 0 1]
 [0 0 0 1]
 [0 0 0 1]
 [0 0 0 1]]
```

左の列にあった印が、画像と一緒に右へ動きました。画像とマスクは、**必ず1回の呼び出しで一緒に渡します。** 別々に呼ぶと、違う変わり方をすることがあります。

## AIの学習で使うとき

### 学習用だけに使う

成績を確かめる画像は、回したり暗くしたりしません。確認のたびに問題が変わると、よくなったか比べられないからです。大きさをそろえることだけは、両方で同じにします。

### 意味が変わる変え方をしない

- 数字の6を大きく回すと、9に見える
- 「右」の矢印を左右逆にすると、「左」になる
- 小さな傷を探す画像で強くぼかすと、傷が消える

学習の前に、変えた画像を20枚くらい自分の目で見ましょう。**人が見ても答えが分からない画像は、使いません。**

### 弱いものから始める

最初は、左右の反転と、少しの明るさだけにします。成績を比べながら、1つずつ増やします。

## よくあるエラー

| エラー、困ったこと | 直し方 |
| :--- | :--- |
| `'format' was renamed to 'coord_format'` | 新しい版では `coord_format` と書く |
| `bboxes must be a np.ndarray` | 枠を `np.array(...)` で渡す |
| 色が青くなる | BGRをRGBに直す |
| 枠が消えた | 画像の外に出ていないか見る |

## よくある質問

### torchvisionと、どちらがよいですか？

画像だけを少し変えるなら、PyTorchと一緒に使う `torchvision` でも十分です。枠やマスク、いろいろな変え方が必要なら、Albumentationsが便利です。

### 画像は保存して増やしますか？

普通は保存しません。学習で画像を読むたびに、その場で変えます。毎回少し違う画像になり、場所も使いません。

### 何倍に増やせばよいですか？

決まった数字はありません。増やしても、新しい種類の写真が増えるわけではありません。成績が上がらないなら、本物の写真を集めるほうが効くことがあります。

## まとめ

- 前の `albumentations` は更新が終わり、今は `albumentationsx`
- 会社で使う前に、ライセンスを確かめる
- 枠やマスクは、画像と一緒に渡す
- 確認用の画像には使わない

## 参考にした資料

- [AlbumentationsX（GitHub）](https://github.com/albumentations-team/AlbumentationsX)
- [前のalbumentations（GitHub）](https://github.com/albumentations-team/albumentations)
- [Albumentations公式ドキュメント](https://albumentations.ai/docs/)

※2026年12月に、Python 3.14で例を動かして確認しました。時間は、CPUを2つだけ使った私たちのMacでの結果です。
