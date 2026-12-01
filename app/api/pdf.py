from fastapi import APIRouter,UploadFile,File,HTTPException
from app.schemas import PdfExtractResponse
import pdfplumber
from io import BytesIO


router = APIRouter(prefix="/pdf",tags=["PDF 文本处理"])


@router.post(
    "/extract",
    response_model=PdfExtractResponse,
    summary="单文件 PDF 全文提取"
)
async def extraxt_pdf(file:UploadFile=File(...,description="待提取的 PDF 文件")):
    #校验文件格式
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400,detail="仅支持 .pdf 格式文件")

    try:
        file_bytes = await file.read()
        full_text=""

        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            total_pages = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"

        return {
            "filename":file.filename,
            "total_pages":total_pages,
            "content":full_text.strip(),
            "char_count":len(full_text.strip())
        }

    except Exception as e:
        raise HTTPException(status_code=500,detail=f"解析失败：{str(e)}")