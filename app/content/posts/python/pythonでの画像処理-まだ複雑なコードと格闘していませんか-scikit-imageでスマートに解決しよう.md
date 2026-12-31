---
category: python
cover: /static/images/covers/python-scikit-image.png
date: 2026-01-05
hatena_path: /entry/2026/01/05/090000_1
slug: pythonでの画像処理-まだ複雑なコードと格闘していませんか-scikit-imageでスマートに解決しよう
summary: scikit-imageは、Pythonで科学的な画像分析・処理を行うための強力なライブラリ。ノイズ除去から物体検出、特徴抽出まで、複雑なタスクを驚くほど簡単に実現できます。
title: scikit-imageで画像処理|Pythonコード例で医療・衛星画像を自動解析
description: scikit-imageはPythonの画像処理ライブラリ。ノイズ除去・物体検出・特徴抽出をコード例で解説。医療・衛星画像・工業検査の実務活用を網羅。
seo_title: scikit-imageで画像処理|Pythonコード例で医療・衛星画像を自動解析
seo_description: scikit-imageはPythonの画像処理を簡単にするライブラリ。ノイズ除去・物体検出・特徴抽出をコード例で解説。医療・衛星画像・工業検査の実務的活用方法を網羅。
---

scikit-image（スキットイメージ）は、**画像の中のものを数えたり、大きさを測ったりする**ためのPythonライブラリです。

この記事では、写真の中のコイン24枚を数えます。最初はうまく数えられませんが、背景の明るさを直すと正しく数えられます。医療や衛星、工場の画像でも、同じ考え方が基本になります。

## scikit-image・OpenCV・Pillowの違い

| やりたいこと | おすすめ |
| :--- | :--- |
| 数える、測る、分析する | scikit-image |
| 動画やカメラを速く処理する | OpenCV |
| 大きさを変える、文字を入れる | Pillow |

3つとも画像をNumPyの配列に変えられるので、一緒に使えます。ただし、OpenCVだけは色の順番が青、緑、赤です。混ぜるときは注意してください。

## インストール

```sh
pip install scikit-image matplotlib
```

入れる名前は `scikit-image`、コードで使う名前は `skimage` です。この記事では0.26.0を使いました。

## 画像を読み込んで変える

練習用の画像が入っているので、写真を用意しなくても試せます。

```python
from skimage import data, io
from skimage.color import rgb2gray
from skimage.filters import gaussian, sobel
from skimage.transform import resize
from skimage.util import img_as_ubyte

image = data.astronaut()
print(image.shape, image.dtype)

gray = rgb2gray(image)
print(gray.shape, gray.dtype, round(gray.min(), 2), round(gray.max(), 2))

small = resize(image, (256, 256), anti_aliasing=True)
smooth = gaussian(gray, sigma=2)
edges = sobel(gray)

io.imsave("small.png", img_as_ubyte(small))
io.imsave("edges.png", img_as_ubyte(edges))
print(small.shape, small.dtype)
```

```text
(512, 512, 3) uint8
(512, 512) float64 0.0 1.0
(256, 256, 3) float64
```

- `rgb2gray`：白黒にする
- `resize`：大きさを変える
- `gaussian`：ぼかして、細かいざらつきを減らす
- `sobel`：形の境目を見つける

自分の写真を使うときは、`io.imread("photo.jpg")` で読みます。透明な部分があるPNGは色が4つになるので、先に `image[..., :3]` で3つにします。

## コインを数える

```python
from skimage import data
from skimage.filters import threshold_otsu
from skimage.measure import label, regionprops
from skimage.morphology import closing, footprint_rectangle


def find_coins(image):
    # 1. 明るい所と暗い所に分ける
    binary = image > threshold_otsu(image)
    # 2. 小さな穴をうめる
    binary = closing(binary, footprint_rectangle((3, 3)))
    # 3. つながった所に番号を付ける
    labels = label(binary)
    # 4. 小さなゴミを除く
    return [r for r in regionprops(labels) if r.area >= 500]


image = data.coins()
coins = find_coins(image)
print("見つかった数:", len(coins))
print("一番大きい面積:", int(max(r.area for r in coins)))
```

