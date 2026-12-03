from pydantic import BaseModel
from typing import Generic,TypeVar,Optional,List


T = TypeVar("T")


class ResponseModel(BaseModel,Generic[T]):
    """统一响应包装"""
    code:int=200
    message:str="seccess"
    data:Optional[T]=None


class PdfExtractResponse(BaseModel):
    """PDF 提取结果响应模型"""
    filename:str        #文件名
    total_pages:int     #总页数
    content:str         #提取的全文文本
    char_count:int      #字符总数


class BatchItemResult(BaseModel):
    """批量提取中单个文件的结果"""
    filename:str
    success:bool
    data:Optional[PdfExtractResponse]=None
    error:Optional[str]=None


class BatchExtractResponse(BaseModel):
    """批量提取汇总响应"""
    total:int
    success_count:int
    failed_count:int
    results:List[BatchItemResult]


class TextChunk(BaseModel):
    """单个文本块"""
    chunk_id:int
    text:str
    char_count:int


class ChunkExtractResponse(BaseModel):
    """分块提取响应模型"""
    filename:str
    total_pages:int
    total_chunks:int
    chunks:List[TextChunk]