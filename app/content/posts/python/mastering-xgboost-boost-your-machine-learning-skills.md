---
category: python
cover: https://storage.googleapis.com/ok-project-assets/okpy/20250402095958.png
date: 2025-04-20
hatena_path: /entry/2025/04/20/161008
slug: mastering-xgboost-boost-your-machine-learning-skills
summary: XGBoostは、表のデータから予測するためのPythonライブラリです。学習、早く止める設定、保存、よくあるミスを、動かしたコードで説明します。
title: XGBoostの使い方｜インストールから予測・保存・よくあるミスまで
description: XGBoostの使い方を、実際に動かしたPythonコードで解説。インストール、学習と予測、早期終了、交差検証、保存、欠損値、過学習を防ぐ設定までやさしく説明します。
seo_description: XGBoostの使い方を、実際に動かしたPythonコードで解説。インストール、学習と予測、早期終了、交差検証、保存、欠損値、過学習を防ぐ設定までやさしく説明します。
seo_title: XGBoostの使い方｜インストールから予測・保存・よくあるミスまで
---

XGBoostは、**表のデータから、数字や種類を予測する**ときに使うPythonライブラリです。小さな決定木を順番に作り、前の間違いを少しずつ直します。

まず `XGBClassifier` で学習し、**途中で確認するデータ**を使って早く止める形を覚えましょう。

## XGBoostが向いていること

| やりたいこと | XGBoost |
| :--- | :--- |
| 売上や価格を予測する | 向いている（`XGBRegressor`） |
| 解約する人を見つける | 向いている（`XGBClassifier`） |
| 画像や長い文章を扱う | 深層学習のほうが向いている |
| 理由を1つの式で説明する | 線形モデルのほうが分かりやすい |

## インストール

```sh
pip install xgboost scikit-learn pandas
```

この記事では、XGBoost 3.5.0とscikit-learn 1.10.0で確認しました。

## 学習して予測する

scikit-learnに入っている、乳がんの検査データを使います。練習用の例で、病気の判断に使うものではありません。

```python
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

data = load_breast_cancer(as_frame=True)
X, y = data.data, data.target  # 0が悪性、1が良性

# 60%を学習、20%を途中の確認、20%を最後のテストに使う
X_tmp, X_test, y_tmp, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
X_train, X_valid, y_train, y_valid = train_test_split(
    X_tmp, y_tmp, test_size=0.25, random_state=42, stratify=y_tmp
)

model = XGBClassifier(
    n_estimators=1000,
    learning_rate=0.05,
    max_depth=3,
    eval_metric="logloss",
    early_stopping_rounds=20,
    random_state=42,
    n_jobs=2,
)
model.fit(X_train, y_train, eval_set=[(X_valid, y_valid)], verbose=False)

pred = model.predict(X_test)
proba = model.predict_proba(X_test)[:, 1]
print("使った木の数:", model.best_iteration + 1)
print("正解率:", round(accuracy_score(y_test, pred), 3))
print("ROC AUC:", round(roc_auc_score(y_test, proba), 3))
```

私たちの環境では、次の結果になりました。

```text
使った木の数: 194
正解率: 0.939
ROC AUC: 0.992
```

数字は、ライブラリのバージョンやパソコンによって少し変わることがあります。

### データを3つに分ける理由

- **学習用**：モデルが答えを覚える
- **確認用**：いつ学習を止めるかを決める
- **テスト用**：最後に1回だけ力を測る

テスト用のデータを見ながら止めると、本当の力より良い数字が出やすくなります。そのため、`eval_set` には確認用を入れます。

`early_stopping_rounds=20` は、「20回続けて良くならなければ止める」という意味です。今の書き方では、`fit()` ではなく**モデルを作るとき**に書きます。`use_label_encoder=False` も、もう必要ありません。

## 最初に変える設定

| 設定 | 意味 | 変え方の目安 |
| :--- | :--- | :--- |
| `learning_rate` | 1回に直す大きさ | 小さくすると、木がたくさん必要 |
| `max_depth` | 木の深さ | 大きいほど、覚えすぎやすい |
| `n_estimators` | 木の最大の数 | 早く止める設定と一緒に使う |
| `subsample` | 1本の木に使う行の割合 | 1より小さくすると、覚えすぎを減らせることがある |

