# Platform Compatibility

This page records what was actually built and run for zASR-vosk-api in the 2026-12-23 release, and what remains unverified. Measurements come from local real runs on CPU; machine names, specific CPU models, and absolute paths are intentionally omitted.

## Verified in this release

- **Operating system:** Windows x64 (Windows 11 class host).
- **Control process:** Python 3.14.7, standard library plus vendored LingoFuse Python binding; Flask 3.1.3, requests 2.34.2, and modelscope 1.40.3 installed for the bridge and downloader.
- **Worker environment:** Python 3.12.10, vosk 0.3.45, NumPy 2.5.5, SciPy 1.18.1, python-soundfile 0.14.0; CPU only, `device=cpu`, `compute_type=int16`.
- **Model:** Vosk small Chinese 0.22, 13 runtime files, 68,292,189 bytes, all sizes and SHA-256 hashes verified with `scripts/download_models.py --check --hash`.
- **LingoFuse service:** App `ASR` on `ipc:asr`; eight APIs (`asr.info`, `asr.health`, `asr.list_models`, `asr.list_languages`, `asr.transcribe`, `asr.ping`, `asr.bye`, `asr.shutdown`); resident service start/stop and lazy worker startup verified.
- **Pascal CLI demo (1700):** compiled with FPC 3.2.2 on Windows x64: 162,849 lines compiled, 7 warnings, 0 errors, executable 836,608 bytes; `--auto` completed 10/10 checks and exit code 0 with `samples/zh.mp3` on CPU (4.96 seconds, RTF 0.883, `lang=zh`).
- **WebUI demo (1701):** served by Python standard-library proxy on port 8092 through the LingoFuse HTTP Bridge on 127.0.0.1:8082; desktop 1440x900 and mobile 500x1500 browser screenshots captured from real runs of the Chinese sample (3.12 seconds / RTF 0.556 / word confidence 92.2% desktop; 3.05 seconds / RTF 0.542 / word confidence 92.0% mobile).
- **File-batch demo (1702):** 1/1 succeeded for `samples/zh.mp3`; 5.62 seconds audio, 3.22 seconds inference, RTF 0.573, wall 3.56 seconds.
- **Python compile checks:** `asr_lf_service.py`, worker modules, downloader, WebUI server, and batch script compile with `python -m py_compile`.

## Compatible by design but not runtime-verified here

- **Delphi compiler compatibility:** the Pascal client and CLI source use Delphi-compatible Object Pascal and FPC-specific branches are guarded, but Delphi IDE/compiler execution was not run in this release.
- **Linux and macOS runtime:** shell helpers (`scripts/start_service.sh`, `scripts/run_selftest.sh`, `demos/web/_1701_ZASR_vosk_api_WebUI/start_web_demo.sh`, `start_web_demo.ps1` sibling) are provided and checked for shell syntax, and the Python code is portable, but no Linux/macOS machine was used for a real service, Pascal build, or screenshot run. Do not claim Linux/macOS runtime validation from this release.
- **GPU:** not supported; Vosk CPU wheel and the small Chinese model do not expose a CUDA path here. All results are CPU INT16 only.
- **Audio formats:** WAV, MP3, and FLAC are the tested local formats. M4A, AAC, WMA, and WebM pass the extension check but decode only if the installed libsndfile supports them.
- **Long audio and streaming:** the worker feeds the clip in 4,000-sample chunks to one recognizer and returns combined segments; very long files and live microphone streaming were not benchmarked. Interactive demos use the short bundled Chinese clip.
- **Punctuation, ITN, and language detection:** not provided by this backend. Output is plain Chinese token text; `itn` is `false`, `emotion`/`event` are empty, `language` is always `zh`, and `language_probability` is 0.0.

## Numeric summary of validated runs

- Model runtime bytes: 68,292,189 across 13 files.
- Selftest: 5.622 seconds audio, 4.866 seconds elapsed, RTF 0.8656, confidence 0.9156.
- Pascal CLI: 10/10 PASS, 4.963 seconds elapsed, RTF 0.883, exit code 0.
- WebUI desktop: 3.12 seconds processing, RTF 0.556, word confidence 92.2%.
- WebUI mobile: 3.05 seconds processing, RTF 0.542, word confidence 92.0%.
- Batch: 1/1 OK, 5.62 seconds audio, 3.22 seconds inference, RTF 0.573, wall 3.56 seconds.

## Boundary statement

If a feature or platform is not listed under "Verified in this release", treat it as unverified rather than supported. The repository ships honest evidence for the tested Windows CPU path and documents gaps explicitly.