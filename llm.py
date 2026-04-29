from openai import OpenAI
import os
from dotenv import load_dotenv

# initialize the openai client
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))



# function to call the llm 
def call_llm(system_message, prompt, output_format, model='gpt-4o-mini', temperature=0, max_tokens=1000):
    response = client.beta.chat.completions.parse(
        model=model,
        messages=[{'role': 'system', 'content': system_message},
                  {'role': 'user', 'content': prompt}],
        temperature=temperature,
        max_tokens=max_tokens,
        response_format=output_format
    )
    return response.choices[0].message.parsed