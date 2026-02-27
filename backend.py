from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from openai import OpenAI
import os
from dotenv import load_dotenv


load_dotenv()

app = FastAPI()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def stream_openai(prompt: str):
    with client.responses.stream(
        model="gpt-4.1",
        input=prompt
    ) as stream:

        for event in stream:
            if event.type == "response.output_text.delta":
                yield f"data: {event.delta}\n\n"

        yield "data: [DONE]\n\n"

@app.post("/chat")
async def chat(request: Request):
    body = await request.json()
    prompt = body["message"]

    return StreamingResponse(
        stream_openai(prompt),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )