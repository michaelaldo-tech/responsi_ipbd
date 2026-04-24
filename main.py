from fastapi import FastAPI
import json

app = FastAPI()

@app.get("/articles")
def get_articles():
    # Mengembalikan seluruh data dari file JSON hasil scraping
    try:
        with open("scraped_data.json", "r") as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        return {"error": "File scraped_data.json tidak ditemukan"}

# Jalankan dengan: uvicorn main:app --host 0.0.0.0 --port 8000 --reload