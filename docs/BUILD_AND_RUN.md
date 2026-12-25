# Build and Run

> **Z core units are bundled**: the complete Z core Pascal source copy ships in `demos\pascal\zcore`; `-ZCoreDir` / `Z_CORE_DIR` defaults to that folder, so no external Z core path is required.


This guide builds the zASR-vosk-api service, worker environment, Pascal CLI demo, WebUI demo, and file-batch demo from a clean checkout. The verified platform is Windows x64 with FPC 3.2.2 and Python control 3.14.7 plus a Python 3.12.10 worker venv. Linux/macOS helper scripts are provided but not runtime-validated in this release.

## 1. Prerequisites

- Git checkout of this repository.
- Python 3.10 or newer for the control process and demos.
- Python 3.10 to 3.12 for the worker virtual environment (verified with 3.12.10; install the `vosk` wheel for that interpreter).
- Free disk space: about 70 MB for model weights plus about 150 MB for the worker virtual environment.
- Windows demos: the four LingoFuse native DLLs copied into `deploy/` (not committed). Run `powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"`.
- Pascal CLI build: FPC 3.2.2 or newer, a directory containing `Z.Core.pas`, and the LingoFuse Pascal bindings (`lingofuse_import.pas`, `lingofuse_helper.pas`).

## 2. Data root layout

Set `ASR_LAB_ROOT` to a data root outside Git:

- `<data-root>/envs/vosk/`: worker virtual environment.
- `<data-root>/models/vosk-model-small-cn-0.22/`: 13 Vosk runtime files.
- `<data-root>/out/`: service scratch output and WebUI uploads.

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py
python scripts\download_models.py --check --hash
```

## 3. Worker environment

```powershell
python -m venv "$env:ASR_LAB_ROOT\envs\vosk"
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install -r requirements\model.txt
python -m pip install -r requirements\service.txt
```

The control Python needs `requirements/service.txt` for the HTTP Bridge (Flask), optional ModelScope SDK, and `requests`. The worker venv installs only `requirements/model.txt`.

## 4. Run the service self-test

```powershell
python -X utf8 asr_lf_service.py --selftest --audio samples\zh.mp3 --language auto
```

Expected: `"ok": true`, `text` equal to `开放时间早上九点至下午五点`, `raw_text` equal to `开放 时间 早上 九点 至 下午 五点`, `language: zh`, `confidence` near 0.9156, `device: cpu`, `compute_type: int16`. The helper `scripts\run_selftest.ps1 -LabRoot $env:ASR_LAB_ROOT -Audio samples\zh.mp3 -Language auto` wraps the same command.

## 5. Start and stop the resident service

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

The service exposes LingoFuse App `ASR` on `ipc:asr`, loads the worker lazily on the first `asr.transcribe` call, checks `deploy\LingoFuse64.dll`, and chooses the control Python from `ASR_SERVICE_PYTHON` or `PATH`. Startup timeout is 180 seconds and call timeout is 300 seconds in `config/service.json`.

## 6. Start the HTTP Bridge and WebUI

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 -LabRoot $env:ASR_LAB_ROOT
```

Or start components manually:

```powershell
python -X utf8 vendor\lingofuse\bridge.py --endpoint ipc:asr --app ASR --port 8082 --timeout 300000 --no-precheck
python -X utf8 demos\web\_1701_ZASR_vosk_api_WebUI\serve_web_demo.py --port 8092 --bridge http://127.0.0.1:8082
```

Open `http://127.0.0.1:8092/` locally; `/?demo=zh` loads and transcribes the bundled Chinese sample. The stop switch is `start_web_demo.ps1 -Stop`.

## 7. Compile the Pascal CLI demo

```powershell
$env:FPC = "<path-to-fpc.exe>"
$env:Z_CORE_DIR = "<path-to-folder-containing-Z.Core.pas>"
$env:LINGOFUSE_PASCAL_DIR = "<path-to-folder-containing-lingofuse_import.pas>"
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1
```

Or pass the paths explicitly:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" -ZCoreDir "<path-to-Z.Core.pas-folder>" -LingoFusePascalDir "<path-to-lingofuse-import-folder>"
```

Output is `demos\pascal\Binary\_1700_ZASR_vosk_api_CLI.exe`; the four runtime DLLs from `deploy\` are copied beside it. The release build with FPC 3.2.2 on Windows x64 compiled 162,849 lines with 7 warnings and 0 errors and produced an 836,608-byte executable. Build products and DCUs are ignored by Git.

Run the self-test:

```powershell
$env:ASR_LF_ROOT = (Get-Location).Path
$env:ASR_LAB_ROOT = "<path-to-data-root>"
$env:ASR_SERVICE_PYTHON = "<path-to-control-python>"
.\demos\pascal\Binary\_1700_ZASR_vosk_api_CLI.exe --auto
```

Expected final line: `RESULT: 10/10 PASS` with exit code 0. Evidence is written into `demos\pascal\Binary\_1700_ZASR_vosk_api_CLI_result.json` and `_1700_ZASR_vosk_api_CLI_run.log`.

## 8. Run the file-batch demo

With the bridge on port 8082:

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_vosk_api_FileReader\transcribe_files.py --input samples --out-dir out_batch --language auto --model vosk-model-small-cn-0.22
```

Expected summary for the bundled sample: `1/1 succeeded | audio 5.62s | inference about 3.2s | wall about 3.5s`.

## 9. Linux / macOS helper commands

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# Create $ASR_LAB_ROOT/envs/vosk and copy liblingofuse.so first.
bash scripts/run_selftest.sh --audio samples/zh.mp3 --language auto
bash scripts/start_service.sh
bash demos/web/_1701_ZASR_vosk_api_WebUI/start_web_demo.sh
```

Runtime execution on Linux/macOS was not validated in this release; only script syntax and Python portability were checked. See `PLATFORM_COMPATIBILITY.md`.