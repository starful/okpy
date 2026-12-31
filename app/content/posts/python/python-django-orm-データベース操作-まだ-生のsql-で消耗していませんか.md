---
category: python
cover: /static/images/covers/django-orm.png
date: 2026-01-16
hatena_path: /entry/2026/01/16/090000_1
slug: python-django-orm-データベース操作-まだ-生のsql-で消耗していませんか
summary: '何？: Django ORMは、Pythonオブジェクトを通じてデータベース（DB）を操作するための「通訳者」です。'
title: 'Python Django ORM: データベース操作、まだ「生のSQL」で消耗していませんか？ ✨'
---

Django ORMは、データベースの表をPythonのクラスとして使う機能です。SQLを書かなくても、データを作る、探す、直す、消すことができます。

ただし、**SQLがなくなるわけではありません。** ORMが裏でSQLを作っています。どんなSQLが何回動くかを知ると、遅いページを直せます。

## SQLとの関係

| Django | SQL |
| :--- | :--- |
| モデルのクラス | 表 |
| クラスの項目 | 列 |
| 1つのオブジェクト | 1行 |
| `filter()` | `WHERE` |
| `annotate()` | `GROUP BY` など |
| `select_related()` | `JOIN` |

## 準備

Django 6.1には、Python 3.12以上が必要です。

```sh
python -m venv .venv
source .venv/bin/activate
pip install django
django-admin startproject config .
python manage.py startapp shop
```

`config/settings.py` の `INSTALLED_APPS` に、`"shop"` を足します。最初の設定ではSQLiteを使うので、データベースを別に入れる必要はありません。

## モデルを書く

`shop/models.py` に書きます。

```python
from django.db import models


class Author(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=100)
    price = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=0)
    released = models.DateField()

    def __str__(self):
        return self.title
```

`on_delete=models.CASCADE` は、著者を消すと、その人の本も消えるという意味です。消えると困るなら `PROTECT` を使います。

表を作ります。

```sh
python manage.py makemigrations
python manage.py migrate
```

`makemigrations` は、変える内容のファイルを作ります。`migrate` は、データベースを本当に変えます。モデルを変えたら、毎回この2つをします。

## 作る、読む、直す、消す

`manage.py` と同じ場所に、`demo.py` を作ります。

```python
from datetime import date

from django.db.models import Count, F, Sum

from shop.models import Author, Book

Author.objects.all().delete()

# 作る
sato = Author.objects.create(name="佐藤")
suzuki = Author.objects.create(name="鈴木")
Book.objects.bulk_create(
    [
        Book(author=sato, title="Python入門", price=2200, stock=5, released=date(2026, 4, 1)),
        Book(author=sato, title="Web入門", price=1980, released=date(2026, 9, 1)),
        Book(author=suzuki, title="SQL入門", price=2500, stock=3, released=date(2025, 12, 1)),
    ]
)

# 読む
books = Book.objects.filter(released__year=2026, price__lt=2200)
print(list(books.values_list("title", flat=True)))

# 直す（今の数に3を足す）
Book.objects.filter(title="Web入門").update(stock=F("stock") + 3)
print(Book.objects.get(title="Web入門").stock)

# 著者ごとに集計する
authors = Author.objects.annotate(count=Count("books"), total=Sum("books__price"))
for author in authors.order_by("name"):
    print(author.name, author.count, author.total)

# 消す
print(Book.objects.filter(title="SQL入門").delete())
print(Book.objects.filter(title="SQL入門").first())
```

```sh
python manage.py shell -c "import demo"
```

```text
['Web入門']
3
佐藤 2 4180
鈴木 1 2500
(1, {'shop.Book': 1})
None
```

**この例は、最初に著者を全部消します。** 練習用のデータベースだけで使ってください。

| 書き方 | 意味 |
| :--- | :--- |
| `released__year=2026` | 2026年のもの |
| `price__lt=2200` | 2200より小さい |
| `title__contains="入門"` | 「入門」が入る |
| `author__name="佐藤"` | 著者の名前で探す |
| `F("stock") + 3` | 今の値に3を足す |

### 数を変えるときはF()を使う

`book.stock += 1` と `save()` では、2人が同時に買ったとき、片方の変更が消えることがあります。`F()` なら、データベースの中で計算します。

## N+1問題を直す

本を3冊出すだけなのに、SQLが4回動く。これが「N+1問題」です。

`count_sql.py` を作り、回数を数えます。

```python
from django.db import connection
from django.test.utils import CaptureQueriesContext

from shop.models import Author, Book


def count(name, work):
    with CaptureQueriesContext(connection) as queries:
        work()
    print(name, len(queries), "回")


count("そのまま", lambda: [book.author.name for book in Book.objects.all()])
count("select_related", lambda: [book.author.name for book in Book.objects.select_related("author")])
count(
    "prefetch_related",
    lambda: [[book.title for book in author.books.all()] for author in Author.objects.prefetch_related("books")],
)
print(Book.objects.filter(price__gte=2000).query)
```

`demo.py` で1冊消したので、本は2冊です。

```text
そのまま 3 回
select_related 1 回
prefetch_related 2 回
SELECT "shop_book"."id", ... WHERE "shop_book"."price" >= 2000
```

そのままだと、本の一覧で1回、著者の名前で2回です。本が100冊なら、101回になります。

- **1つの相手を見るとき**（本の著者）：`select_related`
- **たくさんの相手を見るとき**（著者の本）：`prefetch_related`

最後の行のように、`.query` を見ると、作られたSQLが分かります。画面で見たいときは、`django-debug-toolbar` が便利です。

## いつSQLが動く？

`Book.objects.filter(...)` と書いただけでは、SQLは動きません。`for` で回す、`list()` にする、`len()` で数えるときに動きます。

- あるかどうかだけ知りたい：`.exists()`
- 数だけ知りたい：`.count()`
- 最初の10件だけ：`[:10]`

## 途中で止まると困るとき

```python
from django.db import transaction

with transaction.atomic():
    Book.objects.filter(pk=1).update(stock=F("stock") - 1)
    Book.objects.filter(pk=2).update(stock=F("stock") + 1)
```

どこかでエラーになると、両方とも元に戻ります。

## SQLを直接書くとき

難しい集計では、SQLのほうが分かりやすいことがあります。値は、必ず別に渡します。

```python
Book.objects.raw("SELECT * FROM shop_book WHERE price > %s", [2000])
```

`f"... {value}"` で作ると、悪いSQLを入れられる危険があります。

## よくある質問

### get()でエラーになります

`get()` は、1件だけのときに使います。ないと `DoesNotExist`、2件以上あると `MultipleObjectsReturned` です。ないこともあるなら、`filter(...).first()` を使います。

### update()でsave()の処理が動きません

`update()` と `bulk_create()` は、モデルの `save()` を呼びません。`save()` に大事な処理を書いているなら、気をつけてください。

### SQLも勉強したほうがよいですか？

はい。遅い原因を見つけるとき、`JOIN`、`GROUP BY`、インデックスの知識が役に立ちます。

## まとめ

- モデルを書き、`makemigrations` と `migrate` で表を作る
- 数を変えるときは `F()` を使う
- 一覧が遅いときは、SQLの回数を数える
- `select_related` と `prefetch_related` でN+1を直す

## 参考にした資料

- [Django公式：データを操作する](https://docs.djangoproject.com/ja/6.1/topics/db/queries/)
- [Django公式：データベースを速く使う](https://docs.djangoproject.com/ja/6.1/topics/db/optimization/)
- [Django（PyPI）](https://pypi.org/project/Django/)

※2026年12月に、Python 3.14で例を動かして確認しました。
