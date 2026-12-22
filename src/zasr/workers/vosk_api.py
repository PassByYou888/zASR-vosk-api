# -*- coding: utf-8 -*-
"""Vosk small Chinese adapter (vosk-api / Kaldi backend, offline local weights).

The worker owns one loaded ``vosk.Model`` built from the local
``vosk-model-small-cn-0.22`` directory and serves ``transcribe`` commands one at
a time.  Audio is decoded locally with ``soundfile`` and resampled to 16 kHz
mono PCM16, which is the only input format accepted by ``KaldiRecognizer``.

Upstream runtime: https://github.com/alphacep/vosk-api
Model family:      Vosk small Chinese model 0.22 (Mandarin, offline)
"""

from __future__ import annotations

import json
import math
import os
import re
import sys
import time
import wave

import numpy as np

_state = {}

DEFAULT_LANGS = ["auto", "zh"]
LANG_ALIASES = {
    "auto": "auto",
    "detect": "auto",
    "auto-detect": "auto",
    "zh": "zh",
    "cn": "zh",
    "chinese": "zh",
    "mandarin": "zh",
    "zh-cn": "zh",
    "zh_cn": "zh",
}

_CJK_SPACE_RE = re.compile(r"(?<=[\u3400-\u4DBF\u4E00-\u9FFF])\s+(?=[\u3400-\u4DBF\u4E00-\u9FFF])")


