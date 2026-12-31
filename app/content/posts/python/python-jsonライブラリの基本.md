---
category: python
cover: /static/images/covers/python-json.png
date: 2025-03-06
hatena_path: /entry/2025/03/06/095718
slug: python-jsonライブラリの基本
summary: Python 標準ライブラリの json は、JSON（JavaScript Object Notation）データを扱うための便利なツールです。本記事では、json
  ライブラリの基本概念から実践的な使用例までを詳しく解説します。
title: PythonでJSONを扱う基本：jsonモジュールの使い方（読み込み・書き込み・変換）
description: Python標準のjsonモジュールを使って、JSONデータの変換（エンコード・デコード）、読み込み（load/loads）、書き込み（dump/dumps）を行う基本手順を初心者向けに解説します。
seo_title: Python JSON変換・読み込み・書き込み徹底解説（loads/dumpsの使い方） | OKPy
seo_description: Pythonの標準jsonライブラリを使ったJSONデータの読み込み（load/loads）、書き込み（dump/dumps）、日本語エンコードなどの変換方法をコード付きでわかりやすく解説します。
---

PythonでJSONを使うときは、標準の `json` を使います。インストールはいりません。

覚える命令は4つです。**最後に `s` が付くと文字列、付かないとファイル**と覚えましょう。

| やりたいこと | 文字列 | ファイル |
| :--- | :--- | :--- |
| Python → JSON | `json.dumps()` | `json.dump()` |
| JSON → Python | `json.loads()` | `json.load()` |

## 文字列に変える・戻す

```python
import json

data = {"name": "佐藤", "age": 25, "skills": ["Python", "SQL"], "admin": False, "memo": None}

text = json.dumps(data, ensure_ascii=False)
print(text)

back = json.loads(text)
print(back["name"], back["skills"][0])
print(back == data)
```

```text
{"name": "佐藤", "age": 25, "skills": ["Python", "SQL"], "admin": false, "memo": null}
佐藤 Python
True
```

`ensure_ascii=False` を付けないと、日本語が `\u4f50` のような形になります。間違いではありませんが、人が読みにくくなります。

Pythonの `False` は `false` に、`None` は `null` に変わります。

## ファイルに書く・読む

```python
import json
from pathlib import Path

data = {"name": "佐藤", "skills": ["Python", "SQL"]}

with open("user.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(Path("user.json").read_text(encoding="utf-8"))

with open("user.json", encoding="utf-8") as f:
    user = json.load(f)

print(user["name"])
```

```text
{
  "name": "佐藤",
  "skills": [
    "Python",
    "SQL"
  ]
}
佐藤
```

- `encoding="utf-8"`：日本語が壊れるのを防ぐ
- `indent=2`：改行して見やすくする

## 深い所の値を取る

```python
import json

user = json.loads('{"user": {"name": "佐藤", "address": null}}')

print(user["user"]["name"])
print(user["user"].get("mail", "登録なし"))

address = user["user"].get("address") or {}
print(address.get("city", "住所なし"))
```

```text
佐藤
登録なし
住所なし
```

名前がないかもしれないときは `get()` を使います。値が `null` のときは `None` になるので、`or {}` を付けると止まりません。

## エラーの場所を見つける

```python
import json

for text in ["{'name': 'Sato'}", '{"name": "Sato",}', ""]:
    try:
        json.loads(text)
    except json.JSONDecodeError as e:
        print(f"{e.lineno}行目 {e.colno}文字目: {e.msg}")
```

```text
1行目 2文字目: Expecting property name enclosed in double quotes
1行目 16文字目: Illegal trailing comma before end of object
1行目 1文字目: Expecting value
```

順番に、次の原因です。

1. `'` を使っている。JSONでは `"` を使う
2. 最後に余分な `,` がある
3. 中身が空。Webから取ったなら、エラーの画面が返っていないかも見る

ファイルが正しいかは、コマンドでも調べられます。

```sh
python -m json user.json
```

`python -m json` は3.14から使えます。それより前は `python -m json.tool user.json` です。

## 日付や細かい数を入れる

日付や `Decimal` は、そのままではJSONにできません。変え方を `default` で教えます。

```python
import json
from datetime import date
from decimal import Decimal


def convert(value):
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"{type(value).__name__} はJSONにできません")


order = {"day": date(2026, 12, 31), "price": Decimal("19.90")}
print(json.dumps(order, default=convert))
```

```text
{"day": "2026-12-31", "price": "19.90"}
```

読み込んだときは文字列のままです。`date.fromisoformat()` や `Decimal()` で戻します。

## 変えると形が変わるもの

```python
import json

print(json.loads(json.dumps({1: "one", "pair": (1, 2)})))
print(json.dumps(float("nan")))
try:
    json.dumps(float("nan"), allow_nan=False)
except ValueError as e:
    print("ValueError:", e)
```

```text
{'1': 'one', 'pair': [1, 2]}
NaN
ValueError: Out of range float values are not JSON compliant: nan
```

- 数字のキーは、文字の `"1"` になる
- タプルは、リストになる
- `NaN` は正しいJSONではない。ほかの言語で読めないことがある

外に渡すデータでは、`allow_nan=False` を付けると早く気づけます。

## 大きなデータは1行ずつ

普通のJSONは、全部を一度にメモリーへ入れます。ログなどは、1行に1つのJSONを書く「JSON Lines」が便利です。

```python
import json

with open("log.jsonl", "w", encoding="utf-8") as f:
    for row in [{"id": 1, "ok": True}, {"id": 2, "ok": False}]:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

with open("log.jsonl", encoding="utf-8") as f:
    for line in f:
        row = json.loads(line)
        print(row["id"], row["ok"])
```

```text
1 True
2 False
```

## よくある質問

### pickleとの違いは？

JSONは、ほかの言語でも読めます。`pickle` はPythonだけのもので、**知らない人のファイルを開くと危険な命令が動く**ことがあります。データの受け渡しにはJSONを使いましょう。

### 知らない人のJSONを読んでも安全ですか？

命令は動きませんが、とても大きいデータでメモリーがなくなることがあります。先に大きさの上限を決めます。必要な名前や型がそろっているかは、[Pydantic](/blog/pythonのデータバリデーション決定版-pydantic-v2の使い方とメリットを徹底解説)で確かめられます。

### コメントを書けますか？

JSONには書けません。人が書く設定ファイルなら、TOMLも選べます。

### 2つのJSONを合わせるには？

辞書にしてから `a | b` と書きます。同じ名前があると、右の値になります。中の辞書までは合わせません。

## まとめ

- 文字列は `dumps` と `loads`、ファイルは `dump` と `load`
- 日本語は `ensure_ascii=False` と `encoding="utf-8"`
- 値がないかもしれない所は `get()`
- エラーは、行と文字の番号を見る

## 参考にした資料

- [Python公式：json](https://docs.python.org/ja/3/library/json.html)
- [Python公式：pickle](https://docs.python.org/ja/3/library/pickle.html)

※Python 3.14で確認しました（2026年12月）。
