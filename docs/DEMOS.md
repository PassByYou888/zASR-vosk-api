# Demos

zASR-vosk-api ships three demos around one resident service process:

- `1700` Pascal CLI self-test and single-file transcription (`demos/pascal/_1700_ZASR_vosk_api_CLI/`).
- `1701` Responsive WebUI and mobile web demo (`demos/web/_1701_ZASR_vosk_api_WebUI/`).
- `1702` Audio-file batch transcription (`demos/file_batch/_1702_ZASR_vosk_api_FileReader/`).

All three use the same service on App `ASR` / endpoint `ipc:asr`, the same single model `vosk-model-small-cn-0.22`, and the same bundled Chinese sample `samples/zh.mp3`.

## Shared prerequisites

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
# Worker venv at $env:ASR_LAB_ROOT\envs\vosk, model at $env:ASR_LAB_ROOT\models\vosk-model-small-cn-0.22
python scripts\download_models.py --check --hash
powershell -ExecutionPolicy Bypass -File scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"
```

## 1700: Pascal CLI demo

- Source: `demos/pascal/_1700_ZASR_vosk_api_CLI/zasr_demo_cli.lpr`.
- Build: `powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1` with `Fpc`, `ZCoreDir`, and `LingoFusePascalDir`.
- Output: `demos\pascal\Binary\_1700_ZASR_vosk_api_CLI.exe` (ignored by Git).
- Run: `_1700_ZASR_vosk_api_CLI.exe --auto` starts the service, runs ten checks, writes result JSON and run log, and stops the service. `--keep-service` leaves the service resident. `--transcribe --audio=<path> --language=auto|zh` performs one custom transcription.
- Ten checks: `service_ready`, `client_connect`, `info`, `list_models`, `list_languages`, `transcribe_vosk`, `error_unknown_model`, `error_missing_audio`, `model_ready`, `service_stopped`.
- Verified result: 10/10 PASS on Windows x64 CPU; `samples/zh.mp3` (5.62 seconds) returned `开放时间早上九点至下午五点` in 4.96 seconds, RTF 0.883, `lang=zh`, `device=cpu`. Evidence is in `source-data/demo/_1700_ZASR_vosk_api_CLI_result_cpu.json` and `_1700_ZASR_vosk_api_CLI_run_cpu.log`.

## 1701: WebUI and mobile web demo

- Source: `demos/web/_1701_ZASR_vosk_api_WebUI/` (`index.html`, `serve_web_demo.py`, Windows and Unix start scripts).
- Start: `powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 -LabRoot $env:ASR_LAB_ROOT`.
- Stop: add `-Stop`.
- Ports: WebUI proxy `0.0.0.0:8092`, LingoFuse HTTP Bridge `127.0.0.1:8082`, LingoFuse IPC `ipc:asr`. Both ports can be changed by script parameters; `serve_web_demo.py --host 127.0.0.1` restricts the UI to the local machine.
- Browser behavior: choose the single built-in Chinese sample or upload/drop an audio clip (up to 128 MB), choose language `Auto (Vosk Chinese)` or `Chinese (Mandarin)`, and press Transcribe audio. The page shows the normalized text, language tag `Zh`, device `CPU`, compute type `INT16`, segment count, word confidence, audio length, processing time, RTF, and Copy/Download TXT buttons. `GET /?demo=zh` auto-runs the Chinese sample.
- API routes: `GET /api/health`, `POST /api/sample` with `{"name": "zh.mp3"}`, and `POST /api/transcribe` with raw audio bytes in the body. The proxy sends `audio_path` to the HTTP Bridge which calls `POST /ASR/asr.transcribe`.
- Verified result: desktop layout run 3.12 seconds processing (RTF 0.556, word confidence 92.2%); mobile layout run 3.05 seconds (RTF 0.542, word confidence 92.0%); both produced `开放时间早上九点至下午五点`.
- Screenshots: `demos/screenshots/1701_webui_desktop.jpg` (1440x900) and `demos/screenshots/1701_webui_mobile.jpg` (500x1500).

## 1702: Audio-file batch demo

- Source: `demos/file_batch/_1702_ZASR_vosk_api_FileReader/transcribe_files.py`.
- Run: `python -X utf8 demos\file_batch\_1702_ZASR_vosk_api_FileReader\transcribe_files.py --input samples --out-dir out_batch --language auto --model vosk-model-small-cn-0.22`.
- Inputs: a single audio file or a directory (`--recursive` to descend). Output: per-file numbered TXT/JSON, `batch_report.json`, and `batch_report.md`.
- Needs the HTTP Bridge at `127.0.0.1:8082` (or `--bridge http://<host>:<port>`); service and bridge must run on the same machine because the bridge receives local `audio_path`.
- Verified result: 1/1 succeeded for `samples/zh.mp3`: 5.62 seconds audio, 3.22 seconds inference, RTF 0.573, wall 3.56 seconds, `[zh/cpu/int16]`. Evidence is in `source-data/demo/batch_cpu_20261223.json`, `.md`, and `.log`.

## Screenshot and evidence map

- `demos/screenshots/1700_pascal_cli.jpg`: Pascal CLI 10/10 PASS screen rendering derived from the real result JSON.
- `demos/screenshots/1701_webui_desktop.jpg`: real desktop browser screenshot of the Chinese sample result.
- `demos/screenshots/1701_webui_mobile.jpg`: real mobile-viewport browser screenshot of the Chinese sample result.
- `demos/screenshots/1702_file_batch.jpg`: file-batch run rendering derived from the real batch report.
- `source-data/demo/screenshots_manifest.json`: dimensions, byte sizes, and SHA-256 of all four JPGs.

## Troubleshooting

- **Service does not start from CLI:** set `ASR_LF_ROOT` to the repository root, `ASR_LAB_ROOT` to the data root, and optionally `ASR_SERVICE_PYTHON` to a control Python that can `import lingofuse`. If omitted, the Pascal client searches available Python interpreters for one that imports `lingofuse`.
- **WebUI says bridge unavailable:** check port 8082 with the bridge process and confirm `deploy\LingoFuse64.dll` exists. Restart via the start script `-Stop` then start again.
- **Port 8092 already in use:** pass `-WebPort 8093` (and optional `-BridgePort`) to the start script; open the matching URL.
- **Batch returns HTTP 200 but `ok: false`:** inspect the JSON error code in the report; the bridge transport can succeed while the service reports `AUDIO_NOT_FOUND` or `LANGUAGE_UNSUPPORTED`.
- **Wrong transcript or missing punctuation:** this backend is a small Mandarin-only Vosk model with no punctuation or ITN. Use clearer, shorter Mandarin speech or switch to another zASR backend when higher accuracy is required.