def _audio_meta(path: str):
    """Return (duration_s, sample_rate, channels) using local decoders."""
    try:
        import soundfile as sf  # noqa: WPS433

        info = sf.info(path)
        return float(info.duration), int(info.samplerate), int(info.channels or 1)
    except Exception:  # noqa: BLE001
        pass
    try:
        with wave.open(path, "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate() or 1
            return frames / float(rate), int(rate), int(wf.getnchannels())
    except Exception:  # noqa: BLE001
        pass
    return 0.0, 0, 0


def _decode_audio(path: str):
    """Decode audio to contiguous 16 kHz mono int16 PCM bytes."""
    import soundfile as sf  # noqa: WPS433

    data, sr = sf.read(path, dtype="float32", always_2d=False)
    data = np.asarray(data, dtype=np.float32)
    if data.ndim > 1:
        data = data.mean(axis=1)
    sr = int(sr or 0)
    if sr <= 0:
        raise RuntimeError("audio sample rate is unknown: %s" % path)
    target_sr = 16000
    if sr != target_sr:
        from scipy.signal import resample_poly  # noqa: WPS433

        g = math.gcd(target_sr, sr)
        data = resample_poly(data, target_sr // g, sr // g).astype(np.float32)
    pcm = np.clip(np.round(data.astype(np.float64) * 32767.0), -32768, 32767).astype(np.int16)
    return np.ascontiguousarray(pcm).tobytes(), sr


def _normalise_lang(value: str) -> str:
    raw = str(value or "").strip().lower().strip("<>|")
    raw = raw.replace("zh-cn", "zh").replace("zh_cn", "zh")
    return raw or "auto"


def _normalise_text(value: str) -> str:
    """Collapse whitespace and join spaces between adjacent CJK characters.

    Vosk's Chinese model emits word-level spaces between Chinese tokens, for
    example ``开放 时间 早上 九点``.  The acoustic tokens are unchanged; only
    whitespace between Chinese characters is removed for readable output.
    Spaces next to Latin words or digits are preserved.
    """
    text = re.sub(r"\s+", " ", str(value or "").strip())
    return _CJK_SPACE_RE.sub("", text)


def init(spec, cfg):
    import vosk  # noqa: WPS433

    model_dir = spec.get("model_dir") or ""
    if not model_dir or not os.path.isdir(model_dir):
        raise FileNotFoundError("Vosk model directory not found: %s" % model_dir)

    vosk.SetLogLevel(-1)
    t0 = time.time()
    model = vosk.Model(model_dir)
    load_s = round(time.time() - t0, 3)

    try:
        from importlib.metadata import version as _pkg_version

        runtime_version = _pkg_version("vosk")
    except Exception:  # noqa: BLE001
        runtime_version = getattr(vosk, "__version__", "unknown")

    languages = spec.get("languages") or list(DEFAULT_LANGS)
    if not isinstance(languages, list) or not languages:
        languages = list(DEFAULT_LANGS)
    _state.update(
        {
            "model": model,
            "model_dir": os.path.abspath(model_dir),
            "device": "cpu",
            "compute_type": "int16",
            "model_id": "vosk-model-small-cn-0.22",
            "languages": list(languages),
            "runtime_version": str(runtime_version),
        }
    )
    return {
        "model_id": "vosk-model-small-cn-0.22",
        "backend": "vosk-api KaldiRecognizer (Kaldi / Vosk small CN)",
        "upstream_model": "vosk-model-small-cn-0.22",
        "runtime": "vosk %s" % runtime_version,
        "runtime_python": sys.version.split()[0],
        "device": "cpu",
        "compute_type": "int16",
        "languages": list(languages),
        "features": ["mandarin", "chinese", "offline", "streaming-capable"],
        "load_s": load_s,
        "notes": (
            "Offline Vosk small Chinese model. Output is Mandarin text without punctuation; "
            "confidence is the mean word confidence from Vosk when available. "
            "use_itn is accepted for API compatibility but no inverse text normalization is applied."
        ),
    }


def info():
    return {
        "model_id": _state.get("model_id", "vosk-model-small-cn-0.22"),
        "device": _state.get("device", "cpu"),
        "compute_type": _state.get("compute_type", "int16"),
        "languages": list(_state.get("languages") or []),
    }


def _append_segment(segments, text, words, fallback_start, fallback_end):
    cleaned_raw = str(text or "").strip()
    if not cleaned_raw:
        return
    start = float(words[0].get("start", fallback_start)) if words else fallback_start
    end = float(words[-1].get("end", fallback_end)) if words else fallback_end
    segments.append(
        {
            "start": round(start, 3),
            "end": round(end, 3),
            "text": _normalise_text(cleaned_raw),
            "raw_text": cleaned_raw,
            "words": words,
        }
    )


def transcribe(q):
    import vosk  # noqa: WPS433

    model = _state.get("model")
    if model is None:
        raise RuntimeError("Vosk model is not initialised")
    audio_path = os.path.abspath(str(q.get("audio_path") or ""))
    if not os.path.isfile(audio_path):
        raise FileNotFoundError("audio file not found: %s" % audio_path)

    language = str(q.get("language") or "auto").strip().lower()
    language = LANG_ALIASES.get(language, language)
    allowed = _state.get("languages") or list(DEFAULT_LANGS)
    if allowed and language not in allowed:
        raise ValueError(
            "language %r is not supported (choose from: %s)" % (language, ", ".join(allowed))
        )
    # Vosk small Chinese has no ITN stage; the flag is accepted for API parity.
    use_itn = bool(q.get("use_itn", True))
    duration_s, src_sr, channels = _audio_meta(audio_path)
    t0 = time.perf_counter()
    pcm, decoded_sr = _decode_audio(audio_path)
    if duration_s <= 0.0:
        duration_s = len(pcm) / 2.0 / 16000.0

    recognizer = vosk.KaldiRecognizer(model, 16000)
    recognizer.SetWords(True)
    segments = []
    raw_parts = []
    confs = []
    chunk_bytes = 8000  # 4000 samples at 16 kHz
    result_count = 0
    for offset in range(0, len(pcm), chunk_bytes):
        chunk = pcm[offset : offset + chunk_bytes]
        if recognizer.AcceptWaveform(chunk):
            part = json.loads(recognizer.Result() or "{}")
            text = str(part.get("text") or "").strip()
            if text:
                result_count += 1
                words = part.get("result") or []
                confs.extend(float(w.get("conf", 0.0)) for w in words if w.get("conf") is not None)
                _append_segment(
                    segments,
                    text,
                    words,
                    (result_count - 1) * 4000 / 16000.0,
                    result_count * 4000 / 16000.0,
                )
                raw_parts.append(text)
    final_part = json.loads(recognizer.FinalResult() or "{}")
    final_text = str(final_part.get("text") or "").strip()
    if final_text:
        words = final_part.get("result") or []
        confs.extend(float(w.get("conf", 0.0)) for w in words if w.get("conf") is not None)
        _append_segment(segments, final_text, words, 0.0, duration_s)
        raw_parts.append(final_text)
    elapsed_s = time.perf_counter() - t0

    raw = " ".join(x for x in raw_parts if x).strip()
    text = _normalise_text(raw)
    confidence = round(float(sum(confs) / len(confs)), 4) if confs else 0.0
    rtf = elapsed_s / duration_s if duration_s > 0 else 0.0
    if not segments and text:
        segments = [{"start": 0.0, "end": round(duration_s, 3), "text": text, "raw_text": raw}]
    return {
        "text": text,
        "raw_text": raw,
        "language": "zh",
        "requested_language": language,
        "language_probability": 0.0,
        "confidence": confidence,
        "emotion": "",
        "event": "",
        "itn": False,
        "requested_itn": use_itn,
        "tags": [],
        "segments": segments,
        "duration_s": round(duration_s, 3),
        "sample_rate": int(src_sr or decoded_sr or 16000),
        "channels": int(channels or 1),
        "elapsed_s": round(elapsed_s, 3),
        "rtf": round(rtf, 4),
        "device": _state.get("device", "cpu"),
        "compute_type": _state.get("compute_type", "int16"),
        "audio_path": audio_path,
        "audio_bytes": os.path.getsize(audio_path),
    }