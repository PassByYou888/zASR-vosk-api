# API Reference

zASR-vosk-api exposes a LingoFuse service on App `ASR` and endpoint `ipc:asr`. The Pascal CLI talks to the service directly through LingoFuse. The WebUI and the file-batch demo talk to the same service through the LingoFuse HTTP Bridge.

## Wire format

Requests and responses are UTF-8 JSON. The protocol version is 1.

Request envelope:

```json
{"v": 1, "seq": 7, "data": {"model": "vosk-model-small-cn-0.22", "audio_path": "samples/zh.mp3", "language": "auto", "use_itn": true}}
```

Success envelope:

```json
{"ok": true, "v": 1, "api": "asr.transcribe", "data": {}, "meta": {"elapsed_ms": 5102.6, "uid": "", "ts": 1797976743, "api": "asr.transcribe"}}
```

Error envelope:

```json
{"ok": false, "v": 1, "api": "asr.transcribe", "error": {"code": "AUDIO_NOT_FOUND", "message": "audio file does not exist: missing.wav"}, "meta": {}}
```

The `meta` fields are elapsed milliseconds for this call, caller uid when available, a Unix timestamp, and the API name. `data` is omitted or empty on errors. The service also accepts a bare JSON object as `data` when no envelope is used.

## API methods

### `asr.info`

Returns a service information object describing the service.

Important fields:

- `name`: `zASR-vosk-api`
- `version`: `1.0.0`
- `app`: `ASR`
- `endpoint`: `ipc:asr`
- `default_model`: `vosk-model-small-cn-0.22`
- `models_total`, `models_ready`, `transcribe_count`, `fail_count`
- `models`: per-model status list

Example:

```json
{"ok": true, "v": 1, "api": "asr.info", "data": {"name": "zASR-vosk-api", "version": "1.0.0", "app": "ASR", "endpoint": "ipc:asr", "default_model": "vosk-model-small-cn-0.22", "models_total": 1, "models_ready": 0, "transcribe_count": 0, "fail_count": 0, "models": []}}
```

### `asr.health`

Returns a compact status object with `ok`, `name`, `app`, `endpoint`, `default_model`, `models_total`, `models_ready`, `transcribe_count`, and `fail_count`.

### `asr.list_models`

Returns `{"models": [status...], "default": "vosk-model-small-cn-0.22"}`. Each model status includes `id`, `title`, `status` (`stopped`, `starting`, `ready`, `error`), `enabled`, `model_dir`, `missing_files`, `python_ok`, and `model_ok`. The service lists one model, `vosk-model-small-cn-0.22`.

### `asr.list_languages`

Optional parameter: `model` (defaults to `vosk-model-small-cn-0.22`; aliases are accepted).

Returns `{"model": "vosk-model-small-cn-0.22", "languages": ["auto", "zh"], "default": "auto"}`. The model is Mandarin-only; `auto` and `zh` are both accepted, and transcripts always report `language: zh`.

### `asr.transcribe`

Parameters:

- `audio_path` (required): absolute or relative path to a local audio file. Relative paths resolve against the service working directory. `input` is accepted as an alias.
- `language` (optional, default `auto`): `auto` or `zh`; common aliases `detect`, `auto-detect`, `cn`, `chinese`, `mandarin`, `zh-cn`, and `zh_cn` are normalized. Other values return `LANGUAGE_UNSUPPORTED`.
- `use_itn` (optional, default `true`): accepted for compatibility with other zASR backends. Vosk applies no inverse text normalization, so `itn` is always `false` in the response and `requested_itn` echoes the caller value.
- `model` (optional, default `vosk-model-small-cn-0.22`): model id or alias (`vosk`, `vosk-api`, `vosk-cn`, `vosk-small-cn`, `vosk-model-small-cn`, `vosk-model-small-cn-0.22`). `engine` is accepted as an alias for `model`.

Response `data` fields:

