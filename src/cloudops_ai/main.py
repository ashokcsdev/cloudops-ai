from fastapi import FastAPI

app = FastAPI(title="CloudOps AI Demo")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}