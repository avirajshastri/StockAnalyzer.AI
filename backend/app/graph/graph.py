import os
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph,START,END
from openai import OpenAI
from dotenv import load_dotenv
from .chat_with_user import chat
from ..retrieval.vector_retrieval import getContextfromQdrant
from .factors_comp import compare_stock_factors
from .market_analysis import market_analysis
from .generate_final_report import generate_final_report
from typing_extensions import TypedDict


load_dotenv()
key = os.getenv("OPENAI_KEY")

class DetectCallResponse(BaseModel):
    is_stock_given: bool
    stock_name: str
    company_name: str

class State(TypedDict):
    query: str
    isStockGiven: bool
    stock_name:str
    company_name:str
    vector_context: list
    last5Context: str
    stockDetails: dict
    factorCompReport: str
    market_sentiment: str
    llm_response: str

def is_stock_given(state:State):
    print("Graph invoke")
    user_query= state.get("query")

    system_prompt= '''
    You are an AI agent which detects whether the user has given the Stock name or just talking with you.
    If stock is given, then store stock & company name.

    Example: Hi, How are you
    Output: False, "", ""

    Example: give me the key factor comparison and whether I should buy this stock or not, stock name is SHRIRAMFIN
    Output: True, "SHRIRAMFIN", "Shriram Finance"

    Example: Tell me the comparison result for the stock NYKAA
    Output: True, "NYKAA", "Nykaa"

    Example: What are the factors I should consider before buying stock
    Output: False, "", ""

    '''

    client = OpenAI(api_key=key)

    response = client.chat.completions.parse(
        model="gpt-5-nano",
        response_format=DetectCallResponse,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":user_query}
        ]
    )

    result = response.choices[0].message.parsed
    is_stock = result.is_stock_given
    stock_name = result.stock_name
    company_name = result.company_name

    return {
        "isStockGiven": is_stock,
        "stock_name": stock_name,
        "company_name": company_name,
    }

def routeQuery(state:State):
    print("Routing Query")

    if state.get("isStockGiven"):
        return ["get_vector_context",
                "get_stock_news_and_market_sentiment"]
    else:
        return "talk_with_user"
    
def talk_with_user(state:State):
    print("Talking with user")

    user_message = state.get("query")

    llm_response = chat(user_message)

    return {"llm_response" :llm_response}

def get_vector_context(state:State):
    print("Getting vector context")

    query = state.get("query")
    results = getContextfromQdrant(query)

    # state["vector_context"] = results

    return {"vector_context":results}

def compareStock_factors(state:State):
    print("Comparing factors")

    vector_context = state.get("vector_context")
    stock_details = state.get("stockDetails")

    result = compare_stock_factors(vector_context,stock_details)

    return {"factorCompReport":result}

def get_stock_news_and_market_sentiment(state:State):
    print("Doing Market analysis")

    company_name = state.get("company_name")

    result = market_analysis(company_name)

    # state["market_sentiment"] = result

    return {"market_sentiment":result}

def final_report(state:State):
    print("Making Final report")

    factorComp = state.get("factorCompReport")

    market_report = state.get("market_sentiment")

    result = generate_final_report(factorComp,market_report)

    return {"llm_response" :result}



graph_builder = StateGraph(State)

graph_builder.add_node("is_stock_given",is_stock_given)
graph_builder.add_node("routeQuery",routeQuery)
graph_builder.add_node("talk_with_user",talk_with_user)
graph_builder.add_node("get_vector_context",get_vector_context)
graph_builder.add_node("compareStock_factors",compareStock_factors)
graph_builder.add_node("get_stock_news_and_market_sentiment",get_stock_news_and_market_sentiment)
graph_builder.add_node("final_report",final_report)


graph_builder.add_edge(START,"is_stock_given")
graph_builder.add_conditional_edges("is_stock_given",routeQuery)
graph_builder.add_edge("talk_with_user", END)
graph_builder.add_edge("get_vector_context","compareStock_factors")
graph_builder.add_edge("compareStock_factors","final_report")
graph_builder.add_edge("get_stock_news_and_market_sentiment","final_report")
graph_builder.add_edge("final_report",END)

def createGraph():
    return graph_builder.compile()




