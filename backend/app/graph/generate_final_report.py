import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()
key = os.getenv("OPENAI_KEY")

class LLMResponse(BaseModel):
    report: str

def generate_final_report(factorComp:str, market_report: str) -> str:

    client = OpenAI(api_key=key)

    system_prompt= f'''
    You are an expert AI assistant, which concludes the result from given available contexts & gives the score out of 10 whether user should
    buy that stock or not.
    Keep your response concise.

    Available contexts=
    {factorComp}
    {market_report}
    '''

    query = "Your task is to give me the conclusion of the context that has been provided to you in system prompt"
    response = client.chat.completions.parse(
        model="gpt-5.1",
        response_format= LLMResponse,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":query}
        ]
    )

    result = response.choices[0].message.parsed.report

    return result