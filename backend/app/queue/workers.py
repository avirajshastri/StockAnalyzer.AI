from ..db.collections.stocks_analysis import StockAnalysisSchema
from bson import ObjectId
import os
import base64
from openai import OpenAI
from ..graph.graph import createGraph
from ..db.collections.stocks_analysis import stocks_collection
from bson import ObjectId
from pymongo import MongoClient  
from dotenv import load_dotenv

load_dotenv()
mongodb_url = os.getenv("MONGODB_URL")
graph = createGraph()


def process_stock(id: str,query: str, factors_dict: dict):

    client = MongoClient(mongodb_url)
    db = client["my_db"]
    stocks_collection = db["stocks"]

    stocks_collection.update_one({"_id": ObjectId(id)},{
        "$set":{
            "status":"processing",
        }
    })

    print("procssing request in worker")

    state ={
        "query": query,
        "isStockGiven": False,
        "stock_name":"",
        "company_name":"",
        "vector_context": [],
        "last5Context":"",
        "stockDetails": factors_dict,
        "factorCompReport":"",
        "market_sentiment":"",
        "llm_response":"",
    }

    result = graph.invoke(state)

    print(result["llm_response"])
    stocks_collection.update_one({"_id": ObjectId(id)},{
        "$set": {
            "status": "processed",
            "stock_name": result["stock_name"],
            "company_name": result["company_name"],
            "factor_comp": result["factorCompReport"],
            "market_analysis":result["market_sentiment"],
            "result": result["llm_response"]
        }
    })


#run worker like this
# rq worker --worker-class rq.worker.SimpleWorker --url redis://localhost:6380

