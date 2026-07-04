from fastapi import FastAPI


app = FastAPI()


@app.get("/root/health")
async def root():
    return {"status": "ok"}