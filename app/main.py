#DO NOT MODIFY- PART-A

from fastapi import FastAPI
from app.api import auth, rating, leaderboard
from app.websocket.routes import router as ws_router


app = FastAPI()
app.include_router(ws_router)
app.include_router(auth.router)
app.include_router(rating.router)
app.include_router(leaderboard.router)

@app.get("/")
def root():
    return {"message": "Arena Backend Running"}
#DO NOT MODIFY PART-A