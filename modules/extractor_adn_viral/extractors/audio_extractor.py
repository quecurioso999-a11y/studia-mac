#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extractor de Audio - Transcripción con Whisper y análisis con Librosa.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import warnings

warnings.filterwarnings("ignore")


class AudioExtractor:
    """Extrae y analiza audio: transcripción + análisis de energía."""

    def __init__(self, audio_path: str, whisper_model: str = "base"):
        """
        Args:
            audio_path: Ruta al archivo de audio
            whisper_model: Modelo de whisper (tiny, base, small, medium, large)
        """
        self.audio_path = Path(audio_path)
        if not self.audio_path.exists():
            raise FileNotFoundError(f"Audio no encontrado: {audio_path}")

        self.whisper_model_name = whisper_model
        self._whisper_model = None
        self._transcription: Optional[Dict] = None

    def _load_whisper(self):
        """Carga el modelo de Whisper (lazy loading)."""
        if self._whisper_model is not None:
            return

        # Intentar faster-whisper primero (más rápido)
        try:
            from faster_whisper import WhisperModel
            print(f"[AUDIO] Cargando faster-whisper modelo '{self.whisper_model_name}'...")
            self._whisper_model = WhisperModel(
                self.whisper_model_name,
                device="cpu",
                compute_type="int8"
            )
            self._whisper_type = "faster"
            print("[AUDIO] faster-whisper cargado")
            return
        except ImportError:
            pass

        # Fallback a openai-whisper
        try:
            import whisper
            print(f"[AUDIO] Cargando openai-whisper modelo '{self.whisper_model_name}'...")
            self._whisper_model = whisper.load_model(self.whisper_model_name)
            self._whisper_type = "openai"
            print("[AUDIO] openai-whisper cargado")
            return
        except ImportError:
            raise ImportError(
                "Whisper no instalado. Instala:\n"
                "  pip install faster-whisper  (recomendado, más rápido)\n"
                "  o: pip install openai-whisper"
            )

    def transcribe(self, language: str = "es") -> List[Dict]:
        """
        Transcribe el audio con timestamps.

        Args:
            language: Código de idioma (es, en, etc.)

        Returns:
            Lista de segmentos: [{start, end, text}, ...]
        """
        if self._transcription is not None:
            return self._transcription

        self._load_whisper()
        print(f"[AUDIO] Transcribiendo {self.audio_path.name}...")

        segments = []

        if self._whisper_type == "faster":
            # faster-whisper
            segs, info = self._whisper_model.transcribe(
                str(self.audio_path),
                language=language,
                beam_size=5,
                word_timestamps=True
            )

            for seg in segs:
                segment_data = {
                    "start": round(seg.start, 2),
                    "end": round(seg.end, 2),
                    "text": seg.text.strip()
                }

                # Añadir palabras si están disponibles
                if hasattr(seg, 'words') and seg.words:
                    segment_data["words"] = [
                        {
                            "start": round(w.start, 2),
                            "end": round(w.end, 2),
                            "word": w.word.strip()
                        }
                        for w in seg.words
                    ]

                segments.append(segment_data)

        else:
            # openai-whisper
            result = self._whisper_model.transcribe(
                str(self.audio_path),
                language=language,
                verbose=False
            )

            for seg in result.get("segments", []):
                segments.append({
                    "start": round(seg["start"], 2),
                    "end": round(seg["end"], 2),
                    "text": seg["text"].strip()
                })

        self._transcription = segments
        print(f"[AUDIO] Transcripción completada: {len(segments)} segmentos")
        return segments

    def analyze_energy(self) -> Dict:
        """
        Analiza la energía del audio para detectar BPM, peaks, etc.

        Returns:
            Dict con: bpm, energy_peaks, has_music, has_speech, loudness_db
        """
        try:
            import librosa
            import numpy as np
        except ImportError:
            print("[AUDIO] librosa no instalado, saltando análisis de energía")
            return {
                "bpm_estimated": None,
                "energy_peaks": [],
                "has_music": None,
                "loudness_db": None
            }

        print(f"[AUDIO] Analizando energía de {self.audio_path.name}...")

        # Cargar audio
        y, sr = librosa.load(str(self.audio_path), sr=22050, mono=True)
        duration = len(y) / sr

        result = {}

        # BPM estimado
        try:
            tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
            result["bpm_estimated"] = int(tempo) if tempo else None
            result["beat_times"] = librosa.frames_to_time(beat_frames, sr=sr).tolist()[:50]
        except Exception:
            result["bpm_estimated"] = None
            result["beat_times"] = []

        # Energía RMS
        try:
            rms = librosa.feature.rms(y=y)[0]
            times = librosa.frames_to_time(range(len(rms)), sr=sr)

            # Encontrar picos de energía (momentos de impacto)
            threshold = np.mean(rms) + 1.5 * np.std(rms)
            peak_indices = np.where(rms > threshold)[0]

            # Agrupar picos cercanos
            peaks = []
            last_peak = -1
            for idx in peak_indices:
                t = times[idx]
                if t - last_peak > 1.0:  # Mínimo 1 segundo entre picos
                    peaks.append(round(t, 2))
                    last_peak = t

            result["energy_peaks"] = peaks[:20]  # Máximo 20 picos
        except Exception:
            result["energy_peaks"] = []

        # Loudness aproximada
        try:
            result["loudness_db"] = round(20 * np.log10(np.mean(np.abs(y)) + 1e-10), 1)
        except Exception:
            result["loudness_db"] = None

        # Detectar si hay música vs solo voz
        try:
            # Usar spectral contrast para estimar música
            contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
            avg_contrast = np.mean(contrast)
            result["has_music"] = avg_contrast > 15  # Threshold empírico
        except Exception:
            result["has_music"] = None

        print(f"[AUDIO] Análisis completado: BPM={result.get('bpm_estimated')}, peaks={len(result.get('energy_peaks', []))}")
        return result

    def get_audio_stats(self) -> Dict:
        """Obtiene estadísticas básicas del audio transcrito."""
        transcription = self.transcribe()

        if not transcription:
            return {
                "word_count": 0,
                "words_per_minute": 0,
                "total_speech_time": 0
            }

        # Contar palabras
        all_text = " ".join(seg["text"] for seg in transcription)
        words = all_text.split()
        word_count = len(words)

        # Tiempo total de habla
        total_time = sum(seg["end"] - seg["start"] for seg in transcription)

        # Palabras por minuto
        wpm = (word_count / total_time * 60) if total_time > 0 else 0

        return {
            "word_count": word_count,
            "words_per_minute": round(wpm, 1),
            "total_speech_time": round(total_time, 2),
            "full_text": all_text
        }


# Funciones de conveniencia
def transcribe_audio(audio_path: str, language: str = "es") -> List[Dict]:
    """Transcribe audio con timestamps."""
    extractor = AudioExtractor(audio_path)
    return extractor.transcribe(language)


def analyze_audio_energy(audio_path: str) -> Dict:
    """Analiza energía del audio."""
    extractor = AudioExtractor(audio_path)
    return extractor.analyze_energy()
