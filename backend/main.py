import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from agent import run_agent

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten before production
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

MEDIA_TYPES = {
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".pdf": "application/pdf",
}


class GenerateRequest(BaseModel):
    content: str
    constraint: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate")
def generate(req: GenerateRequest):
    try:
        file_path = run_agent(req.content, req.constraint)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    ext = os.path.splitext(file_path)[1].lower()
    media_type = MEDIA_TYPES.get(ext, "application/octet-stream")
    filename = f"output{ext}"

    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=filename,
        background=None,
    )
