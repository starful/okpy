---
category: python
cover: /static/images/covers/python-itertools.png
date: 2025-03-09
hatena_path: /entry/2025/03/09/105322
slug: python-itertools-efficient-iteration-and-manipulation
summary: itertoolsで、組み合わせを作る、10個ずつに分ける、となりと比べる方法を、動かしたコードで説明します。groupbyの注意もあります。
title: Python itertoolsの使い方｜組み合わせ・分割・グループ分け
seo_title: Python itertoolsの使い方｜組み合わせ・分割・グループ分け
description: Python標準ライブラリitertoolsの使い方です。combinations、product、batched、pairwise、groupby、chain、accumulateなどを目的別にまとめ、並べ替えを忘れたgroupbyや、2回使えないイテレータの注意も説明します。
seo_description: Python標準ライブラリitertoolsの使い方です。combinations、product、batched、pairwise、groupby、chain、accumulateなどを目的別にまとめ、並べ替えを忘れたgroupbyや、2回使えないイテレータの注意も説明します。
---

itertools（イターツールズ）は、くり返しの処理を短く書くための、Pythonの標準ライブラリです。インストールはいりません。

全部を覚える必要はありません。**したいことから選びましょう。**

## したいことから選ぶ

| したいこと | 使うもの |
| :--- | :--- |
| いくつかのリストをつなぐ | `chain` |
| 3個ずつに分ける | `batched` |
| となりの値と比べる | `pairwise` |
| 足した合計を順に出す | `accumulate` |
| 組み合わせを作る | `combinations` |
| 並び方を作る | `permutations` |
| 色とサイズなどを全部組む | `product` |
| 同じ種類でまとめる | `groupby` |
| 最初の何個かだけ取る | `islice` |

## よく使う例

```python
from itertools import accumulate, batched, chain, combinations, groupby, islice, pairwise, permutations, product, zip_longest

print(list(chain([1, 2], [3], [4, 5])))
print(list(batched(range(1, 8), 3)))
print(list(pairwise([100, 120, 90])))
print(list(accumulate([100, 120, 90])))
print(list(combinations("ABC", 2)))
print(list(permutations("ABC", 2)))
print(list(product(["赤", "青"], ["S", "M"])))
print(list(zip_longest([1, 2, 3], ["a"], fillvalue="-")))

rows = [("東京", 100), ("大阪", 80), ("東京", 50)]
rows.sort(key=lambda row: row[0])
for shop, group in groupby(rows, key=lambda row: row[0]):
    print(shop, sum(total for _, total in group))
```

```text
[1, 2, 3, 4, 5]
[(1, 2, 3), (4, 5, 6), (7,)]
[(100, 120), (120, 90)]
[100, 220, 310]
[('A', 'B'), ('A', 'C'), ('B', 'C')]
[('A', 'B'), ('A', 'C'), ('B', 'A'), ('B', 'C'), ('C', 'A'), ('C', 'B')]
[('赤', 'S'), ('赤', 'M'), ('青', 'S'), ('青', 'M')]
[(1, 'a'), (2, '-'), (3, '-')]
大阪 80
東京 150
```

### combinationsとpermutationsの違い

- `combinations`：順番は関係ない。「AとB」は1つ
- `permutations`：順番も数える。「A、B」と「B、A」は別

3人から係を2人選ぶなら `combinations`、1番と2番を決めるなら `permutations` です。

### batchedは、APIに送るときに便利

「1回に100件まで」というAPIに、たくさんのデータを送るときに使えます。Python 3.12から使えます。

最後が足りないときにエラーにしたいなら、`strict=True` を付けます（Python 3.13から）。

## groupbyは、先に並べ替える

**`groupby` は、となり同士の同じものだけをまとめます。** 並べ替えないと、「東京」が2回出ます。

並べ替えが面倒なら、`defaultdict` のほうが簡単です。

```python
from collections import defaultdict

totals = defaultdict(int)
for shop, total in [("東京", 100), ("大阪", 80), ("東京", 50)]:
    totals[shop] += total
print(dict(totals))
```

```text
{'東京': 150, '大阪': 80}
```

詳しくは、[collectionsの使い方](/blog/data-structures-in-python-harnessing-the-power-of-colle)を見てください。

## 終わらないものと、2回使えないもの

```python
from itertools import count, cycle, islice, takewhile, tee

print(list(islice(count(10, 5), 4)))
print(list(islice(cycle(["A班", "B班"]), 5)))
print(list(takewhile(lambda n: n < 3, [1, 2, 5, 1])))

numbers = (n * n for n in range(4))
print(list(numbers))
print("2回目:", list(numbers))

try:
    from itertools import batched

    print(list(batched("ABCDE", 2, strict=True)))
except ValueError as error:
    print("ValueError:", error)
```

```text
[10, 15, 20, 25]
['A班', 'B班', 'A班', 'B班', 'A班']
[1, 2]
[0, 1, 4, 9]
2回目: []
ValueError: batched(): incomplete batch
```

### countとcycleは終わらない

`list(count())` と書くと、止まりません。`islice` で数を決めるか、`for` の中で `break` します。

### 1回使うと、空になる

itertoolsの結果は、1回読むと終わりです。2回使いたいときは、先に `list()` にします。

`print(list(result))` で中を見たあと、次の処理が空になる。よくある間違いです。

### takewhileは、途中で終わる

`[1, 2, 5, 1]` から「3より小さい」を取ると、`[1, 2]` です。5で終わるので、最後の1は入りません。全部から探すなら、普通の `if` を使います。

## 組み合わせは、すぐに増える

| 作るもの | 数 |
| :--- | :--- |
| 10個から3個（`combinations`） | 120 |
| 10個を並べる（`permutations`） | 3,628,800 |
| 10種類を6回選ぶ（`product`） | 1,000,000 |

`list()` に入れる前に、数を計算しましょう。`math.comb(10, 3)` と `math.perm(10)` で分かります。

## なぜメモリが少ない？

itertoolsは、答えを1つずつ作ります。全部をリストに入れないので、大きなファイルを1行ずつ読むときにも使えます。

```python
from itertools import islice

with open("big.log", encoding="utf-8") as file:
    for line in islice(file, 5):
        print(line.rstrip())
```

大きなファイルでも、最初の5行だけを読みます。

## よくある質問

### forの中のforより、速いですか？

速いことが多いですが、いつもではありません。まず、読みやすいほうを選びましょう。

### リストの中のリストを1つにできますか？

`list(chain.from_iterable([[1, 2], [3]]))` で `[1, 2, 3]` になります。

### teeは、いつ使いますか？

1つの流れを2つに分けるときです。片方だけ先に進むとメモリを使うので、小さいデータなら `list()` のほうが簡単です。

## まとめ

- したいことから、使うものを選ぶ
- `groupby` の前に並べ替える
- 結果は1回しか読めない
- 組み合わせの数を、先に計算する

## 参考にした資料

- [Python公式：itertools](https://docs.python.org/ja/3/library/itertools.html)
- [Python公式：イテレータ](https://docs.python.org/ja/3/tutorial/classes.html#iterators)

※2026年12月に、Python 3.14で例を動かして確認しました。
