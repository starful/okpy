---
title: pandasのapplyが遅いときの直し方｜swifterはpandas 3で使える？
date: 2026-04-28
category: python
slug: pandasのapplyが遅い-swifter-でデータ処理を1行で高速化・並列化する方法徹底解説
summary: pandasのapplyを速くする方法を、実際に測って説明します。swifterはpandas 3で動かなかったので、代わりの方法を紹介します。
hatena_path: '/entry/2026/03/23/090000'
cover: /static/images/covers/pandas-apply-speed.png
seo_title: pandasのapplyが遅いときの直し方｜swifterはpandas 3で使える？
description: pandasのapplyが遅い理由と直し方。列の計算、np.where、map、2つのCPUで分ける方法を、動かしたコードと時間で比べます。swifter 1.4.0がpandas 3で動かない理由と、使う場合の条件も説明します。
seo_description: pandasのapplyが遅い理由と直し方。列の計算、np.where、map、2つのCPUで分ける方法を、動かしたコードと時間で比べます。swifter 1.4.0がpandas 3で動かない理由と、使う場合の条件も説明します。
---

pandasの `apply` が遅いとき、一番よく効くのは**1行ずつの処理をやめて、列のまま計算すること**です。

「1行足すだけで速くなる」と紹介されるswifterは、**pandas 3では動きませんでした。** 最後の版の1.4.0は、2023年7月のものです。今から新しく使うのは、おすすめしません。

## どうすればよい？

| 今していること | 変える方法 |
| :--- | :--- |
| 列どうしの足し算、かけ算 | そのまま列で計算 |
| もし〜なら | `np.where`、`np.select` |
| 決まった言葉の置き換え | `map` と辞書 |
| 文字を直す | `.str` の機能 |
| 日付を取り出す | `.dt` の機能 |
| どうしても重いPythonの計算 | CPUに分ける |

## 例1：1行ずつのかけ算をやめる

```python
import time

import numpy as np
import pandas as pd

frame = pd.DataFrame({"price": np.arange(200_000), "count": 3})

start = time.perf_counter()
a = frame.apply(lambda row: row["price"] * row["count"], axis=1)
print("1行ずつ", round(time.perf_counter() - start, 3), "秒")

start = time.perf_counter()
b = frame["price"] * frame["count"]
print("列のまま", round(time.perf_counter() - start, 4), "秒")
print("同じ答え:", a.equals(b))
```

```text
1行ずつ 0.574 秒
列のまま 0.0008 秒
同じ答え: True
```

20万行の結果です。`axis=1` の `apply` は、1行ごとに小さな表を作るので、とても時間がかかります。

## 例2：「もし」を列で書く

```python
import time

import numpy as np
import pandas as pd

frame = pd.DataFrame({"x": np.arange(1_000_000)})


def label(value):
    return "even" if value % 2 == 0 else "odd"


def measure(name, work):
    start = time.perf_counter()
    result = work()
    print(name, round(time.perf_counter() - start, 3), "秒")
    return result


a = measure("apply", lambda: frame["x"].apply(label))
b = measure("np.where", lambda: pd.Series(np.where(frame["x"] % 2 == 0, "even", "odd")))
print("同じ答え:", a.tolist() == b.tolist())
```

```text
apply 0.086 秒
np.where 0.051 秒
同じ答え: True
```

100万行でも、差は小さいですね。1つの列に使う簡単な `apply` は、思ったより速いです。**困っていないなら、読みやすいほうを選んで大丈夫です。**

条件が3つ以上なら、`np.select` が読みやすくなります。

```python
conditions = [frame["score"] >= 80, frame["score"] >= 60]
names = ["A", "B"]
frame["rank"] = np.select(conditions, names, default="C")
```

## 例3：言葉を置き換える

```python
names = {"13": "東京", "27": "大阪"}
frame["city"] = frame["code"].map(names).fillna("その他")
```

別の表にある値を使うなら、`apply` の中で探さず、`merge` でつなぎます。

## 例4：重い計算を2つのCPUで分ける

列の計算に変えられない重い処理なら、Pythonだけで分けられます。

```python
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd


def slow(value):
    total = 0
    for i in range(value):
        total += (i * i) % 7
    return total


if __name__ == "__main__":
    frame = pd.DataFrame({"n": np.arange(4000) + 20000})

    start = time.perf_counter()
    normal = frame["n"].apply(slow)
    print("apply", round(time.perf_counter() - start, 2), "秒")

    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=2) as pool:
        answers = pool.map(slow, frame["n"].tolist(), chunksize=200)
        frame["answer"] = list(answers)
    print("2つで分担", round(time.perf_counter() - start, 2), "秒")

    print("同じ答え:", normal.tolist() == frame["answer"].tolist())
```

```text
apply 3.13 秒
2つで分担 2.01 秒
同じ答え: True
```

いつも速くなるわけではありません。計算を5分の1くらいに軽くすると、分けたほうが遅くなりました（0.69秒が0.85秒）。**準備とデータを渡す時間もかかるからです。**

`if __name__ == "__main__":` は必ず書きます。`max_workers` を増やしすぎると、メモリが足りなくなることがあります。

インターネットのAPIを呼ぶ処理は、CPUではなく返事を待つ時間が長いので、`ThreadPoolExecutor` が合います。相手の決めた回数も守ってください。

## swifterを試した結果

swifterは、関数をまとめて動かせるか試し、だめならDaskで分けるか、普通の `apply` を選ぶライブラリです。

```python
frame["x"].swifter.apply(label)
```

pandas 3.1.2では、次のエラーで止まりました。

```text
TypeError: label() got an unexpected keyword argument 'convert_dtype'
```

swifterが、pandas 3で使えなくなった `convert_dtype` を渡しているためです。インストールは成功するので、動かすまで気づきません。

pandas 2.3.3では動きました。でも、上の軽い計算では普通の `apply` より速くなりませんでした。

すでに使っているコードがあるなら、次のどちらかです。

- しばらくは `pandas<3` に決めて使う
- `.swifter.apply(` を `.apply(` に戻し、遅い所だけこの記事の方法で直す

長く使うなら、2つ目がおすすめです。

## 遅い所を探す

直す前に、本当に `apply` が遅いか測ります。

```python
import time

start = time.perf_counter()
result = frame["x"].apply(label)
print(time.perf_counter() - start)
```

CSVを読む時間や、データベースを待つ時間のほうが長いこともあります。

## よくある質問

### applyは使ってはいけませんか？

使って大丈夫です。行が少ないときや、ほかの方法では読みにくいときは便利です。`axis=1` で行が多いときだけ、先に別の方法を考えましょう。

### Numbaは使えますか？

数字だけの `for` が多い計算なら、`numba` で速くできることがあります。文字や辞書を使う関数には向きません。

### Polarsに変えたほうがよいですか？

データが大きく、ほかの処理も遅いなら試す価値があります。`apply` が1か所遅いだけなら、まずそこを直すほうが簡単です。

## まとめ

- まず、1行ずつの処理を列の計算に変える
- 重い計算だけ、CPUに分ける
- swifter 1.4.0は、pandas 3では動かなかった
- 直す前と後に時間を測り、答えも比べる

## 参考にした資料

- [swifter（GitHub）](https://github.com/jmcarpenter2/swifter)
- [pandas公式：速くする方法](https://pandas.pydata.org/docs/user_guide/enhancingperf.html)
- [Python公式：concurrent.futures](https://docs.python.org/ja/3/library/concurrent.futures.html)

※2026年12月に、Python 3.14で例を動かして確認しました。時間は、CPUを2つだけ使った私たちのMacでの結果です。
