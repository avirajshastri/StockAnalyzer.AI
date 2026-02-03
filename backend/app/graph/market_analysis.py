import os
from dotenv import load_dotenv
from openai import OpenAI
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo


load_dotenv()
key = os.getenv("OPENAI_KEY")

def market_analysis(company_name: str) -> str:
    client = OpenAI(api_key=key)
    
    Allowed_domains = [
        "https://www.nseindia.com/",
        "https://in.investing.com/",
        "https://groww.in/share-market-today",
    ]

    Market_sentiment_domains = [
        "https://worldview.stratfor.com/region/south-asia/india",
        "https://www.tickertape.in/market-mood-index",
    ]

    stock_topics=[
        f"{company_name} latest news",
        f"{company_name} Future planning & expantion",
        f"How {company_name} is competitng with its competitors",
    ]

    sentiment_topics=[
        "Market sentiment in India",
        f"Geopolitical news which will affect {company_name} supply chain of raw materials/transportation",
        f"Government Policies which will affect {company_name} stock",
        f"{company_name} Latest shareholders/owner/investors news which will affect the stock price",
        f"Public sentiment of {company_name} stock in India",
    ]


    current_time = datetime.now(timezone.utc).astimezone(ZoneInfo('Asia/Kolkata'))
    stock_date = (current_time - timedelta(days=30)).date().isoformat()
    sentiment_date= (current_time - timedelta(days=2)).date().isoformat()

    system_prompt = f'''
    You are an expert web researcher, topics related to finance. Your task is to
    find recent news about the stock & market sentiment on these topics related to the domains:

    stock allowed domains=
    {", ".join(Allowed_domains)}

   stock topics=
    {", ".join(stock_topics)}

    For stock only consider articles/ news published on or after=
    {stock_date}

    market sentiment allowed domains=
    {", ".join(Market_sentiment_domains)}

    market sentiment topics=
    {", ".join(sentiment_topics)}

    For market sentiment only consider articles/news published on or after=
    {sentiment_date}


    You are also an professional financial report formatter.
    Striclty follow below rule before generating response
    Important Rules-
    1) Keep all factual information
    2) Remove all repititive lines
    3) Remove constraints e.g. Relax the date window slightly so that I can give you much richer view.
    4) For Headings/bullet points do not use char like "*", "-" or markdown clutter, make Headings heirarchy like we see in a professional documents.
    5) Make report like a finance expert has made it.
    6) Do not copy hyperlink text from the webpage into your statement/text body moved them into respective Source Url section.

    Output format (from which you can get a idea on how to make a report), If data not found on internet then do not include Source URL field
    Stock Topics-
    1) <Company> Latest News:
        a) Heading
        Source URLs - 
    
    2) Future planning & expantion:
        a) Heading
        Source URLs -
    
    3) Compitetion with peers & Compiteting Strategy:
        a)..
        Source URLs -

    Sentiment Topics-
    1) Market sentiment in India:
        a) ...
        Source URLs -
    2) Geopolitical news affecting supply chain:
        a) ...
        Source link-

    3) Government policies affecting stock:
        a) ...
        Source link-

    4) Shareholder / Ownership News:
        a) ...
        Source link-

    5) Public sentiment of the stock:
        a) ...
        Source link- 
    '''

    print("Running Responses API web search for stock news & market sentiment in India...")
    print(f"Lookback for stock (earliest date): {stock_date}")
    print(f"Lookback for market sentiment(earliest date): {sentiment_date}")

    response = client.responses.create(
        model="gpt-5.1",
        reasoning={"effort":"low"},
        tools=[
            {
                "type":"web_search",
                "filters": {
                    "allowed_domains" : [
                        "www.nseindia.com",
                        "in.investing.com",
                        "groww.in",
                        "worldview.stratfor.com",
                        "www.tickertape.in",
                    ]
                },
                "external_web_access": True,
            }
        ],
        input = system_prompt,
        include=["web_search_call.action.sources"],
        tool_choice="auto",
    )

    print("Response API web search completed.")

    result = getattr(response, "output_text","")
    print(result)
    return result


# def main():
#     print("call aaya")
#     company_name = "Hindustan Auronautical Limited"
#     market_analysis(company_name)
    

# if __name__ == "__main__":
#     main()