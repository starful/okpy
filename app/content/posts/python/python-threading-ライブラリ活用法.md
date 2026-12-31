---
category: python
cover: /static/images/covers/python-threading.png
date: 2025-03-11
hatena_path: /entry/2025/03/11/201558
slug: python-threading-ライブラリ活用法
summary: threadingは、通信を待つ間などに、別の仕事を進めるための標準ライブラリです。基本、エラーの受け取り、Lock、安全な止め方を、動かしたコードで説明します。
title: Pythonマルチスレッド完全ガイド｜threadingで並行処理・I/O高速化【実装例付き】
description: Python threadingの使い方を、実際に動かしたコードで解説。ThreadとThreadPoolExecutor、Lock、Queue、Event、安全な止め方、GILで計算が速くならない理由、asyncioとの選び方まで説明します。
seo_title: Pythonマルチスレッド完全ガイド｜threadingで並行処理・I/O高速化【実装例付き】
seo_description: Python threadingの使い方を、実際に動かしたコードで解説。ThreadとThreadPoolExecutor、Lock、Queue、Event、安全な止め方、GILで計算が速くならない理由、asyncioとの選び方まで説明します。
---

threadingは、**何かを待っている間に、ほかの仕事を進める**ためのPythonの標準ライブラリです。たくさんのページを取りに行く、ファイルを読む、といった仕事が速くなることがあります。

一方、**重い計算は、普通のPythonではほとんど速くなりません**。まず `ThreadPoolExecutor` を使うと、簡単で間違いも減らせます。

## どの方法を選ぶ？

| 仕事 | 合う方法 |
| :--- | :--- |
| 通信やファイルを待つ | スレッド |
| とても多くの通信を扱う | `asyncio` |
| 重い計算をする | `multiprocessing` |

普通のPythonには、GILという仕組みがあります。1つのプログラムの中で、Pythonの計算を同時に進めるのは1つのスレッドだけです。通信などを待っている間は、別のスレッドが動けます。

Python 3.14には、GILを使わない版もあります。ただし、普通の版とは別に入れるもので、使えないライブラリもあります。

## 一番基本の使い方

```python
import threading
import time

def work(name):
    print(name, "開始")
    time.sleep(1)      # 通信を待っている代わり
    print(name, "終了")

start = time.perf_counter()
threads = [threading.Thread(target=work, args=(f"仕事{i}",)) for i in range(3)]
for t in threads:
    t.start()
for t in threads:
    t.join()           # 全部終わるまで待つ
print(f"{time.perf_counter() - start:.1f}秒")
```

私たちの環境では、1秒待つ仕事が3つあっても、全部で約1.0秒でした。順番に動かすと約3秒かかります。

- `start()`：始める
- `join()`：終わるまで待つ

「終了」と出る順番は、毎回変わることがあります。

## おすすめ：ThreadPoolExecutor

結果とエラーを簡単に受け取れます。

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def fetch(number):
    time.sleep(0.5)
    if number == 3:
        raise ValueError("3番は失敗しました")
    return number * 10

with ThreadPoolExecutor(max_workers=3) as pool:
    futures = {pool.submit(fetch, n): n for n in range(1, 6)}
    for future in as_completed(futures):
        n = futures[future]
        try:
            print(n, "→", future.result())
        except ValueError as e:
            print(n, "→ エラー:", e)
```

```text
3 → エラー: 3番は失敗しました
1 → 10
2 → 20
4 → 40
5 → 50
```

終わったものから出るので、順番は変わります。`result()` を呼ぶと、スレッドの中で起きたエラーが分かります。**呼ばないと、失敗に気づかないことがあります。**

`max_workers` を大きくしすぎると、相手のサイトに迷惑をかけます。サイトのルールを確かめ、小さな数から始めましょう。

## 同じデータを変えるときはLock

2つのスレッドが同じ数字を同時に変えると、結果が正しくならないことがあります。`Lock` を使うと、1つずつ変えられます。

```python
lock = threading.Lock()
count = 0

def add():
    global count
    for _ in range(1000):
        with lock:
            count += 1

threads = [threading.Thread(target=add) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(count)
```

```text
4000
```

`with lock:` の中には、データを変える部分だけを入れます。長い通信を入れると、ほかのスレッドが待つことになります。

## 仕事を順番に渡すQueue

`queue.Queue` は、スレッドの間で安全に仕事を渡せます。

```python
import queue

jobs = queue.Queue()

def worker():
    while True:
        item = jobs.get()
        try:
            if item is None:      # 終わりの合図
                return
            print("処理:", item)
        finally:
            jobs.task_done()

t = threading.Thread(target=worker)
t.start()
for name in ["a.txt", "b.txt", "c.txt"]:
    jobs.put(name)
jobs.put(None)
t.join()
```

`None` を「終わりの合図」として使っています。

## 安全に止めるEvent

外から無理にスレッドを止める方法はありません。`Event` で「止まって」と伝え、自分で終わるようにします。

```python
stop = threading.Event()

def watch():
    while not stop.wait(timeout=0.2):   # 0.2秒ごとに確認する
        print("確認中")
    print("止まりました")

t = threading.Thread(target=watch)
t.start()
time.sleep(0.5)
stop.set()
t.join()
```

## よくある間違い

### `target=work()` と書く

かっこを付けると、スレッドではなく、その場で動きます。`target=work` と書き、渡す値は `args=("名前",)` に入れます。1つだけのときも、最後の「,」が必要です。

### 2つのLockでずっと止まる

AがBを待ち、BがAを待つと、どちらも進めません。これをデッドロックと言います。Lockを取る順番を全部のスレッドで同じにします。

### daemonスレッドで保存する

`daemon=True` のスレッドは、本体が終わると途中で止まります。ファイルの保存など、最後まで必要な仕事には使わないでください。

### 画面のアプリを別のスレッドから変える

多くの画面用ライブラリでは、画面を変えるのは最初のスレッドだけです。別のスレッドは結果をQueueに入れ、最初のスレッドが画面を変えます。

## よくある質問

### 何個のスレッドがよいですか？

決まった答えはありません。3から5個で始め、時間、エラー、相手のサイトのルールを見て決めます。

### asyncioとどちらがよいですか？

今ある普通のコードを少し速くしたいなら、スレッドが簡単です。最初から多くの通信を扱うアプリなら、`asyncio` も考えましょう。

### 変数を読むだけならLockは必要ありませんか？

誰も変えないデータなら必要ありません。誰かが変えている途中で読む可能性があるなら、必要になることがあります。

### スレッドの結果を `return` で受け取れますか？

`threading.Thread` では、そのまま受け取れません。`ThreadPoolExecutor` の `result()` を使うのが簡単です。

## まとめ

**待つ仕事ならThreadPoolExecutor、同じデータを変えるならLock、重い計算なら別の方法**を選びましょう。速くなったかは、必ず時間を測って確かめてください。

## 参考にした資料

- [Python公式：threading](https://docs.python.org/ja/3/library/threading.html)
- [Python公式：concurrent.futures](https://docs.python.org/ja/3/library/concurrent.futures.html)
- [Python公式：GILを使わない版（英語）](https://docs.python.org/3/howto/free-threading-python.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
