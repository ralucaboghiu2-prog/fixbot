"""Prints the model names your key can use, so you can pick one for FIXBOT_MODEL."""
from openai import OpenAI
from fixbot.agent import API_KEY, BASE_URL

for m in OpenAI(api_key=API_KEY, base_url=BASE_URL).models.list():
    print(m.id)
