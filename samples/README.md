# Samples

This directory contains the built-in Mandarin Chinese sample used by the CLI, WebUI, and batch demos:

- `zh.mp3`: 44,973 bytes, 5.622 seconds, 48 kHz mono MP3. Mandarin Chinese speech saying the opening hours sentence. The bundled Vosk small Chinese 0.22 backend transcribes it as `开放时间早上九点至下午五点` (raw Vosk tokens: `开放 时间 早上 九点 至 下午 五点`). Mean word confidence is 0.9156; output has no punctuation because Vosk does not apply ITN or punctuation restoration.

Only one sample is shipped because this repository supports one Mandarin-only backend. Uploaded or custom audio files are accepted by the WebUI and batch demos as described in `docs/DEMOS.md`.