- `text`, `raw_text`: Vosk returns word tokens separated by spaces, for example `开放 时间 早上 九点 至 下午 五点`. `raw_text` is that exact token string. `text` collapses repeated whitespace and removes spaces only between adjacent CJK characters, producing `开放时间早上九点至下午五点`. Spaces next to Latin words or digits remain. There is no punctuation and no ITN.
- `language`: always `zh` for this Mandarin model.
- `requested_language`: the normalized caller value (`auto` or `zh`).
- `language_probability`: always `0.0` because the model has no language detector; the WebUI displays `n/a` for language probability where applicable.
- `confidence`: mean of the `conf` values returned by Vosk for word entries across all segments, rounded to four decimals; `0.0` when no words are returned. For `samples/zh.mp3` the value is `0.9156` in selftest/CLI runs and `0.92` in WebUI runs.
- `emotion`, `event`: always empty strings because Vosk does not emit emotion or audio-event tags.
- `itn`: always `false`. `requested_itn`: echoes the caller `use_itn` value.
- `tags`: always an empty list for this backend.
- `segments`: array of spans with `start`, `end`, `text`, `raw_text`, and `words`. Each word entry has `word`, `start`, `end`, and `conf`. Segment start and end come from the first and last word timestamps when available; a single coverage span is used if no word entries are available.
- `duration_s`: audio duration in seconds.
- `sample_rate`: source sample rate in Hz (for example 48000 for the bundled MP3; decoding always resamples to 16000 for the recognizer).
- `channels`: source channel count.
- `elapsed_s`: audio decode plus inference time in seconds. The first call in a new worker also pays model load time before timing starts.
- `rtf`: real-time factor, `elapsed_s / duration_s`.
- `device`: `cpu` in this release.
- `compute_type`: `int16` (16-bit PCM input to KaldiRecognizer).
- `audio_path`, `audio_bytes`, `audio_format`.
- `model`, `model_id`: `vosk-model-small-cn-0.22`.
- `wall_ms`: end-to-end time measured by the service, including worker scheduling.

Example response data from a fresh selftest on `samples/zh.mp3` (CPU):

```json
{
  "text": "开放时间早上九点至下午五点",
  "raw_text": "开放 时间 早上 九点 至 下午 五点",
  "language": "zh",
  "requested_language": "auto",
  "language_probability": 0.0,
  "confidence": 0.9156,
  "emotion": "",
  "event": "",
  "itn": false,
  "requested_itn": true,
  "tags": [],
  "segments": [
    {
      "start": 0.69,
      "end": 5.13,
      "text": "开放时间早上九点至下午五点",
      "raw_text": "开放 时间 早上 九点 至 下午 五点",
      "words": [
        {"word": "开放", "start": 0.69, "end": 1.2, "conf": 0.792648},
        {"word": "时间", "start": 1.2, "end": 1.8, "conf": 1.0},
        {"word": "至", "start": 3.3, "end": 3.78, "conf": 0.616702}
      ]
    }
  ],
  "duration_s": 5.622,
  "sample_rate": 48000,
  "channels": 1,
  "elapsed_s": 4.866,
  "rtf": 0.8656,
  "device": "cpu",
  "compute_type": "int16",
  "audio_bytes": 44973,
  "audio_format": "mp3",
  "model": "vosk-model-small-cn-0.22",
  "model_id": "vosk-model-small-cn-0.22",
  "wall_ms": 6360.2
}
```

Notes:

- `audio_path` is an absolute local path in the raw JSON response. The WebUI adds `audio_name` and uses the basename in its display; sanitized evidence replaces the path with `samples/zh.mp3`.
- The service checks extension, existence, non-empty size, and the 256 MB limit before starting a worker.
- Allowed extensions: `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`. Decoding support is documented in `docs/DEPENDENCIES.md`; WAV, MP3, and FLAC are the safest inputs.
- Vosk output is plain token text. Punctuation, ITN, and simplified/traditional conversion are not performed by this release. `raw_text` preserves Vosk spaces; `text` joins adjacent CJK tokens for readability.

### `asr.ping`

Returns `{"pong": true, "uptime_s": <seconds>}`. Used by health checks.

### `asr.bye`

Releases the caller. The service tracks connected callers and can stay resident after a client disconnects.

### `asr.shutdown`

Stops the service and its worker process. Optional `reason` is recorded in the service log.

## Error codes

