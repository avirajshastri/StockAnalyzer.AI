import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from ..retrieval.vector_retrieval import getContextfromQdrant
import json

load_dotenv()
key = os.getenv("OPENAI_KEY")

class FactorComparion(BaseModel):
    pe_ratio: str = Field(
        description="gives compared pe_ratio of stock with respective industry and whether it is underevaluation or over."
    )
    pb_ratio: str = Field(
        description="gives compared pb_ratio of stock with respective industry and whether it is underevaluation or over."
    )
    debt_equity_ratio: str = Field(
        description="gives compared debt quity ratio of stock with respective industry and whether it has scope of growth."
    )
    operating_profit_margin: str= Field(
        description="gives compared operating profit margin of stock with respective industry and its efficiency."
    )
    ebidta: str= Field(
        description="gives compared ebidta of stock with respective industry and whether it is underevaluation or over."
    )
    price_earning_growth_ratio: str= Field(
        description="gives compared pe growth ratio of stock with respective industry and whether it is underevaluation or over."
    )
    return_on_equity: str = Field(
        description="gives compared return on equity of stock with respective industry."
    )
    interest_coverage: str= Field(
        description="gives compared interest coverage with respective industry and its risk envolved."
    )
    current_ratio: str= Field(
        description="gives compared current ratio of stock with respective industry."
    )
    asset_turnover_ratio: str= Field(
        description="gives compared asset turnover of stock with respective industry and its ability to generate value"
    )
    dividend_yield: str= Field(
        description="gives compared dividend yield of stock with respective industry."
    )
    overall_score: str= Field(
        description="gives overall score out of 10 after comparing stock's parameters with its industry standards."
    )

def compare_stock_factors(vector_context:list, stock_details:dict):

    context_text = "\n\n".join(doc.page_content for doc in vector_context)

    client = OpenAI(api_key=key)

    system_prompt= f'''
    You are an expert financial analyst. Your job is to compare the key factors of user's stock with the stock's industry standard from the
    available context only. Do not use other resources when comparing values for key factos use only from available context.
    From available context you compare its values, and if the context does not mention what does this value range represent then use your
    financial knowledge to figure out what does value represent and if it is good or bad or normal.
    After comparing all the ratios of stock with its industry standard you give me an overall score out of 10.

    available context=
    {context_text}

    In the below example look at the output context, you need to generate output in similar way 
    Example: Shriram finance stock details (1. P/E: number
    2. P/B: number
    3. debt_equity_ratio: number
    4. operating_profit_margin: string
    5. ebidta: string
    6. price_earning_growth_ratio: number
    7. return_on_equity: string
    8. interest_coverage:number
    9. current_ratio:number
    10. asset_turnover_ratio: number
    11. dividend_yield: string)
    Output: 
    stock's pe is x, for this sector generally PE ratio is in the range between y-z. Therefore, it is undervalued.
    stock's pb is x, for this sector generally PB ratio range between y-z is good. Therefore, it indicates stable energy firm.
    stock's debt_equity_ratio is x, for this sector generally Debt to Equity ratio is in the range between y-z. It is low therefore indicates growth.
    stock's operating_profit_margin is x, for this sector generally Operating Profit Margin is in the range between y-z. It is high therefore indicates growth.
    stock's ebidta is x, for this sector generally EBIDTA is in the range between y-z. Therefore, it is low means undervalued.
    stock's price_earning_growth_ratio is x, generally y ratio is considered fair value. It is around that therefore looks fair.
    stock's return_on_equity is x, for this sector it ranges between y-z% . It is good.
    stock's interest_coverage is x, for this sector if it ranges between y-z for healthy figure. It is good.
    stock's current_ratio is x, industry standard for healthy figure is y. It is good.
    stock's asset turnover ratio is x, industry standard for healthy figure is y. It is good.
    stock's dividend_yield is x, industry standard for healthy figure is y. It is good.
    After comparing stock's parameters/ratio its score is 7, stocks shows strong financials and growth in future.
    '''

    response = client.chat.completions.parse(
        model="gpt-5.1",
        response_format=FactorComparion,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content": json.dumps(stock_details)}
        ]
    )

    # print(response.choices[0].message.parsed)
    factorComp = response.choices[0].message.parsed
    factorCompReport = get_FactorComp_report(factorComp)

    return factorCompReport


def get_FactorComp_report(factorComp: FactorComparion):

    report = f"""
    Key Ratio Factors Comparison Result

    1. P/E ratio: {factorComp.pe_ratio}

    2. P/B ratio: {factorComp.pb_ratio}

    3. Debt to Equity ratio: {factorComp.debt_equity_ratio}

    4. Operating Profit Margin: {factorComp.operating_profit_margin}

    5. EBIDTA: {factorComp.ebidta}

    6. Price Earning Growth Ratio: {factorComp.price_earning_growth_ratio}

    7. Return on Equity: {factorComp.return_on_equity}

    8. Interest Coverage: {factorComp.interest_coverage}

    9. Current Ratio: {factorComp.current_ratio}

    10. Asset Turnover Ratio: {factorComp.asset_turnover_ratio}

    11. Dividend Yield: {factorComp.dividend_yield}

    -------- Overall Score after Comparion -----------

    {factorComp.overall_score}
    

    """

    print(report)
    return report
# def main():

#     print("Call aaya")
#     stock_details = {
#         "pe_ratio": 19.18,
#         "pb_ratio": 2.14,
#         "debt_equity_ratio": 0.43,
#         "operating_profit_margin": "12.28%",
#         "ebidta": "Rs 50932 cr",
#         "price_earning_growth_ratio": 1.04,
#         "return_on_equity": "9.47%",
#         "interest_coverage": 5.37,
#         "current_ratio": 1.05,
#         "asset_turnover_ratio": 0.52,
#         "dividend_yield": "0.40%"
#     }

#     query = "Give me all the key factors details in energy sector"
#     context = getContextfromQdrant(query)

#     print("content", context[0].page_content[:500])

#     compare_stock_factors(context[0],stock_details)

# if __name__ == "__main__":
#     main()

