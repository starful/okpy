"""Two hub pages: the AWS/GCP/Azure service map and the Python library chooser.

Rows point at existing posts by slug prefix, so long Japanese slugs don't
have to be typed in full. A prefix that matches nothing is simply dropped.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------
# /cloud-map : AWS・GCP・Azure サービス対応表
# Each row: (用途, AWS, Google Cloud, Azure, [slug prefixes of comparison posts])
# "—" means there is no close one-to-one equivalent.
# ---------------------------------------------------------------------------
CLOUD_SECTIONS = [
    ("compute", "コンピューティング", [
        ("仮想マシン", "Amazon EC2", "Compute Engine", "Azure Virtual Machines",
         ["クラウド比較-aws-ec2-vs-gcp-compute-engine", "aws-ec2-vs-gcp-compute-engine-vs-azure-cpu", "aws-ec2-vs-gcp-compute-engine-vs-azure-メモリ"]),
        ("サーバーレス関数", "AWS Lambda", "Cloud Run functions（旧 Cloud Functions）", "Azure Functions",
         ["aws-lambda-vs-gcp-cloud-functions-vs-azure-functions", "aws-lambda-layers-vs-gcp", "クラウドコンピューティングの進化-aws-lambda"]),
        ("コンテナ実行（サーバーレス）", "Amazon ECS / AWS Fargate", "Cloud Run", "Azure Container Apps / Container Instances",
         ["aws-ecs-vs-gcp-cloud-run-vs-azure", "コンテナ管理の革新-aws-ecsとgcp-cloud-run"]),
        ("マネージド Kubernetes", "Amazon EKS", "Google Kubernetes Engine（GKE）", "Azure Kubernetes Service（AKS）",
         ["aws-eks-vs-gcp-gke-vs-azure-aks", "マルチクラウド対応と総合スコア-aws-eks"]),
        ("PaaS（アプリ実行環境）", "AWS Elastic Beanstalk", "App Engine", "Azure App Service",
         ["比較分析-aws-elastic-beanstalk"]),
        ("小規模・定額サーバー", "Amazon Lightsail", "—", "—",
         ["aws-lightsail-vs-gcp"]),
        ("バッチ処理", "AWS Batch", "Batch", "Azure Batch",
         ["aws-batch-vs-gcp-batch"]),
        ("スポット（割引）インスタンス", "EC2 スポットインスタンス", "Spot VM", "Azure Spot Virtual Machines",
         ["aws-spot-instances"]),
        ("専有ホスト", "EC2 Dedicated Hosts", "単一テナントノード（Sole-tenant nodes）", "Azure Dedicated Host",
         ["aws-dedicated-hosts"]),
        ("ハイブリッド・オンプレミス", "AWS Outposts", "Google Distributed Cloud / GKE Enterprise（旧 Anthos）", "Azure Arc / Azure Local",
         ["クラウドソリューションの選択-aws-outposts"]),
    ]),
    ("storage", "ストレージ", [
        ("オブジェクトストレージ", "Amazon S3", "Cloud Storage", "Azure Blob Storage",
         ["aws-s3-vs-gcp-cloud-storage", "aws-s3-standard-vs-gcp"]),
        ("自動階層化", "S3 Intelligent-Tiering", "Autoclass", "Blob ライフサイクル管理",
         ["aws-s3-intelligent-tiering"]),
        ("アーカイブ", "S3 Glacier", "Cloud Storage Archive クラス", "Blob Storage アーカイブ層",
         ["aws-s3-glacier"]),
        ("ブロックストレージ", "Amazon EBS", "Persistent Disk / Hyperdisk", "Azure Managed Disks",
         ["aws-ebs-vs-gcp-persistent-disk", "高性能なaws-ebsとgcp", "aws-ebs-io2"]),
        ("ファイルストレージ（NFS/SMB）", "Amazon EFS / FSx", "Filestore", "Azure Files / Azure NetApp Files",
         ["aws-efs-vs-gcp-filestore-vs-azure", "aws-efsとgcp-filestore", "aws-fsx-vs-gcp"]),
        ("バックアップ", "AWS Backup", "Backup and DR Service", "Azure Backup",
         ["data-protection-solutions-aws-backup"]),
        ("大容量データ移行（物理）", "AWS Snowball Edge", "Transfer Appliance", "Azure Data Box",
         ["クラウドデータ移行ソリューションの選択"]),
        ("ファイル転送（SFTP など）", "AWS Transfer Family", "—（Storage Transfer Service はストレージ間の転送用）", "—",
         ["ファイル転送の選択-aws-transfer-family"]),
    ]),
    ("database", "データベース", [
        ("リレーショナル DB", "Amazon RDS", "Cloud SQL", "Azure SQL Database / Azure Database for PostgreSQL・MySQL",
         ["マネージドデータベースサービスの選択-aws-rds", "aws-rds-for-sql-server"]),
        ("高性能 PostgreSQL 互換", "Amazon Aurora", "AlloyDB for PostgreSQL", "—",
         ["クラウドデータベース比較-aws-aurora"]),
        ("NoSQL（キーバリュー・ドキュメント）", "Amazon DynamoDB", "Firestore / Bigtable", "Azure Cosmos DB",
         ["データ処理の最適解-aws-dynamodb"]),
        ("グラフ DB", "Amazon Neptune", "Spanner Graph", "Azure Cosmos DB for Apache Gremlin",
         ["aws-neptune-vs-gcp", "neptune-vs-cloud-spanner"]),
        ("インメモリキャッシュ", "Amazon ElastiCache", "Memorystore", "Azure Cache for Redis",
         ["比較分析-aws-elasticache"]),
        ("データウェアハウス", "Amazon Redshift", "BigQuery", "Azure Synapse Analytics / Microsoft Fabric",
         ["aws-redshift-serverless"]),
    ]),
    ("data", "データ連携・分析", [
        ("ETL・データパイプライン", "AWS Glue", "Dataflow / Cloud Data Fusion", "Azure Data Factory",
         ["aws-glue-vs-gcp-dataflow", "データ統合の選択-aws-glue", "etl革命-gcp-data-fusion"]),
        ("ノーコードのデータ準備", "AWS Glue DataBrew", "—", "—",
         ["データ処理サービスの選択-glue-databrew"]),
        ("ストリーミング", "Amazon Kinesis Data Streams", "Pub/Sub", "Azure Event Hubs",
         ["aws-kinesis-data-streams", "ストリーミングデータ処理の選択"]),
        ("データカタログ・ガバナンス", "AWS Glue Data Catalog / Lake Formation", "Dataplex", "Microsoft Purview",
         ["aws-glue-data-catalog", "2024最新-aws・gcp・azureデータガバナンス"]),
    ]),
    ("network", "ネットワーク", [
        ("仮想ネットワーク", "Amazon VPC", "VPC", "Azure Virtual Network",
         ["比較分析-aws-vpc-vs-gcp-vpc", "aws-vpc-vs-gcp-vpc-network"]),
        ("ロードバランサ", "Elastic Load Balancing", "Cloud Load Balancing", "Azure Load Balancer / Application Gateway",
         ["クラウド負荷分散の選択肢", "aws-application-load-balancer"]),
        ("CDN", "Amazon CloudFront", "Cloud CDN", "Azure Front Door",
         ["比較分析-aws-cloudfront"]),
        ("DNS", "Amazon Route 53", "Cloud DNS", "Azure DNS",
         ["aws-route-53"]),
        ("専用線接続", "AWS Direct Connect", "Cloud Interconnect", "Azure ExpressRoute",
         ["aws-direct-connect-vs-gcp", "ネットワーク接続の革新-aws-direct-connect"]),
        ("サイト間 VPN", "AWS Site-to-Site VPN", "Cloud VPN", "Azure VPN Gateway",
         ["aws-site-to-site-vpn"]),
        ("グローバル通信の高速化", "AWS Global Accelerator", "プレミアム ティア ネットワーク", "Azure Front Door",
         ["アプリケーションパフォーマンス-aws-global-accelerator"]),
    ]),
    ("security", "セキュリティ・ID", [
        ("ID・アクセス管理", "AWS IAM", "Cloud IAM", "Microsoft Entra ID / Azure RBAC",
         ["2024年最新-aws・gcp・azureのiam", "アクセス管理の進化-aws-iam"]),
        ("ゼロトラストアクセス", "AWS Verified Access", "BeyondCorp（Chrome Enterprise Premium）", "Microsoft Entra アプリケーション プロキシ",
         ["aws-verified-access"]),
        ("鍵管理", "AWS KMS", "Cloud KMS", "Azure Key Vault",
         ["2024年最新比較-aws・gcp・azureのkms", "セキュリティ強化への道-aws-kms"]),
        ("シークレット管理", "AWS Secrets Manager", "Secret Manager", "Azure Key Vault",
         ["最適解-aws-secrets-manager"]),
        ("証明書管理", "AWS Certificate Manager", "Certificate Manager", "Azure Key Vault（証明書）",
         ["徹底比較-aws・gcp・azureの証明書管理"]),
        ("WAF", "AWS WAF", "Cloud Armor", "Azure Web Application Firewall",
         ["aws-waf-vs-gcp-cloud-armor"]),
        ("脅威検知", "Amazon GuardDuty", "Security Command Center", "Microsoft Defender for Cloud",
         ["徹底比較-aws・gcp・azureの脅威検知"]),
        ("脆弱性管理", "Amazon Inspector", "Security Command Center", "Microsoft Defender for Cloud",
         ["徹底比較-aws-inspector"]),
        ("機密データの検出", "Amazon Macie", "Sensitive Data Protection（旧 Cloud DLP）", "Microsoft Purview",
         ["データ保護のクラウド比較-aws-macie"]),
        ("監査ログ", "AWS CloudTrail", "Cloud Audit Logs", "Azure Monitor アクティビティ ログ",
         ["セキュリティ監査-aws-cloudtrail"]),
    ]),
    ("ops", "運用・開発", [
        ("監視・アラート", "Amazon CloudWatch", "Cloud Monitoring", "Azure Monitor",
         ["aws-cloudwatch-vs-gcp-cloud-monitoring", "徹底比較-aws-vs-gcp-vs-azure-監視アラート"]),
        ("ワークフロー", "AWS Step Functions", "Workflows", "Azure Logic Apps",
         ["比較-aws-step-functions"]),
        ("ビルド（CI）", "AWS CodeBuild", "Cloud Build", "Azure Pipelines",
         ["optimizing-development-environment-aws-codebuild"]),
        ("デプロイ（CD）", "AWS CodeDeploy", "Cloud Deploy", "Azure Pipelines",
         ["自動デプロイメントサービスの比較"]),
        ("IoT", "AWS IoT Core", "—（Cloud IoT Core は 2023 年に提供終了）", "Azure IoT Hub",
         ["クラウドサービスの選択肢-aws-iot-core"]),
    ]),
    ("ai", "AI・機械学習", [
        ("機械学習プラットフォーム", "Amazon SageMaker AI", "Vertex AI", "Azure Machine Learning",
         ["クラウド機械学習の最適選択-sagemaker"]),
        ("生成 AI・LLM", "Amazon Bedrock", "Vertex AI（Gemini）", "Azure OpenAI",
         ["aws-bedrock-vs-gcp-vertex-ai"]),
        ("RAG・エンタープライズ検索", "Bedrock Knowledge Bases", "Vertex AI Search", "Azure AI Search",
         ["amazon-bedrock-knowledge-bases"]),
        ("音声認識", "Amazon Transcribe", "Speech-to-Text", "Azure AI Speech",
         ["音声認識サービス比較分析", "2024最新比較-音声認識aiクラウド3選"]),
        ("音声合成", "Amazon Polly", "Text-to-Speech", "Azure AI Speech",
         ["aws-polly-vs-gcp-text-to-speech"]),
        ("自然言語分析", "Amazon Comprehend", "Natural Language API", "Azure AI Language",
         ["aws-comprehend"]),
    ]),
]

CLOUD_GUIDES = ["主なクラウドプラットフォームの比較と活用ガイド", "クラウドコンピューティングの定義と基本概念", "python-boto3-aws"]


# ---------------------------------------------------------------------------
# /python-libraries : 目的別 Python ライブラリの選び方
# (anchor, 見出し, 選び方のひとこと, [(やりたいこと, まず試すライブラリ)], [slug prefixes])
# ---------------------------------------------------------------------------
PY_SECTIONS = [
    ("dataframe", "表データの処理を速くしたい（pandas が遅い・メモリ不足）",
     "まずは pandas のままでよいか確認し、遅ければ Polars か DuckDB に置き換えるのが近道です。メモリに載らないほど大きいなら DuckDB・PySpark・Dask、GPU があるなら cuDF が候補です。",
     [("pandas を手早く置き換える", "Polars"), ("CSV や Parquet を SQL で処理する", "DuckDB"),
      ("列指向フォーマットの読み書き", "PyArrow"), ("複数マシンで分散処理する", "PySpark / Dask")],
     ["pandas-vs-polars", "高速なデータ処理を可能にするpythonのpolars", "pythonでduckdbを使いこなす", "duckdb-pyarrow",
      "python-pyarrow", "pandasのapplyが遅い", "python-modin", "daskを使って", "決定版-pyspark入門", "pythonデータ処理の限界を突破-cudf",
      "pythonapache-datafusion", "python-datatable", "petlライブラリ"]),
    ("speed", "数値計算・Python コードそのものを速くしたい",
     "ループが遅いなら Numba の @njit を最初に試し、型を付けて C に近づけたいなら Cython を使います。CPU を複数使うなら multiprocessing、I/O 待ちが長いなら threading が向いています。",
     [("ループを数行で高速化", "Numba"), ("配列計算の基本", "NumPy"), ("CPU を並列に使う", "multiprocessing")],
     ["numba", "cython", "python-numpy-大量の数値計算", "効率的なデータ処理を実現するpythonのmultiprocessing", "python-threading"]),
    ("charts", "グラフ・表を作りたい",
     "静止画のグラフや論文向けなら Matplotlib、ブラウザで動かせるインタラクティブなグラフなら Bokeh・Plotly・Altair が向いています。きれいな表を出力したいなら Great Tables です。",
     [("2 軸グラフなど細かい調整", "Matplotlib"), ("インタラクティブなグラフ", "Bokeh / Plotly / Altair"),
      ("見やすい表を出力", "Great Tables"), ("ダッシュボードを作る", "Dash")],
     ["matplotlib-2", "pythonistaのためのbokeh", "python-altair", "グラフ作成の新時代-ggplot", "python-plotly", "python-pygal",
      "great-tables", "保存版-pythonのデータ可視化を自動化-lux", "python-dash"]),
    ("apps", "Web アプリ・画面を作りたい",
     "API なら FastAPI、Python だけで管理画面のような UI を作るなら NiceGUI、ターミナルで動くアプリなら Textual が手早く作れます。分析ノートブックを再現性よく共有したいなら marimo です。",
     [("Web API", "FastAPI"), ("Python だけで Web UI", "NiceGUI"), ("ターミナル（TUI）アプリ", "Textual"),
      ("小さな Web アプリ", "Flask / Bottle"), ("再現性のあるノートブック", "marimo")],
     ["nicegui", "textual", "marimo", "pythonで光速web-api開発", "flaskライブラリの完全ガイド", "python-bottle", "python-tornado", "python-pyramid",
      "pythonで作った分析結果-まさかjupyter"]),
    ("cli", "コマンドラインツールを作りたい",
     "型ヒントから引数を組み立てたいなら Typer、細かく制御したいなら Click が定番です。",
     [("型ヒントで簡単に", "Typer"), ("細かく制御する", "Click")],
     ["python-typer", "python-click"]),
    ("database", "データベースを操作したい",
     "PostgreSQL の同期処理なら psycopg2、非同期で速さを求めるなら asyncpg、Django を使うなら ORM、分析用のデータ変換をコードで管理するなら dbt です。",
     [("PostgreSQL に接続", "psycopg2"), ("非同期で高速に", "asyncpg"), ("SQL を書かずに操作", "Django ORM"), ("データ変換の管理", "dbt")],
     ["pythonでpostgresqlを操作するならこれ-psycopg2", "pythonpostgresql最速構成-asyncpg", "python-django-orm", "pythonエンジニアのためのdbt入門"]),
    ("validation", "データの検証・テストを自動化したい",
     "API の入出力やアプリ内の型チェックなら Pydantic、データ基盤の品質チェックなら Great Expectations、テスト用のダミーデータ作りなら Faker が便利です。",
     [("型とバリデーション", "Pydantic v2"), ("データ品質のチェック", "Great Expectations"), ("テストデータの生成", "Faker"), ("単体テスト", "unittest")],
     ["pythonのデータバリデーション決定版-pydantic", "python-marshmallow", "pythonでデータ品質管理を自動化-great-expectations",
      "テストデータ作成", "pythonのunittest"]),
    ("image", "画像・動画を処理したい",
     "リサイズや加工は Pillow、物体検出やカメラ映像なら OpenCV、学習用の画像処理なら torchvision・Kornia・Albumentations、顔や手の検出なら MediaPipe が使えます。",
     [("リサイズ・加工", "Pillow"), ("画像解析・検出", "OpenCV / scikit-image"), ("画像・動画の読み書き", "imageio"),
      ("学習用の前処理・拡張", "torchvision / Albumentations"), ("顔・手・姿勢の検出", "MediaPipe")],
     ["pythonで画像リサイズやフィルター加工", "pythonで画像の中の-何か", "pythonでの画像処理-まだ複雑なコード", "python-imageio",
      "python-kornia", "pythonの画像データ拡張", "画像処理特化モジュール-pytorch-torchvision", "pythonで画像認識", "python-mediapipe"]),
    ("ocr", "画像から文字を読み取りたい（OCR）",
     "日本語や手書きも含めて手早く試すなら EasyOCR、Tesseract に慣れているなら pytesseract です。",
     [("日本語・手書きを含む OCR", "EasyOCR"), ("Tesseract を使う", "pytesseract")],
     ["python-easyocr", "python-tesseract-ocr"]),
    ("nlp", "テキストを分析したい（自然言語処理）",
     "形態素解析や固有表現抽出は spaCy、似た文章の検索は SentenceTransformers、要約は sumy、深層学習モデルを使うなら Hugging Face Transformers が出発点です。",
     [("固有表現・構文解析", "spaCy"), ("似た文章を探す", "SentenceTransformers"), ("要約", "sumy"),
      ("事前学習モデルを使う", "Transformers"), ("感情分析の入門", "TextBlob")],
     ["python-spacy-大量", "pythonでテキスト分析", "文章解析のスタート-python-nltk", "python-textblob", "python-flair", "polyglot", "python-sumy",
      "pythonで-似ている文章-探し", "pythonでaiがこんなに簡単-huggingface"]),
    ("ml", "機械学習・ディープラーニングをしたい",
     "表データの予測なら LightGBM・XGBoost・CatBoost、画像や文章の深層学習なら PyTorch、統計的な分析なら statsmodels が定番です。",
     [("表データの予測", "LightGBM / XGBoost / CatBoost"), ("深層学習", "PyTorch"), ("統計モデル・回帰", "statsmodels")],
     ["ディープラーニングライブラリpytorchの基本的な使い方", "fastai入門", "python-lightgbm", "python-xgboost", "python-catboost",
      "pythonのstatsmodelsライブラリ"]),
    ("llm", "LLM・AI アプリを作りたい",
     "OpenAI の API を呼ぶなら公式 SDK、LLM の出力を型どおりに受け取るなら instructor、自作ツールを AI アシスタントにつなぐなら MCP SDK が使えます。",
     [("LLM の API を呼ぶ", "openai"), ("出力を構造化する", "instructor"), ("MCP サーバーを作る", "mcp")],
     ["python-openai-api入門", "instructor", "mcp"]),
    ("excel", "Excel を自動化したい",
     "新しく Excel ファイルを作って書式やグラフを付けるなら XlsxWriter、既存ファイルの読み書きなら openpyxl です。",
     [("書式・グラフ付きで新規作成", "XlsxWriter"), ("既存ファイルの読み書き", "openpyxl")],
     ["excel自動化の魔法-python-xlsxwriter", "python-excel-automation-with-openpyxl", "xlwt-ライブラリ", "python-xlrdライブラリ"]),
    ("scraping", "Web からデータを集めたい・ブラウザを操作したい",
     "API や単純なページなら Requests と BeautifulSoup、大量のページを巡回するなら Scrapy、JavaScript で描画されるページならブラウザ自動操作ツールが必要です。",
     [("ページを取得", "Requests"), ("HTML を解析", "BeautifulSoup / lxml"), ("大量に巡回", "Scrapy"), ("ブラウザ・PC 操作", "Pyppeteer / PyAutoGUI")],
     ["webからのデータ取得", "pythonのbeautifulsoup", "pythonでwebデータ収集", "python-lxml", "webサイトを自動操作-pythonのpyppeteer",
      "python-mechanize", "python-pyautogui"]),
    ("infra", "サーバー作業・インフラを自動化したい",
     "複数サーバーへのコマンド実行は Fabric、構成管理は Ansible、AWS のインフラをコードで書くなら AWS CDK、データ処理の流れを管理するなら Dagster です。",
     [("サーバーにコマンドを送る", "Fabric"), ("構成管理", "Ansible"), ("AWS をコードで構築", "AWS CDK"), ("データパイプラインの管理", "Dagster")],
     ["python-fabric", "python-ansible", "aws-cdk-lib", "python-dagster"]),
    ("stdlib", "標準ライブラリを使いこなしたい",
     "追加のインストールなしで使えるモジュールにも、ファイル操作・ログ・キャッシュなど便利な機能がそろっています。",
     [("ファイル・フォルダ操作", "shutil"), ("ログ出力", "logging"), ("関数のキャッシュ", "functools")],
     ["管理を自動化するpython-shutil", "python-loggingライブラリ", "python-functools", "python-jsonライブラリ", "文字列操作の強力なツール-pythonのre",
      "強力なツール-python-sys", "効率的な時間処理-python-time", "python-math-ライブラリ"]),
]


def resolve(prefixes, posts):
    """Map slug prefixes to posts, in the order given, without duplicates."""
    by_slug = sorted(posts, key=lambda p: len(p["slug"]))
    out, seen = [], set()
    for prefix in prefixes:
        for p in by_slug:
            if p["slug"].startswith(prefix) and p["slug"] not in seen:
                seen.add(p["slug"])
                out.append({"slug": p["slug"], "title": str(p.get("title") or p["slug"])})
                break
    return out


def cloud_sections(posts):
    out = []
    for anchor, name, rows in CLOUD_SECTIONS:
        out.append({
            "anchor": anchor,
            "name": name,
            "rows": [
                {"use": use, "aws": aws, "gcp": gcp, "azure": az, "links": resolve(prefixes, posts)}
                for use, aws, gcp, az, prefixes in rows
            ],
        })
    return out


def python_sections(posts):
    return [
        {"anchor": a, "name": n, "lead": lead, "picks": picks, "links": resolve(prefixes, posts)}
        for a, n, lead, picks, prefixes in PY_SECTIONS
    ]


def all_prefixes():
    for _a, _n, rows in CLOUD_SECTIONS:
        for row in rows:
            yield from row[4]
    yield from CLOUD_GUIDES
    for sec in PY_SECTIONS:
        yield from sec[4]