- `BAD_REQUEST`: invalid request JSON or parameter type.
- `UNKNOWN_API`: API name is not registered.
- `UNKNOWN_MODEL`: model id or alias is unknown. The message lists known ids.
- `MODEL_DISABLED`: model is disabled in `config/service.json`.
- `MODEL_NOT_READY`: worker has not finished loading the model.
- `MODEL_MISSING`: model directory or required files are missing.
- `MODEL_INCOMPLETE`: one or more required model files are absent or too small.
- `MODEL_LOAD_FAILED`: `vosk` could not load the model or initialize the recognizer.
- `AUDIO_REQUIRED`: `audio_path` was not provided.
- `AUDIO_NOT_FOUND`: file does not exist.
- `AUDIO_EMPTY`: file size is zero.
- `AUDIO_TOO_LARGE`: file exceeds the 256 MB service limit.
- `AUDIO_UNSUPPORTED`: extension is not in the allowed list.
- `LANGUAGE_UNSUPPORTED`: language code is not in the model's `auto`/`zh` list.
- `INFERENCE_FAILED`: audio decoding or model inference failed.
- `INTERNAL`: unexpected service error.

Every error response uses `{"ok": false, "error": {"code": "...", "message": "..."}}` and keeps the same `v`, `api`, and `meta` fields as success responses.

## LingoFuse HTTP Bridge

`vendor/lingofuse/bridge.py` listens on `http://127.0.0.1:8082` by default. It maps HTTP POST requests to LingoFuse methods by path:

```text
POST http://127.0.0.1:8082/ASR/asr.transcribe
Content-Type: application/json

{"audio_path": "...", "language": "auto", "use_itn": true, "model": "vosk-model-small-cn-0.22"}
```

The bridge accepts a JSON `data` object in the POST body, forwards it to App `ASR` on `ipc:asr`, and returns the service JSON envelope. A successful call returns HTTP 200 with `"ok": true`; model, audio, or inference errors are returned in a JSON error envelope. The WebUI and file-batch demo both use this route.

## WebUI routes

`serve_web_demo.py` listens on port 8092 and provides:

- `GET /` or `GET /index.html`: serves the responsive single-page WebUI. Query parameter `?demo=zh` or `?demo=cn` selects and runs the built-in Chinese sample automatically.
- `GET /api/health`: calls the bridge `asr.ping` and returns `ok`, bridge URL, HTTP status, bridge response, and upload output directory.
- `POST /api/sample`: JSON body `{"name": "zh.mp3", "language": "auto", "use_itn": true, "model": "vosk-model-small-cn-0.22"}`. Transcribes the bundled Chinese sample and returns `{"ok": true, "data": {...}}` with `audio_name` added. Only `zh.mp3` is a valid sample in this release.
- `POST /api/transcribe`: raw audio bytes in the request body, optional query parameters `language`, `use_itn`, `model`, and header `X-Filename`. Limited to 128 MB. Saves to `<out_dir>/uploads` with a sanitized timestamped name and forwards the absolute path to the service.

The WebUI server binds to `0.0.0.0` by default so a phone on the same network can connect; pass `--host 127.0.0.1` to restrict access to the local machine. It uses only the Python standard library. Uploaded audio stays on the local machine.

## Pascal client

`clients/pascal/` exposes the typed client used by the CLI demo:

- `ASR.Types.pas`: records for service info, model list, language list, and transcripts.
- `ASR.Protocol.pas`: JSON envelope and error parsing.
- `ASR.Client.pas`: LingoFuse client calls for all eight APIs.
- `ASR.Service.Manager.pas`: starts and stops the Python service, finds the service script and control Python, and waits for readiness.
- `ASR.ShellRunner.pas`: local FPC-compatible copy of the LingoFuse shell runner with a UTF-8 to UTF-16 command-line fix. Delphi uses the original `BuildWideChar`; FPC uses `UTF8Decode`.
- `ASR.Json.pas`: small JSON helpers.
- LingoFuse binding units: `lingofuse_import.pas` and `lingofuse_helper.pas`.

The CLI calls `ASRClient.Info`, `ListModels`, `ListLanguages`, `Transcribe`, and the manager's `StartService` and `StopService`. See `docs/BUILD_AND_RUN.md` for compiler flags.