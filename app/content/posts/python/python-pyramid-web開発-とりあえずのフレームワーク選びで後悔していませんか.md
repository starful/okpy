---
category: python
cover: /static/images/covers/pyramid-web.png
date: 2025-12-15
hatena_path: /entry/2025/12/15/093000
slug: python-pyramid-web開発-とりあえずのフレームワーク選びで後悔していませんか
summary: Pyramidは、どんな規模のWebアプリケーションにも対応できる、驚くほど柔軟なPythonフレームワークです。
title: 'Python Pyramid: Web開発、"とりあえず"のフレームワーク選びで後悔していませんか？'
---

Pyramid（ピラミッド）は、小さく始めて、必要な部品を足していくPythonのWebフレームワークです。

新しくWebを作る人の多くには、**FastAPI、Flask、Djangoのほうが始めやすい**です。使う人と日本語の情報が多いからです。Pyramidは、今のPyramidのアプリを守る人や、URLと権限を細かく決めたい人に向いています。

## どれを選ぶ？

| 作りたいもの | 合うもの |
| :--- | :--- |
| JSONを返すAPI | FastAPI |
| 小さなWebアプリ | Flask |
| 管理画面、ログイン、DBが全部必要 | Django |
| データごとに権限を細かく決めたい | Pyramid |
| 今あるPyramidのアプリ | Pyramidを続ける |

Pyramidは終わったわけではありません。2026年3月に2.1が出て、Python 3.10から3.14で使えます。

## インストール

```sh
python -m venv .venv
source .venv/bin/activate
pip install "pyramid>=2.1"
```

## 本のAPIを作る

次のコードを `app.py` に保存します。本の一覧を見る、足す、1冊だけ見る、の3つができます。

```python
from wsgiref.simple_server import make_server

from pyramid.config import Configurator
from pyramid.httpexceptions import HTTPBadRequest, HTTPNotFound
from pyramid.view import view_config

BOOKS = {1: {"id": 1, "title": "Python入門"}}


@view_config(route_name="books", request_method="GET", renderer="json")
def list_books(request):
    return list(BOOKS.values())


@view_config(route_name="books", request_method="POST", renderer="json")
def add_book(request):
    try:
        title = request.json_body["title"].strip()
    except (ValueError, KeyError, TypeError, AttributeError):
        raise HTTPBadRequest("titleを送ってください")
    if not title:
        raise HTTPBadRequest("titleが空です")

    book = {"id": max(BOOKS, default=0) + 1, "title": title}
    BOOKS[book["id"]] = book
    request.response.status_code = 201
    return book


@view_config(route_name="book", request_method="GET", renderer="json")
def show_book(request):
    book = BOOKS.get(int(request.matchdict["id"]))
    if book is None:
        raise HTTPNotFound("本がありません")
    return book


def main(global_config=None, **settings):
    with Configurator(settings=settings) as config:
        config.add_route("books", "/books")
        config.add_route("book", r"/books/{id:\d+}")
        config.scan(__name__)
        return config.make_wsgi_app()


if __name__ == "__main__":
    with make_server("127.0.0.1", 6543, main()) as server:
        print("http://127.0.0.1:6543/books")
        server.serve_forever()
```

動かします。

```sh
python app.py
```

別の画面から試します。

```sh
curl http://127.0.0.1:6543/books

curl -X POST http://127.0.0.1:6543/books \
  -H 'Content-Type: application/json' \
  -d '{"title": "Web入門"}'
```

```text
[{"id": 1, "title": "Python\u5165\u9580"}]
{"id": 2, "title": "Web\u5165\u9580"}
```

`\u5165` は「入」という字です。JSONの書き方の1つで、受け取った側では普通の日本語になります。

本はメモリの中だけにあります。止めると消えるので、本当のアプリではデータベースに入れます。

## コードの意味

