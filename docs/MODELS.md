# Models

zASR-vosk-api contains exactly one speech-recognition backend: the Vosk small Chinese model 0.22, served by the `vosk-model-small-cn-0.22` model id through the `vosk-api` Python runtime (Kaldi).

## Model identity

- **Model id:** `vosk-model-small-cn-0.22`
- **Language:** Mandarin Chinese (`zh`); the service accepts `auto` and `zh` and always reports `language: zh`.
- **Model family:** Vosk small Chinese model 0.22, catalogued by Alpha Cephei at https://alphacephei.com/vosk/models
- **Inference runtime:** `vosk-api` (https://github.com/alphacep/vosk-api), installed from the `vosk` PyPI package (verified with 0.3.45). No inference source is vendored in this repository.
- **ModelScope mirror used by this project:** https://www.modelscope.cn/models/PassByYou888/vosk-model-small-cn-0.22
- **License:** Apache-2.0 as listed on the Vosk models catalogue and in the model card. See `LICENSES/vosk-model-small-cn-0.22-Apache-2.0.txt`.
- **Accuracy note:** the upstream Vosk catalogue reports CER 23.54% on speechio_02 and 38.29% on speechio_06 for this small mobile-oriented model. It is a compact offline baseline, not a high-accuracy Mandarin recognizer; punctuation, inverse text normalization, and language detection are not provided.

## Runtime files

The downloader manifest has 13 runtime files totaling 68,292,189 bytes. The zero-byte `ivector/online_cmvn.conf` is part of the downloader manifest and SHA-256 verification; `config/service.json` lists the 12 non-empty files for the service readiness check.

- `am/final.mdl`: 15,901,896 bytes; SHA-256 `91eda2c04c4f599361cb92b0e5298ccdf6b3c7a1fa52bfcefcd2c4e07aa1c131`
- `conf/mfcc.conf`: 153 bytes; SHA-256 `6c326fea5741c2d78be12f76eb1b36ea2ace040da9e355e4cfe6bb80e5f7d5ab`
- `conf/model.conf`: 289 bytes; SHA-256 `468a8125c07530f96adcc219a0a5f993e8e0721ccf18acbd3169b77fc685fb9b`
- `graph/disambig_tid.int`: 234 bytes; SHA-256 `c9200318c2a265549ebfbea7e0176fa62e131e953abd140c9b0b39fe61e24015`
- `graph/Gr.fst`: 26,082,259 bytes; SHA-256 `46d41a9b1723abccdcb354d731a5b58d87c060100d88ada1a3e31220f52b0434`
- `graph/HCLr.fst`: 16,158,762 bytes; SHA-256 `798af0d9ba6f2d727747f58e1e7b2305f8618bc8ea7f6c51beecd8a2c965b965`
- `graph/phones/word_boundary.int`: 7,161 bytes; SHA-256 `11ca784b99f03188b451fb54714c2de3dd694e662a5f88e82df435c2789b9aec`
- `ivector/final.dubm`: 168,048 bytes; SHA-256 `e33276cbd548c0a03ae5812c98115940614997dff23a6d59968af6eaf7630ff8`
- `ivector/final.ie`: 9,927,287 bytes; SHA-256 `c39d46fbff04efb7baa9660ae7a728b0e2f35a4a1250b56ed3a599e26956df86`
- `ivector/final.mat`: 44,975 bytes; SHA-256 `42706d88818070ea0d0182b4d11367ba52a13b9a2be45630f60858a422109ada`
- `ivector/global_cmvn.stats`: 1,090 bytes; SHA-256 `b267dc89c1556fdd5bc358f0a480929da1743eeccfa06a67daf8db629ca336bb`
- `ivector/online_cmvn.conf`: 0 bytes; SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `ivector/splice.conf`: 35 bytes; SHA-256 `9f0c5f7c82d18eaf25d8bce470efa9f7741f88411fe428774bc0a9bb69a24756`

Optional repository files such as `README.md` and `LICENSE` are not required for inference and are not included in the 13-file runtime total. Weights live under `<data-root>/models/vosk-model-small-cn-0.22/` and are never committed to Git.

## Downloading and verifying

The standalone downloader is `scripts/download_models.py`; the repository root also has a beginner-friendly wrapper with the same options.

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py
python scripts\download_models.py --check --hash
python scripts\download_models.py --target "<model-dir>" --check --hash
```

Behavior:

- Default target is `<ASR_LAB_ROOT>/models/vosk-model-small-cn-0.22` (or the repository `data/models/...` directory when `ASR_LAB_ROOT` is unset).
- The default source is ModelScope repository `PassByYou888/vosk-model-small-cn-0.22`. The downloader tries the ModelScope SDK (`modelscope`) when it is installed and falls back to standard-library HTTPS; `--source https` forces the HTTPS path.
- File paths include nested directories and are URL-encoded segment by segment; `--check` without `--hash` validates exact file sizes only; `--check --hash` validates exact sizes and SHA-256 checksums for every manifest entry.
- Downloads are written through a `.part` temporary file and moved into place after the expected byte count is reached. Complete files are skipped on reruns.
- A successful verification prints `"ok": true`, `"hash_checked": true`, `"total_bytes": 68292189`, 13 file entries with `"ok": true`, and empty `"missing"` and `"bad"` arrays. The sanitized output from the release run is archived at `source-data/demo/model_check_20261223.json`.

## Using another local Vosk model directory

The backend contract expects the Vosk small Chinese 0.22 layout (`am`, `conf`, `graph`, `ivector`). To use a different local path for the same model, keep the 12 non-empty required files present and point `ASR_LAB_ROOT` to a data root whose `models/vosk-model-small-cn-0.22` directory contains them. Other languages or model sizes are not part of this single-model release.

## Licensing and redistribution

The model card lists Apache-2.0. The upstream model is distributed by Alpha Cephei through the Vosk model catalogue; the ModelScope mirror in this project is provided for convenient downloading. Review the upstream catalogue and the included license copy before redistributing weights. This repository does not commit or redistribute model weights.