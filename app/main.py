from fastapi import FastAPI

app = FastAPI(title = "HelpDesk Agent", version = "0.1.0")

@app.get("/health")  #GET /health 路由
def health() -> dict:
    return {"status":"ok"}
