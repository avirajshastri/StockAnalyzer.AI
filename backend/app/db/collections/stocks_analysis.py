from pydantic import Field
from typing import TypedDict, Optional
from pymongo.asynchronous.collection import AsyncCollection
from ..db import database
import os
from dotenv import load_dotenv

load_dotenv()
mongodb_collection = os.getenv("MONGODB_COLLECTION")

class StockAnalysisSchema(TypedDict):
    query: str= Field(..., description="User's query")
    stock_name: str = Field(..., description="Name of the stock")
    company_name: str= Field(..., description="Name of the company")
    factors: dict = Field(..., description="Key factors values")
    status:str = Field(..., description="status of process")
    factor_comp: Optional[str] = Field(..., description="Comparison of key factors of a given stock with its industry.")
    market_analysis: Optional[str]= Field(..., description="Market sentiment of India & any latest geopolitics,shareholder,gov policy news regarding stock")
    result: Optional[str]= Field(..., description="Conclusion of factor comparison & market sentiment of a stock.")

stocks_collection: AsyncCollection = database[mongodb_collection]