```text
見つかった数: 23
一番大きい面積: 10659
```

写真のコインは24枚です。23個になり、面積がとても大きいものもあります。左上の背景が明るくて、**背景とコインが1つにつながった**からです。

### 背景の明るさを引く

画像を強くぼかすと、だいたいの背景の明るさが分かります。元の画像から、それを引きます。

```python
from skimage.filters import gaussian

background = gaussian(image, sigma=50, preserve_range=True)
coins = find_coins(image - background)

print("見つかった数:", len(coins))
for r in coins[:3]:
    y, x = r.centroid
    print(f"中心 ({x:.0f}, {y:.0f})  面積 {r.area:.0f}")
```

```text
見つかった数: 24
中心 (335, 43)  面積 2603
中心 (155, 51)  面積 1628
中心 (215, 51)  面積 1585
```

24枚を正しく数えられました。

![背景を直す前は23個、直した後は24個見つかったコインの写真](/static/images/covers/scikit-image-coins.png)

### 結果を画像で確かめる

数だけを見ると、間違いに気づけません。必ず枠を描いて見ましょう。

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.imshow(image, cmap="gray")
for r in coins:
    top, left, bottom, right = r.bbox
    ax.add_patch(plt.Rectangle((left, top), right - left, bottom - top,
                               fill=False, edgecolor="red", linewidth=2))
ax.axis("off")
fig.savefig("coins-result.png", bbox_inches="tight")
```

## コードの意味

| 命令 | すること |
| :--- | :--- |
| `threshold_otsu` | 明るさの境目を自動で決める |
| `closing` | 小さな穴をうめる |
| `label` | つながった所に番号を付ける |
| `regionprops` | 面積や中心を測る |

`500` は、このコインの写真に合わせた数です。自分の画像では、測りたいものの大きさを見て変えます。

## squareは使わない

古い記事にある `square(3)` は、0.25から非推奨です。次のように変えます。

```python
# 古い書き方
# from skimage.morphology import square
# closing(binary, square(3))

# 新しい書き方
from skimage.morphology import closing, footprint_rectangle

closing(binary, footprint_rectangle((3, 3)))
```

`rectangle` と `cube` も、同じ `footprint_rectangle` に変わりました。

## 0〜255と0〜1に注意

普通の画像は、明るさを0から255で表します。scikit-imageの多くの命令は、結果を0から1の数で返します。

```python
import numpy as np
from skimage.util import img_as_float

image = np.array([0, 128, 255], dtype=np.uint8)
print(img_as_float(image).round(2))
print(image.astype(float))
```

```text
[0.  0.5 1. ]
[  0. 128. 255.]
```

**`astype(float)` では0から1になりません。** `img_as_float` を使います。保存するときは `img_as_ubyte` で0から255に戻します。

## 仕事で使う前に

- **医療**：この記事のコードで診断をしない。専門家と決められた手順で確かめる
- **衛星**：雲、影、季節で色が変わる。いろいろな日の画像で試す
- **工場**：照明とカメラの場所を決める。画像が安定すると、コードも簡単になる

どの場合も、人が数えた答えと比べて、どれくらい間違えるかを調べてから使いましょう。

## よくある質問

### くっついているものを分けられますか？

`skimage.segmentation.watershed` を使う方法があります。[公式の例](https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_watershed.html)で、重なった丸を分けています。

### 犬や車を見つけられますか？

形や明るさだけでは難しいです。YOLOなど、学習したAIのモデルが向いています。

### 処理が遅いときは？

先に画像を小さくします。それでも遅いなら、同じ処理をOpenCVで試しましょう。

## まとめ

1. 白黒にして、明るさで分ける
2. 背景がむらなら、先に直す
3. 番号を付けて、数と面積を測る
4. 枠を描いて、目で確かめる

## 参考にした資料

- [scikit-image公式：例の一覧](https://scikit-image.org/docs/stable/auto_examples/index.html)
- [scikit-image公式：数の種類](https://scikit-image.org/docs/stable/user_guide/data_types.html)
- [scikit-image公式：0.25の変更点](https://scikit-image.org/docs/stable/release_notes/release_0.25.html)

※Python 3.14で確認しました（2026年12月）。
