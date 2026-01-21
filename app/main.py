from pathlib import Path

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse

from app.pipeline import AudioAnalysisPipeline, PipelineConfig, analyze_audio_bytes
from app.schemas import AudioAnalysisResult

app = FastAPI(title="Audio Analysis API")

pipeline_config = PipelineConfig()
pipeline_instance = AudioAnalysisPipeline(pipeline_config)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze", response_model=AudioAnalysisResult)
async def analyze(file: UploadFile = File(...)) -> AudioAnalysisResult:
    audio_bytes = await file.read()
    suffix = Path(file.filename or "upload.wav").suffix or ".wav"
    return analyze_audio_bytes(audio_bytes, suffix, pipeline_instance)


@app.exception_handler(Exception)
async def handle_exception(_, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": "Ошибка обработки аудио", "error": str(exc)},
    )
