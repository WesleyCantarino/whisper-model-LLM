import os
import tempfile
import torch
import whisper
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="Whisper Transcription API",
    description="API local para transcrição de áudio usando OpenAI Whisper",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_NAME = os.getenv("WHISPER_MODEL", "large-v2")

print(f"🔧 Dispositivo: {DEVICE}")
print(f"📦 Carregando modelo Whisper '{MODEL_NAME}'...")
model = whisper.load_model(MODEL_NAME).to(DEVICE)
print(f"✅ Modelo carregado com sucesso!")

ALLOWED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm", ".mp4", ".mpeg"}


@app.get("/")
def root():
    return {
        "service": "Whisper Transcription API",
        "model": MODEL_NAME,
        "device": DEVICE,
        "status": "online",
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_NAME, "device": DEVICE}


@app.post("/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str = Query(default="pt", description="Código do idioma (ex: pt, en, es)"),
    without_timestamps: bool = Query(default=False, description="Remover timestamps da transcrição"),
    task: str = Query(default="transcribe", description="'transcribe' mantém idioma, 'translate' traduz para inglês")
):
    """
    Transcreve um arquivo de áudio usando o Whisper.

    - **file**: Arquivo de áudio (wav, mp3, m4a, ogg, flac, webm...)
    - **language**: Idioma do áudio (padrão: pt)
    - **without_timestamps**: Se True, retorna só o texto sem segmentos
    - **task**: 'transcribe' ou 'translate'
    """
    ext = os.path.splitext(file.filename or "")[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato '{ext}' não suportado. Use: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        audio = whisper.load_audio(tmp_path)
        result = model.transcribe(audio, language=language, task=task, verbose=False)

        response = {
            "text": result["text"].strip(),
            "language": result.get("language", language),
            "model": MODEL_NAME,
            "device": DEVICE,
        }

        if not without_timestamps and "segments" in result:
            response["segments"] = [
                {
                    "id": seg["id"],
                    "start": round(seg["start"], 2),
                    "end": round(seg["end"], 2),
                    "text": seg["text"].strip()
                }
                for seg in result["segments"]
            ]

        return JSONResponse(content=response)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na transcrição: {str(e)}")
    finally:
        os.unlink(tmp_path)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)
