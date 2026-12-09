
from fastapi import FastAPI
from backup.model_load import predict
from pydantic import BaseModel
import json
import os

app = FastAPI()

class Message(BaseModel):
    text: str

@app.post("/")
def home(data: Message):

    result = predict(data.text)

    if os.path.exists("message.json"):
        with open("message.json", "r", encoding="utf-8") as f:
            mess = json.load(f)
    else:
        mess = []

    mess.append({
        "message": data.text,
        "result": result["label"],
        "probability": result["probability"]
    })

    with open("message.json", "w", encoding="utf-8") as f:
        json.dump(mess, f, indent=4)

    return {
        "message": data.text,
        "result": result
    }