一度に全部を変えず、1つずつ確かめましょう。

## 何回かに分けて力を測る

データの分け方で、結果はたまたま良くなることがあります。5回に分けて測ると、ばらつきも分かります。

```python
from sklearn.model_selection import StratifiedKFold, cross_val_score

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_model = XGBClassifier(n_estimators=100, learning_rate=0.05, max_depth=3, random_state=42, n_jobs=2)
scores = cross_val_score(cv_model, X, y, cv=cv, scoring="roc_auc")
print("平均:", scores.mean().round(3), "ばらつき:", scores.std().round(3))
```

```text
平均: 0.99 ばらつき: 0.007
```

## どの列をよく使ったかを見る

```python
import pandas as pd

importance = pd.Series(model.feature_importances_, index=X.columns)
print(importance.sort_values(ascending=False).head(5).round(3))
```

ここで分かるのは、**モデルが予測によく使った列**です。「その列が原因で結果が変わった」という意味ではありません。

1件ごとの理由も見たいときは、SHAPというライブラリが使えます。

```python
import shap

explainer = shap.TreeExplainer(model)
values = explainer(X_test)
print(values.shape)
```

`pip install shap` が必要です。結果の `(114, 30)` は、114人分について、30列それぞれの影響を計算したという意味です。

## モデルを保存する

```python
model.save_model("model.json")

loaded = XGBClassifier()
loaded.load_model("model.json")
print((loaded.predict(X_test) == pred).all())
```

`True` と出れば、保存する前と同じ予測です。別のバージョンでも開きやすいように、`pickle` より `save_model()` を使いましょう。

## 空の値と文字の列を使う

XGBoostは、空の数字（`NaN`）をそのまま扱えます。文字の列は、pandasの `Categorical` にして、`enable_categorical=True` を付けます。

```python
import numpy as np
import pandas as pd
from xgboost import XGBClassifier

df = pd.DataFrame({
    "age": [25, np.nan, 40, 35, 52, 29],
    "city": pd.Categorical(["東京", "大阪", None, "東京", "福岡", "大阪"]),
})
target = [0, 1, 1, 0, 1, 0]

small = XGBClassifier(n_estimators=5, enable_categorical=True, random_state=42)
small.fit(df, target)
print(small.predict(df).shape)
```

6行だけの例なので、書き方の確認用です。予測の力は測れません。

## よくあるミス

### 正解率だけを見る

100人のうち5人だけが解約するデータでは、全員を「解約しない」と予測しても正解率は95%です。見つけたい人をどのくらい見つけたか（再現率）も見ましょう。

### 未来の情報を入れてしまう

「解約した日」のように、予測するときには分からない列は使えません。時間のあるデータは、古い期間で学習し、新しい期間でテストします。

### `max_depth` を大きくしすぎる

学習用だけ成績が良く、確認用が悪いなら、覚えすぎです。木を浅くするか、`learning_rate` を小さくして試します。

## よくある質問

### LightGBMやCatBoostとの違いは？

3つとも、小さな決定木を順番に作る仲間です。文字の列が多いなら[CatBoost](/blog/python-catboost-面倒なデータの前処理-まだ手作業でやっていますか)、大きなデータなら[LightGBM](/blog/python-lightgbm-機械学習の予測モデル-まだ実行に時間がかかっていますか)も試しましょう。どれが一番良いかは、データによって変わります。

### GPUは必要ですか？

小さなデータなら必要ありません。対応するNVIDIAのGPUがあれば、`device="cuda"` を付けて使えます。この設定は、私たちの環境では試していません。

### 数字の大きさをそろえる必要はありますか？

普通の決定木を使う場合は、ほとんど必要ありません。値の大小で分けるためです。

## まとめ

**データを3つに分け、確認用で早く止め、テスト用で最後に測る**。この形を守れば、最初のモデルとして十分に使えます。

## 参考にした資料

- [XGBoost公式：Pythonの使い方（英語）](https://xgboost.readthedocs.io/en/stable/python/python_intro.html)
- [XGBoost公式：インストール（英語）](https://xgboost.readthedocs.io/en/stable/install.html)
- [XGBoost公式：文字の列の扱い（英語）](https://xgboost.readthedocs.io/en/stable/tutorials/categorical.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
