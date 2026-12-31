---
category: python
cover: /static/images/covers/python-sys.png
date: 2025-02-24
hatena_path: /entry/2025/02/24/195826
slug: 強力なツール-python-sys-ライブラリ
summary: sysは、動いているPythonの情報や、コマンドから渡された値を扱う標準ライブラリです。引数、終了コード、標準入力、エラー出力を、動かしたコードで説明します。
title: Python sys ライブラリの使い方｜基本から実践まで解説
description: Python sysの使い方を、実際に動かしたコードで解説。sys.argv、sys.exitと終了コード、標準入力と標準エラー出力、バージョン確認、sys.pathの注意点、argparseやosとの違いまで説明します。
seo_title: Python sys ライブラリの使い方｜基本から実践まで解説
seo_description: Python sysの使い方を、実際に動かしたコードで解説。sys.argv、sys.exitと終了コード、標準入力と標準エラー出力、バージョン確認、sys.pathの注意点、argparseやosとの違いまで説明します。
---

sysは、**動いているPythonの情報を調べたり、コマンドから渡された値を受け取ったりする**標準ライブラリです。インストールはいりません。

よく使うのは、`sys.argv`（渡された値）、`sys.exit()`（終わる）、`sys.stderr`（エラーを出す場所）の3つです。

## よく使う機能

| 書き方 | できること |
| :--- | :--- |
| `sys.argv` | コマンドから渡された値を見る |
| `sys.exit()` | プログラムを終わる |
| `sys.stdin` | 前のコマンドなどから文字を受け取る |
| `sys.stderr` | エラーの説明を出す |
| `sys.version_info` | Pythonのバージョンを調べる |
| `sys.executable` | 使っているPythonの場所を見る |

## コマンドから値を受け取る

次の内容を `hello.py` という名前で保存します。

```python
import sys

def main():
    if len(sys.argv) != 2:
        print("使い方: python hello.py 名前", file=sys.stderr)
        return 2

    print(f"{sys.argv[1]}さん、こんにちは")
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

ターミナルで動かします。

```sh
python hello.py 田中
```

```text
田中さん、こんにちは
```

`sys.argv[0]` はプログラムの名前、`sys.argv[1]` が最初に渡した値です。**受け取る値は、全部文字です。** 計算するときは `int()` などで変えます。

数を確かめずに `sys.argv[1]` を使うと、値がないときに `IndexError` になります。

### 終了コードとは？

`sys.exit(0)` は「うまくいった」、0以外は「問題があった」という合図です。自動で動かす仕組みは、この数字を見て失敗に気づきます。

## 値が多いときはargparse

説明や選べる設定が必要なら、`argparse` のほうが簡単です。

```python
import argparse

parser = argparse.ArgumentParser(description="あいさつをします")
parser.add_argument("name", help="名前")
parser.add_argument("--count", type=int, default=1, help="回数")
args = parser.parse_args()

for _ in range(args.count):
    print(f"{args.name}さん、こんにちは")
```

```sh
python hello2.py 田中 --count 2
```

```text
田中さん、こんにちは
田中さん、こんにちは
```

`--help` を付けると、使い方も自動で表示されます。

## 結果とエラーを分けて出す

```python
import sys

print("処理の結果です")
print("エラーの説明です", file=sys.stderr)
```

画面では同じように見えます。しかし、`python app.py > result.txt` のように結果を保存すると、ファイルには「処理の結果です」だけが入ります。エラーが結果に混ざりません。

## 前のコマンドから文字を受け取る

次の内容を `total.py` という名前で保存します。

```python
import sys

total = 0
for number, line in enumerate(sys.stdin, start=1):
    try:
        total += int(line)
    except ValueError:
        print(f"{number}行目は数字ではありません", file=sys.stderr)
print("合計:", total)
```

```sh
printf '10\nabc\n5\n' | python total.py
```

```text
2行目は数字ではありません
合計: 15
```

1行ずつ読むので、大きなファイルでもメモリをあまり使いません。`printf` は、MacとLinuxの書き方です。

## 画面に出る文字を変数に入れる

`sys.stdout` を自分で入れ替える方法もありますが、戻し忘れることがあります。`redirect_stdout` を使いましょう。

```python
import io
from contextlib import redirect_stdout

buffer = io.StringIO()
with redirect_stdout(buffer):
    print("あとで使う文字")
print("取り出した文字:", buffer.getvalue().strip())
```

## Pythonのバージョンと場所を調べる

```python
import sys

print(sys.version_info >= (3, 11))
print(f"{sys.version_info.major}.{sys.version_info.minor}")
```

バージョンを比べるときは、`sys.version` の文字ではなく、`sys.version_info` を使います。文字で比べると、「3.9」が「3.14」より新しいと判断されることがあります。

ライブラリを入れたのに見つからないときは、`print(sys.executable)` で、思っているPythonが動いているかを確かめます。

```sh
python -m pip install ライブラリの名前
```

このように書くと、動かすPythonと同じ場所に入れられます。

## `sys.path` を変えるときの注意

`sys.path` は、Pythonがライブラリを探す場所の一覧です。`sys.path.append()` で足せますが、別のパソコンで動かなくなる原因になります。

自分のファイルを読みたいだけなら、フォルダの形を整え、`python -m パッケージ名.ファイル名` で動かす方法を先に考えましょう。

## よくある質問

### `exit()` と `sys.exit()` の違いは？

`exit()` は、対話画面で使うためのものです。プログラムの中では `sys.exit()` を使います。

### `sys.exit()` で終わらないことがあります

`sys.exit()` は `SystemExit` という例外を出します。`except:` で全部受け取ると、止まりません。`except Exception:` なら、`SystemExit` は受け取りません。

### `sys.getsizeof()` で本当のメモリが分かりますか？

リストの場合、リスト自体の大きさだけが分かります。中に入っている物の大きさは入りません。全体を調べるなら `tracemalloc` を使います。

### 再帰の上限を増やしてもよいですか？

`sys.setrecursionlimit()` で増やせますが、大きすぎるとPythonごと止まることがあります。まず、`for` などの繰り返しに変えられないかを考えましょう。

### osとの違いは？

`sys` は動いているPython、`os` はパソコンのファイルや環境変数を扱います。ファイルの場所なら、`pathlib` が分かりやすいです。

## まとめ

小さなプログラムなら `sys.argv` と `sys.exit()`、設定が増えたら `argparse` を使いましょう。**結果は普通に出し、エラーは `sys.stderr` に出す**と、ほかの道具とも一緒に使いやすくなります。

## 参考にした資料

- [Python公式：sys](https://docs.python.org/ja/3/library/sys.html)
- [Python公式：argparse](https://docs.python.org/ja/3/library/argparse.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
