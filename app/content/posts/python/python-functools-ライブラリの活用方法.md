---
category: python
cover: /static/images/covers/python-functools.png
date: 2025-03-10
hatena_path: /entry/2025/03/10/160422
slug: python-functools-ライブラリの活用方法
summary: Python標準ライブラリfunctoolsの3つの主要機能を実装例で解説。lru_cacheの結果キャッシュからpartialの関数部分適用まで、開発効率を上げるテクニック。
title: Python functools完全ガイド：lru_cache・partial・wrapsで関数を最適化
description: Python標準ライブラリfunctoolsで関数の高速化と最適化。lru_cacheでキャッシング、partialで部分適用、wrapsでデコレータ。
seo_title: Python functools完全ガイド：lru_cache・partial・wrapsで関数を最適化
seo_description: Python標準ライブラリfunctoolsで関数の高速化と最適化。lru_cacheでキャッシング、partialで部分適用、wrapsでデコレータ。実装例付き。
---

functoolsは、**関数をもっと便利に使う**ためのPythonの標準ライブラリです。インストールはいりません。

まず覚えるとよいのは、結果を覚える `lru_cache`、引数を決めておく `partial`、デコレーターを正しく作る `wraps` の3つです。

## よく使う機能

| やりたいこと | 機能 |
| :--- | :--- |
| 同じ計算を2回しない | `lru_cache` |
| 引数を先に決めておく | `partial` |
| デコレーターで関数の名前を守る | `wraps` |
| クラスの重い計算を1回にする | `cached_property` |
| 型によって動きを変える | `singledispatch` |
| 全部の値を1つにまとめる | `reduce` |

## lru_cache：計算の結果を覚える

同じ引数で呼ばれたら、前の結果を返します。

```python
from functools import lru_cache


@lru_cache(maxsize=128)
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


print(fibonacci(50))
print(fibonacci.cache_info())
```

```text
12586269025
CacheInfo(hits=48, misses=51, maxsize=128, currsize=51)
```

`misses=51` は、実際に計算した回数です。`hits=48` は、覚えていた結果を使った回数です。

`maxsize=128` は、最近使った128個まで覚えるという意味です。`maxsize=None` にすると、いくつでも覚えます。引数の種類が多いと、メモリが増え続けるので注意しましょう。

覚えた結果を消すには、次のようにします。

```python
fibonacci.cache_clear()
print(fibonacci.cache_info())
```

### 使ってはいけない場面

- 今の時刻や在庫など、**毎回変わる値**を返す関数
- メールを送る、ファイルに書くなど、**毎回動いてほしい**関数
- リストや辞書を引数にする関数

リストを渡すと、次のエラーになります。

```text
unhashable type: 'list'
```

リストの代わりに、タプルを渡せば使えます。

### 返したリストを変えない

```python
@lru_cache
def make_list():
    return [1, 2]


first = make_list()
first.append(3)
print(make_list())
```

```text
[1, 2, 3]
```

覚えていたリストそのものが変わってしまいました。変えられたくない値は、タプルで返すと安全です。

## partial：引数を先に決める

```python
from functools import partial


def add_tax(price, rate):
    return round(price * (1 + rate))


food_price = partial(add_tax, rate=0.08)
item_price = partial(add_tax, rate=0.10)

print(food_price(1000), item_price(1000))
```

```text
1080 1100
```

税率を先に決めて、新しい関数を2つ作りました。同じ引数を何度も書かずにすみます。お金の計算では、端数の決まりも確かめてください。

## wraps：デコレーターを正しく作る

関数にかかった時間を測るデコレーターです。

```python
import time
from functools import wraps


def measure(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            seconds = time.perf_counter() - start
            print(f"{func.__name__}: {seconds:.2f}秒")
    return wrapper


@measure
def work():
    """0.1秒かかる仕事"""
    time.sleep(0.1)


work()
print(work.__name__, "/", work.__doc__)
```

```text
work: 0.11秒
work / 0.1秒かかる仕事
```

`@wraps(func)` がないと、`work.__name__` が `wrapper` になります。エラーを調べるときに困るので、デコレーターには必ず付けましょう。

## cached_property：重い計算を1回にする

```python
from functools import cached_property


class Report:
    def __init__(self, sales):
        self.sales = sales

    @cached_property
    def total(self):
        print("計算しました")
        return sum(self.sales)


report = Report([100, 200, 300])
print(report.total)
print(report.total)
```

```text
計算しました
600
600
```

2回目は計算していません。元の `sales` を後から変えても、`total` は**古いまま**です。変えたら `del report.total` で消します。

## singledispatch：型によって動きを変える

```python
from functools import singledispatch


@singledispatch
def show(value):
    return f"その他: {value}"


@show.register
def _(value: int):
    return f"数: {value:,}"


@show.register
def _(value: list):
    return f"リスト: {len(value)}個"


print(show(12000), show(["a", "b"]), show("こんにちは"), sep="\n")
```

```text
数: 12,000
リスト: 2個
その他: こんにちは
```

最初の引数の型を見て、使う関数を選びます。`if isinstance(...)` が長くなったときに便利です。

## reduce：値を1つにまとめる

```python
from functools import reduce

print(reduce(lambda a, b: a * b, [2, 3, 4], 1))
```

`2 × 3 × 4` で24になります。最後の `1` は、始まりの値です。

足し算なら `sum()`、掛け算なら `math.prod()` のほうが読みやすいです。`reduce` は、ちょうどよい関数がないときに使いましょう。

## よくある質問

### lru_cacheとcacheは何が違いますか？

`functools.cache` は、`lru_cache(maxsize=None)` と同じです。覚える数に上限がありません。

### 覚えた結果は、プログラムを止めても残りますか？

残りません。残したいときは、ファイルやデータベースに保存します。

### メソッドにlru_cacheを付けてもよいですか？

動きますが、注意が必要です。結果を覚えている間、そのオブジェクトもメモリに残ります。引数のない計算なら、`cached_property` が使いやすいです。

## まとめ

- 同じ計算を何度もするなら `lru_cache`
- 引数を決めた関数を作るなら `partial`
- デコレーターには `wraps`
- 毎回変わる値には、結果を覚える機能を使わない

## 参考にした資料

- [Python公式：functools](https://docs.python.org/ja/3/library/functools.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
