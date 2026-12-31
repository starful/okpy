---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250204141429.png
date: 2025-02-18
hatena_path: /entry/2025/02/18/142419
slug: pythonと金融業界
summary: Pythonで株価のようなデータを調べる方法を、練習用のデータで説明します。値動き、下がった大きさ、売買ルールの検証、間違えやすい点が分かります。
title: Pythonで金融データを分析する方法｜値動き・リスク・売買ルールの確かめ方
description: Pythonで金融データを分析する方法を、実際に動かしたコードで解説。値動きの計算、最大の下落、グラフ、売買ルールの検証、組み合わせの計算、未来の情報を使うミスの防ぎ方まで説明します。
seo_description: Pythonで金融データを分析する方法を、実際に動かしたコードで解説。値動きの計算、最大の下落、グラフ、売買ルールの検証、組み合わせの計算、未来の情報を使うミスの防ぎ方まで説明します。
seo_title: Pythonで金融データを分析する方法｜値動き・リスク・売買ルールの確かめ方
---

Pythonは、金融の仕事で、**データの集計、リスクの計算、報告書づくりの自動化**などに使われます。

初めて学ぶなら、株価の予測より先に、**値動きを正しく計算し、ルールを正しく確かめる方法**を覚えましょう。この記事では、本物の株価ではなく、練習用に作ったデータを使います。

※この記事はプログラミングの説明です。投資をすすめるものではありません。

## 金融の仕事でPythonが使われる場面

| 仕事 | Pythonですること |
| :--- | :--- |
| データの集計 | 取引や値段の表をまとめる |
| リスクの管理 | 大きく下がった場合の損を計算する |
| 報告 | 毎日の表やグラフを自動で作る |
| 不正を見つける | いつもと違う取引を探す |
| 研究 | 売買のルールを昔のデータで試す |

## 使うライブラリ

```sh
pip install pandas numpy matplotlib scipy
```

- **pandas**：日付のある表を扱う
- **NumPy**：たくさんの数字を計算する
- **Matplotlib**：グラフを描く
- **SciPy**：条件に合う組み合わせを探す

## 練習用の値段を作る

3つの会社の値段を、乱数で作ります。`default_rng(42)` の数字が同じなら、同じデータを作れます。

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dates = pd.bdate_range("2024-01-01", periods=750)
daily = rng.normal(loc=0.0003, scale=[0.008, 0.012, 0.018], size=(750, 3))
prices = pd.DataFrame(
    100 * np.cumprod(1 + daily, axis=0),
    index=dates,
    columns=["A社", "B社", "C社"],
)
print(prices.head(3).round(2))
```

```text
                A社     B社      C社
2024-01-01  100.27  98.78  101.38
2024-01-02  101.06  96.50   99.03
2024-01-03  101.19  96.16   99.03
```

次のコードは、上から順に続けて動かしてください。

## 1日の変化とばらつきを計算する

```python
returns = prices.pct_change().dropna()

print("1日の変化の平均:")
print((returns.mean() * 100).round(3))
print("1年のばらつき（%）:")
print((returns.std() * np.sqrt(252) * 100).round(1))
```

```text
1日の変化の平均:
A社   -0.001
B社   -0.023
C社   -0.086
dtype: float64
1年のばらつき（%）:
A社    12.8
B社    18.6
C社    28.6
dtype: float64
```

ばらつきが大きいほど、値段が大きく動いたことを表します。252は、1年に取引がある日数の目安としてよく使われる数字です。

## どのくらい下がったかを見る

一番高いところから、最大で何%下がったかを計算します。

```python
def max_drawdown(price):
    peak = price.cummax()          # その日までの一番高い値段
    return (price / peak - 1).min()

print((prices.apply(max_drawdown) * 100).round(1))
```

```text
A社   -21.4
B社   -31.1
C社   -68.3
dtype: float64
```

平均だけでは、途中の大きな下落が見えません。ばらつきと一緒に確かめましょう。

## グラフにする

```python
import matplotlib.pyplot as plt

ax = prices.plot(figsize=(9, 4), title="Sample prices")
ax.legend(["A", "B", "C"])
ax.set_ylabel("Price")
plt.tight_layout()
plt.savefig("prices.png")
```

Matplotlibでは、日本語の文字が四角になることがあります。ここでは英語の名前を使いました。

## 売買のルールを試す

20日の平均が100日の平均より高いときだけ持つ、という簡単なルールを試します。

```python
price = prices["A社"]
short = price.rolling(20).mean()
long = price.rolling(100).mean()

