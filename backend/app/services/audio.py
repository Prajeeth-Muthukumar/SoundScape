from pathlib import Path

import librosa
import numpy as np
import soundfile as sf


SAMPLE_RATE = 22050
ANALYSIS_DURATION = 30
MAX_DURATION = 600


def load_audio(file_path: Path):
    y, sr = librosa.load(
        file_path,
        sr=SAMPLE_RATE,
        mono=True,
        duration=ANALYSIS_DURATION
    )

    return y, sr


def get_audio_info(file_path: Path):
    info = sf.info(file_path)

    if info.duration <= 0:
        raise ValueError("Audio is empty")

    if info.duration > MAX_DURATION:
        raise ValueError("Audio duration exceeds 10 minutes")

    y, sr = load_audio(file_path)

    if len(y) == 0 or not np.isfinite(y).all():
        raise ValueError("Invalid audio samples")

    return {
        "duration": round(float(info.duration), 2),
        "original_sample_rate": int(info.samplerate),
        "channels": int(info.channels),
        "analysis_sample_rate": int(sr),
        "analysis_duration": round(len(y) / sr, 2),
        "sample_count": int(len(y))
    }