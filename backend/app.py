import os
from typing import List, Dict
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq
from fastapi.middleware.cors import CORSMiddleware


load_dotenv()

Groq.api_key = os.getenv("GROQ_API_KEY")

if not Groq.api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set.")


app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client=Groq(api_key=Groq.api_key)


class UserInput(BaseModel):
    message: str
    role:str="user"
    conversation_id: str 


class Conversation:
    def __init__(self):
        self.messages:List[Dict[str, str]] = [
            {"role": "system", "content": "You are a helpful assistant."}
        ]
        self.active: bool = True


conversations: Dict[str, Conversation] = {}


def query_groq_api(conversation:Conversation) -> str:
    try:
        completion=client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=conversation.messages,
            temperature=1,
            max_tokens=1024,
            top_p=1,
            stream=True,
            stop=None,
        )

        response=""

        for chunk in completion:
            response+=chunk.choices[0].delta.content or ""

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error querying GROQ API: {str(e)}")


def get_or_create_conversation(conversation_id: str) -> Conversation:
    if conversation_id not in conversations:
        conversations[conversation_id] = Conversation()
    return conversations[conversation_id]



@app.post("/chat")
async def chat(input: UserInput):
    conversation = get_or_create_conversation(input.conversation_id)

    if not conversation.active:
        raise HTTPException(
            status_code=400,
            detail="Conversation is inactive."
        )

    try:
        # append the user message to the conversation
        conversation.messages.append({
            "role": input.role,
            "content": input.message
        })

        # query the GROQ API
        response = query_groq_api(conversation)

        conversation.messages.append({
            "role": "assistant",
            "content": response
        })

        return {
            "response": response,
            "conversation_id": input.conversation_id
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)