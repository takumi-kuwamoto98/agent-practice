# LangChain Agent Practice

LangChainを使用したRAG（Retrieval-Augmented Generation）システムとAIエージェントの実装練習プロジェクトです。

## 📋 概要

このプロジェクトは、LangChainを使用して以下の機能を実装しています：

1. **RAGシステム** (`main.py`)：PDFやWord文書などの複数形式のドキュメントを読み込み、質問に対して関連する内容を検索して回答
2. **AIエージェント** (`agent.py`)：数学計算やPython実行などのツールを使用して問題を解決

## 🔧 環境構築

### 必要な要件

- Python 3.8以上
- Poetry（パッケージ管理）
- OpenAI APIキー

### インストール手順

1. リポジトリをクローン
```bash
git clone <repository-url>
cd agent-practice
```

2. Poetryを使用して依存関係をインストール
```bash
poetry install
```

3. 環境変数の設定
`.env`ファイルを作成し、以下の内容を記入：
```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002
```

## 🚀 使い方

### RAGシステムの実行（問題1の実装）

dataフォルダ内のドキュメントを読み込み、質問応答を行います：

```bash
poetry run python main.py
```

実行すると対話形式で質問を入力できます。例：
- 「働き方改革の基本的な考え方を教えてください」
- 「介護相談への対応方法は？」

### AIエージェントの実行（問題2の実装）

数学計算などのツールを使用した問題解決：

```bash
poetry run python agent.py
```

実行例：
- 「320の15%は何ですか？」
- 「100 + 200 * 3を計算してください」

## 📁 プロジェクト構成

```
agent-practice/
├── README.md          # このファイル
├── main.py           # RAGシステムの実装
├── agent.py          # AIエージェントの実装
├── data/             # 読み込み対象のドキュメント
│   ├── 一億総活躍社会の実現に向けて.pdf
│   ├── 従業員からの介護相談の対応について.docx
│   └── 雇用・失業調整の動向.pdf
├── vector_store/     # ベクトルデータベース（自動生成）
├── pyproject.toml    # Poetryの設定ファイル
├── poetry.lock       # 依存関係のロックファイル
└── .env             # 環境変数（要作成）
```

## 📝 演習問題

### 問題1: RAGシステムの実装

#### レベル1
LangChainのRetrievalを使い、特定のPDFファイルを読み込んで質問に回答するシステムを作成。

**実装済み機能：**
- PDFファイルの読み込み
- ベクトルデータベースへの保存
- 類似度検索による関連文書の取得
- OpenAI APIを使用した回答生成

#### レベル2
dataフォルダ内の全ファイルを読み込み、複数形式のドキュメントに対応。

**実装済み機能：**
- `os.listdir()`を使用したループ処理
- 拡張子別のDocument Loaderの使い分け
  - PDF: PyPDFLoader
  - Word: Docx2txtLoader
  - Text: TextLoader
  - CSV: CSVLoader
- エラーハンドリング付きのファイル読み込み関数

#### レベル3
while文とinput()関数を使用した対話型システム。

**実装済み機能：**
- 継続的な質問入力
- 会話履歴の保持（ConversationBufferMemory）
- "exit"コマンドによる終了

### 問題2: AIエージェントの実装

llm-mathツールを使用した数学計算エージェント。

**実装済み機能：**
- LLMMathChainによる数学計算
- PythonREPLToolによるPython実行
- Zero-Shot ReActエージェント

## 💡 主な機能

### RAGシステム（main.py）

- **マルチフォーマット対応**: PDF、Word、テキスト、CSVファイルの読み込み
- **ベクトル検索**: Chromaを使用した効率的な文書検索
- **会話履歴管理**: 過去の会話を考慮した回答生成
- **動的クエリ生成**: ユーザーの質問から最適な検索クエリを自動生成
- **エラーハンドリング**: ファイル読み込み時の例外処理

### AIエージェント（agent.py）

- **数学計算**: 複雑な数学的問題の解決
- **Python実行**: Pythonコードの実行による問題解決
- **ツール選択**: タスクに応じた適切なツールの自動選択

## 🛠️ トラブルシューティング

### よくある問題と解決方法

1. **OpenAI APIエラー**
   - `.env`ファイルにAPIキーが正しく設定されているか確認
   - APIキーの有効性を確認

2. **ファイル読み込みエラー**
   - dataフォルダにファイルが存在するか確認
   - ファイルの形式がサポートされているか確認

3. **メモリエラー**
   - 大きなファイルの場合は、チャンクサイズを調整

## 📚 参考資料

- [LangChain Documentation](https://python.langchain.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [Chroma Documentation](https://www.trychroma.com/)

## 📄 ライセンス

このプロジェクトは学習目的で作成されています。