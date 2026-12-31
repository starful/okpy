---
category: python
cover: /static/images/covers/python-tornado.png
date: 2025-12-19
hatena_path: /entry/2025/12/19/090000
slug: python-tornado-大量のアクセス-まだ1つずつ順番にさばいていますか
summary: Tornadoは、Python製の強力な「非同期」Webフレームワークです。
title: 'Python Tornado: 大量のアクセス、まだ1つずつ順番にさばいていますか？'
---

Tornado（トルネード）は、たくさんの人とつないだままにできる、PythonのWebフレームワークです。チャットのように、サーバーからすぐに知らせたい仕事に向いています。

**新しく普通のAPIを作るなら、FastAPIのほうが始めやすい**です。Tornadoは、今あるTornadoのアプリを守る人や、小さなWebSocketのサーバーを作る人に役立ちます。Jupyterも、中でTornadoを使っています。

## どれを選ぶ？

| 作りたいもの | 合うもの |
| :--- | :--- |
| JSONを返す新しいAPI | FastAPI |
| ログインや管理画面があるサイト | Django |
| 小さなWebSocketのサーバー | TornadoかFastAPI |
| 今あるTornadoのアプリ | Tornadoを続ける |

## なぜ、待ちながらほかの仕事ができる？

レストランで考えてみましょう。1人の店員が、料理ができるのを待つ間に、ほかのテーブルの注文を聞きます。

Tornadoも同じです。データベースやほかのAPIの返事を待つ間に、別の人の仕事をします。

でも、店員が自分で30分料理を作ったら、ほかの人は待ちます。**CPUをたくさん使う計算は、速くなりません。**

## インストール

Python 3.11以上が必要です。

```sh
pip install tornado
```

## サーバーを作る

1秒待ってから答えるページと、小さなチャットを作ります。`app.py` に保存します。

```python
import asyncio

import tornado.web
import tornado.websocket


class Slow(tornado.web.RequestHandler):
    async def get(self):
        await asyncio.sleep(1)
        self.write({"message": "1秒待ちました"})


class Chat(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        self.clients.add(self)

    def on_message(self, message):
        text = message[:200]
        for client in list(self.clients):
            client.write_message(text)

    def on_close(self):
        self.clients.discard(self)


def make_app():
    return tornado.web.Application([(r"/slow", Slow), (r"/chat", Chat)])


async def main():
    make_app().listen(8888, address="127.0.0.1")
    print("http://127.0.0.1:8888/slow")
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
```

```sh
python app.py
```

別の画面から試します。

```sh
curl http://127.0.0.1:8888/slow
```

止めるときは、`Ctrl+C` を押します。

## 10人が同時に来たら？

1人1秒かかるページに、同時に10回お願いしました。

```python
import asyncio
import time

from tornado.httpclient import AsyncHTTPClient


async def main():
    client = AsyncHTTPClient(max_clients=20)
    start = time.perf_counter()
    await asyncio.gather(*[client.fetch("http://127.0.0.1:8888/slow") for _ in range(10)])
    print("10回:", round(time.perf_counter() - start, 1), "秒")


asyncio.run(main())
```

```text
10回: 1.0 秒
```

順番に待つと10秒ですが、約1秒で終わりました。待っている時間が重なったからです。

## 絶対に避けること

`async def` の中で、`time.sleep(1)` を使わないでください。**全員が止まります。**

| 止まる書き方 | 直し方 |
| :--- | :--- |
| `time.sleep(1)` | `await asyncio.sleep(1)` |
| `requests.get(...)` | `AsyncHTTPClient` を使う |
| 重い計算 | 別のプロセスに分ける |
| 普通のファイルやDBの処理 | スレッドに分ける |

どうしても普通の関数を使うなら、スレッドに分けます。

```python
result = await asyncio.to_thread(read_big_file, "data.csv")
```

## チャットの部分

| 名前 | いつ動く？ |
| :--- | :--- |
| `open` | つながったとき |
| `on_message` | 文字が来たとき |
| `on_close` | 切れたとき |

ブラウザの開発者ツールの「コンソール」で試せます。先に `http://127.0.0.1:8888/slow` を開いてから入力します。

```js
const chat = new WebSocket("ws://127.0.0.1:8888/chat");
chat.onmessage = (event) => console.log(event.data);
chat.onopen = () => chat.send("こんにちは");
```

例では、文字を200字で切っています。本当のサービスでは、次のことも必要です。

- だれがつないでいるか確かめる
- `wss://` で、通信を守る
- 1人が送れる数を決める
- 画面に出すとき、HTMLとして動かないようにする

Tornadoは、最初の設定では別のサイトからのWebSocketを断ります。`check_origin` で `return True` と書くと、どのサイトからもつなげるので危険です。

## テストする

```sh
pip install pytest
```

`app.py` と同じ場所に、`test_app.py` を作ります。

```python
import asyncio
import time

from tornado.testing import AsyncHTTPTestCase, gen_test
from tornado.websocket import websocket_connect

from app import make_app


class AppTest(AsyncHTTPTestCase):
    def get_app(self):
        return make_app()

    @gen_test
    async def test_ten_requests(self):
        start = time.perf_counter()
        results = await asyncio.gather(
            *[self.http_client.fetch(self.get_url("/slow")) for _ in range(10)]
        )
        assert all(result.code == 200 for result in results)
        assert time.perf_counter() - start < 3

    @gen_test
    async def test_chat(self):
        url = self.get_url("/chat").replace("http://", "ws://")
        first = await websocket_connect(url)
        second = await websocket_connect(url)
        first.write_message("こんにちは")
        assert await second.read_message() == "こんにちは"
        first.close()
        second.close()
```

```sh
pytest -q
```

10回のお願いが3秒より早く終わること、1人が送った文字がもう1人に届くことを確かめています。

## 本番で動かすとき

- 前にnginxなどを置き、HTTPSを受ける
- CPUの数に合わせて、プロセスをいくつか動かす
- `debug=True` は使わない

**プロセスが2つになると、`clients` も2つに分かれます。** 別のプロセスの人には、文字が届きません。Redisなどを使って、プロセスの間で伝えます。

## よくある質問

### FlaskやDjangoと一緒に使えますか？

`WSGIContainer` で動かせますが、待つ処理の良さがなくなります。別々に動かすほうが分かりやすいです。

### `@gen.coroutine` と `yield` は使いますか？

古い書き方です。新しく書くなら、`async` と `await` を使います。

### 1台で何人までつなげますか？

メモリ、送る量、設定で変わります。自分のアプリで、人数を少しずつ増やして測ってください。

## まとめ

- Tornadoは、待つ時間が多い仕事に向いている
- 新しい普通のAPIなら、FastAPIが始めやすい
- `time.sleep` や重い計算で、全員が止まる
- プロセスを増やすときは、チャットの相手を共有する

## 参考にした資料

- [Tornado公式ドキュメント](https://www.tornadoweb.org/en/stable/)
- [Tornado公式：WebSocket](https://www.tornadoweb.org/en/stable/websocket.html)
- [Tornado公式：本番で動かす](https://www.tornadoweb.org/en/stable/guide/running.html)

※2026年12月に、Python 3.14で例を動かして確認しました。
