---
category: python
cover: /static/images/covers/modin-pandas.png
date: 2025-09-17
hatena_path: /entry/2025/09/17/121421
slug: python-modin-データ処理を爆速化
summary: Modinは、pandasのコードをほぼそのまま使い、いくつかのCPUで動かすライブラリです。実際に測った時間、使えるpandasの版、注意点を説明します。
title: Modinの使い方｜pandasを速くできる場合と、遅くなる場合
seo_title: Modinの使い方｜pandasを速くできる場合と、遅くなる場合
description: Modinの使い方と、pandasより速くなる場合・遅くなる場合を、実際に測って説明します。pandas 2.3までという制限、RayとDaskの選び方、よくあるエラー、PolarsやDuckDBとの違いも分かります。
seo_description: Modinの使い方と、pandasより速くなる場合・遅くなる場合を、実際に測って説明します。pandas 2.3までという制限、RayとDaskの選び方、よくあるエラー、PolarsやDuckDBとの違いも分かります。
---

Modin（モーディン）は、pandasのコードをほぼそのまま使い、いくつかのCPUに分けて動かすライブラリです。

ただし、**いつも速くなるわけではありません。** 私たちが試すと、軽い集計ではpandasのほうがずっと速く、重い計算ではModinが速くなりました。

## 先に確かめること

2026年12月の新しい版は、2025年10月に出たModin 0.37.1です。この版は **pandas 2.2か2.3だけ** で動きます。pandas 3とは一緒に使えません。

pandas 3をもう使っているなら、Modinのために戻すより、先に「コードを直して速くする」「Polarsを使う」を考えましょう。

## インストール

今の環境のpandasが古い版に変わることがあります。**新しい環境を作って**入れてください。

```sh
python -m venv modin-env
source modin-env/bin/activate
pip install "modin[dask]"
```

後ろの `dask` は、仕事を分ける部品です。`modin[ray]` なら、Rayを使います。最初はどちらでも大丈夫です。

## 使い方

```python
if __name__ == "__main__":
    import modin.pandas as pd

    sales = pd.read_csv("sales.csv")
    print(sales.groupby("item")["price"].sum())
```

`import pandas as pd` を、`import modin.pandas as pd` に変えます。ほかは同じです。

`if __name__ == "__main__":` も大切です。MacやWindowsで `.py` のファイルから動かすとき、ないとエラーになることがあります。

## 実際に測った結果

CPUを2つだけ使い、Daskで動かしました。

| 仕事 | pandas | Modin |
| :--- | :--- | :--- |
| 100万行を100の店ごとに平均 | 0.006秒 | 0.126秒 |
| 100万行を1行ずつかけ算 | 3.2秒 | 4.0秒 |
| 2万行に重い計算 | 2.15秒 | 1.17秒 |

軽い仕事では、分ける準備とデータを渡す時間のほうが長くなります。1つ1つの計算が重いときに、分ける意味が出ます。

CPUが多いパソコンや、もっと大きなデータでは結果が変わります。**自分のデータの一部で測ってから決めてください。**

重い計算を試したコードです。

```python
import time

if __name__ == "__main__":
    import modin.pandas as md
    import pandas as pd

    def heavy(value):
        total = 0
        for i in range(3000):
            total += (i * value) % 7
        return total

    for name, lib in (("pandas", pd), ("modin", md)):
        frame = lib.DataFrame({"n": range(20_000)})
        frame["n"].sum()
        start = time.perf_counter()
        answer = frame["n"].map(heavy).sum()
        print(name, round(time.perf_counter() - start, 2), "秒", answer)
```

動かすときに、CPUの数を決められます。

```sh
MODIN_ENGINE=dask MODIN_CPUS=2 python modin_b.py
```

## Modinの前に試すこと

1行ずつかけ算する仕事は、列のまま計算すると、とても速くなります。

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

これはpandas 3で、20万行を計算した結果です。**CPUを増やすより、書き方を変えるほうが効くことがあります。**

次の順番で試しましょう。

1. `apply` や `for` を、列の計算に変える
2. 必要な列だけを `usecols` で読む
3. CSVをParquetに変える
4. それでも遅ければ、PolarsやDuckDB、Modinを比べる

## pandasの表に戻す

グラフなど、Modinの表を受け取れないライブラリがあります。

```python
normal = sales.modin.to_pandas()
```

全部のデータが1か所に集まります。メモリに入る大きさか、先に見てください。

## よくある注意

| 困ったこと | すること |
| :--- | :--- |
| `defaulting to pandas` と出る | その機能はpandasで動いている。何度も出るなら別の方法を考える |
| 最初だけ遅い | 仕事を分ける準備の時間 |
| メモリが足りない | `MODIN_CPUS` を減らす。必要な列だけ読む |
| pandas 3が入らない | Modin用の環境を分ける |

## よくある質問

### メモリより大きなデータも使えますか？

RayやDaskがディスクも使うので、少し大きなデータなら動くことがあります。でも、とても遅くなることもあります。最初から大きいと分かっているなら、DuckDBやPolarsの `scan_parquet` が向いています。

### pandasとまったく同じですか？

多くの機能は同じですが、全部ではありません。行の順番や型も含めて、小さなデータで同じ答えになるか比べてください。

### Polarsとの違いは？

Modinは、今のpandasのコードをあまり変えたくない人向けです。Polarsは書き方を覚える必要がありますが、pandasの版に縛られません。新しく作るなら、Polarsから試すのがおすすめです。

## まとめ

- Modinは、pandasのコードをいくつかのCPUで動かす
- 今の版は、pandas 2.2か2.3だけで使える
- 軽い仕事では、pandasより遅くなることがある
- 先に、1行ずつの処理を列の計算に変える

## 参考にした資料

- [Modin公式ドキュメント](https://modin.readthedocs.io/)
- [Modin（PyPI）](https://pypi.org/project/modin/)
- [pandas公式：速くする方法](https://pandas.pydata.org/docs/user_guide/enhancingperf.html)

※2026年12月に確認しました。Modinの例はModin 0.37.1とpandas 2.3.3、比べる例はpandas 3.1.2を使い、Python 3.14で動かしました。
