from io import BytesIO
from typing import List, Optional,Annotated

import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile

from app.dependencies import log_request
from app.schemas import (
    BatchExtractResponse,
    BatchItemResult,
    PdfExtractResponse,
    ResponseModel,
    ChunkExtractResponse,
    TextChunk,
)

router = APIRouter(
    prefix="/pdf",
    tags=["PDF 文本处理"],
    dependencies=[Depends(log_request)],
)


def _extract_text_from_pdf(pdf, start_page: int, end_page: int) -> str:
    """从 pdfplumber 对象中提取指定页码范围的文本（页码从 1 开始，闭区间）"""
    full_text = ""
    for i in range(start_page - 1, end_page):
        page_text = pdf.pages[i].extract_text()
        if page_text:
            full_text += page_text + "\n"
    return full_text.strip()


@router.post(
    "/extract",
    response_model=ResponseModel[PdfExtractResponse],
    summary="PDF 指定页码范围提取",
)
async def extract_pdf(
    file: UploadFile = File(..., description="待提取的 PDF 文件"),
    start_page: int = Query(1, ge=1, description="起始页码，从1开始"),
    end_page: Optional[int] = Query(
        None, ge=1, description="结束页码，不传则提取到最后一页"
    ),
):
    filename = file.filename or "unknown.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="仅支持 .pdf 格式文件")

    try:
        file_bytes = await file.read()

        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            max_page = len(pdf.pages)

            if start_page > max_page:
                raise HTTPException(
                    status_code=400, detail="起始页码超出文件总页数"
                )
            if end_page is not None and end_page < start_page:
                raise HTTPException(
                    status_code=400, detail="结束页码不能小于起始页码"
                )

            end = min(end_page or max_page, max_page)
            full_text = _extract_text_from_pdf(pdf, start_page, end)

        return ResponseModel(
            data=PdfExtractResponse(
                filename=filename,
                total_pages=max_page,
                content=full_text,
                char_count=len(full_text),
            )
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析失败：{str(e)}")


@router.post(
    "/batch-extract",
    response_model=ResponseModel[BatchExtractResponse],
    summary="批量 PDF 文本提取",
)
async def batch_extract_pdf(
    files: Annotated[List[UploadFile], File(description="多个 PDF 文件")]
):
    results: List[BatchItemResult] = []

    for file in files:
        filename = file.filename or "unknown.pdf"

        if not filename.lower().endswith(".pdf"):
            results.append(
                BatchItemResult(
                    filename=filename,
                    success=False,
                    error="仅支持 .pdf 格式文件",
                )
            )
            continue

        try:
            file_bytes = await file.read()
            with pdfplumber.open(BytesIO(file_bytes)) as pdf:
                total_pages = len(pdf.pages)
                full_text = _extract_text_from_pdf(pdf, 1, total_pages)

            results.append(
                BatchItemResult(
                    filename=filename,
                    success=True,
                    data=PdfExtractResponse(
                        filename=filename,
                        total_pages=total_pages,
                        content=full_text,
                        char_count=len(full_text),
                    ),
                )
            )
        except Exception as e:
            results.append(
                BatchItemResult(
                    filename=filename,
                    success=False,
                    error=str(e),
                )
            )

    success_count = sum(1 for r in results if r.success)
    return ResponseModel(
        data=BatchExtractResponse(
            total=len(results),
            success_count=success_count,
            failed_count=len(results) - success_count,
            results=results,
        )
    )


@router.post(
    "/extract-chunks",
    response_model=ResponseModel[ChunkExtractResponse],
    summary="PDF 提取并切分为 RAG 文本块",
)
async def extract_chunks(
    file:UploadFile=File(...,description="待提取的 PDF 文件"),
    chunk_size:int=Query(500,ge=100,description="每个文本块的字符数"),
    chunk_overlap:int=Query(50,ge=0,description="文本块之间的重叠字符数")
):
    filename=file.filename or "juknown.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400,detail="仅支持 .pdf 格式文件")

    try:
        file_bytes=await file.read()
        with pdfplumber.open(BytesIO(file_bytes)) as pdf:
            total_pages=len(pdf.pages)
            full_text=_extract_text_from_pdf(pdf,1,total_pages)

        #使用LangChain的切分器
        text_splitter=RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            is_separator_regex=False,
        )

        #切分文本
        raw_chunks=text_splitter.split_text(full_text)

        #构造响应数据
        chunks=[
            TextChunk(chunk_id=i,text=text,char_count=len(text))
            for i, text in enumerate(raw_chunks)
        ]

        return ResponseModel(
            data=ChunkExtractResponse(
                filename=filename,
                total_pages=total_pages,
                total_chunks=len(chunks),
                chunks=chunks
            )
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"解析或分析失败：{str(e)}")
