---
category: python
cover: /static/images/covers/python-catboost.png
date: 2025-11-19
hatena_path: /entry/2025/11/19/090000
slug: python-catboost-面倒なデータの前処理-まだ手作業でやっていますか
summary: CatBoostは、「天気」や「都市」のような文字の列をそのまま使える機械学習ライブラリです。学習、予測、保存、空の値の注意点を、動かしたコードで説明します。
title: 'Python CatBoost: 面倒なデータの前処理、まだ手作業でやっていますか？'
description: CatBoostの使い方を、実際に動かしたPythonコードで解説。文字の列の指定、学習と予測、早期終了、重要度、保存、空の値で起こるエラーの直し方までやさしく説明します。
seo_description: CatBoostの使い方を、実際に動かしたPythonコードで解説。文字の列の指定、学習と予測、早期終了、重要度、保存、空の値で起こるエラーの直し方までやさしく説明します。
---

CatBoostは、**「天気」や「都市」のような文字の列を、そのまま使って予測できる**Pythonライブラリです。文字を数字に変える作業を減らせます。

ただし、前の準備が全部いらなくなるわけではありません。**文字の列が空のときは、「不明」などに変える必要があります。**

## CatBoostが向いているデータ

- 都市、商品、曜日など、文字の列が多い
- 行と列がある、表のデータ
- 最初から細かい調整をせずに試したい

画像、音声、長い文章には、別の方法のほうが向いています。

## インストール

```sh
pip install catboost scikit-learn pandas
```

この記事では、CatBoost 1.2.10とpandas 3.1.2で確認しました。

## カフェの売上を予測する

練習用に作ったデータです。天気、曜日、時間から売上を予測します。

```python
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

# 練習用に作った、カフェの売上データ
rows = []
for week in range(20):
    for weather, w in [("晴れ", 40), ("くもり", 15), ("雨", -20)]:
        for day, d in [("平日", 0), ("休日", 60)]:
            for time, t in [("朝", 0), ("昼", 50), ("夕方", 20)]:
                noise = (week * 7 + w + d + t) % 11 - 5
                rows.append([weather, day, time, week, 200 + w + d + t + noise])

df = pd.DataFrame(rows, columns=["weather", "day", "time", "week", "sales"])
X = df.drop(columns="sales")
y = df["sales"]
cat_features = ["weather", "day", "time"]

X_tmp, X_test, y_tmp, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
X_train, X_valid, y_train, y_valid = train_test_split(X_tmp, y_tmp, test_size=0.25, random_state=42)

model = CatBoostRegressor(
    iterations=500,
    learning_rate=0.05,
    depth=4,
    loss_function="MAE",
    random_seed=42,
    verbose=False,
    allow_writing_files=False,
    thread_count=2,
)
model.fit(
    X_train, y_train,
    cat_features=cat_features,
    eval_set=(X_valid, y_valid),
    early_stopping_rounds=30,
)

pred = model.predict(X_test)
print("平均の誤差:", round(mean_absolute_error(y_test, pred), 1))
print("平均だけで予測した誤差:", round((y_test - y_train.mean()).abs().mean(), 1))
```

```text
平均の誤差: 3.3
平均だけで予測した誤差: 40.0
```

いつも平均を答えるだけの方法より、誤差がずっと小さくなりました。ただし、これは**決まった計算で作ったデータ**です。本当のお店では、ここまできれいに当たりません。

### 大切な2つの設定

- `cat_features`：文字の列の名前を書く
- `eval_set`：学習を止める時を決めるデータを入れる

テスト用のデータは `eval_set` に入れず、最後に力を測るために残します。

## 新しい日の売上を予測する

```python
new = pd.DataFrame([{"weather": "晴れ", "day": "休日", "time": "昼", "week": 10}])
print("予測した売上:", round(model.predict(new)[0]))
```

```text
予測した売上: 348
```

新しいデータの列は、学習したときと同じ名前と順番にしましょう。

## どの列をよく使ったかを見る

```python
print(model.get_feature_importance(prettified=True))
```

```text
  Feature Id  Importances
0        day    52.590088
1    weather    26.455682
2       time    20.502380
3       week     0.451850
```

この例では、平日か休日かを一番よく使っています。これは「モデルがよく使った順番」で、原因を証明するものではありません。

## モデルを保存する

```python
model.save_model("cafe.cbm")

loaded = CatBoostRegressor()
loaded.load_model("cafe.cbm")
print(loaded.predict(new).round())
```

## 空の値で起こるエラー

数字の列の `NaN` は、そのまま使えます。文字の列に空の値があると、次のようなエラーが出ます。

```text
cat_features must be integer or string, real number values and NaN values should be converted to string.
```

学習する前に、文字に変えましょう。

```python
df["city"] = df["city"].fillna("不明")
```

予測するときの新しいデータにも、同じ処理が必要です。

## よくあるミス

### `cat_features` を書き忘れる

文字の列を数字として読もうとして、エラーになります。列の名前を全部入れてください。

### 郵便番号を普通の数字として使う

郵便番号や商品番号は、数が大きいほど良いという意味ではありません。文字に変えて `cat_features` に入れます。

### 1人に1つしかない番号を入れる

会員番号をそのまま入れても、新しい人の予測には役立ちにくいです。普通は外します。

### 分け方を考えない

売上のように時間があるデータは、古い日で学習し、新しい日でテストします。順番を混ぜると、未来を知っている状態になることがあります。

## よくある質問

### XGBoostとどちらが良いですか？

文字の列が多く、簡単に始めたいならCatBoostが便利です。今の[XGBoost](/blog/mastering-xgboost-boost-your-machine-learning-skills)も文字の列を扱えます。同じデータと分け方で、両方を比べるのが確実です。

### `catboost_info` というフォルダは消してもよいですか？

学習の記録が入るフォルダです。モデル本体ではありません。最初から作りたくないときは、上の例のように `allow_writing_files=False` を付けます。

### GPUは使えますか？

対応するNVIDIAのGPUがあれば、`task_type="GPU"` で使えます。この設定は、私たちの環境では試していません。小さなデータならCPUで十分です。

## まとめ

**文字の列を `cat_features` に書き、空の文字を「不明」に変え、最後に別のデータで測る**。この3つを守れば、CatBoostをすぐ試せます。

## 参考にした資料

- [CatBoost公式：文字の列の扱い（英語）](https://catboost.ai/docs/en/features/categorical-features)
- [CatBoost公式：空の値の扱い（英語）](https://catboost.ai/docs/en/concepts/algorithm-missing-values-processing)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
