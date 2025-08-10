import os
import sys
from langchain_community.vectorstores import Chroma
import chromadb
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader
from langchain_community.document_loaders.word_document import Docx2txtLoader
import dotenv
from langchain.prompts import PromptTemplate
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.memory import ConversationBufferMemory
from langchain.chains import LLMChain

os.environ['PYTHONIOENCODING'] = 'utf-8'

dotenv.load_dotenv()

def load_config():
    required_vars = ["OPENAI_API_KEY", "OPENAI_EMBEDDING_MODEL", "OPENAI_MODEL"]
    for var in required_vars:
        if not os.getenv(var):
            raise ValueError(f"{var} is not set")
    
    return {
        "api_key": os.getenv("OPENAI_API_KEY"),
        "embedding_model": os.getenv("OPENAI_EMBEDDING_MODEL"),
        "model": os.getenv("OPENAI_MODEL")
    }

def create_llm():
    return ChatOpenAI(
        model=os.getenv("OPENAI_MODEL"),
        temperature=0,
        max_retries=2,
    )

def create_chain(prompt_template, memory):
    llm = create_llm()
    return LLMChain(
        llm=llm,
        prompt=prompt_template,
        memory=memory,
        verbose=True
    )

def get_docs_from_file(filepath):
    name, ext = os.path.splitext(filepath)
    
    loaders = {
        ".pdf": PyPDFLoader,
        ".txt": lambda f: TextLoader(f, encoding="utf-8"),
        ".csv": CSVLoader,
        ".docx": Docx2txtLoader
    }
    
    if ext.lower() not in loaders:
        raise ValueError(f"未対応のファイル形式: {filepath}")
    
    try:
        loader = loaders[ext.lower()](filepath)
        return loader.load()
    except Exception as e:
        raise ValueError(f"ファイルの読み込み中にエラーが発生しました: {filepath} ({e})")

def load_documents_from_directory(dir_path):
    all_docs = []
    
    try:
        files = os.listdir(dir_path)
        for file in files:
            filepath = os.path.join(dir_path, file)
            docs = get_docs_from_file(filepath)
            all_docs.extend(docs)
        return all_docs
    except Exception as e:
        raise ValueError(f"ディレクトリの読み込みに失敗しました: {e}")

def initialize_vector_store(embeddings, dir_vector_store, all_docs=None):
    if not os.path.exists(dir_vector_store) or not os.listdir(dir_vector_store):
        if all_docs is None:
            raise ValueError("新しいベクトルストアを作成するにはドキュメントが必要です")
        return Chroma.from_documents(documents=all_docs, embedding=embeddings, persist_directory=dir_vector_store)
    else:
        client = chromadb.PersistentClient(path="./" + dir_vector_store)
        return Chroma(client=client, embedding_function=embeddings)

def search_documents(query, vector_store):
    selected_docs = vector_store.similarity_search(query, k=3)
    print(f"selected_docs_count: {len(selected_docs)}")
    return "\n".join([doc.page_content for doc in selected_docs])

def generate_search_query(user_input, memory):
    query_template = """あなたは検索クエリ生成の専門家です。
ユーザーの質問と過去の会話履歴を分析して、最も適切な検索クエリを生成してください。

過去の会話履歴:
{chat_history}

現在のユーザーの質問: {user_input}

以下のルールに従ってクエリを生成してください：
1. ユーザーの質問の意図を理解する
2. 過去の会話履歴を参考にする
3. 「最初の質問に答えてください」のような質問の場合は、過去の会話で最初に質問された内容を参照する
4. 検索に適した簡潔で効果的なクエリを生成する
5. 日本語で回答する

生成された検索クエリ:"""

    query_prompt = PromptTemplate(
        input_variables=["chat_history", "user_input"],
        template=query_template
    )

    query_chain = create_chain(query_prompt, memory)
    generated_query = query_chain.predict(user_input=user_input)
    
    print(f"生成された検索クエリ: '{generated_query}'")
    return generated_query

def generate_answer(input_text, combined_docs, memory):
    answer_template = f"""あなたは文書検索システムのアシスタントです。
下記の選択したドキュメントを元にユーザーが質問した内容に回答してください。
選択したドキュメント: {combined_docs}

過去の会話履歴も参考にして、一貫性のある回答を提供してください。

{{chat_history}}
Human: {{human_input}}
Assistant:"""

    answer_prompt = PromptTemplate(
        input_variables=["chat_history", "human_input"],
        template=answer_template
    )

    answer_chain = create_chain(answer_prompt, memory)
    return answer_chain.predict(human_input=input_text)

def process_query(input_text, memory, embeddings):
    dir_path = 'data'
    dir_vector_store = 'vector_store'
    
    search_query = generate_search_query(input_text, memory)
    
    if not os.path.exists(dir_vector_store) or not os.listdir(dir_vector_store):
        all_docs = load_documents_from_directory(dir_path)
        vector_store = initialize_vector_store(embeddings, dir_vector_store, all_docs)
    else:
        vector_store = initialize_vector_store(embeddings, dir_vector_store)
    
    combined_docs = search_documents(search_query, vector_store)
    return generate_answer(input_text, combined_docs, memory)



def main():
    load_config()
    embeddings = OpenAIEmbeddings(model=os.getenv("OPENAI_EMBEDDING_MODEL"))
    memory = ConversationBufferMemory(memory_key="chat_history")
    
    while True:
        print("--------------------------------")
        print("質問を入力してください。")
        print("exitと入力すると終了します。")
        print("--------------------------------")
        print("<質問>")
        try:
            query = input().strip()
        except (UnicodeDecodeError, UnicodeError):
            query = sys.stdin.readline().strip()
        except EOFError:
            print('終了します。')
            break
        
        if query.lower() == 'exit':
            print('終了します。')
            break
        
 
        
        answer = process_query(query, memory, embeddings)
        print("<回答>")
        print(answer)

if __name__ == "__main__":
    main()
    
    
    

