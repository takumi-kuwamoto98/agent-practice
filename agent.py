import os
import sys
from langchain_community.llms import OpenAI
from langchain.chains import LLMMathChain
from langchain.agents import Tool, initialize_agent, AgentType
from langchain_community.agent_toolkits.load_tools import load_tools
from langchain_experimental.tools import PythonREPLTool
import dotenv

os.environ['PYTHONIOENCODING'] = 'utf-8'

dotenv.load_dotenv()

def load_config():
    """環境変数の設定を確認・読み込み"""
    required_vars = ["OPENAI_API_KEY"]
    for var in required_vars:
        if not os.getenv(var):
            raise ValueError(f"{var} is not set")


def create_llm():
    """LLMを作成する"""
    return OpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo-instruct"),
        temperature=0,
        max_retries=2,
    )

def create_tools(llm):
    """ツールを作成する"""
    # 基本ツールの読み込み
    tool_names = []
    tools = load_tools(tool_names)
    
    # Python REPLツールを追加
    tools.append(PythonREPLTool())
    
    # 数学計算ツールを追加
    llm_math_chain = LLMMathChain.from_llm(llm=llm, verbose=True)
    tools.append(
        Tool(
            name="Calculator",
            func=llm_math_chain.run,
            description="useful for when you need to answer questions about math"
        ),
    )
    
    return tools




def create_agent(llm, tools):
    """エージェントを作成する"""
    return initialize_agent(
        tools, 
        llm, 
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True
    )

def process_query(query):
    """クエリを処理する"""
    try:
        # LLMとツールを作成
        llm = create_llm()
        tools = create_tools(llm)
        
        # エージェントを作成
        agent = create_agent(llm, tools)
        
        # クエリを実行
        result = agent.invoke({"input": query})
        return result["output"]
        
    except Exception as e:
        return f"エラーが発生しました: {str(e)}"

def main():
    try:                  
    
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
            
            answer = process_query(query)
            print("<回答>")
            print(answer)
            
    except Exception as e:
        print(f"初期化エラー: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()