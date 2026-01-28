#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extractor de Video - Usa ffmpeg para extraer frames, audio y metadata.
"""

import subprocess
import json
import os
import shutil
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from datetime import datetime


class VideoExtractor:
    """Extrae frames, audio y metadata de videos usando ffmpeg."""

    def __init__(self, video_path: str, temp_dir: Optional[str] = None):
        self.video_path = Path(video_path)
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video no encontrado: {video_path}")

        self.temp_dir = Path(temp_dir) if temp_dir else self.video_path.parent / "temp_extraction"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

        self._metadata: Optional[Dict] = None
        self._check_ffmpeg()

    def _check_ffmpeg(self):
        """Verifica que ffmpeg esté disponible."""
        try:
            subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise RuntimeError(
                "ffmpeg no encontrado. Instálalo:\n"
                "- Windows: winget install ffmpeg\n"
                "- macOS: brew install ffmpeg\n"
                "- Linux: sudo apt install ffmpeg"
            )

    def get_metadata(self) -> Dict:
        """Extrae metadata del video usando ffprobe."""
        if self._metadata:
            return self._metadata

        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            str(self.video_path)
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Error extrayendo metadata: {e.stderr}")
        except json.JSONDecodeError:
            raise RuntimeError("Error parseando metadata del video")

        # Extraer información relevante
        format_info = data.get("format", {})
        video_stream = None
        audio_stream = None

        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video" and not video_stream:
                video_stream = stream
            elif stream.get("codec_type") == "audio" and not audio_stream:
                audio_stream = stream

        duration = float(format_info.get("duration", 0))
        width = int(video_stream.get("width", 0)) if video_stream else 0
        height = int(video_stream.get("height", 0)) if video_stream else 0

        # Calcular FPS
        fps = 30.0
        if video_stream:
            fps_str = video_stream.get("r_frame_rate", "30/1")
            if "/" in fps_str:
                num, den = fps_str.split("/")
                fps = float(num) / float(den) if float(den) != 0 else 30.0

        # Calcular aspect ratio
        if width and height:
            from math import gcd
            g = gcd(width, height)
            aspect_ratio = f"{width // g}:{height // g}"
        else:
            aspect_ratio = "unknown"

        self._metadata = {
            "source_file": self.video_path.name,
            "full_path": str(self.video_path),
            "duration_seconds": round(duration, 2),
            "resolution": f"{width}x{height}",
            "width": width,
            "height": height,
            "fps": round(fps, 2),
            "aspect_ratio": aspect_ratio,
            "format": format_info.get("format_name", "unknown"),
            "bitrate": int(format_info.get("bit_rate", 0)),
            "has_audio": audio_stream is not None,
            "analyzed_at": datetime.now().isoformat()
        }

        return self._metadata

    def extract_frames(self, fps: float = 2.0, max_frames: int = 500) -> List[str]:
        """
        Extrae frames del video a X fps.

        Args:
            fps: Frames por segundo a extraer (default 2 = 1 frame cada 0.5s)
            max_frames: Máximo de frames a extraer

        Returns:
            Lista de paths a los frames extraídos
        """
        frames_dir = self.temp_dir / "frames"
        frames_dir.mkdir(parents=True, exist_ok=True)

        output_pattern = str(frames_dir / "frame_%05d.jpg")

        cmd = [
            "ffmpeg",
            "-i", str(self.video_path),
            "-vf", f"fps={fps}",
            "-q:v", "2",  # Alta calidad JPEG
            "-frames:v", str(max_frames),
            "-y",  # Sobrescribir
            output_pattern
        ]

        try:
            subprocess.run(
                cmd,
                capture_output=True,
                check=True,
                timeout=300  # 5 min timeout
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError("Timeout extrayendo frames (video muy largo)")
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Error extrayendo frames: {e.stderr.decode()}")

        # Obtener lista de frames ordenados
        frames = sorted(frames_dir.glob("frame_*.jpg"))
        return [str(f) for f in frames]

    def extract_audio(self, output_format: str = "wav") -> str:
        """
        Extrae el audio del video.

        Args:
            output_format: Formato de salida (wav, mp3)

        Returns:
            Path al archivo de audio extraído
        """
        metadata = self.get_metadata()
        if not metadata.get("has_audio"):
            raise RuntimeError("El video no tiene pista de audio")

        audio_path = self.temp_dir / f"audio.{output_format}"

        cmd = [
            "ffmpeg",
            "-i", str(self.video_path),
            "-vn",  # Sin video
            "-acodec", "pcm_s16le" if output_format == "wav" else "libmp3lame",
            "-ar", "16000",  # 16kHz para whisper
            "-ac", "1",  # Mono
            "-y",
            str(audio_path)
        ]

        try:
            subprocess.run(
                cmd,
                capture_output=True,
                check=True,
                timeout=120
            )
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Error extrayendo audio: {e.stderr.decode()}")

        return str(audio_path)

    def extract_thumbnail(self, time_seconds: float = 0) -> str:
        """Extrae un frame específico como thumbnail."""
        thumb_path = self.temp_dir / "thumbnail.jpg"

        cmd = [
            "ffmpeg",
            "-ss", str(time_seconds),
            "-i", str(self.video_path),
            "-frames:v", "1",
            "-q:v", "2",
            "-y",
            str(thumb_path)
        ]

        try:
            subprocess.run(cmd, capture_output=True, check=True)
        except subprocess.CalledProcessError:
            raise RuntimeError("Error extrayendo thumbnail")

        return str(thumb_path)

    def get_frame_timestamps(self, frame_paths: List[str], fps: float = 2.0) -> List[float]:
        """Calcula los timestamps de cada frame extraído."""
        return [i / fps for i in range(len(frame_paths))]

    def cleanup(self):
        """Limpia archivos temporales."""
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir, ignore_errors=True)


# Función de conveniencia
def extract_frames(video_path: str, output_dir: str, fps: float = 2) -> List[str]:
    """
    Extrae frames del video a X fps.

    Args:
        video_path: Ruta al video
        output_dir: Directorio de salida
        fps: Frames por segundo

    Returns:
        Lista de paths a los frames
    """
    extractor = VideoExtractor(video_path, output_dir)
    return extractor.extract_frames(fps)
