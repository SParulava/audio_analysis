from pydantic import BaseModel, Field


class TranscriptionResult(BaseModel):
    text: str = Field(..., description="Полная транскрибация")
    language: str = Field(..., description="Язык аудио")


class SummaryResult(BaseModel):
    text: str = Field(..., description="Краткая выжимка")


class InsightResult(BaseModel):
    points: list[str] = Field(default_factory=list, description="Инсайды и выводы")


class AudioAnalysisResult(BaseModel):
    transcription: TranscriptionResult
    summary: SummaryResult
    insights: InsightResult
    duration_seconds: float = Field(..., description="Длительность аудио в секундах")
