---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250321143123.png
date: 2025-03-21
hatena_path: /entry/2025/03/21/143148
slug: pythonのstatsmodelsライブラリ-統計モデリングとデータ分析の完全ガイド
summary: Python statsmodelsの主要機能を、OLS回帰からARIMA時系列解析まで10個の実行可能なコード例で紹介する完全ガイドです。
title: Python statsmodelsの使い方｜OLS・ロジスティック回帰・ARIMAを10コード例で解説 — OKPy
description: Python statsmodelsの基本を10個のコード例で解説。OLS回帰・ロジスティック回帰・ARIMA時系列解析・仮説検定まで、コピペで試せるサンプル付きです。
seo_title: Python statsmodelsの使い方｜OLS・ロジスティック回帰・ARIMAを10コード例で解説 — OKPy
seo_description: Python statsmodelsの基本を10個のコード例で解説。OLS回帰・ロジスティック回帰・ARIMA時系列解析・仮説検定まで、コピペで試せるサンプル付きです。
---

statsmodels は、Python で**統計モデルを当てはめて、その結果を「解釈」する**ためのライブラリです。scikit-learn が「予測の精度」を重視するのに対して、statsmodels は「どの要因がどれくらい効いているか」「その差は偶然ではないか」を、係数・標準誤差・p 値・信頼区間といった形で詳しく出してくれます。

この記事では、売上データを例に、**回帰分析（OLS）→ 結果の読み方 → ロジスティック回帰 → t 検定・分散分析 → 時系列予測（ARIMA）**の順に、実際に動くコードで使い方を説明します。

## statsmodels と scikit-learn の使い分け

| やりたいこと | 向いているライブラリ |
| :--- | :--- |
| 「広告費を 1 万円増やすと売上はいくら増えるか」を知りたい | statsmodels |
| 係数の p 値・信頼区間を見たい、レポートに載せたい | statsmodels |
| 検定（t 検定、分散分析など）をしたい | statsmodels / SciPy |
| 時系列の予測（ARIMA など）をしたい | statsmodels |
| とにかく予測精度を上げたい、大量の特徴量を使いたい | scikit-learn、LightGBM など |

## インストールと準備

```bash
pip install statsmodels pandas
```

例として、店舗ごとの広告費・価格・地域と売上のデータを作っておきます。実際の分析では、ここを自分のデータ（CSV など）に置き換えてください。

```python
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

rng = np.random.default_rng(0)
n = 200
df = pd.DataFrame({
    "ad_cost": rng.uniform(10, 100, n),      # 広告費（万円）
    "price": rng.uniform(500, 1500, n),      # 価格（円）
    "region": rng.choice(["east", "west"], n),
})
df["sales"] = (50 + 3.0 * df["ad_cost"] - 0.05 * df["price"]
               + (df["region"] == "west") * 20 + rng.normal(0, 15, n))
```

## 1. 回帰分析（OLS）：formula で書くのがおすすめ

statsmodels には、R と同じような**式（formula）**でモデルを書く方法と、配列を渡す方法があります。カテゴリ変数を自動でダミー変数にしてくれるので、まずは formula を使うのがおすすめです。

```python
model = smf.ols("sales ~ ad_cost + price + C(region)", data=df).fit()
print(model.summary())
```

`C(region)` と書くと、地域（east / west）が自動でダミー変数になります。配列で書く場合は、切片を自分で足す必要があります（`sm.add_constant` を忘れると切片なしのモデルになるので注意）。

```python
X = sm.add_constant(df[["ad_cost", "price"]])
model_arr = sm.OLS(df["sales"], X).fit()
```

## 2. summary() の読み方

`summary()` の真ん中の表が、いちばん大事な部分です。上のデータでは次のような結果になります。

```text
                        coef    std err          t      P>|t|      [0.025      0.975]
Intercept            36.9448      4.573      8.079      0.000      27.927      45.963
C(region)[T.west]    21.1054      2.001     10.549      0.000      17.160      25.051
ad_cost               3.0536      0.037     83.261      0.000       2.981       3.126
price                -0.0409      0.003    -11.832      0.000      -0.048      -0.034
```

| 列 | 意味 | この例での読み方 |
| :--- | :--- | :--- |
| coef | 係数（ほかの条件が同じときの影響の大きさ） | 広告費が 1 増えると売上が約 3.05 増える |
| std err | 係数の標準誤差（ばらつき） | 小さいほど推定が安定している |
| t | 係数 ÷ 標準誤差 | 絶対値が大きいほど「0 ではない」可能性が高い |
| P>\|t\| | p 値 | 0.05 未満なら、一般に「偶然とは言いにくい」と判断する |
| [0.025, 0.975] | 95% 信頼区間 | 広告費の効果は 2.98〜3.13 の間にあると考えられる |

`C(region)[T.west]` は「east と比べて west は売上が約 21 高い」という意味です。カテゴリ変数の係数は、**基準のカテゴリとの差**として読みます。

上の表のほかに、モデル全体の当てはまり（`R-squared`）も確認します。個別の値は属性で取り出せます。

