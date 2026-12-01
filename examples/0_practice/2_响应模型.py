from fastapi import FastAPI
from pydantic import BaseModel,EmailStr

app=FastAPI()


class UserRequest(BaseModel):
    user_naem:str
    password:str
    email:EmailStr

class UserResponse(BaseModel):
    user_name:str
    email:EmailStr


@app.post("/user/",response_model=UserResponse)
async def get_user(user:UserRequest):
    return user