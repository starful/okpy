---
category: python
cover: /static/images/covers/python-collections.png
date: 2025-03-07
hatena_path: /entry/2025/03/07/171719
slug: data-structures-in-python-harnessing-the-power-of-colle
summary: collectionsで、数を数える、グループに分ける、両端から出し入れする方法を、動かしたコードで説明します。dictやlistとの使い分けも分かります。
title: Python collectionsの使い方｜Counter・defaultdict・deque
seo_title: Python collectionsの使い方｜Counter・defaultdict・deque
description: Python標準ライブラリcollectionsの使い方です。Counter、defaultdict、deque、namedtuple、ChainMap、OrderedDictを目的別に説明し、listとdequeの時間の差、defaultdictで空の値が増える注意、dataclassとの選び方もまとめます。
seo_description: Python標準ライブラリcollectionsの使い方です。Counter、defaultdict、deque、namedtuple、ChainMap、OrderedDictを目的別に説明し、listとdequeの時間の差、defaultdictで空の値が増える注意、dataclassとの選び方もまとめます。
---

collections（コレクションズ）は、`list` や `dict` を少し便利にした道具を集めた、Pythonの標準ライブラリです。インストールはいりません。

まずは **`Counter`、`defaultdict`、`deque` の3つ**を覚えれば十分です。

## したいことから選ぶ

| したいこと | 使うもの |
| :--- | :--- |
| 同じものがいくつあるか数える | `Counter` |
| 種類ごとにまとめる | `defaultdict` |
| 前から取り出す、最後の何件かを残す | `deque` |
| 名前付きの、変わらない値を作る | `NamedTuple` |
| 設定をいくつか重ねる | `ChainMap` |
| 順番も大事な辞書 | `OrderedDict` |

## よく使う例

```python
from collections import ChainMap, Counter, defaultdict, deque

words = ["りんご", "みかん", "りんご", "ぶどう", "りんご", "みかん"]
counter = Counter(words)
print(counter.most_common(2))
print(counter["もも"], "もも" in counter)
print(Counter(a=3, b=1) - Counter(a=1, b=2))

groups = defaultdict(list)
for shop, item in [("東京", "りんご"), ("大阪", "みかん"), ("東京", "ぶどう")]:
    groups[shop].append(item)
print(dict(groups))

recent = deque(maxlen=3)
for number in range(5):
    recent.append(number)
print(recent)

queue = deque(["A", "B"])
queue.append("C")
print(queue.popleft(), list(queue))

default = {"theme": "light", "lang": "ja"}
user = {"theme": "dark"}
settings = ChainMap(user, default)
print(settings["theme"], settings["lang"])
```

```text
[('りんご', 3), ('みかん', 2)]
0 False
Counter({'a': 2})
{'東京': ['りんご', 'ぶどう'], '大阪': ['みかん']}
deque([2, 3, 4], maxlen=3)
A ['B', 'C']
dark ja
```

## Counter：数える

`most_common(2)` で、多い順に2つ取れます。

ないものを聞いても、エラーにならず0が返ります。`Counter` どうしの引き算では、0以下になったものは消えます。

文字の数を数えるときも、`Counter("banana")` と書くだけです。

## defaultdict：グループに分ける

普通の `dict` では、最初に空のリストを作る必要があります。`defaultdict(list)` なら、自動で作ってくれます。

- まとめる：`defaultdict(list)`
- 合計する：`defaultdict(int)`
- 同じものを1つにする：`defaultdict(set)`

`defaultdict([])` ではなく、`defaultdict(list)` です。かっこを付けず、作り方を渡します。

**見るだけでも、空の値が増えます。** 後で例を出します。あるかどうかを知りたいときは、`in` か `.get()` を使いましょう。

## deque：両端から出し入れする

`list` の `pop(0)` は、残りを全部ずらすので、長いと遅くなります。10万個を前から全部取り出して比べました。

