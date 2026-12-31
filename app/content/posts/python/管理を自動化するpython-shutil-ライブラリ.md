---
category: python
cover: /static/images/covers/python-shutil.png
date: 2025-03-14
hatena_path: /entry/2025/03/14/163414
slug: 管理を自動化するpython-shutil-ライブラリ
summary: shutilは、ファイルやフォルダのコピー、移動、削除、圧縮ができるPythonの標準ライブラリです。安全に使う方法とバックアップの例を、動かしたコードで説明します。
title: Python shutilの使い方｜コピー・移動・削除・圧縮とバックアップの例
description: Python shutilの使い方を、実際に動かしたコードで解説。copy2とcopytree、move、rmtreeを安全に使う方法、ZIPの作成と展開、バックアップの自動化、よくあるエラーまで説明します。
seo_title: Python shutilの使い方｜コピー・移動・削除・圧縮とバックアップの例
seo_description: Python shutilの使い方を、実際に動かしたコードで解説。copy2とcopytree、move、rmtreeを安全に使う方法、ZIPの作成と展開、バックアップの自動化、よくあるエラーまで説明します。
---

shutilは、**ファイルやフォルダをまとめてコピー、移動、削除、圧縮する**ためのPythonの標準ライブラリです。インストールはいりません。

一番気をつけるのは `rmtree()` です。**ごみ箱に入らず、すぐに消えます。** 最初は練習用のフォルダで試しましょう。

## よく使う命令

| やりたいこと | 命令 |
| :--- | :--- |
| ファイルをコピー | `shutil.copy2()` |
| フォルダをコピー | `shutil.copytree()` |
| 移動、名前を変える | `shutil.move()` |
| フォルダを消す | `shutil.rmtree()` |
| ZIPにする | `shutil.make_archive()` |
| ZIPを開く | `shutil.unpack_archive()` |

## 練習用のフォルダを作る

次のコードは、今いる場所に `shutil_test` というフォルダを作ります。この後の例は、上から順に続けて動かしてください。

```python
from pathlib import Path

base = Path("shutil_test")
(base / "data" / "img").mkdir(parents=True, exist_ok=True)
(base / "data" / "memo.txt").write_text("メモ", encoding="utf-8")
(base / "data" / "old.tmp").write_text("いらないファイル", encoding="utf-8")
(base / "data" / "img" / "photo.txt").write_text("写真の代わり", encoding="utf-8")
```

## ファイルをコピーする

```python
import shutil

shutil.copy2(base / "data" / "memo.txt", base / "memo_copy.txt")
print((base / "memo_copy.txt").exists())
```

コピーの命令は、残す情報が違います。

| 命令 | コピーするもの |
| :--- | :--- |
| `copyfile()` | 中身だけ |
| `copy()` | 中身と、読む・書く権限 |
| `copy2()` | 上の2つと、更新日時など |

迷ったら `copy2()` を使いましょう。

同じ名前のファイルがあると、**確認なしで上書き**します。残したいときは、先に調べます。

```python
target = base / "memo_copy.txt"
if target.exists():
    print("同じ名前があるので、コピーしません")
else:
    shutil.copy2(base / "data" / "memo.txt", target)
```

## フォルダをコピーする

いらないファイルを除いてコピーできます。

```python
shutil.copytree(
    base / "data",
    base / "backup",
    ignore=shutil.ignore_patterns("*.tmp"),
    dirs_exist_ok=True,
)
print(sorted(p.name for p in (base / "backup").rglob("*")))
```

```text
['img', 'memo.txt', 'photo.txt']
```

`dirs_exist_ok=True` を付けると、コピー先がすでにあってもエラーになりません。同じ名前のファイルは上書きされ、**コピー先にだけあるファイルは残ります**。

## 移動する・名前を変える

```python
(base / "done").mkdir(exist_ok=True)
new_path = shutil.move(base / "memo_copy.txt", base / "done" / "memo_2026.txt")
print(Path(new_path).name)
```

移動先に同じ名前のファイルがあると、上書きされることがあります。大切なファイルは、先に `exists()` で調べましょう。

## フォルダを安全に消す

`rmtree()` は、中のファイルも全部消します。元に戻せません。消してよい場所の中にあるかを確かめてから使います。

```python
folder = (base / "backup").resolve()
allowed = base.resolve()

if folder.is_dir() and folder != allowed and allowed in folder.parents:
    shutil.rmtree(folder)
    print("消しました")
else:
    print("安全のため、消しません")
```

ファイルを1つだけ消すときは、`Path("名前").unlink()` を使います。

## ZIPにする・開く

```python
archive = shutil.make_archive(base / "data_backup", "zip", root_dir=base / "data")
print(Path(archive).name)

shutil.unpack_archive(archive, base / "opened")
print(sorted(p.name for p in (base / "opened").iterdir()))
```

`make_archive()` には、`.zip` を付けない名前を書きます。後ろの `.zip` は自動で付きます。

知らない人からもらった圧縮ファイルは、中身を確かめずに開かないでください。`.tar` のファイルを開くときは、`filter="data"` を付けると、危ない場所への書き込みなどを防ぎやすくなります。ZIPには `filter` を付けられず、エラーになります。

## 例：バックアップを3つだけ残す

フォルダを日付の付いたZIPにし、古いものを消します。

```python
from datetime import datetime

name = datetime.now().strftime("backup_%Y%m%d_%H%M%S")
result = shutil.make_archive(base / name, "zip", root_dir=base / "data")

backups = sorted(base.glob("backup_*.zip"))
for old in backups[:-3]:   # 新しい3つを残す
    old.unlink()
print("保存:", Path(result).name, "残り:", len(list(base.glob("backup_*.zip"))))
```

消すのは、名前が `backup_` で始まるZIPだけです。自分のフォルダで使う前に、`old.unlink()` を `print(old)` に変えて、消えるファイルを確かめましょう。

同じパソコンの中のコピーだけでは、パソコンが壊れたときに困ります。大切なデータは、別の場所にも置いてください。

## 空き容量を調べる

```python
total, used, free = shutil.disk_usage(".")
print(f"空き容量: {free / 1024**3:.1f} GB")
```

## よくあるエラー

### `FileExistsError`

`copytree()` のコピー先がすでにあります。中にまとめてよいなら `dirs_exist_ok=True` を付けます。

### `FileNotFoundError`

場所か名前が違います。`print(Path.cwd())` で、今いる場所を確かめましょう。コピー先のフォルダがないときも起こります。

### `PermissionError`

ファイルをほかのアプリが開いているか、変える権限がありません。無理に権限を変えず、まずアプリを閉じて試します。

### `SameFileError`

コピー元とコピー先が同じファイルです。

## よくある質問

### osやpathlibとの違いは？

`pathlib` は、場所を表し、1つのファイルを調べたり作ったりするのに便利です。`shutil` は、フォルダごとのコピーや圧縮のような大きな作業に使います。一緒に使うことが多いです。

### ごみ箱に入れることはできますか？

shutilではできません。ごみ箱を使いたいときは、`send2trash` という別のライブラリがあります。

### 毎日自動で動かせますか？

できます。Windowsはタスクスケジューラ、MacやLinuxはcronなどを使います。先に手で動かし、結果を確かめましょう。

## まとめ

**コピーは `copy2()`、フォルダは `copytree()`、消す前には場所を確かめる**。この3つを守れば、毎日のファイル整理を安全に自動化できます。

## 参考にした資料

- [Python公式：shutil](https://docs.python.org/ja/3/library/shutil.html)
- [Python公式：pathlib](https://docs.python.org/ja/3/library/pathlib.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
