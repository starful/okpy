---
category: python
cover: /static/images/covers/python-multiprocessing.png
date: 2025-03-12
hatena_path: /entry/2025/03/12/092101
slug: 効率的なデータ処理を実現するpythonのmultiprocessing活用法
summary: Pythonの重い計算は、複数のプロセスに分けると速くなります。実際に測った例で、使い方と、逆に遅くなる場合を説明します。
title: Python multiprocessingの使い方｜計算を速くする方法と遅くなる原因
description: Pythonのmultiprocessingで計算を速くする方法を、実際に測った結果で解説。ProcessPoolExecutorの使い方、chunksizeで遅さを直す方法、エラーの受け取り方、3.14で変わった点まで説明します。
seo_title: Python multiprocessingの使い方｜計算を速くする方法と遅くなる原因
seo_description: Pythonのmultiprocessingで計算を速くする方法を、実際に測った結果で解説。ProcessPoolExecutorの使い方、chunksizeで遅さを直す方法、エラーの受け取り方、3.14で変わった点まで説明します。
---

Pythonの重い計算は、**複数のプロセスに分けると速くなる**ことがあります。普通のPythonでは、スレッドを増やしても、計算は一度に1つしか進まないからです。

ただし、軽い計算では逆に遅くなります。この記事では、速くなる例と遅くなる例を実際に測りました。

## どれを使う？

| 遅い原因 | 使うもの |
| :--- | :--- |
| 計算が重い | 複数のプロセス |
| Webやファイルを待っている | スレッドか `asyncio` |
| 表や配列をforで処理している | 先にNumPyやPolars |

最初に、どこが遅いかを測りましょう。待っているだけなら、プロセスを増やしてもあまり得になりません。

## 一番簡単な使い方

標準の `ProcessPoolExecutor` を使います。中では `multiprocessing` が動いています。

```python
import time
from concurrent.futures import ProcessPoolExecutor


def count_primes(limit):
    count = 0
    for n in range(2, limit):
        if all(n % i for i in range(2, int(n**0.5) + 1)):
            count += 1
    return count


if __name__ == "__main__":
    jobs = [400_000] * 4

    start = time.perf_counter()
    one = [count_primes(n) for n in jobs]
    print(f"1つずつ: {time.perf_counter() - start:.2f}秒")

    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=2) as pool:
        two = list(pool.map(count_primes, jobs))
    print(f"2プロセス: {time.perf_counter() - start:.2f}秒")

    print("答えは同じ:", one == two)
```

```text
1つずつ: 2.64秒
2プロセス: 1.43秒
答えは同じ: True
```

このMacでは、2つのプロセスで約1.8倍速くなりました。時間はパソコンで変わります。

**`if __name__ == "__main__":` は必ず書きます。** 新しいプロセスが同じファイルを読むので、これがないとエラーになります。

## 軽い計算では遅くなる

1を足すだけの計算を、2万回しました。

```python
import time
from concurrent.futures import ProcessPoolExecutor


def add_one(n):
    return n + 1


if __name__ == "__main__":
    data = range(20_000)

    start = time.perf_counter()
    [add_one(n) for n in data]
    print(f"普通のfor: {time.perf_counter() - start:.4f}秒")

    with ProcessPoolExecutor(max_workers=2) as pool:
        start = time.perf_counter()
        list(pool.map(add_one, data))
        print(f"1個ずつ渡す: {time.perf_counter() - start:.4f}秒")

        start = time.perf_counter()
        list(pool.map(add_one, data, chunksize=1000))
        print(f"1000個ずつ渡す: {time.perf_counter() - start:.4f}秒")
```

```text
普通のfor: 0.0009秒
1個ずつ渡す: 1.2209秒
1000個ずつ渡す: 0.0036秒
```

1個ずつ渡すと、普通の `for` よりずっと遅くなりました。データを渡す時間のほうが長いからです。

`chunksize=1000` でまとめて渡すと、かなり短くなります。それでも、この軽い計算では `for` が一番でした。**1回の計算が重いときだけ分けましょう。**

