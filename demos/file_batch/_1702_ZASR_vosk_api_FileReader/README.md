# 1702 — zASR-vosk-api File Batch Transcription Demo

`transcribe_files.py` transcribes a single audio file or a whole folder through the LingoFuse HTTP Bridge and writes structured JSON and readable Markdown reports alongside a console summary.

## Prerequisites

- The zASR-vosk-api service must be running on `ipc:asr` (App `ASR`) and the LingoFuse HTTP Bridge on `http://127.0.0.1:8082` (or another `--bridge` URL).
- Python 3 standard library only.
- The worker environment and model must already be installed under `ASR_LAB_ROOT`; see `docs/BUILD_AND_RUN.md`.

Start the service and Bridge with the WebUI launcher:

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 `
  -LabRoot $env:ASR_LAB_ROOT -Python "python.exe" -BridgePort 8082 -WebPort 8092
```

Or start them manually:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
python -X utf8 vendor\lingofuse\bridge.py --endpoint ipc:asr --app ASR --port 8082 --timeout 300000 --no-precheck
```

## Run

Single file:

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_vosk_api_FileReader\transcribe_files.py `
  --input samples\zh.mp3 --language auto --out-dir out_batch_one
```

Folder:

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_vosk_api_FileReader\transcribe_files.py `
  --input samples --recursive --language auto --out-dir out_batch
```

## Options

- `--input`: required. Audio file or folder.
- `--recursive`: walk sub-folders when input is a folder.
- `--extensions`: comma-separated extensions without dots, for example `mp3,wav,flac`. Default uses the standard audio extension list.
- `--language`: `auto` or `zh` (default `auto`). Validated by the service; this Vosk model is Mandarin-only and always returns `language: zh`.
- `--no-itn`: send `use_itn=false` for API compatibility; Vosk applies no ITN in either mode, so the response `itn` field is always `false`.
- `--model`: model id or alias (default `vosk-model-small-cn-0.22`).
- `--bridge`: bridge base URL (default `http://127.0.0.1:8082`).
- `--out-dir`: report directory. Default is `<repo>/out/batch_<timestamp>`.
- `--timeout`: per-file HTTP timeout in seconds.

## Outputs

- `batch_report.json`: `demo`, `generated_at`, `input`, `model`, `language`, `use_itn`, `bridge`, `total`, `ok_count`, `fail_count`, `total_audio_s`, `total_elapsed_s`, `wall_s`, and an `items` array. Each successful item contains `index`, `file`, `path`, `ok`, `text`, `raw_text`, `language`, `language_probability`, `confidence`, `compute_type`, `device`, `model`, `duration_s`, `elapsed_s`, `rtf`, `wall_ms`, and `audio_bytes`; failed items contain `error_code` and `error_message`.
- `batch_report.md`: Markdown report with one heading and block per file plus the summary lines.
- Console: one `OK` or `FAIL` line per file, then `Summary: X/Y succeeded | audio ... | inference ... | wall ...`.

The output already includes `confidence`, matching the response schema; `language_probability` stays `0.0`. The batch script prints the absolute path in progress lines and report `path` fields. Sanitize paths before sharing reports outside the local machine; the committed evidence under `source-data/demo/` has been sanitized.

## Verified result

Recorded on CPU with compute type `int16` through the LingoFuse HTTP Bridge on port 8082:

- Input: `samples\zh.mp3` (the only bundled sample; single-language Mandarin repository).
- Result: `Summary: 1/1 succeeded | audio 5.62s | inference 3.22s | wall 3.56s`.
- Chinese `zh.mp3`: 5.622 seconds of audio, 3.219 seconds inference, RTF 0.5726, model `vosk-model-small-cn-0.22`, device `cpu`, compute type `int16`, transcript `开放时间早上九点至下午五点`, raw text `开放 时间 早上 九点 至 下午 五点`.
- Evidence: `source-data/demo/batch_cpu_20261223.json`, `batch_cpu_20261223.md`, `batch_cpu_20261223.log`; screenshot `demos/screenshots/1702_file_batch.jpg` (1380x230).

## Notes and troubleshooting

- Files are processed sequentially. The batch script does not parallelize requests.
- Vosk output is plain token text with no punctuation and no ITN; `text` joins adjacent CJK tokens, while `raw_text` preserves spaces. `use_itn` is accepted for compatibility but ignored by the backend.
- `language` in the result is always `zh` for this Mandarin-only model; `requested_language` is validated by the service.
- If `--extensions` is omitted, the allowed list is `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`.
- If bridge connection is refused, ensure `bridge.py` is listening on the chosen port and the service is healthy. See `docs/DEMOS.md` for full startup.
- On Windows PowerShell, prefix with `-X utf8` to print Chinese transcripts correctly in the console.
- Exit code is 0 when all files succeed, 1 on partial failure, and 2 on input/usage errors.