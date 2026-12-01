from typing import Annotated

from fastapi import FastAPI,File,UploadFile,HTTPException

app=FastAPI()


@app.post("/files/")
async def create_files(files:Annotated[list[UploadFile],File()]):
    max_size=1024*1024
    for file in files:
        if file.size and file.size > max_size:
            raise HTTPException(status_code=400,detail="文件不能大于1MB")
    res=[]
    for f in files:
        res.append({"filename":f.filename,"size":f.size})
    return {"files":res}


@app.post("/uploadfiles/")
async def create_upload_files(uploadfiles:Annotated[list[UploadFile],File()]):
    max_size=1024*1024
    for uploadfile in uploadfiles:
        if uploadfile.size and uploadfile.size > max_size:
            raise HTTPException(status_code=400,detail="文件不能大于1MB")
    return [{"file_name":uploadfile.filename,"file_size":uploadfile.size} for uploadfile in uploadfiles]
