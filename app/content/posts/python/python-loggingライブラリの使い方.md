---
category: python
cover: /static/images/covers/python-logging.png
date: 2025-03-13
hatena_path: /entry/2025/03/13/104509
slug: python-loggingライブラリの使い方
summary: Python 標準ライブラリの logging は、アプリケーションのログを記録・管理するためのツールを提供します。本記事では、logging の主要な機能とその活用方法について詳しく解説します。
title: Python loggingライブラリの使い方
---

loggingは、**プログラムで何が起きたかを記録する**Pythonの標準ライブラリです。インストールはいりません。

`print()` と違い、時刻と大切さを付けて残せます。ファイルへの保存や、いらない記録を隠すことも簡単です。

## printとloggingの違い

| 項目 | print | logging |
| :--- | :--- | :--- |
| 時刻を付ける | 自分で書く | 設定で付く |
| 大切さで分ける | できない | できる |
| ファイルに残す | 自分で書く | 設定で残せる |
| 向いている場面 | 結果を見せる | 動きを記録する |

## 5つのレベル

| レベル | 使うとき |
| :--- | :--- |
| `DEBUG` | 作るときに細かく調べる |
| `INFO` | 予定どおり進んでいる |
| `WARNING` | 気になるが、続けられる |
| `ERROR` | 一部の処理ができなかった |
| `CRITICAL` | プログラムを続けられない |

何も設定しないと、`WARNING` と、それより大切なものだけが出ます。`info()` が出ないときは、まずレベルを確かめましょう。

## 基本の使い方

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

logger.debug("これは表示されません")
logger.info("処理を始めます")
logger.warning("空の行がありました")
```

```text
2026-12-31 10:45:16,828 INFO __main__: 処理を始めます
2026-12-31 10:45:16,828 WARNING __main__: 空の行がありました
```

`basicConfig()` は、プログラムの始まりで1回だけ呼びます。ほかのファイルでは `logging.getLogger(__name__)` だけを書きます。どのファイルの記録か、名前で分かります。

## エラーを詳しく残す

`except` の中では `logger.exception()` を使います。どの行で失敗したかも残ります。

```python
def divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        logger.exception("計算できませんでした a=%s b=%s", a, b)
        return None


divide(10, 0)
```

```text
2026-12-31 10:45:16,828 ERROR __main__: 計算できませんでした a=10 b=0
Traceback (most recent call last):
  ...
ZeroDivisionError: division by zero
```

値は `%s` を使って渡します。そのレベルの記録を出さないときは、文字を作る仕事も省けます。

## 画面とファイルの両方に残す

画面には `INFO` から、ファイルには `DEBUG` から残す例です。ファイルが約1MBになったら新しくし、古いものを3つまで残します。

```python
import logging
from logging.handlers import RotatingFileHandler


def make_logger():
    logger = logging.getLogger("shop")
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    form = logging.Formatter("%(asctime)s %(levelname)s %(message)s")

    screen = logging.StreamHandler()
    screen.setLevel(logging.INFO)
    screen.setFormatter(form)

    file = RotatingFileHandler(
        "app.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file.setLevel(logging.DEBUG)
    file.setFormatter(form)

    logger.addHandler(screen)
    logger.addHandler(file)
    return logger


log = make_logger()
log.debug("ファイルだけに残ります")
log.info("画面とファイルに残ります")
```

画面には1行だけ出ます。`app.log` には2行とも残ります。

```text
2026-12-31 10:45:16,832 DEBUG ファイルだけに残ります
2026-12-31 10:45:16,832 INFO 画面とファイルに残ります
```

日ごとに分けたいときは、`TimedRotatingFileHandler` を使います。

## JSONで残す

ログを集めるサービスでは、JSONにすると探しやすくなります。

```python
import json
import logging


class JsonFormatter(logging.Formatter):
    def format(self, record):
        data = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        if record.exc_info:
            data["error"] = self.formatException(record.exc_info)
        return json.dumps(data, ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
json_log = logging.getLogger("json")
json_log.setLevel(logging.INFO)
json_log.propagate = False
json_log.addHandler(handler)

json_log.info("注文を受けました id=%s", 15)
```

```text
{"time": "2026-12-31 10:45:16,833", "level": "INFO", "message": "注文を受けました id=15"}
```

## よくある失敗

### 同じ記録が2回出る

ハンドラーを2回足したか、親のロガーにも送られています。上の例では、次の2つで防いでいます。

- `if logger.handlers:` で、もう設定したか確かめる
- `propagate = False` で、親に送らない

### basicConfigを書いても変わらない

先にほかの場所で設定されていると、2回目は何もしません。プログラムの始まりに移しましょう。

### 秘密の情報を残してしまう

パスワード、APIキー、カード番号、メールアドレスはログに書かないでください。ログは多くの人が見たり、別の場所に送られたりします。

## よくある質問

### logging.info()とlogger.info()はどちらを使いますか？

小さな1つのファイルなら、どちらでも動きます。ファイルが増えるなら、`logger = logging.getLogger(__name__)` を使いましょう。

### 複数のプロセスから同じファイルに書けますか？

標準のファイル用ハンドラーでは、安全ではありません。`QueueHandler` で1つのプロセスに集めるか、画面に出してほかの仕組みで集めます。スレッドだけなら安全に使えます。

### ライブラリを作るときはどうしますか？

ライブラリの中で `basicConfig()` を呼ばないでください。どこに残すかは、使う人が決めます。

## まとめ

- `getLogger(__name__)` で、ファイルごとに名前を付ける
- 失敗は `logger.exception()` で残す
- 長く動くプログラムでは、ファイルの大きさを決める
- 秘密の情報は書かない

## 参考にした資料

- [Python公式：logging](https://docs.python.org/ja/3/library/logging.html)
- [Python公式：ログ出力の入門](https://docs.python.org/ja/3/howto/logging.html)
- [Python公式：ログ出力の例](https://docs.python.org/ja/3/howto/logging-cookbook.html)
- [Python公式：ログのハンドラー](https://docs.python.org/ja/3/library/logging.handlers.html)

※内容は2026年12月に確認しました。コードはPython 3.14で実際に動かしました。
