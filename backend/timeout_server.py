from fastapi import FastAPI
import time

app = FastAPI()

@app.post("/analyze")
def analyze():
    time.sleep(5)
    return {"status": "success"}