from typing import Annotated

from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field

app=FastAPI(title="REST方法示例")


db = [
    {"id":1,"name":"fruits","num":34},
    {"id":2,"name":"vegetables","num":23},
]


class Item(BaseModel):
    name:str
    num:Annotated[int,Field(ge=0)]


@app.get("/items/{item_id}")
async def get_item(item_id:int):
    for i in db:
        if i["id"] == item_id:
            return i
    raise HTTPException(status_code=404,detail="没有该类物品")


@app.post("/items/")
async def create_item(item:Item):
    new_id=max(item["id"] for item in db) + 1
    new_item={"id":new_id,"neme":item.name,"num":item.num}
    db.append(new_item)
    return new_item


@app.put("/items/{itme_id}")
async def update_item_full(item_id:int,item:Item):
    for idx,i in enumerate(db):
        if i["id"] == item_id:
            db[idx] = item.model_dump()
            return db[idx]
    return {"msg":"没有该类物品"}


@app.delete("/items/{item_id}")
async def delete_item(itme_id:int):
    global db
    old_len=len(db)
    db = [i for i in db if i["id"] != itme_id]
    if len(db) < old_len:
        return {"msg":"删除成功"}
    return {"msg":"没有该类物品"}