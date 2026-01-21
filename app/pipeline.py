from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from faster_whisper import WhisperModel
from transformers import pipeline

from app.schemas import AudioAnalysisResult, InsightResult, SummaryResult, TranscriptionResult


@dataclass
class PipelineConfig:
    whisper_model: str = os.getenv("WHISPER_MODEL", "medium")
    summary_model: str = os.getenv("SUMMARY_MODEL", "IlyaGusev/mbart_ru_sum_gazeta")
    insights_model: str = os.getenv("INSIGHTS_MODEL", "ai-forever/ruT5-base")
    device: str = os.getenv("MODEL_DEVICE", "cpu")
    compute_type: str = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    max_summary_tokens: int = int(os.getenv("MAX_SUMMARY_TOKENS", "220"))
    max_insight_tokens: int = int(os.getenv("MAX_INSIGHT_TOKENS", "180"))


class AudioAnalysisPipeline:
    def __init__(self, config: PipelineConfig | None = None) -> None:
        self.config = config or PipelineConfig()
        self._whisper_model = WhisperModel(
            self.config.whisper_model,
            device=self.config.device,
            compute_type=self.config.compute_type,
        )
        self._summary_pipeline = pipeline(
            "summarization",
            model=self.config.summary_model,
            tokenizer=self.config.summary_model,
            device=0 if self.config.device == "cuda" else -1,
        )
        self._insights_pipeline = pipeline(
            "text2text-generation",
            model=self.config.insights_model,
            tokenizer=self.config.insights_model,
            device=0 if self.config.device == "cuda" else -1,
        )

    def analyze(self, audio_path: Path) -> AudioAnalysisResult:
        transcription, language, duration = self._transcribe(audio_path)
        summary = self._summarize(transcription)
        insights = self._insights(transcription, summary)
        return AudioAnalysisResult(
            transcription=TranscriptionResult(text=transcription, language=language),
            summary=SummaryResult(text=summary),
            insights=InsightResult(points=insights),
            duration_seconds=duration,
        )

    def _transcribe(self, audio_path: Path) -> tuple[str, str, float]:
        segments, info = self._whisper_model.transcribe(
            str(audio_path),
            vad_filter=True,
        )
        transcription = " ".join(segment.text.strip() for segment in segments)
        return transcription.strip(), info.language, info.duration

    def _summarize(self, text: str) -> str:
        if not text:
            return ""
        summary = self._summary_pipeline(
            text,
            max_length=self.config.max_summary_tokens,
            min_length=40,
            do_sample=False,
        )[0]["summary_text"]
        return summary.strip()

    def _insights(self, text: str, summary: str) -> list[str]:
        if not text:
            return []
        prompt = (
            "Сформулируй 3-5 ключевых инсайтов и выводов на русском языке. "
            "Используй короткие пункты.\n\n"
            f"Транскрибация: {text}\n\n"
            f"Краткая выжимка: {summary}"
        )
        result = self._insights_pipeline(
            prompt,
            max_new_tokens=self.config.max_insight_tokens,
            do_sample=False,
        )[0]["generated_text"]
        return self._split_points(result)

    @staticmethod
    def _split_points(text: str) -> list[str]:
        points: list[str] = []
        for line in text.splitlines():
            cleaned = line.strip("-• \t")
            if cleaned:
                points.append(cleaned)
        if not points:
            points = [sentence.strip() for sentence in text.split(".") if sentence.strip()]
        return points


def analyze_audio_bytes(
    audio_bytes: bytes,
    suffix: str,
    pipeline_instance: AudioAnalysisPipeline | None = None,
) -> AudioAnalysisResult:
    pipeline_instance = pipeline_instance or AudioAnalysisPipeline()
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir) / f"upload{suffix}"
        temp_path.write_bytes(audio_bytes)
        return pipeline_instance.analyze(temp_path)
