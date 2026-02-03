from fastapi import FastAPI, Form, Path
from uuid import uuid4
from .db.collections.stocks_analysis import stocks_collection, StockAnalysisSchema
from .queue.q import q
from .queue.workers import process_stock
from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional

class Parameters(BaseModel):
    pe_ratio: Optional[str]= Field(..., description="P/E ratio of stock")
    pb_ratio: Optional[str]= Field(..., description="P/B ratio of stock")
    debt_equity_ratio: Optional[str]= Field(..., description="Debt Equity ratio of stock")
    operating_profit_margin: Optional[str]= Field(..., description="Operating profit margin of stock")
    ebidta: Optional[str]= Field(..., description="EBIDTA of stock")
    price_earning_growth_ratio: Optional[str]= Field(..., description="Price to Earn Growth ratio of stock")
    return_on_equity: Optional[str]= Field(..., description="Return on Equity of stock")
    interest_coverage: Optional[str]= Field(..., description="Interest Coverage of stock")
    current_ratio: Optional[str]= Field(..., description="Current ratio of stock")
    asset_turnover_ratio: Optional[str]= Field(..., description="Asset Turnover ratio of stock")
    dividend_yield: Optional[str]= Field(..., description="Dividend Yield of stock")
app = FastAPI()

@app.get("/")
def hello():
    return {"status":"Healthy"}

@app.get("/{id}")
async def get_stock_by_id(id: str = Path(..., description="stock ID")):
    print("id->", id)
    db_item = await stocks_collection.find_one({"_id": ObjectId(id)})
    
    print("get id kara tab file aayi ki nai", db_item)
    return {
        "_id": str(db_item["_id"]),
        "status": db_item["status"],
        "stock_name": db_item["stock_name"],
        "company_name": db_item["company_name"],
        "factor_comp":db_item["factor_comp"],
        "market_analysis":db_item["market_analysis"],
        "result": db_item["result"] if "result" in db_item else None
    }

@app.post("/analyze")
async def analyzeStock(
    query: str,
    parameters: Parameters,
):
    print("saving in mongoDB")
    factors_dict = parameters.model_dump(exclude_none=True)
    mongodb_item = await stocks_collection.insert_one(document=StockAnalysisSchema(
        query= query,
        factors= factors_dict,
        status="saving in mongodb",
    ))

    print("saved in mongoDB")

    #id converted to string because mongodb_item.id is object
    q.enqueue("app.queue.workers.process_stock",str(mongodb_item.inserted_id),query,factors_dict)

    await stocks_collection.update_one({"_id": mongodb_item.inserted_id},{
        "$set":{
            "status":"queued",
        }
    })

    return {"item_id": str(mongodb_item.inserted_id)}


