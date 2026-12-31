---
category: python
cover: /static/images/covers/python-math.png
date: 2025-03-03
hatena_path: /entry/2025/03/03/154158
slug: python-math-ライブラリ完全ガイド
summary: Pythonのmathは、平方根、切り上げ、三角関数、logなどを計算する標準の道具です。よく使う命令を、動かした結果と一緒に説明します。
title: Python mathの使い方｜切り上げ・平方根・三角関数・logの一覧と例
seo_title: Python mathの使い方｜切り上げ・平方根・三角関数・logの一覧と例
description: Pythonのmathモジュールの使い方を一覧と例で解説。切り上げと切り捨て、平方根、小数の比べ方、角度の計算、log、階乗と最大公約数、2地点の距離、エラーの直し方まで動かした結果で説明します。
seo_description: Pythonのmathモジュールの使い方を一覧と例で解説。切り上げと切り捨て、平方根、小数の比べ方、角度の計算、log、階乗と最大公約数、2地点の距離、エラーの直し方まで動かした結果で説明します。
---

`math` は、平方根や三角関数を計算するPythonの標準の道具です。インストールはいりません。

```python
import math
```

## よく使う命令

| やりたいこと | 命令 | 例の答え |
| :--- | :--- | :--- |
| 切り上げ | `math.ceil(3.2)` | 4 |
| 切り捨て | `math.floor(3.8)` | 3 |
| 平方根 | `math.sqrt(16)` | 4.0 |
| 円周率 | `math.pi` | 3.14159… |
| 度をラジアンに | `math.radians(180)` | 3.14159… |
| 最大公約数 | `math.gcd(36, 60)` | 12 |
| 小数を比べる | `math.isclose(a, b)` | TrueかFalse |

足し算の `sum`、絶対値の `abs`、`round` は、`math` がなくても使えます。

## 切り上げと切り捨て

```python
import math

print(math.ceil(3.2), math.floor(3.8), math.trunc(3.8))
print(math.ceil(-3.2), math.floor(-3.8), math.trunc(-3.8))
print(round(2.5), round(3.5))
```

```text
4 3 3
-3 -4 -3
2 4
```

マイナスの数では、`floor` と `trunc` の答えが違います。`floor` は小さいほうへ、`trunc` は0のほうへ動きます。

**`round(2.5)` は3ではなく2です。** ちょうど真ん中のときは、偶数になります。お金などで普通の四捨五入が必要なら、次のように書きます。

```python
from decimal import ROUND_HALF_UP, Decimal

print(Decimal("2.5").quantize(Decimal("1"), rounding=ROUND_HALF_UP))  # 3
```

## 平方根と距離

```python
import math

print(math.sqrt(16))
print(math.isqrt(17))
print(math.hypot(3, 4))
print(math.dist((0, 0), (3, 4)))
```

```text
4.0
4
5.0
5.0
```

- `sqrt`：答えは小数になる
- `isqrt`：整数の平方根。小数の部分は捨てる
- `hypot`：直角三角形の一番長い辺
- `dist`：2つの点の距離

## 小数を比べる

```python
import math

print(0.1 + 0.2 == 0.3)
print(math.isclose(0.1 + 0.2, 0.3))
print(math.isclose(0.0, 1e-12))
print(math.isclose(0.0, 1e-12, abs_tol=1e-9))
```

```text
False
True
False
True
```

コンピューターの小数には、とても小さなずれがあります。`==` ではなく `isclose` を使いましょう。

**0と比べるときは `abs_tol` が必要**です。最初の設定では、0にとても近い数でも `False` になります。

## 三角関数

`sin` や `cos` には、度ではなくラジアンを渡します。

```python
import math

angle = math.radians(30)
print(round(math.sin(angle), 3))
print(round(math.cos(angle), 3))
print(math.degrees(math.pi))
print(round(math.degrees(math.atan2(1, 1)), 1))
```

```text
0.5
0.866
180.0
45.0
```

`math.sin(30)` と書くと、30度ではなく30ラジアンの答えになります。よくある間違いです。

`atan2` は `(y, x)` の順番です。`x` が先ではありません。

## logと指数

```python
import math

print(round(math.log(math.e), 3))
print(math.log10(1000))
print(math.log2(8))
print(round(math.exp(1), 5))
```

```text
1.0
3.0
3.0
2.71828
```

`math.log(x)` は、10ではなく `e` を使うlogです。10なら `log10`、2なら `log2` を使います。

## 整数の計算

```python
import math

print(math.factorial(5))
print(math.gcd(36, 60), math.lcm(4, 6))
print(math.comb(5, 2), math.perm(5, 2))
print(math.prod([2, 3, 4]))
```

```text
120
12 12
10 20
24
```

- `factorial`：階乗。5なら 5×4×3×2×1
- `gcd` と `lcm`：最大公約数と最小公倍数
- `comb`：5人から2人を選ぶ方法の数
- `perm`：5人から2人を選んで並べる方法の数
- `prod`：全部をかける

Python 3.15では、`factorial`、`gcd`、`lcm`、`comb`、`perm`、`isqrt` のために `math.integer` ができました。今までの `math.gcd` なども使えますが、3.15以降だけで動くコードなら、新しいほうがすすめられています。

## 例：2つの駅の距離

緯度と経度から、だいたいの距離を出します。

```python
import math


def distance_km(lat1, lon1, lat2, lon2):
    """地球を丸い球と考えて、2地点の距離を出す"""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


# 東京駅から大阪駅
print(round(distance_km(35.681, 139.767, 34.702, 135.496)), "km")
```

```text
403 km
```

道の長さではなく、まっすぐ進んだときの距離です。

## エラーになるとき

```python
import math

try:
    math.sqrt(-1)
except ValueError as e:
    print("ValueError:", e)

import cmath
print(cmath.sqrt(-1))
```

```text
ValueError: expected a nonnegative input, got -1.0
1j
```

マイナスの数の平方根は、`math` では計算できません。複素数が必要なら `cmath` を使います。

## よくある質問

### mathとNumPyのどちらを使いますか？

数が1つなら `math`、たくさんの数を一度に計算するならNumPyです。`math.sqrt([1, 4, 9])` はエラーになりますが、`np.sqrt([1, 4, 9])` は使えます。

### お金の計算に使えますか？

小数のずれが困るので、`Decimal` か、円のような整数で計算しましょう。

### 平均や標準偏差は？

標準の `statistics` を使います。例は `statistics.mean([1, 2, 3])` です。

## まとめ

- 切り上げは `ceil`、切り捨ては `floor`
- 角度は `radians` で変えてから使う
- 小数は `isclose` で比べる
- たくさんの数にはNumPyを使う

## 参考にした資料

- [Python公式：math](https://docs.python.org/ja/3/library/math.html)
- [Python公式：math.integer](https://docs.python.org/3/library/math.integer.html)
- [Python公式：decimal](https://docs.python.org/ja/3/library/decimal.html)

※Python 3.14で確認しました（2026年12月）。
