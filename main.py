from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello, world"}


@app.get("/topics")
def get_topics():
    return {"topics": ["AI", "Economics", "Europe"]}