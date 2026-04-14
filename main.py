from venv import create
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from app.api import polls, votes, danger, exceptions
from dotenv import load_dotenv
import redis
from upstash_redis import Redis
from dotenv import load_dotenv
import os

from app.models.Polls import PollCreate



app = FastAPI(
    title="Polls API",
    description="A simple API to create and vote on polls",
    version="0.1",
    openapi_tags=[
        {
            "name": "polls",
            "description": "Operations related to creating and viewing polls",
        },
        {
            "name": "Danger",
            "description": "Operations that lead to irreversible data loss",
        },
        {
            "name": "Votes",
            "description": "Operations related to casting votes",
        },
    ],
)


app.add_exception_handler(
    RequestValidationError, exceptions.custom_validation_exception_handler
)
app.include_router(polls.router, prefix="/polls", tags=["Polls"])
app.include_router(danger.router, prefix="/polls", tags=["Danger"])
app.include_router(votes.router, prefix="/vote", tags=["Votes"])


# Objective:
# - reshape the pydantic error messages into custom messages that only
# include the "msg" property of the error

REDIS_URL=os.getenv("REDIS_URL")
load_dotenv()

redis_client=redis.from_url(REDIS_URL)
redis_client.ping()

# r = redis.Redis(host='localhost', port=6379, decode_responses=True)

# creds_provider = redis.UsernamePasswordCredentialProvider("username", "password")
# user_connection = redis.Redis(host="localhost", port=6379, credential_provider=creds_provider)
# user_connection.ping()




@app.post("/redis/save", tags=["Throwaway"])
def save_redis(id:str, name:str):
    redis_client.set(id,name)
    return {"status":"success"}

@app.get("/redis/get/{id}", tags=["Throwaway"])
def get_redis(id:str):
    name=redis_client.get(id)
    return {"id":id, "name":name}

@app.get("/test")
def test():
    return {"message":"hello there"}

@app.post("/polls/create")
def create_poll(poll: PollCreate):
    new_poll=poll.create.poll()
    return {
        "detail":"Poll successfully created",
        "poll_id":new_poll.id,
        "poll":new_poll,
    }


