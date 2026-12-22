# 1701 — zASR-vosk-api WebUI and Mobile Web Demo

`index.html` plus a small Python standard-library server serve a responsive speech recognition page. A desktop browser or a phone on the same Wi-Fi/LAN can open the page, upload audio, or run the bundled Mandarin Chinese sample.

The WebUI reaches the Python ASR service through the LingoFuse HTTP Bridge (App `ASR`, endpoint `ipc:asr`, paths under `/ASR/`). There is no model or recognition logic in JavaScript; the page only renders the bridge result.

## Start

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 `
  -LabRoot $env:ASR_LAB_ROOT -Python "python.exe" -BridgePort 8082 -WebPort 8092
```

The launcher starts three processes and waits for each health check:

1. `asr_lf_service.py` — LingoFuse service on `ipc:asr` (App `ASR`).
2. `vendor\lingofuse\bridge.py` — LingoFuse HTTP Bridge on `http://127.0.0.1:8082`.
3. `serve_web_demo.py` — static page, upload proxy, and sample proxy on port 8092, bound to `0.0.0.0` so a phone can connect.

Server-side configuration:

- `-LabRoot`: data root containing `envs\vosk`, `models\vosk-model-small-cn-0.22`, and `out`. Pass your local data root explicitly or set `%ASR_LAB_ROOT%`.
- `-Python`: control Python. Default is the environment Python used to launch the script.
- `-BridgePort`: default 8082.
- `-WebPort`: default 8092.
- `-Host`: WebUI listen address, default `0.0.0.0`.
- `-Stop`: stop the three recorded PIDs.
- `-Restart`: stop existing processes for the same `-LabRoot` and start again.

Process logs under `logs\`: `asr_service.log`, `asr_service.stdout.log`, `asr_service.stderr.log`, `asr_bridge.log`, `asr_bridge.stderr.log`, `asr_webui.log`, `asr_webui.stdout.log`, `asr_webui.stderr.log`. PID records are `logs\asr_service.pid`, `logs\asr_bridge.pid`, `logs\asr_webui.pid`.

When the script stops the service, it first calls the LingoFuse `asr.shutdown` path through the Bridge, so connected transports close cleanly before the PID fallback is used.

## Open

- Local desktop: `http://127.0.0.1:8092/`
- Phone on the same network: `http://<desktop-lan-ip>:8092/`
- Automatic sample run: `http://127.0.0.1:8092/?demo=zh` (the `cn` alias is also accepted)

On Windows, find the desktop LAN IP with `ipconfig` and use the IPv4 address of the active Wi-Fi or Ethernet adapter. If the phone cannot connect, allow inbound TCP 8092 in Windows Firewall for the current network or run `start_web_demo.ps1 -Host 0.0.0.0` (the default).

## Page features

- Upload or drag-and-drop audio: `.wav`, `.mp3`, `.flac`, `.m4a`, `.ogg`, `.opus`, `.aac`, `.wma`, `.webm`; limit 128 MB.
- Load the single bundled Mandarin sample `samples\zh.mp3` with one click; the page explains that this release ships one compact Chinese model.
- Model selector: `vosk-model-small-cn-0.22 · CPU`.
- Language selector: `Auto (Vosk Chinese)` and `Chinese (Mandarin)`. Both are accepted; the service always returns `language: zh` because the model is Mandarin-only.
- Result card: normalized transcript, language tag `Zh`, compute device `CPU`, compute type `INT16`, segment count, mean word confidence, audio length, processing time, RTF, tag list (`Vosk Chinese`, `CPU INT16`, `offline`), raw token text (spaced Vosk tokens), and Copy/Download TXT buttons.
- Status line and error area report upload, bridge, and transcription errors in plain text.
- Responsive layout: two-column desktop layout switches to a single-column mobile layout with larger tap targets.
- Output text has no punctuation or ITN because the Vosk small Chinese model does not provide them; `raw_text` is shown for transparency.

## API used

- `/`: GET. Serve the single-page WebUI. Query `?demo=zh` (or `?demo=cn`) auto-runs the bundled sample. `/index.html` serves the same page.
- `/api/health`: GET. Check the bridge and upload directory through `asr.ping`.
- `/api/sample`: POST. JSON body `{"name": "zh.mp3", "language": "auto", "use_itn": true, "model": "vosk-model-small-cn-0.22"}`. Transcribes the bundled sample; only `zh.mp3` is valid in this release.
- `/api/transcribe`: POST. Raw audio bytes in the body; `X-Filename` header supplies a display name; optional query `language`, `use_itn`, `model`. Server saves under `<out_dir>/uploads` and forwards to `asr.transcribe`.

## Direct Bridge call (optional)

```powershell
$body = '{"name":"zh.mp3","language":"auto","use_itn":true,"model":"vosk-model-small-cn-0.22"}'
Invoke-RestMethod -Uri 'http://127.0.0.1:8092/api/sample' -Method Post `
  -ContentType 'application/json; charset=utf-8' -Body $body -TimeoutSec 240
```

To call the Bridge directly:

```powershell
$req = '{"audio_path":"samples\\zh.mp3","language":"auto","use_itn":true,"model":"vosk-model-small-cn-0.22"}'
Invoke-RestMethod -Uri 'http://127.0.0.1:8082/ASR/asr.transcribe' -Method Post `
  -ContentType 'application/json; charset=utf-8' -Body $req -TimeoutSec 240
```

## Verified results and screenshots

Recorded on CPU with compute type `int16`, through the LingoFuse HTTP Bridge, using the bundled `zh.mp3` (5.62-second Mandarin clip):

- Desktop layout: transcript `开放时间早上九点至下午五点`, 3.12 seconds processing, RTF 0.556, device CPU, compute type INT16, language `Zh`, mean word confidence 92.2%. Screenshot `demos/screenshots/1701_webui_desktop.jpg` (1440x900).
- Mobile layout: same transcript, 3.05 seconds processing, RTF 0.542, device CPU, compute type INT16, language `Zh`, mean word confidence 92.0%. Screenshot `demos/screenshots/1701_webui_mobile.jpg` (500x1500).
- `language_probability` is shown as `n/a` because this Mandarin-only Vosk backend returns 0.0 for language probability. `itn` is reported as off because Vosk applies no inverse text normalization.

## Stop

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 -Stop
```

Stopping the WebUI also stops the ASR service and Bridge processes recorded in `logs\`. The page is local-network only; do not expose port 8092 directly to the public internet without an authenticated reverse proxy.

## Troubleshooting

- If the page reports bridge unavailable, check `logs\asr_bridge.log` and confirm port 8082 is listening.
- If a phone cannot load the page, check the desktop firewall and confirm both devices are on the same network; use the LAN IP, not `127.0.0.1`.
- If recognition is slow on the first request, the model is cold-loading (a few seconds for the 68 MB model; warm requests took about 3.1 seconds for the 5.62-second clip).
- If desktop and mobile evidence files are captured from a live server, remember that `/api/transcribe` writes uploaded files under `<out_dir>/uploads` and raw responses include absolute local paths. Sanitize before publishing evidence.