## エラーを受け取る

```python
from concurrent.futures import ProcessPoolExecutor, as_completed


def divide(n):
    return 100 / n


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs = {pool.submit(divide, n): n for n in [5, 0, 20]}

        for job in as_completed(jobs):
            n = jobs[job]
            try:
                print(n, "->", job.result())
            except ZeroDivisionError as e:
                print(n, "-> 失敗:", e)
```

```text
5 -> 20.0
0 -> 失敗: division by zero
20 -> 5.0
```

`result()` を呼ぶと、別のプロセスで起きたエラーがここに出ます。呼ばないと、失敗に気づけないことがあります。終わった順に出るので、並ぶ順番は毎回変わります。

## プロセスの間でデータを渡す

普通の変数は共有できません。`Queue` を使います。

```python
from multiprocessing import Process, Queue


def worker(queue):
    for i in range(3):
        queue.put(i * 10)
    queue.put(None)  # 終わりの合図


if __name__ == "__main__":
    queue = Queue()
    process = Process(target=worker, args=(queue,))
    process.start()

    while (item := queue.get()) is not None:
        print("受け取った:", item)

    process.join()
```

```text
受け取った: 0
受け取った: 10
受け取った: 20
```

`join()` より先に、データを全部受け取ります。大きなデータが残ったまま `join()` すると、止まってしまうことがあります。

## 同じ数を増やす

`Value` は共有できる数です。同時に変えないように、ロックを使います。

```python
from multiprocessing import Process, Value


def add(counter):
    for _ in range(10_000):
        with counter.get_lock():
            counter.value += 1


if __name__ == "__main__":
    counter = Value("i", 0)
    workers = [Process(target=add, args=(counter,)) for _ in range(2)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    print(counter.value)
```

```text
20000
```

`counter.value += 1` は「読む、足す、書く」の3つの作業です。ロックがないと、答えが小さくなることがあります。

ロックを何度も使うと遅くなります。できれば、それぞれで計算し、最後に結果を合わせましょう。

## Python 3.14で変わったこと

Linuxでの始め方が、`fork` から `forkserver` に変わりました。WindowsとMacは、前から `spawn` です。

- 親の変数が、そのまま伝わると思わない
- 必要な値は、引数で渡す
- 渡すものは、`pickle` で変えられるものにする
- `lambda` や、関数の中で作った関数は渡さない

「3.14にしたらLinuxで動かなくなった」ときは、この4つを確かめてください。

## プロセスの数

書かないと、使えるCPUの数に合わせます。ほかの仕事もするパソコンなら、少なくしましょう。

NumPyなどは、1つのプロセスの中でも複数のCPUを使うことがあります。両方を増やすと、かえって遅くなります。メモリーも、プロセスの数だけ必要です。

## よくある質問

### PoolとProcessPoolExecutorの違いは？

どちらも同じような仕事ができます。新しく書くなら、エラーを受け取りやすい `ProcessPoolExecutor` が使いやすいです。

### Jupyterで動きません

ノートの中で作った関数を、別のプロセスが見つけられないことがあります。関数を `.py` のファイルに書き、`import` して使います。

### GILがないPythonなら、いりませんか？

GILは、スレッドの計算を一度に1つにする仕組みです。これをなくした特別なPythonもあり、スレッドで計算を速くできます。ただし、普通に入れるPythonとは別のもので、使うライブラリが対応しているかも確かめる必要があります。

## まとめ

1. 計算が重いのか、待っているのかを調べる
2. 重い計算なら `ProcessPoolExecutor` を使う
3. 軽い計算はまとめるか、分けない
4. 必ず前と後の時間を測る

## 参考にした資料

- [Python公式：multiprocessing](https://docs.python.org/ja/3/library/multiprocessing.html)
- [Python公式：concurrent.futures](https://docs.python.org/ja/3/library/concurrent.futures.html)
- [Python公式：GILのないPython](https://docs.python.org/3/howto/free-threading-python.html)

※Python 3.14で確認しました（2026年12月）。
