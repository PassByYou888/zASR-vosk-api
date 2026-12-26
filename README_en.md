# zASR-vosk-api

> **Z-series open-source navigation**: this project is part of the Z-series open-source ecosystem. Project entry [zpascal.net/capabilities.html?cat=voice](https://zpascal.net/capabilities.html?cat=voice) · Capability and download overview [zpascal.net](https://zpascal.net/) · Desktop workbench [Z-Studio](https://zpascal.net/zstudio.html) · GitHub [@PassByYou888](https://github.com/PassByYou888) · Feedback [Issues](https://github.com/PassByYou888/zASR-vosk-api/issues)

> Chinese version: [README.md](README.md) | English version: [README_en.md](README_en.md)

**Standalone single-backend speech-to-text (ASR) project: the Vosk small Chinese 0.22 model through `vosk-api` / Kaldi, wrapped as a LingoFuse service with a Pascal client and CLI demo, a responsive WebUI and mobile web demo, and an audio-file batch transcription demo.**

zASR-vosk-api is the `vosk-api` entry in the zASR series. Each ASR backend is published as its own independent repository, and each repository loads one model backend offline from local weights. The naming rule is strict: `zTTS-<backend>` is used only for text-to-speech and `zASR-<backend>` is used only for speech-to-text.

This repository contains one backend, `vosk-model-small-cn-0.22`: a compact offline Mandarin Chinese model for Kaldi through the Vosk Python runtime. Weights are not committed to Git. They are downloaded separately from the ModelScope mirror `PassByYou888/vosk-model-small-cn-0.22`. The model is a Mandarin-only backend: the accepted language labels are `auto` and `zh`, and every transcript reports `language: zh`.

## Highlights

- **Single-model Python service:** `asr_lf_service.py` exposes LingoFuse App `ASR` on endpoint `ipc:asr` and registers one model, `vosk-model-small-cn-0.22`. The adapter lives in `src/zasr/workers/vosk_api.py`.
- **Mandarin Chinese offline recognition:** `vosk.KaldiRecognizer` decodes 16 kHz mono PCM16 audio produced locally by `soundfile` plus `scipy.signal.resample_poly`. No network is used during transcription.
- **Small CPU model:** the 13 runtime files total 68,292,189 bytes (about 65 MB). The model runs on CPU only with `device=cpu` and `compute_type=int16`; no PyTorch or CUDA installation is required.
- **Word timing and mean word confidence:** `SetWords(True)` returns word-level `start`, `end`, `conf`, and `word` entries inside each segment. The response `confidence` is the mean Vosk word confidence (for the bundled Chinese clip it is 0.9156, shown as 92.2% in the desktop WebUI run). `language_probability` remains 0.0 because the model is Mandarin-only.
- **Plain text without punctuation or ITN:** the model emits Chinese words separated by spaces; the service keeps `raw_text` unchanged and builds `text` by removing whitespace between adjacent Chinese characters while preserving spaces next to Latin words or digits. `use_itn` is accepted for API compatibility but no inverse text normalization is applied; the response reports `itn: false` and echoes `requested_itn`.
- **No emotion or event tags:** `emotion` and `event` are empty strings and `tags` is an empty list, keeping the same response schema as the other zASR backends.
- **Standalone model downloader:** `scripts/download_models.py` downloads the 13 files from ModelScope (`PassByYou888/vosk-model-small-cn-0.22`) with an HTTPS fallback, and verifies exact sizes plus SHA-256 checksums with `--check --hash`.
- **Pascal client and CLI demo (1700):** `clients/pascal/` contains the shared ASR client units; `demos/pascal/_1700_ZASR_vosk_api_CLI/zasr_demo_cli.lpr` is a one-backend 10-check self-test that builds with FPC 3.2.2 and is written to stay Delphi-compatible.
- **Responsive WebUI and mobile web demo (1701):** upload an audio clip or use the built-in Chinese sample from a desktop or mobile browser. Requests go through the LingoFuse HTTP Bridge (`POST /ASR/asr.transcribe`), then to the resident `ipc:asr` service.
- **Audio-file batch demo (1702):** transcribe one file or a folder of audio files and write `batch_report.json` and `batch_report.md`.
- **Beginner-friendly defaults:** the service starts a control Python from `ASR_SERVICE_PYTHON` when provided, checks every required model file before reporting ready, and exposes clear error codes for unsupported languages, missing audio, and unknown models.

## Verified results in this release

- **Model verification:** `scripts/download_models.py --check --hash` reports `ok: true`, `hash_checked: true`, 13 of 13 files present, total 68,292,189 bytes, `missing: []`, and `bad: []`. Evidence: `source-data/demo/model_check_20261223.json`.
- **One-shot service self-test on CPU with the Chinese sample:** `ok: true`; the 5.622-second clip produced `开放时间早上九点至下午五点` in 4.866 seconds (RTF 0.8656, device `cpu`, compute type `int16`, mean word confidence 0.9156) on the first call in a fresh process. Evidence: `source-data/demo/selftest_cpu_zh_20261223.json`.
- **Pascal CLI on Windows x64 CPU:** `RESULT: 10/10 PASS`, exit code 0. The Chinese sample was transcribed in 4.963 seconds (RTF 0.883, device `cpu`, `lang=zh`, `compute_type=int16`). Evidence: `source-data/demo/_1700_ZASR_vosk_api_CLI_result_cpu.json` and `_1700_ZASR_vosk_api_CLI_run_cpu.log`.
- **WebUI through the HTTP Bridge on CPU:** the built-in Chinese sample transcribed through the desktop WebUI in 3.12 seconds (RTF 0.556, mean word confidence 92.2%); the mobile layout run transcribed it in 3.05 seconds (RTF 0.542, mean word confidence 92.0%). Both returned `开放时间早上九点至下午五点`. Screenshots are at the end of this README.
- **File-batch demo on CPU:** 1 of 1 files succeeded (`zh.mp3`); 5.62 seconds of audio took 3.22 seconds of inference (RTF 0.573, wall 3.56 seconds). Evidence: `source-data/demo/batch_cpu_20261223.json`, `.md`, and `.log`.

## CPU and GPU

- **CPU:** works with the packages in `requirements/model.txt` and no PyTorch installation. The validated path uses Python 3.12.10, vosk 0.3.45, NumPy 2.5.5, SciPy 1.18.1, and python-soundfile 0.14.0, with `device=cpu` and `compute_type=int16`. Warm WebUI and batch calls reached RTF 0.54 to 0.57 on the validation machine; the first call in a fresh process pays model load time of a few seconds.
- **GPU:** not supported by this release. The Vosk Python wheel and the small Chinese model run on CPU; `ASR_PROVIDER` and config `provider` do not add a CUDA path.
- **Output traits:** Vosk returns lowercase word tokens separated by spaces and does not add punctuation or inverse text normalization. The service preserves `raw_text` and removes spaces only between adjacent CJK characters for `text`. Word timestamps and per-word confidence are available in `segments[].words`.

## Python dependencies

The project separates the light control process from the worker environment. The control process and the worker use different Python installations by design.

1. **Control service and tools:** `asr_lf_service.py` and `src/zasr/` use only the Python standard library plus the vendored `vendor/lingofuse` Python binding. Python 3.10 or newer is recommended; this release used Python 3.14.7 for the control process. The WebUI proxy and the file-batch client also use only the standard library.
2. **Worker environment:** `src/zasr/workers/vosk_api.py` runs in a separate virtual environment at `<data-root>/envs/vosk`. Install `requirements/model.txt`: `vosk`, `numpy`, `scipy`, and `soundfile`. This release used Python 3.12.10, vosk 0.3.45, numpy 2.5.5, scipy 1.18.1, and soundfile 0.14.0. No PyTorch, CUDA toolkit, or C++ compiler is needed.
3. **HTTP Bridge and optional downloader helpers:** `vendor/lingofuse/bridge.py` needs Flask. Install `requirements/service.txt` into the control Python when you want the WebUI or batch demo: it contains `flask>=3.0`, `requests>=2.31`, and `modelscope>=1.20.0`. `requests` and `modelscope` are optional for the downloader because it can fall back to standard-library HTTPS.

### Install the worker on Windows

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python -m venv "$env:ASR_LAB_ROOT\envs\vosk"
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install -r requirements\model.txt
```

### Install the worker on Linux or macOS

```bash
export ASR_LAB_ROOT="<path-to-data-root>"
python3 -m venv "$ASR_LAB_ROOT/envs/vosk"
"$ASR_LAB_ROOT/envs/vosk/bin/python" -m pip install --upgrade pip
"$ASR_LAB_ROOT/envs/vosk/bin/python" -m pip install -r requirements/model.txt
```

The service resolves the worker interpreter from `config/service.json` (`${ASR_LAB_ROOT}/envs/vosk/Scripts/python.exe`) and falls back to the Linux path `${ASR_LAB_ROOT}/envs/vosk/bin/python` when the Windows path does not exist. Full dependency notes and troubleshooting are in `docs/DEPENDENCIES.md`.

## Model download and verification

- **Default ModelScope repository:** https://www.modelscope.cn/models/PassByYou888/vosk-model-small-cn-0.22
- **Upstream runtime project:** `vosk-api` by Alpha Cephei, https://github.com/alphacep/vosk-api (Apache-2.0).
- **Model catalogue:** https://alphacephei.com/vosk/models (the Vosk small Chinese 0.22 model card lists Apache-2.0; the catalogue reports CER 23.54% on speechio_02 and 38.29% on speechio_06, so this compact model is intended for lightweight offline use rather than high-accuracy dictation).
- **Required runtime files:** 13 Kaldi/Vosk files under `am/`, `conf/`, `graph/`, and `ivector/`. Total required size: 68,292,189 bytes. The zero-byte `ivector/online_cmvn.conf` is part of the downloader manifest and checksum check; the service readiness check lists the 12 non-empty files in `config/service.json`.
- **Optional files in the model repository:** `README.md` and `LICENSE`. They are not needed to run inference.
- **Download location:** `<data-root>/models/vosk-model-small-cn-0.22/`. Weights are never committed to Git.

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py                  # ModelScope first, HTTPS fallback
python scripts\download_models.py --check --hash   # verify local files and SHA-256 only
python scripts\download_models.py --target "<model-dir>" --check --hash
```

Expected verification output: `ok: true`, `hash_checked: true`, all 13 runtime files marked `ok: true`, `total_bytes` equal to 68292189, empty `missing` and `bad` lists. The downloader skips complete files, resumes through a `.part` file, and verifies exact size and SHA-256 for every manifest entry. See `docs/MODELS.md`.

## Quick start (Windows x64)

### 1. Prepare the data root and model

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
python scripts\download_models.py --check --hash
```

If the check fails, run `python scripts\download_models.py` without `--check`. The data root holds three subfolders: `envs\vosk` (worker interpreter), `models\vosk-model-small-cn-0.22` (weights), and `out` (service scratch output).

### 2. Install the worker and bridge dependencies

```powershell
python -m venv "$env:ASR_LAB_ROOT\envs\vosk"
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install -r requirements\model.txt
python -m pip install -r requirements\service.txt
```

### 3. Run the one-shot self-test

```powershell
python -X utf8 asr_lf_service.py --selftest --audio samples\zh.mp3 --language zh
```

Or use the helper:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_selftest.ps1 -LabRoot $env:ASR_LAB_ROOT -Audio samples\zh.mp3 -Language zh
```

A successful run prints JSON with `"ok": true` and the transcript `开放时间早上九点至下午五点`. The first call loads the model, so allow up to 300 seconds on slow machines.

### 4. Start the resident service

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

If the LingoFuse native DLLs are not in `deploy\`, run `scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"` first. Native DLLs and executables are not stored in Git.

### 5. Build and run the Pascal CLI demo

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<path-to-Z.Core.pas-folder>" `
  -LingoFusePascalDir "<path-to-lingofuse-import-folder>"
.\demos\pascal\Binary\_1700_ZASR_vosk_api_CLI.exe --auto
```

The build copies the four LingoFuse runtime DLLs from `deploy\` beside the executable. `--auto` starts the service, runs ten checks, and stops the service. Add `--keep-service` to leave a resident service running. Use `--transcribe --audio=<path> --language=<code>` for a single custom transcription. Run `--help` or see `docs/DEMOS.md` for all options.

### 6. Run the WebUI and mobile web demo

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1
# local: http://127.0.0.1:8092/     phone on the same LAN: http://<host-ip>:8092/
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 -Stop
```

The script starts three components: `asr_lf_service.py` on `ipc:asr`, the LingoFuse HTTP Bridge on `127.0.0.1:8082`, and the WebUI proxy on port 8092. Opening `/?demo=zh` selects and runs the built-in Chinese sample automatically. The WebUI has one built-in sample because this repository ships one Mandarin model.

### 7. Run the audio-file batch demo

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_vosk_api_FileReader\transcribe_files.py --input samples --out-dir out_batch --language auto
```

The batch demo needs the HTTP Bridge at `127.0.0.1:8082` (started by the WebUI script) or a custom `--bridge` URL. It accepts one audio file or a folder and writes a JSON report and a Markdown report.

## Quick start (Linux / macOS)

The Python service, worker, downloader, WebUI proxy, and batch client are portable. Shell helpers are included:

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# Create the worker environment at $ASR_LAB_ROOT/envs/vosk first.
# Copy liblingofuse.so and its dependent libraries into deploy/ first.
bash scripts/run_selftest.sh --audio samples/zh.mp3 --language auto
bash scripts/start_service.sh
bash demos/web/_1701_ZASR_vosk_api_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_vosk_api_WebUI/start_web_demo.sh --stop
```

Linux and macOS runtime behavior was not verified in this release. See `PLATFORM_COMPATIBILITY.md` for the exact tested scope.

## Architecture

```mermaid
flowchart LR
  P["Pascal CLI 1700"] -->|"LingoFuse ipc:asr (App ASR)"| S["asr_lf_service.py (Python control process)"]
  W["WebUI 1701 (desktop / mobile browser)"] --> H["serve_web_demo.py :8092"]
  F["File Batch 1702 (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> C["worker vosk_api.py (envs/vosk + vosk-api KaldiRecognizer, CPU int16)"]
  C --> D["models/vosk-model-small-cn-0.22 (13 Kaldi files, 68 MB)"]
  C --> O["UTF-8 JSON transcript, zh language, word timings/confidence, segments, RTF"]
```

## Repository layout

- `asr_lf_service.py`: service entry point (`--info`, `--models`, `--selftest --audio`, resident service).
- `src/zasr/`: service config, protocol, worker manager, LingoFuse transport, and the single worker `workers/vosk_api.py`.
- `config/service.json`: service config for `vosk-model-small-cn-0.22`; `device` is `cpu`, the language list is `["auto", "zh"]`, and the notes describe the Mandarin-only behavior.
- `scripts/download_models.py`: model downloader and checksum verifier.
- `requirements/model.txt`: worker dependencies. `requirements/service.txt`: HTTP Bridge and optional downloader helpers.
- `vendor/lingofuse/`: vendored LingoFuse Python binding and HTTP Bridge (MIT).
- `clients/pascal/`: Pascal client units (`ASR.Types.pas`, `ASR.Json.pas`, `ASR.Protocol.pas`, `ASR.Client.pas`, `ASR.Service.Manager.pas`, `ASR.ShellRunner.pas`, plus LingoFuse bindings). `ASR.ShellRunner.pas` is a local FPC-compatible copy of the LingoFuse shell runner with a UTF-8 to UTF-16 command-line fix.
- `demos/pascal/_1700_ZASR_vosk_api_CLI/`: Pascal CLI demo source; build output goes to `demos/pascal/Binary/` and is ignored by Git.
- `demos/web/_1701_ZASR_vosk_api_WebUI/`: responsive WebUI and mobile web demo (`index.html`, `serve_web_demo.py`, Windows and Unix launch scripts).
- `demos/file_batch/_1702_ZASR_vosk_api_FileReader/`: audio-file batch transcription demo (`transcribe_files.py`).
- `demos/screenshots/`: real-run JPG screenshots embedded at the end of this README.
- `samples/`: built-in Chinese audio sample (`zh.mp3`).
- `source-data/demo/`: sanitized real-run evidence for CPU checks, batch reports, and model verification.
- `scripts/`: model download, runtime fetch, service start, self-test, Pascal build, and Unix shell helpers.
- `docs/`: dependency, model, demo, build/run, and API documentation.
- `LICENSES/`, `THIRD_PARTY_NOTICES.md`, `LICENSE`: licenses and third-party notices.

## Service behavior and limits

- **LingoFuse API:** `asr.info`, `asr.health`, `asr.list_models`, `asr.list_languages`, `asr.transcribe`, `asr.ping`, `asr.bye`, and `asr.shutdown`. Full request and response fields are in `docs/API.md`.
- **Accepted audio:** WAV, MP3, FLAC, OGG, and other formats supported by `libsndfile` are decoded locally by `soundfile`; `scipy.signal.resample_poly` resamples to 16 kHz mono PCM16. AAC, M4A, WMA, and WebM are accepted by the control service's extension check but are not guaranteed to decode unless a suitable backend is installed. WAV at 16 kHz mono is the safest input.
- **Audio size:** the service accepts files up to 256 MB; the WebUI upload proxy accepts up to 128 MB.
- **Long audio:** the worker streams the whole clip to one recognizer in 4,000-sample chunks and returns the combined transcript with per-segment word timings. For interactive demos, keep clips short (tens of seconds) so the browser waits only a few seconds.
- **Language:** the model is Mandarin-only. Requests may pass `auto` or `zh`; aliases such as `cn`, `chinese`, `mandarin`, `zh-cn`, and `detect` are normalized. Other values return `LANGUAGE_UNSUPPORTED`. The response `language` is always `zh`, and `requested_language` echoes the normalized request.
- **Text style and ITN:** the raw Vosk output is word tokens separated by spaces, for example `开放 时间 早上 九点 至 下午 五点`. `raw_text` preserves this form; `text` removes whitespace only between adjacent CJK characters and yields `开放时间早上九点至下午五点`. Spaces next to Latin words or digits remain. Vosk returns no punctuation and no ITN; `use_itn` is accepted for compatibility, `itn` is `false`, and `requested_itn` echoes the caller value.
- **Confidence and word timing:** when Vosk returns word entries, each segment carries `words` with `word`, `start`, `end`, and `conf`. `confidence` is the mean of all word confidences rounded to four decimals (0.9156 for the bundled clip across the selftest and CLI runs; WebUI runs showed 92.2% and 92.0%). If no words are returned, `confidence` is 0.0. `language_probability` is 0.0 because the model has no language detector.
- **Emotion and event fields:** Vosk does not report speech emotion or audio-event tags. `emotion` and `event` are empty strings, `tags` is `[]`, and `segments` contain only transcript spans, start/end, and word entries.
- **Network:** transcription is fully offline after weights are installed. The downloader and WebUI server use localhost only unless the user opens the WebUI to the LAN for a phone demo.

## Documentation

- `docs/DEPENDENCIES.md`: Python versions, package lists, CPU setup, and troubleshooting.
- `docs/MODELS.md`: model repository, files, sizes, checksums, download, verification, and license.
- `docs/DEMOS.md`: startup and verification for demos 1700, 1701, and 1702.
- `docs/BUILD_AND_RUN.md`: building from scratch, starting the service, and compiling the Pascal demo.
- `docs/API.md`: LingoFuse API, error codes, and HTTP Bridge/WebUI routes.
- `PLATFORM_COMPATIBILITY.md`: verified platform and compiler scope.
- `demos/pascal/LEDGER.md`: demo numbering and ownership ledger.

## License

- Original code and documentation in this repository: Apache-2.0, see `LICENSE`.
- Third-party dependencies and model terms: see `THIRD_PARTY_NOTICES.md` and `LICENSES/`.
- Model weights: `vosk-model-small-cn-0.22` is listed as Apache-2.0 in the Vosk models catalogue. `vosk-api`: Apache-2.0; NumPy: BSD-3-Clause; SciPy: BSD-3-Clause; python-soundfile: BSD-3-Clause; libsndfile: LGPL-2.1; LingoFuse: MIT; Flask: BSD-3-Clause.

## Demo screenshots

### 1700 · Pascal CLI (`10/10 PASS`, CPU INT16)

![Pascal CLI 10/10 PASS](demos/screenshots/1700_pascal_cli.jpg)

### 1701 · WebUI desktop (LingoFuse HTTP Bridge -> ipc:asr, CPU INT16)

![WebUI desktop](demos/screenshots/1701_webui_desktop.jpg)

### 1701 · WebUI narrow / mobile layout

![WebUI mobile](demos/screenshots/1701_webui_mobile.jpg)

### 1702 · Audio-file batch transcription demo (1/1 Chinese file, CPU INT16)

![File batch demo](demos/screenshots/1702_file_batch.jpg)

## Licensing and legal risk self-assessment checklist

> This checklist is an engineering self-assessment. It is not legal advice and does not warrant clean title; read the root `LICENSE`, `THIRD_PARTY_NOTICES.md` and `LICENSES/` before use or distribution.

- **Root license**: Apache-2.0 (see the root `LICENSE`); third-party components retain their own licenses.
- **Source redistribution**: keep the root `LICENSE`, copyright notices, source-file headers and third-party license notices; when modifying third-party files, keep the original notices and state the changes.
- **Binary and model distribution**: ship this repository's license and third-party notices with the package; if Release assets contain third-party libraries or models, attach their full license texts and attribution as required upstream.
- **Commercial / closed-source distribution**: check the attribution, source-code availability, patent and redistribution obligations of the root license and every third-party license.
- **Patents and standards**: where codecs, algorithms, models or industry standards are involved, the repository license grants no patent license; perform your own FTO / patent assessment before commercial distribution.
- **No warranty**: the software is provided "as is", without warranties of merchantability, fitness for a particular purpose or non-infringement; use at your own risk.
- **Conclusion**: if you cannot accept any residual risk above, replace the relevant components, obtain a license, or stop using or distributing the project.

<!-- ZMODELS:START -->
## Available Models (ModelScope PassByYou888)

The local models used by this project are hosted by [PassByYou888](https://www.modelscope.cn/organization/PassByYou888) on ModelScope (15 applicable models). See [MODELS.md](MODELS.md) for each model's role in this project, upstream origin, license and download command. Web archive: [zpascal.net/models.html](https://zpascal.net/models.html).

Applicable models: `campplus-3dspeaker-16k`, `frcrn-ans-cirm-16k`, `emotion2vec-plus-large`, `zipformer-audio-tagging`, `dolphin-cn-dialect-base`, `dolphin-small`, `tele-speech-asr1.0-base`, `seaco-paraformer-large`, `belle-whisper-large-v3-turbo-zh-ct2`, `glm-asr-nano-2512`, `dolphin-cn-dialect-small`, `chinese-wav2vec2-base`, `speech-eres2netv2-sv-zh-cn-16k`, `speech-campplus-speaker-diarization-common`, `tele-speech-asr1.0-large-kespeech`
<!-- ZMODELS:END -->