| 部分 | すること |
| :--- | :--- |
| `add_route` | URLに名前を付ける |
| `@view_config` | そのURLで動く関数を決める |
| `renderer="json"` | 返した値をJSONにする |
| `config.scan` | `@view_config` を探して登録する |
| `HTTPNotFound` | 404を返す |

URLの場所と、動く関数が分かれています。1つのURLに、GETとPOSTで別の関数を付けられます。

`{id:\d+}` は、数字だけを受け取るという意味です。`/books/abc` は、関数に届く前に404になります。

**`config.scan` を忘れると、URLがあっても404になります。** 最初によくある間違いです。

## テストする

```sh
pip install pytest webtest
```

`test_app.py` に保存します。

```python
from webtest import TestApp

from app import main


def test_books():
    client = TestApp(main())

    assert client.get("/books").json[0]["title"] == "Python入門"

    response = client.post_json("/books", {"title": "Web入門"}, status=201)
    assert response.json == {"id": 2, "title": "Web入門"}

    client.get("/books/99", status=404)
    client.post_json("/books", {}, status=400)
```

```sh
pytest -q
```

サーバーを動かさずに、URLの動きを確かめられます。よい場合だけでなく、本がないときと、送る内容が足りないときも試しています。

## 大きなアプリにするとき

公式の「cookiecutter」を使うと、設定、テスト、データベースの形ができます。最初から全部を自分で作らなくて済みます。

本番では、`wsgiref` ではなく、WaitressやGunicornなどのサーバーを使います。`wsgiref` は練習用です。

秘密の値は `.ini` ファイルに直接書かず、環境変数などから渡します。画面にエラーの中身を出す `pyramid_debugtoolbar` も、本番では使いません。

## 権限の決め方

Pyramidでは、データに「だれが、何をできるか」を付けられます。

```python
from pyramid.authorization import Allow, Everyone


class Book:
    def __init__(self, owner):
        self.owner = owner

    def __acl__(self):
        return [
            (Allow, Everyone, "view"),
            (Allow, f"user:{self.owner}", "edit"),
        ]
```

「見るのは全員、直すのは持ち主だけ」という決まりです。ログインした人を確かめる部分は、`ISecurityPolicy` で別に作ります。

2.0より前の記事では、`AuthTktAuthenticationPolicy` などを使っています。新しく作るなら、2.0からの「Security Policy」を見てください。

## よくあるエラー

| 困ったこと | 見る所 |
| :--- | :--- |
| いつも404 | `config.scan` があるか、`route_name` が同じか |
| 別のURLが動く | `add_route` は上から順に見る |
| 値が文字になる | URLの値は文字。`int()` で変える |
| `pkg_resources` のエラー | `setuptools` が82より前の版か |

## よくある質問

### FastAPIに移ったほうがよいですか？

今のアプリが問題なく動き、直せる人がいるなら、急ぐ必要はありません。新しいAPIだけを別に作り、少しずつ移す方法もあります。

### asyncは使えますか？

普通のPyramidは、`async` を使う形ではありません。たくさんの人とずっとつなぐチャットなどでは、FastAPIなどを考えます。

### データベースはどれを使いますか？

決まっていません。SQLAlchemyを使う例が多く、公式の作り方にもあります。

## まとめ

- 初めてなら、FastAPI、Flask、Djangoから考える
- Pyramidは、URLと権限を細かく決められる
- `config.scan` を忘れない
- 2.0より前の、ログインの古い書き方に気をつける

## 参考にした資料

- [Pyramid公式ドキュメント](https://docs.pylonsproject.org/projects/pyramid/en/latest/)
- [Pyramid 2.1で変わったこと](https://docs.pylonsproject.org/projects/pyramid/en/latest/whatsnew-2.1.html)
- [Pyramid公式：セキュリティ](https://docs.pylonsproject.org/projects/pyramid/en/latest/narr/security.html)

※2026年12月に、Python 3.14で例を動かして確認しました。
