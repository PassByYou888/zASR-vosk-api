# Third-Party Notices

zASR-vosk-api original code and documentation are released under the Apache License 2.0 (see `LICENSE`). The project uses or references the following third-party components. Third-party components remain under their own licenses.

## Vendored source

### LingoFuse Python binding, HTTP Bridge, and Pascal binding helpers

- Location: `vendor/lingofuse/`, `clients/pascal/lingofuse_import.pas`, `clients/pascal/lingofuse_helper.pas`, `clients/pascal/ASR.ShellRunner.pas` (derived from the LingoFuse shell runner)
- Copyright: LingoFuse authors
- License: MIT
- Upstream: https://github.com/PassByYou888/LingoFuse
- License copy: `LICENSES/lingofuse-MIT.txt`
- Notes: `ASR.ShellRunner.pas` is a local modified copy of `Z.ShellRunner.pas` with an FPC UTF-8 to UTF-16 command-line fix.

No speech-inference source code is vendored in this repository.

## Model and inference runtime

### vosk-api runtime

- Package: `vosk` from PyPI (installed in the worker virtual environment)
- Upstream project: https://github.com/alphacep/vosk-api
- License: Apache-2.0
- License copy: `LICENSES/vosk-api-Apache-2.0.txt`
- Notes: Provides `vosk.Model` and `vosk.KaldiRecognizer`. Installed separately, not redistributed in this repository.

### Vosk small Chinese model 0.22

- Model: `vosk-model-small-cn-0.22`
- Model catalogue: https://alphacephei.com/vosk/models
- Default download mirror: https://www.modelscope.cn/models/PassByYou888/vosk-model-small-cn-0.22
- License: Apache-2.0 per the Vosk models catalogue
- License copy: `LICENSES/vosk-model-small-cn-0.22-Apache-2.0.txt`
- Notes: Model weights are not redistributed in this repository. `scripts/download_models.py` downloads the 13 Kaldi/Vosk runtime files from ModelScope.

## Runtime dependencies installed separately

The worker environment installs these packages from PyPI; they are not redistributed in this repository:

- `vosk`, Apache-2.0, https://github.com/alphacep/vosk-api
- `numpy`, BSD-3-Clause, https://github.com/numpy/numpy
- `scipy`, BSD-3-Clause, https://github.com/scipy/scipy
- `soundfile` (python-soundfile), BSD-3-Clause, https://github.com/bastibe/python-soundfile
- `libsndfile` (system library loaded by soundfile), LGPL-2.1, https://github.com/libsndfile/libsndfile
- Kaldi runtime shared libraries bundled with the `vosk` wheel, Apache-2.0, https://github.com/kaldi-asr/kaldi

Control-side and optional packages:

- `flask`, BSD-3-Clause, https://github.com/pallets/flask (HTTP Bridge only)
- `requests`, Apache-2.0, https://github.com/psf/requests (optional downloader helper)
- `modelscope`, Apache-2.0, https://github.com/modelscope/modelscope (optional downloader SDK)
- Python standard library, PSF License

## LingoFuse native runtime

- Location: `deploy/` (not committed to Git; fetched with `scripts/fetch_runtime.ps1`)
- Files: `LingoFuse64.dll`, `z_ipc_64.dll`, `mimalloc64.dll`, `mimalloc-redirect.dll`
- License: MIT (LingoFuse)
- Notes: Native runtime required by the resident service and Pascal demo.

## Data and samples

- `samples/zh.mp3`: short Mandarin speech sample used by the built-in demos.
- Batch evidence in `source-data/demo/` records local test runs on that sample. Absolute paths and machine-specific details were removed before committing.

## Trademarks

All product names, model names, and project names are the property of their respective owners. They are used only for identification and attribution.