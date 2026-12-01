from pydantic import BaseModel


class PdfExtractResponse(BaseModel):
    """PDF 提取结果响应模型"""
    filename:str        #文件名
    total_pages:int     #总页数
    content:str         #提取的全文文本
    char_count:int      #字符总数