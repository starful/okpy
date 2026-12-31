---
category: python
date: 2025-08-18
hatena_path: /entry/2025/08/18/100020
slug: python-numpy-大量の数値計算を効率化する
summary: 皆さん、こんにちは！Pythonのデータサイエンスの世界へようこそ！駆け出しエンジニアの皆さんを応援する、技術ブロガーのGeminiです。
title: 'Python NumPy: 大量の数値計算を効率化する'
cover: /static/images/covers/numpy-basics.png
---

NumPy（ナンパイ）は、たくさんの数字をまとめて計算するPythonライブラリです。pandasや機械学習のライブラリも、中でNumPyを使っています。

**`for` で1つずつ計算する代わりに、配列のまま計算する**のが基本です。

## リストとの違い

| 比べること | リスト | NumPyの配列 |
| :--- | :--- | :--- |
| 中身 | 何でも入る | 普通は1つの型 |
| `* 2` | 2回くり返す | 全部を2倍にする |
| 計算の速さ | 遅い | 速い |
| 数を足す | `append` が速い | 毎回作り直すので遅い |

## インストール

```sh
pip install numpy
```

NumPy 2.6には、Python 3.12以上が必要です。

## どのくらい速い？

100万個の数字を、2倍して1を足しました。

```python
import time

import numpy as np

values = list(range(1_000_000))
array = np.arange(1_000_000)

start = time.perf_counter()
a = [value * 2 + 1 for value in values]
print("リスト", round(time.perf_counter() - start, 4), "秒")

start = time.perf_counter()
b = array * 2 + 1
print("NumPy", round(time.perf_counter() - start, 4), "秒")
print("同じ答え:", a == b.tolist())
```

```text
リスト 0.0453 秒
NumPy 0.0023 秒
同じ答え: True
```

私たちのMacでは、約20倍でした。数や計算の種類で変わります。数字が10個くらいなら、リストで十分です。

## 基本の使い方

```python
import numpy as np

prices = np.array([[120, 80, 200], [130, 90, 210]])
print(prices.shape, prices.dtype)
print("全部の合計:", prices.sum())
print("列ごとの合計:", prices.sum(axis=0))
print("行ごとの平均:", prices.mean(axis=1).round(1))

print(prices * 1.1)
print("100以上だけ:", prices[prices >= 100])
print(np.where(prices >= 100, "高い", "安い"))

rate = np.array([1.0, 0.5, 0.9])
print(prices * rate)
```

```text
(2, 3) int64
全部の合計: 830
列ごとの合計: [250 170 410]
行ごとの平均: [133.3 143.3]
[[132.  88. 220.]
 [143.  99. 231.]]
100以上だけ: [120 200 130 210]
[['高い' '安い' '高い']
 ['高い' '安い' '高い']]
[[120.  40. 180.]
 [130.  45. 189.]]
```

### axisの覚え方

2行3列の表で考えます。

- `axis=0`：上から下に計算する。答えは列の数（3つ）
- `axis=1`：左から右に計算する。答えは行の数（2つ）

迷ったら、答えの `shape` を見ましょう。

### 形が違っても計算できる

最後の `prices * rate` は、2行3列と、3つの数のかけ算です。3つの数が、それぞれの行に使われます。これを「ブロードキャスト」といいます。

形が合わないと、`operands could not be broadcast together` というエラーになります。まず、両方の `.shape` を見ます。

## 間違えやすい所

```python
import numpy as np

a = np.array([1, 2, 3, 4])
part = a[:2]
part[0] = 99
print("元も変わる:", a)

safe = a[:2].copy()
safe[0] = 0
print("元はそのまま:", a)

small = np.array([250], dtype=np.uint8)
print("小さな型:", small + np.array([10], dtype=np.uint8))
print("NaNを飛ばす:", np.nanmean([1.0, np.nan, 3.0]))
print("小数を比べる:", 0.1 + 0.2 == 0.3, np.isclose(0.1 + 0.2, 0.3))

rng = np.random.default_rng(42)
print(rng.integers(1, 7, size=5))
```

```text
元も変わる: [99  2  3  4]
元はそのまま: [99  2  3  4]
小さな型: [4]
NaNを飛ばす: 2.0
小数を比べる: False True
[1 5 4 3 3]
```

- **切り取った配列を変えると、元も変わる。** 別にしたいなら `.copy()` を付ける
- **小さな型は、大きな数が入らない。** `uint8` は0から255まで。250に10を足すと4になる。画像の計算でよく起きる
- **NaNが1つあると、`mean` もNaNになる。** `nanmean` を使うか、先に原因を見る
- **小数は `==` で比べない。** `np.isclose` か `np.allclose` を使う
- 同じ乱数がほしいときは、`default_rng(42)` のように番号を決める

## 配列に1つずつ足さない

`np.append` は、毎回新しい配列を作ります。くり返すと、とても遅くなります。

```python
values = []
for number in range(1000):
    values.append(number * 2)

array = np.array(values)
```

リストに集めて、最後に1回だけ配列にします。大きさが分かっているなら、`np.empty(1000)` で先に作る方法もあります。

## 保存する

| したいこと | 書き方 |
| :--- | :--- |
| 1つの配列を保存 | `np.save("a.npy", array)` |
| 読む | `np.load("a.npy")` |
| いくつかを圧縮して保存 | `np.savez_compressed(...)` |
| CSVを読む | pandasの `read_csv` が便利 |

知らない人からもらった `.npy` に、`allow_pickle=True` を使わないでください。悪いコードが動くことがあります。

## NumPy 2で変わったこと

古い記事のコードは、NumPy 2でエラーになることがあります。

| 前 | 今 |
| :--- | :--- |
| `np.float_` | `np.float64` |
| `np.Inf`、`np.NaN` | `np.inf`、`np.nan` |
| `np.product` | `np.prod` |

ほかのライブラリが `A module that was compiled using NumPy 1.x` と出したら、そのライブラリを新しくします。

## よくある質問

### pandasと、どちらを使いますか？

列に名前がある表ならpandas、数字だけの計算、画像、行列ならNumPyが向いています。

### GPUで動きますか？

NumPyはCPUで計算します。GPUを使うなら、CuPyやPyTorchなどがあります。

### forは使ってはいけませんか？

使っても大丈夫です。数が少ないときや、前の結果を使う複雑な計算では、`for` のほうが読みやすいこともあります。

## まとめ

- 配列のまま計算すると、短く、速く書ける
- `axis=0` は列ごと、`axis=1` は行ごとの答え
- 切り取った配列は、元とつながっている
- 型の大きさとNaNに気をつける

## 参考にした資料

- [NumPy公式：初めての人のガイド](https://numpy.org/doc/stable/user/absolute_beginners.html)
- [NumPy公式：ブロードキャスト](https://numpy.org/doc/stable/user/basics.broadcasting.html)
- [NumPy公式：2.0への移り方](https://numpy.org/doc/stable/numpy_2_0_migration_guide.html)

※2026年12月に、Python 3.14で例を動かして確認しました。時間は、CPUを2つだけ使った私たちのMacでの結果です。