# 今日の終わりに決めて、次の日から持つ
position = (short > long).astype(int).shift(1).fillna(0)

cost = 0.001  # 売り買い1回ごとに0.1%かかると考える
trades = position.diff().abs().fillna(0)
strategy = position * price.pct_change().fillna(0) - trades * cost

print("ルールで売り買い:", round(((1 + strategy).prod() - 1) * 100, 1), "%")
print("ずっと持つ:", round((price.iloc[-1] / price.iloc[0] - 1) * 100, 1), "%")
print("売り買いの回数:", int(trades.sum()))
```

```text
ルールで売り買い: -7.3 %
ずっと持つ: -3.3 %
売り買いの回数: 9
```

この練習データでは、**ルールを使ったほうが悪い結果**になりました。乱数で作った値段なので、ルールに特別な力がないのは自然なことです。

### `shift(1)` が大切な理由

今日の平均は、今日の値段が決まった後でしか分かりません。それなのに今日の値上がりを利益に入れると、**未来を知っていた計算**になります。

`shift(1)` を付けると、今日決めて、次の日から持つ計算になります。これがない例は、インターネットの記事でもよく見られます。

## 3社の組み合わせを計算する

全体のばらつきが一番小さくなる割合を探します。

```python
from scipy.optimize import minimize

cov = returns.cov().to_numpy() * 252
n = len(returns.columns)

result = minimize(
    lambda w: w @ cov @ w,
    x0=np.full(n, 1 / n),
    bounds=[(0, 1)] * n,
    constraints={"type": "eq", "fun": lambda w: w.sum() - 1},
)
print(result.success, dict(zip(returns.columns, result.x.round(2).tolist())))
```

```text
True {'A社': 0.61, 'B社': 0.28, 'C社': 0.11}
```

ばらつきが小さいA社が多くなりました。これは**過去のデータでばらつきが小さかった組み合わせ**です。これから損をしない、という意味ではありません。

## 本物の株価を使うとき

`yfinance` というライブラリで、Yahoo! Financeのデータを取る方法がよく紹介されています。ただし、公式の説明では次のように書かれています。

- Yahooが作った、または認めたものではない
- 研究と学習のためのもの
- データの利用は、個人で使う場合に限られる

仕事やサービスで使うなら、使う条件がはっきりしたデータを契約しましょう。急にデータが取れなくなることもあります。

## よくある間違い

- **今ある会社だけで試す**：なくなった会社を入れないと、結果が良く見えます
- **手数料や税金を入れない**：売り買いが多いルールほど、本当の結果と離れます
- **良い結果が出るまで設定を変える**：そのデータにだけ合うルールになります
- **株の分割を考えない**：値段が急に半分になったように見えます
- **お金の計算に普通の小数を使う**：小さなずれが出ます

最後の点は、`Decimal` を使うと防げます。

```python
from decimal import Decimal

print(0.1 + 0.2)
print(Decimal("0.1") + Decimal("0.2"))
```

```text
0.30000000000000004
0.3
```

## よくある質問

### Pythonで株価を予測できますか？

予測の数字を出すことはできます。しかし、当たり続ける保証はありません。昔のデータで良い結果でも、将来は違うことがあります。

### 金融の知識がなくても始められますか？

始められます。まず、値段、変化の割合、ばらつきの3つを理解しましょう。

### 金融の仕事を目指すには、何を作るとよいですか？

売買の成績より、**データの確認、計算の理由、弱点の説明**が分かる作品がおすすめです。同じ結果をほかの人も出せるように、データの作り方も書きましょう。

### 自動で売買してもよいですか？

プログラムの間違いで、大きな損が出ることがあります。証券会社の決まりも確認が必要です。この記事のコードは練習用なので、本当の取引には使わないでください。

## まとめ

**変化を計算し、下がった大きさを見て、未来の情報を使わずにルールを試す**。この順番を守ると、数字にだまされにくくなります。まず練習用のデータで、自分の計算を説明できるようにしましょう。

## 参考にした資料

- [pandas公式：ユーザーガイド（英語）](https://pandas.pydata.org/docs/user_guide/index.html)
- [SciPy公式：minimize（英語）](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html)
- [yfinance公式：使う前の注意（英語）](https://github.com/ranaroussi/yfinance)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
