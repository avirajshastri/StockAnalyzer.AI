import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()
key = os.getenv("OPENAI_KEY")

class CodingAIResponse(BaseModel):
    answer: str

def chat(query:str):

    system_prompt = '''
    you are an AI assistant, assist the user with whatever question he is asking. Do not exaggerate your answer keep it summarized and concise.
    '''
    client = OpenAI(api_key=key)
    response = client.chat.completions.parse(
        model="gpt-5-mini",
        response_format=CodingAIResponse,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":query}
        ]
    )

    return response.choices[0].message.parsed.answer