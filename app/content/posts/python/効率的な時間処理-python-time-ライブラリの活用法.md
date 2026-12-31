---
category: python
cover: /static/images/covers/python-time.png
date: 2025-02-26
hatena_path: /entry/2025/02/26/190532
slug: 効率的な時間処理-python-time-ライブラリの活用法
summary: timeは、少し待つ、かかった時間を測る、今の日時を表示するための標準ライブラリです。perf_counterとtimeの違い、やり直しの待ち方を、動かしたコードで説明します。
title: Python timeの使い方｜待つ・処理時間を測る・日時を表示する
description: Python timeの使い方を、実際に動かしたコードで解説。sleep、perf_counterで処理時間を測る方法、time.timeとの違い、strftime、秒を時分秒に変える方法、datetimeとの使い分けまで説明します。
seo_description: Python timeの使い方を、実際に動かしたコードで解説。sleep、perf_counterで処理時間を測る方法、time.timeとの違い、strftime、秒を時分秒に変える方法、datetimeとの使い分けまで説明します。
seo_title: Python timeの使い方｜待つ・処理時間を測る・日時を表示する
---

timeは、**少し待つ、かかった時間を測る、今の時刻を取る**ためのPythonの標準ライブラリです。インストールはいりません。

時間を測るときは、`time.time()` ではなく **`time.perf_counter()`** を使いましょう。日付の計算や時差には、`datetime` が向いています。

## どれを使う？

| やりたいこと | 使うもの |
| :--- | :--- |
| 少し待つ | `time.sleep()` |
| かかった時間を測る | `time.perf_counter()` |
| 今の時刻を数字で取る | `time.time()` |
| 明日の日付や時差を計算する | `datetime` |
| 短いコードの速さを比べる | `timeit` |

## 少し待つ

```python
import time

print("開始")
time.sleep(1.5)
print("1.5秒たちました")
```

`sleep()` に入れる数字は秒です。0.1秒なら `time.sleep(0.1)` と書きます。パソコンの状態によって、少し長くなることがあります。

`asyncio` を使うプログラムでは、`time.sleep()` の代わりに `await asyncio.sleep()` を使います。`time.sleep()` は、ほかの仕事も止めてしまいます。

## かかった時間を測る

```python
start = time.perf_counter()

total = sum(range(1_000_000))

seconds = time.perf_counter() - start
print(f"{seconds:.4f}秒")
```

表示される秒数は、パソコンによって違います。

`time.time()` は、パソコンの時計が直されると、急に進んだり戻ったりします。`perf_counter()` は時間を測るための時計なので、戻りません。

### 待った時間と計算した時間を分ける

```python
wall = time.perf_counter()
cpu = time.process_time()
time.sleep(1)
print(f"全体: {time.perf_counter() - wall:.1f}秒")
print(f"計算: {time.process_time() - cpu:.1f}秒")
```

```text
全体: 1.0秒
計算: 0.0秒
```

`process_time()` は、待っている時間を入れません。遅い理由が「計算」なのか「待ち」なのかを考える手がかりになります。

## 今の日時を表示する

```python
now = time.time()
print(now)

text = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
print(text)
```

`time.time()` の数字は、1970年1月1日0時（世界の基準時刻）から何秒たったかを表します。

| 記号 | 意味 | 例 |
| :--- | :--- | :--- |
| `%Y` | 年 | 2026 |
| `%m` | 月 | 12 |
| `%d` | 日 | 31 |
| `%H` | 時 | 09 |
| `%M` | 分 | 05 |
| `%S` | 秒 | 07 |

`%m`（月）と `%M`（分）は、間違えやすいので注意しましょう。

## 秒を「時:分:秒」に変える

```python
def to_text(seconds):
    hours, rest = divmod(int(seconds), 3600)
    minutes, sec = divmod(rest, 60)
    return f"{hours}:{minutes:02d}:{sec:02d}"

print(to_text(3725))
print(to_text(90000))
```

```text
1:02:05
25:00:00
```

`time.gmtime()` を使って変える方法もよく紹介されますが、24時間を超えると0時に戻ります。長い時間には、上の方法を使いましょう。

## 失敗したら、少し待ってやり直す

通信は、少し待つと成功することがあります。待つ時間をだんだん長くします。

```python
def retry(action, times=3, wait=0.5):
    for i in range(times):
        try:
            return action()
        except ConnectionError:
            if i == times - 1:
                raise
            time.sleep(wait * 2 ** i)   # 0.5秒、1秒と長くする

answers = iter([ConnectionError(), ConnectionError(), "成功"])

def sample():
    result = next(answers)
    if isinstance(result, Exception):
        raise result
    return result

print(retry(sample))
```

3回目も失敗したら、エラーを隠さずに出します。本当のサイトで使うときは、相手が決めた回数や待ち時間を守ってください。

## 時差を扱う

`datetime` と `zoneinfo` を使います。

```python
from datetime import datetime
from zoneinfo import ZoneInfo

tokyo = datetime(2026, 12, 31, 9, 0, tzinfo=ZoneInfo("Asia/Tokyo"))
print(tokyo.astimezone(ZoneInfo("America/New_York")))
```

```text
2026-12-30 19:00:00-05:00
```

日本の12月31日9時は、ニューヨークでは12月30日19時です。Windowsで場所の名前が見つからないときは、`pip install tzdata` を試します。

## 短いコードの速さを比べる

```python
import timeit

seconds = timeit.timeit("sorted(data)", setup="data = list(range(1000, 0, -1))", number=1000)
print(f"1回あたり {seconds / 1000 * 1_000_000:.1f} マイクロ秒")
```

1回だけ測ると、たまたま速いことも遅いこともあります。`timeit` は何回も動かすので、比べやすくなります。

## よくある質問

### 毎日決まった時間に動かせますか？

`sleep()` でずっと待つより、Windowsのタスクスケジューラや、MacとLinuxのcronなどを使うほうが確実です。

### `perf_counter()` の数字は何時を表しますか？

時刻は表しません。2回測って、**引き算した結果**だけに意味があります。

### ミリ秒で表示するには？

秒を1,000倍します。`print(f"{seconds * 1000:.1f} ms")` と書きます。

### サーバーと自分のパソコンで時間が違います

場所の設定が違うことが多いです。保存するときは世界の基準時刻（UTC）にし、見せるときに日本時間に変えると間違いが減ります。

## まとめ

**待つなら `sleep()`、測るなら `perf_counter()`、日付や時差なら `datetime`** と覚えましょう。まず自分のコードの前後に `perf_counter()` を入れて、どこが遅いかを調べてみてください。

## 参考にした資料

- [Python公式：time](https://docs.python.org/ja/3/library/time.html)
- [Python公式：zoneinfo](https://docs.python.org/ja/3/library/zoneinfo.html)
- [Python公式：timeit](https://docs.python.org/ja/3/library/timeit.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