```python
import time
from collections import deque

size = 100_000
numbers = list(range(size))
start = time.perf_counter()
while numbers:
    numbers.pop(0)
print("list", round(time.perf_counter() - start, 3), "秒")

numbers = deque(range(size))
start = time.perf_counter()
while numbers:
    numbers.popleft()
print("deque", round(time.perf_counter() - start, 3), "秒")
```

```text
list 0.678 秒
deque 0.004 秒
```

私たちのMacでの結果です。後ろから取り出すだけなら、`list` の `pop()` で十分です。

`deque(maxlen=3)` は、最後の3個だけを残します。最近のログを残すときに便利です。

`deque` は、真ん中の値を番号で取るのは得意ではありません。`queue[5000]` のように使うなら `list` にします。スレッドの間で仕事を渡すなら、`queue.Queue` が向いています。

## 名前付きの値と、気をつけること

```python
from collections import OrderedDict, defaultdict, namedtuple
from dataclasses import dataclass
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int = 0


@dataclass
class Item:
    name: str
    count: int = 0


point = Point(3)
print(point, point.x, point._replace(y=5))
try:
    point.x = 10
except AttributeError as error:
    print("AttributeError:", error)

item = Item("りんご")
item.count += 1
print(item)

groups = defaultdict(list)
print("東京" in groups)
groups["東京"]
print("東京" in groups)

print({"a": 1, "b": 2} == {"b": 2, "a": 1})
print(OrderedDict(a=1, b=2) == OrderedDict(b=2, a=1))
cache = OrderedDict(a=1, b=2)
cache.move_to_end("a")
print(list(cache))
```

```text
Point(x=3, y=0) 3 Point(x=3, y=5)
AttributeError: can't set attribute
Item(name='りんご', count=1)
False
True
True
False
['b', 'a']
```

### NamedTupleとdataclass

| 比べること | NamedTuple | dataclass |
| :--- | :--- | :--- |
| 値を変える | できない | できる |
| 番号で取る | できる | できない |
| 向いているもの | 小さな決まった値 | 後で変わるデータ |

`collections.namedtuple` でも作れます。新しく書くなら、型も書ける `typing.NamedTuple` が分かりやすいです。

古い記事に「`NamedTuple` は値を変えられる」と書いてあることがありますが、間違いです。上の例のように、エラーになります。

### 辞書に空の値が増えた

例の `False` と `True` を見てください。`groups["東京"]` と見ただけで、「東京」が辞書に入りました。

### OrderedDictは、まだ必要？

今の `dict` も、入れた順番を覚えています。普通は `dict` で十分です。

`OrderedDict` を使うのは、次のような場合です。

- 比べるときに、順番も同じか見たい
- `move_to_end` で、順番を変えたい

## ChainMap：設定を重ねる

前にある辞書から順に探します。例では、使う人が決めた `dark` が先に見つかります。決めていない `lang` は、最初の設定の `ja` です。

値を入れると、**一番前の辞書だけ**が変わります。

新しい辞書を作ってよいなら、`default | user` のほうが簡単です。この場合は、後ろの値が使われます。

## よくある質問

### 普通のdictだけではだめですか？

だめではありません。`dict` でも同じことができます。`Counter` や `defaultdict` を使うと、短く書けて、何をしたいかも伝わりやすくなります。

### JSONにできますか？

`Counter` と `defaultdict` は、`json.dumps` でそのままJSONにできます。`deque` は、先に `list()` にしてください。

### 大きなデータの集計にも使えますか？

使えます。でも、列がたくさんある表なら、pandasやPolarsのほうが向いています。

## まとめ

- 数えるなら `Counter`、まとめるなら `defaultdict`
- 前から取り出すなら `deque`
- `defaultdict` は、見るだけで値が増える
- 変わるデータなら `dataclass`

グループ分けには、[itertoolsの `groupby`](/blog/python-itertools-efficient-iteration-and-manipulation)もあります。

## 参考にした資料

- [Python公式：collections](https://docs.python.org/ja/3/library/collections.html)
- [Python公式：dataclasses](https://docs.python.org/ja/3/library/dataclasses.html)

※2026年12月に、Python 3.14で例を動かして確認しました。