```python
print(model.params)       # 係数
print(model.pvalues)      # p 値
print(model.conf_int())   # 信頼区間
print(model.rsquared)     # 決定係数（この例では 0.974）
```

新しいデータに対する予測も簡単です。

```python
new = pd.DataFrame({"ad_cost": [60], "price": [1000], "region": ["east"]})
print(model.predict(new))
```

## 3. 結果を信じる前のチェック

回帰分析は、前提が崩れていると係数や p 値が当てにならなくなります。最低限、次の 2 つは確認しておきましょう。

**説明変数どうしが強く相関していないか（多重共線性）**：VIF（分散拡大係数）が 10 を超える変数があれば要注意です。

```python
from statsmodels.stats.outliers_influence import variance_inflation_factor

vif = [variance_inflation_factor(X.values, i) for i in range(1, X.shape[1])]
print(dict(zip(X.columns[1:], vif)))
```

**誤差のばらつきが一定でない（不均一分散）**：その疑いがあるときは、頑健な標準誤差を使います。係数は同じで、標準誤差と p 値だけが補正されます。

```python
robust = smf.ols("sales ~ ad_cost + price + C(region)", data=df).fit(cov_type="HC3")
print(robust.summary())
```

## 4. ロジスティック回帰：「買う・買わない」を分析する

結果が 0 / 1 のとき（購入したか、解約したか など）は、ロジスティック回帰を使います。

```python
df["bought"] = (rng.uniform(0, 1, n) < 1 / (1 + np.exp(-(df["ad_cost"] - 55) / 15))).astype(int)

logit = smf.logit("bought ~ ad_cost", data=df).fit(disp=False)
print(logit.summary())
print(np.exp(logit.params))   # オッズ比
```

係数そのものは分かりにくいので、`np.exp()` で**オッズ比**に直して読むのが一般的です。この例ではオッズ比が約 1.08 なので、「広告費が 1 増えると、購入のオッズが約 8% 上がる」と読めます。

## 5. 2 つのグループの差を検定する（t 検定）

「east と west で売上に差があるか」のように、2 つのグループの平均を比べるときは t 検定を使います。

```python
from statsmodels.stats.weightstats import ttest_ind

east = df.loc[df["region"] == "east", "sales"]
west = df.loc[df["region"] == "west", "sales"]
t, p, dof = ttest_ind(east, west, usevar="unequal")   # 等分散を仮定しない（Welch）
print(t, p)
```

この例では p 値が約 0.32 で、単純に平均を比べただけでは差があるとは言えません。一方で、回帰分析では広告費と価格をそろえたうえで「west が約 21 高い」という結果でした。**ほかの要因をそろえて比べるかどうかで結論が変わる**ことがある、というのが回帰分析を使う理由の一つです。

3 つ以上のグループや、複数の要因の効果をまとめて見るときは分散分析（ANOVA）を使います。

```python
from statsmodels.stats.anova import anova_lm

print(anova_lm(model, typ=2))
```

## 6. 時系列の予測（ARIMA）

月次の売上のような時系列データは、ARIMA モデルで予測できます。

```python
from statsmodels.tsa.arima.model import ARIMA

y = pd.Series(
    100 + np.cumsum(rng.normal(0.5, 2, 120)),
    index=pd.date_range("2016-01-01", periods=120, freq="MS"),
)
fit = ARIMA(y, order=(1, 1, 1)).fit()
print(fit.forecast(steps=6))   # 6 か月先まで予測
```

`order=(p, d, q)` の決め方は、データのトレンドや自己相関を見ながら試行錯誤するのが基本です。季節性（毎年 12 月に売上が増える など）があるデータでは、`seasonal_order` を指定するか `SARIMAX` を使います。

## よくあるエラーと注意点

| 症状 | 原因 | 対処 |
| :--- | :--- | :--- |
| 切片（const）が結果にない | `sm.OLS` で `add_constant` を忘れた | formula（`smf.ols`）を使うか `sm.add_constant` を付ける |
| `PerfectSeparationError` / 収束しない | ロジスティック回帰で、ある変数だけで 0/1 が完全に分かれる | 変数を見直す、データを増やす |
| `MissingDataError` | 欠損値がある | `df.dropna()` で除くか、補完してから当てはめる |
| p 値が小さいのに効果が小さい | データが多いと小さな差でも有意になる | 係数の大きさと信頼区間も合わせて判断する |

p 値だけで「効果がある・ない」を決めつけず、**係数の大きさ・信頼区間・分析の前提**をあわせて見ることが大切です。

## まとめ

- 「どの要因がどれくらい効いているか」を知りたいなら statsmodels
- まずは `smf.ols("y ~ x1 + x2 + C(カテゴリ)", data=df)` で回帰分析
- `summary()` は coef・P>|t|・信頼区間の 3 つを中心に読む
- 0/1 の結果はロジスティック回帰、時系列の予測は ARIMA

データ分析・機械学習に使うライブラリの選び方は、[Python ライブラリの選び方](/python-libraries#ml)にまとめています。
