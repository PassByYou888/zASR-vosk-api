# -*- coding: utf-8 -*-
"""Download vosk-model-small-cn-0.22 weights for zASR-vosk-api.

Default source: ModelScope repository ``PassByYou888/vosk-model-small-cn-0.22``.

Examples:
    python scripts/download_models.py
    python scripts/download_models.py --check
    python scripts/download_models.py --check --hash
    ASR_LAB_ROOT=/opt/asr-lab python scripts/download_models.py --target /opt/asr-lab/models/vosk-model-small-cn-0.22

The download is safe to re-run: complete files are skipped, partial downloads
resume through a ``.part`` file, and the final directory is verified against
the 13 Kaldi/Vosk model files the worker needs. Optional documentation files
(``README.md``, ``README``, ``LICENSE``) are downloaded when available.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)

# Runtime files loaded by vosk.Model(). Sizes and SHA-256 values were computed
# from the official vosk-model-small-cn-0.22 archive.
REQUIRED_FILES = {
    "am/final.mdl": (15_901_896, "91eda2c04c4f599361cb92b0e5298ccdf6b3c7a1fa52bfcefcd2c4e07aa1c131"),
    "conf/mfcc.conf": (153, "6c326fea5741c2d78be12f76eb1b36ea2ace040da9e355e4cfe6bb80e5f7d5ab"),
    "conf/model.conf": (289, "468a8125c07530f96adcc219a0a5f993e8e0721ccf18acbd3169b77fc685fb9b"),
    "graph/disambig_tid.int": (234, "c9200318c2a265549ebfbea7e0176fa62e131e953abd140c9b0b39fe61e24015"),
    "graph/Gr.fst": (26_082_259, "46d41a9b1723abccdcb354d731a5b58d87c060100d88ada1a3e31220f52b0434"),
    "graph/HCLr.fst": (16_158_762, "798af0d9ba6f2d727747f58e1e7b2305f8618bc8ea7f6c51beecd8a2c965b965"),
    "graph/phones/word_boundary.int": (7_161, "11ca784b99f03188b451fb54714c2de3dd694e662a5f88e82df435c2789b9aec"),
    "ivector/final.dubm": (168_048, "e33276cbd548c0a03ae5812c98115940614997dff23a6d59968af6eaf7630ff8"),
    "ivector/final.ie": (9_927_287, "c39d46fbff04efb7baa9660ae7a728b0e2f35a4a1250b56ed3a599e26956df86"),
    "ivector/final.mat": (44_975, "42706d88818070ea0d0182b4d11367ba52a13b9a2be45630f60858a422109ada"),
    "ivector/global_cmvn.stats": (1_090, "b267dc89c1556fdd5bc358f0a480929da1743eeccfa06a67daf8db629ca336bb"),
    "ivector/online_cmvn.conf": (0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
    "ivector/splice.conf": (35, "9f0c5f7c82d18eaf25d8bce470efa9f7741f88411fe428774bc0a9bb69a24756"),
}
OPTIONAL_FILES = ["README.md", "README", "LICENSE"]
DEFAULT_MS_REPO = "PassByYou888/vosk-model-small-cn-0.22"
MODELSCOPE_BASE = "https://www.modelscope.cn/models/{repo}/resolve/{revision}/{path}"


def default_target() -> str:
    lab = os.environ.get("ASR_LAB_ROOT")
    if lab:
        return os.path.join(os.path.abspath(lab), "models", "vosk-model-small-cn-0.22")
    return os.path.join(REPO_ROOT, "data", "models", "vosk-model-small-cn-0.22")


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_dir(target: str, check_hash: bool = False):
    """Return (ok, files_report, missing, bad, total_bytes)."""
    report = []
    missing = []
    bad = []
    total = 0
    for name, (expected_size, expected_sha) in REQUIRED_FILES.items():
        path = os.path.join(target, name.replace("/", os.sep))
        if not os.path.isfile(path):
            missing.append(name)
            report.append({"file": name, "bytes": 0, "ok": False})
            continue
        size = os.path.getsize(path)
        total += size
        ok = size == expected_size
        item = {"file": name, "bytes": size, "expected_bytes": expected_size, "ok": ok}
        if check_hash and ok:
            actual_sha = _sha256(path)
            item["sha256"] = actual_sha
            ok = actual_sha == expected_sha
            item["ok"] = ok
        if not ok:
            bad.append(name)
        report.append(item)
    return not missing and not bad, report, missing, bad, total


def _download_https(url: str, dest: str, timeout: float = 90.0) -> None:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    part = dest + ".part"
    have = os.path.getsize(part) if os.path.isfile(part) else 0
    headers = {"User-Agent": "zASR-vosk-api-downloader/1.0"}
    if have > 0:
        headers["Range"] = "bytes=%d-" % have
    req = urllib.request.Request(url, headers=headers)
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = getattr(resp, "status", 200)
        mode = "ab" if (have > 0 and status == 206) else "wb"
        if mode == "wb":
            have = 0
        with open(part, mode) as fh:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
                have += len(chunk)
    if os.path.getsize(part) < 0:
        raise RuntimeError("downloaded file is invalid: %s" % url)
    os.replace(part, dest)
    speed = (os.path.getsize(dest) / 1048576.0) / max(time.time() - t0, 0.001)
    print("  saved %s (%.1f KB, %.1f MB/s)" % (dest, os.path.getsize(dest) / 1024.0, speed))


def _download_modelscope_sdk(repo: str, revision: str, target: str, allow_patterns) -> None:
    from modelscope import snapshot_download  # noqa: WPS433

    os.makedirs(target, exist_ok=True)
    snapshot_download(repo, revision=revision, local_dir=target, allow_patterns=allow_patterns)


def _download_https_files(repo: str, revision: str, target: str, files) -> None:
    os.makedirs(target, exist_ok=True)
    for name in files:
        dest = os.path.join(target, name.replace("/", os.sep))
        if os.path.isfile(dest):
            if name in REQUIRED_FILES:
                if os.path.getsize(dest) == REQUIRED_FILES[name][0]:
                    print("  skip %s (%d bytes)" % (name, os.path.getsize(dest)))
                    continue
            else:
                print("  skip %s (%d bytes)" % (name, os.path.getsize(dest)))
                continue
        encoded = "/".join(urllib.parse.quote(part) for part in name.split("/"))
        url = MODELSCOPE_BASE.format(repo=repo, revision=urllib.parse.quote(revision), path=encoded)
        print("[download] %s" % name)
        _download_https(url, dest)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Download and verify vosk-model-small-cn-0.22 weights for zASR-vosk-api")
    ap.add_argument("--repo", default=DEFAULT_MS_REPO, help="override ModelScope repository id")
    ap.add_argument("--revision", default="master", help="branch or tag")
    ap.add_argument("--target", default=None, help="local model directory (default: ASR_LAB_ROOT/models/vosk-model-small-cn-0.22)")
    ap.add_argument("--check", action="store_true", help="verify local files only; do not download")
    ap.add_argument("--hash", action="store_true", help="with --check, also verify embedded SHA-256 hashes")
    ap.add_argument("--force", action="store_true", help="remove an existing target directory first")
    args = ap.parse_args(argv)

    target = os.path.abspath(args.target or default_target())
    if args.check:
        ok, report, missing, bad, total = verify_dir(target, check_hash=args.hash)
        print(
            json.dumps(
                {
                    "ok": ok,
                    "target": target,
                    "total_bytes": total,
                    "hash_checked": bool(args.hash),
                    "files": report,
                    "missing": missing,
                    "bad": bad,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0 if ok else 1

    if args.force and os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target, exist_ok=True)

    ok, _report, _missing, _bad, _total = verify_dir(target)
    if ok and not args.force:
        print("[ok] model already complete at %s (nothing to download)" % target)
        return 0

    required = list(REQUIRED_FILES)
    optional = [f for f in OPTIONAL_FILES if not os.path.isfile(os.path.join(target, f.replace("/", os.sep)))]
    files = required + optional
    print("[zASR-vosk-api] source=modelscope repo=%s revision=%s target=%s" % (args.repo, args.revision, target))

    sdk_done = False
    try:
        import modelscope  # noqa: F401,WPS433

        _download_modelscope_sdk(args.repo, args.revision, target, files)
        sdk_done = True
    except Exception as exc:  # noqa: BLE001
        print("[warn] ModelScope SDK download failed (%s: %s); falling back to HTTPS" % (type(exc).__name__, exc))
    if not sdk_done:
        _download_https_files(args.repo, args.revision, target, required)
        for name in optional:
            try:
                _download_https_files(args.repo, args.revision, target, [name])
            except Exception as exc:  # noqa: BLE001
                print("[warn] optional %s not downloaded: %s" % (name, exc))

    ok, report, missing, bad, total = verify_dir(target, check_hash=True)
    print(
        json.dumps(
            {
                "ok": ok,
                "target": target,
                "total_bytes": total,
                "hash_checked": True,
                "files": report,
                "missing": missing,
                "bad": bad,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())