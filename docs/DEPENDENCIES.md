# Dependencies

zASR-vosk-api separates the light control process from the worker environment. The control process uses only the Python standard library plus the vendored LingoFuse runtime; the worker uses `vosk` and audio decoding packages in its own virtual environment.

## Control process and tools

- Python 3.10 or newer (verified with Python 3.14.7 on Windows x64).
- Standard library modules only for `asr_lf_service.py`, `src/zasr/`, `serve_web_demo.py`, and `transcribe_files.py`.
- Vendored `vendor/lingofuse` Python binding (MIT) for LingoFuse IPC.
- Optional for the WebUI and batch demos: `requirements/service.txt` installs `flask>=3.0`, `requests>=2.31`, and `modelscope>=1.20.0`. Verified versions on the control Python were Flask 3.1.3, requests 2.34.2, and modelscope 1.40.3.
- Optional for demos on Windows: the four native DLLs in `deploy/` (`LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, `mimalloc-redirect.dll`). They are not committed to Git; run `scripts/fetch_runtime.ps1 -Source "<lingofuse>\Binary"`.

## Worker environment

Install `requirements/model.txt` into `<data-root>/envs/vosk` (Windows) or `<data-root>/envs/vosk` (Linux/macOS). This release verified:

- Python 3.12.10
- vosk 0.3.45
- NumPy 2.5.5
- SciPy 1.18.1
- python-soundfile 0.14.0 (with libsndfile loaded by the wheel)

`vosk` is the Python binding for `vosk-api` and its Kaldi shared libraries; the wheel is self-contained for CPU inference. No PyTorch, no CUDA toolkit, no ONNX Runtime, and no C++ compiler are required. The model files are downloaded separately by `scripts/download_models.py`.

### Windows installation

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python -m venv "$env:ASR_LAB_ROOT\envs\vosk"
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install -r requirements\model.txt
```

### Linux / macOS installation

```bash
export ASR_LAB_ROOT="<path-to-data-root>"
python3 -m venv "$ASR_LAB_ROOT/envs/vosk"
"$ASR_LAB_ROOT/envs/vosk/bin/python" -m pip install --upgrade pip
"$ASR_LAB_ROOT/envs/vosk/bin/python" -m pip install -r requirements/model.txt
```

The service reads the worker interpreter path from `config/service.json` as `${ASR_LAB_ROOT}/envs/vosk/Scripts/python.exe` and falls back to `${ASR_LAB_ROOT}/envs/vosk/bin/python` on Unix-like systems. The worker is started lazily on the first transcription request; allow up to 180 seconds for startup and 300 seconds for a call on slow machines (both values are in `config/service.json`).

## Audio decoding and resampling

- `soundfile` (libsndfile) decodes WAV, MP3, FLAC, OGG, and other formats supported by the installed libsndfile build.
- Multi-channel input is mixed down to mono by averaging channels.
- Any source sample rate is resampled to 16 kHz with `scipy.signal.resample_poly`; samples are quantized to signed 16-bit PCM.
- The service checks the file extension, existence, non-empty size, and the 256 MB limit before launching the worker. Allowed extensions are `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`; WAV, MP3, and FLAC are the safest tested inputs. M4A/AAC/WMA/WebM are extension-accepted but depend on the installed libsndfile decoder.

## Offline behavior

After the model directory and worker virtual environment are present, transcription uses no network. The downloader contacts ModelScope (or the HTTPS fallback) only when populating or checking missing model files. The WebUI proxy and HTTP Bridge bind to localhost by default; the WebUI server binds `0.0.0.0` for phone access on the same LAN.

## Troubleshooting

- **`MODEL_MISSING` or `MODEL_INCOMPLETE`:** run `download_models.py --check --hash --target <model-dir>` and download missing files. Confirm the folder is `<ASR_LAB_ROOT>/models/vosk-model-small-cn-0.22`.
- **Worker fails to start:** confirm `<ASR_LAB_ROOT>/envs/vosk/Scripts/python.exe` (Windows) or `bin/python` (Unix) exists and can `import vosk, numpy, scipy, soundfile`.
- **`AUDIO_UNSUPPORTED` / decode failure:** convert to 16 kHz mono WAV or MP3 and retry.
- **Model output has no punctuation or numbers normalized:** expected for Vosk; this backend returns lowercase Chinese tokens as plain text and does not implement ITN or punctuation restoration.
- **`confidence` is 0.0:** the clip produced no Vosk word entries; check audio length and whether speech is present.
- **Bridge connection errors in WebUI/batch:** start the bridge on `http://127.0.0.1:8082` and ensure the service and bridge run on the same machine, because `audio_path` is a local path.

## Python compile checks

All Python entry points, worker modules, and scripts compile with `python -m py_compile`. Shell helpers are checked with `bash -n`; Linux/macOS runtime execution was not validated in this release and is described in `PLATFORM_COMPATIBILITY.md`.