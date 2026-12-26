# zASR-vosk-api

> **Z 系开源项目导航**：本项目属于 Z 系开源生态。项目入口 [zpascal.net/capabilities.html?cat=voice](https://zpascal.net/capabilities.html?cat=voice) · 能力与下载总览 [zpascal.net](https://zpascal.net/) · 桌面工作台 [Z-Studio](https://zpascal.net/zstudio.html) · 开源主页 [GitHub @PassByYou888](https://github.com/PassByYou888) · 问题反馈 [Issues](https://github.com/PassByYou888/zASR-vosk-api/issues)

> 中文版：[README.md](README.md) | English version: [README_en.md](README_en.md)

**单后端独立语音识别（ASR）项目：通过 `vosk-api` / Kaldi 运行 Vosk small Chinese 0.22 模型，封装为 LingoFuse 服务，并附带 Pascal 客户端与 CLI 演示、自适应 WebUI 与移动端网页演示、音频文件批量转写演示。**

zASR-vosk-api 是 zASR 系列中的 `vosk-api` 成员。每个 ASR 后端都独立发布为一个仓库，每个仓库只从本地权重离线加载一个模型后端。命名规则严格：`zTTS-<backend>` 只用于语音合成，`zASR-<backend>` 只用于语音识别。

本仓库只包含一个后端 `vosk-model-small-cn-0.22`：一个通过 Vosk Python 运行时驱动 Kaldi 的紧凑型离线普通话模型。权重不提交到 Git，而是另行从 ModelScope 镜像 `PassByYou888/vosk-model-small-cn-0.22` 下载。该模型只支持普通话：可接受的语言标签为 `auto` 与 `zh`，所有转写结果都报告 `language: zh`。

## 亮点

- **单模型 Python 服务**：`asr_lf_service.py` 在端点 `ipc:asr` 上暴露 LingoFuse App `ASR`，只注册一个模型 `vosk-model-small-cn-0.22`。适配器在 `src/zasr/workers/vosk_api.py`。
- **普通话离线识别**：`vosk.KaldiRecognizer` 解码 16 kHz 单声道 PCM16 音频，音频由 `soundfile` 加 `scipy.signal.resample_poly` 在本地生成。转写过程中不访问网络。
- **小型 CPU 模型**：13 个运行时文件共 68,292,189 字节（约 65 MB）。模型只在 CPU 上运行，`device=cpu`、`compute_type=int16`；不需要安装 PyTorch 或 CUDA。
- **词级时间与平均词置信度**：`SetWords(True)` 会在每个分段中返回词级 `start`、`end`、`conf` 与 `word` 条目。响应的 `confidence` 是 Vosk 词置信度的平均值（随附中文片段为 0.9156，在桌面 WebUI 运行中显示为 92.2%）。由于模型只支持普通话，`language_probability` 保持 0.0。
- **无标点、无 ITN 的纯文本**：模型输出以空格分隔的中文词；服务保持 `raw_text` 不变，构建 `text` 时只移除相邻汉字之间的空白，保留拉丁单词或数字旁边的空格。`use_itn` 为 API 兼容而接受，但不做逆文本归一化；响应报告 `itn: false` 并回显 `requested_itn`。
- **无情感或事件标签**：`emotion` 与 `event` 为空字符串，`tags` 为空列表，与其他 zASR 后端保持相同的响应结构。
- **独立模型下载器**：`scripts/download_models.py` 从 ModelScope（`PassByYou888/vosk-model-small-cn-0.22`）下载 13 个文件（可回退 HTTPS），并在 `--check --hash` 时校验精确大小与 SHA-256 校验和。
- **Pascal 客户端与 CLI 演示（1700）**：`clients/pascal/` 包含共享的 ASR 客户端单元；`demos/pascal/_1700_ZASR_vosk_api_CLI/zasr_demo_cli.lpr` 是单后端 10 项自检，可用 FPC 3.2.2 构建，并按 Delphi 兼容方式编写。
- **自适应 WebUI 与移动端网页演示（1701）**：在桌面或手机浏览器上传音频片段或使用内置中文样例。请求经 LingoFuse HTTP Bridge（`POST /ASR/asr.transcribe`）转发到常驻的 `ipc:asr` 服务。
- **音频文件批量演示（1702）**：转写单个文件或整个文件夹，写出 `batch_report.json` 与 `batch_report.md`。
- **对新手友好的默认值**：提供 `ASR_SERVICE_PYTHON` 时服务用它启动控制 Python；报告就绪前会检查每个必需的模型文件；对不支持的语言、缺失音频和未知模型给出清晰的错误码。

## 本次发布已验证的结果

- **模型校验**：`scripts/download_models.py --check --hash` 报告 `ok: true`、`hash_checked: true`，13/13 文件存在，共 68,292,189 字节，`missing: []`、`bad: []`。证据：`source-data/demo/model_check_20261223.json`。
- **CPU 上用中文样例的单次服务自检**：`ok: true`；5.622 秒片段在新进程首次调用时用 4.866 秒得到 `开放时间早上九点至下午五点`（RTF 0.8656，设备 `cpu`，计算类型 `int16`，平均词置信度 0.9156）。证据：`source-data/demo/selftest_cpu_zh_20261223.json`。
- **Windows x64 CPU 上的 Pascal CLI**：`RESULT: 10/10 PASS`，退出码 0。中文样例在 4.963 秒内转写完成（RTF 0.883，设备 `cpu`，`lang=zh`，`compute_type=int16`）。证据：`source-data/demo/_1700_ZASR_vosk_api_CLI_result_cpu.json` 与 `_1700_ZASR_vosk_api_CLI_run_cpu.log`。
- **CPU 上经 HTTP Bridge 的 WebUI**：内置中文样例在桌面 WebUI 中 3.12 秒转写完成（RTF 0.556，平均词置信度 92.2%）；移动端布局 3.05 秒完成（RTF 0.542，平均词置信度 92.0%）。两者都返回 `开放时间早上九点至下午五点`。截图见本 README 末尾。
- **CPU 上的文件批量演示**：1/1 文件成功（`zh.mp3`）；5.62 秒音频用了 3.22 秒推理（RTF 0.573，实际耗时 3.56 秒）。证据：`source-data/demo/batch_cpu_20261223.json`、`.md` 与 `.log`。

## CPU 与 GPU

- **CPU**：装好 `requirements/model.txt` 中的包即可使用，无需安装 PyTorch。验证路径使用 Python 3.12.10、vosk 0.3.45、NumPy 2.5.5、SciPy 1.18.1 与 python-soundfile 0.14.0，`device=cpu`、`compute_type=int16`。验证机上预热后的 WebUI 与批量调用达到 RTF 0.54 至 0.57；新进程首次调用需要几秒钟加载模型。
- **GPU**：本次发布不支持。Vosk Python wheel 与小型中文模型在 CPU 上运行；`ASR_PROVIDER` 与配置中的 `provider` 不提供 CUDA 路径。
- **输出特征**：Vosk 返回以小写词元、空格分隔的文本，不添加标点也不做逆文本归一化。服务保留 `raw_text`，只为 `text` 移除相邻 CJK 字符之间的空格。逐词时间戳与逐词置信度可在 `segments[].words` 中获得。

## Python 依赖

本项目把轻量的控制进程与 worker 环境分开。控制进程与 worker 按设计使用不同的 Python 安装。

1. **控制服务与工具**：`asr_lf_service.py` 与 `src/zasr/` 只用 Python 标准库加随仓的 `vendor/lingofuse` Python 绑定。建议 Python 3.10 或更高；本次发布控制进程用的是 Python 3.14.7。WebUI 代理与文件批量客户端也只用标准库。
2. **Worker 环境**：`src/zasr/workers/vosk_api.py` 运行在独立虚拟环境 `<data-root>/envs/vosk` 中。安装 `requirements/model.txt`：`vosk`、`numpy`、`scipy`、`soundfile`。本次发布使用 Python 3.12.10、vosk 0.3.45、numpy 2.5.5、scipy 1.18.1 与 soundfile 0.14.0。不需要 PyTorch、CUDA 工具包或 C++ 编译器。
3. **HTTP Bridge 与可选下载辅助**：`vendor/lingofuse/bridge.py` 需要 Flask。需要 WebUI 或批量演示时，把 `requirements/service.txt` 安装到控制 Python：其中包含 `flask>=3.0`、`requests>=2.31` 与 `modelscope>=1.20.0`。对下载器而言 `requests` 与 `modelscope` 是可选的，因为它可以回退到标准库 HTTPS。

### 在 Windows 上安装 worker

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python -m venv "$env:ASR_LAB_ROOT\envs\vosk"
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install --upgrade pip
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install -r requirements\model.txt
```

### 在 Linux 或 macOS 上安装 worker

```bash
export ASR_LAB_ROOT="<path-to-data-root>"
python3 -m venv "$ASR_LAB_ROOT/envs/vosk"
"$ASR_LAB_ROOT/envs/vosk/bin/python" -m pip install --upgrade pip
"$ASR_LAB_ROOT/envs/vosk/bin/python" -m pip install -r requirements/model.txt
```

服务从 `config/service.json` 解析 worker 解释器（`${ASR_LAB_ROOT}/envs/vosk/Scripts/python.exe`），Windows 路径不存在时回退到 Linux 路径 `${ASR_LAB_ROOT}/envs/vosk/bin/python`。完整依赖说明与故障排查见 `docs/DEPENDENCIES.md`。

## 模型下载与校验

- **默认 ModelScope 仓库**：https://www.modelscope.cn/models/PassByYou888/vosk-model-small-cn-0.22
- **上游运行时项目**：Alpha Cephei 的 `vosk-api`，https://github.com/alphacep/vosk-api （Apache-2.0）。
- **模型目录**：https://alphacephei.com/vosk/models （Vosk small Chinese 0.22 模型卡标注 Apache-2.0；目录报告其在 speechio_02 上 CER 23.54%、在 speechio_06 上 38.29%，因此这个紧凑模型面向轻量离线场景，而非高精度听写）。
- **必需运行时文件**：`am/`、`conf/`、`graph/` 与 `ivector/` 下的 13 个 Kaldi/Vosk 文件。必需总计 68,292,189 字节。零字节的 `ivector/online_cmvn.conf` 包含在下载清单与校验和中；服务就绪检查列出 `config/service.json` 中的 12 个非空文件。
- **模型仓库中的可选文件**：`README.md` 与 `LICENSE`，运行推理不需要它们。
- **下载位置**：`<data-root>/models/vosk-model-small-cn-0.22/`。权重绝不提交到 Git。

```powershell
$env:ASR_LAB_ROOT = "<path-to-data-root>"
python scripts\download_models.py                  # 优先 ModelScope，失败回退 HTTPS
python scripts\download_models.py --check --hash   # 仅校验本地文件与 SHA-256
python scripts\download_models.py --target "<model-dir>" --check --hash
```

预期校验输出：`ok: true`、`hash_checked: true`，13 个运行时文件均为 `ok: true`，`total_bytes` 等于 68292189，`missing` 与 `bad` 列表为空。下载器会跳过完整文件、通过 `.part` 文件续传，并对清单中每一项校验精确大小与 SHA-256。见 `docs/MODELS.md`。

## 快速开始（Windows x64）

### 1. 准备数据根目录与模型

```powershell
cd <repository>
$env:ASR_LAB_ROOT = (Join-Path (Get-Location) 'data')
python scripts\download_models.py --check --hash
```

如果校验失败，去掉 `--check` 运行 `python scripts\download_models.py`。数据根目录包含三个子文件夹：`envs\vosk`（worker 解释器）、`models\vosk-model-small-cn-0.22`（权重）与 `out`（服务临时输出）。

### 2. 安装 worker 与 bridge 依赖

```powershell
python -m venv "$env:ASR_LAB_ROOT\envs\vosk"
& "$env:ASR_LAB_ROOT\envs\vosk\Scripts\python.exe" -m pip install -r requirements\model.txt
python -m pip install -r requirements\service.txt
```

### 3. 运行单次自检

```powershell
python -X utf8 asr_lf_service.py --selftest --audio samples\zh.mp3 --language zh
```

或者使用辅助脚本：

```powershell
powershell -ExecutionPolicy Bypass -File scripts\run_selftest.ps1 -LabRoot $env:ASR_LAB_ROOT -Audio samples\zh.mp3 -Language zh
```

运行成功会打印带 `"ok": true` 与转写文本 `开放时间早上九点至下午五点` 的 JSON。首次调用需要加载模型，较慢的机器请预留最多 300 秒。

### 4. 启动常驻服务

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -LabRoot $env:ASR_LAB_ROOT
powershell -ExecutionPolicy Bypass -File scripts\start_service.ps1 -Stop
```

如果 LingoFuse 原生 DLL 不在 `deploy\` 中，先运行 `scripts\fetch_runtime.ps1 -Source "<lingofuse>\Binary"`。原生 DLL 与可执行文件不存入 Git。

### 5. 构建并运行 Pascal CLI 演示

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_pascal_demo.ps1 `
  -Fpc "<path-to-fpc.exe>" `
  -ZCoreDir "<path-to-Z.Core.pas-folder>" `
  -LingoFusePascalDir "<path-to-lingofuse-import-folder>"
.\demos\pascal\Binary\_1700_ZASR_vosk_api_CLI.exe --auto
```

构建会把 `deploy\` 中的 4 个 LingoFuse 运行时 DLL 复制到可执行文件旁边。`--auto` 会启动服务、执行 10 项检查并停止服务。加 `--keep-service` 可保留常驻服务。用 `--transcribe --audio=<path> --language=<code>` 做单次自定义转写。运行 `--help` 或查看 `docs/DEMOS.md` 了解全部选项。

### 6. 运行 WebUI 与移动端网页演示

```powershell
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1
# 本机：http://127.0.0.1:8092/     同一局域网手机：http://<host-ip>:8092/
powershell -ExecutionPolicy Bypass -File demos\web\_1701_ZASR_vosk_api_WebUI\start_web_demo.ps1 -Stop
```

脚本启动三个组件：`ipc:asr` 上的 `asr_lf_service.py`、`127.0.0.1:8082` 上的 LingoFuse HTTP Bridge、端口 8092 上的 WebUI 代理。打开 `/?demo=zh` 会自动选中并运行内置中文样例。因为本仓库只提供一个普通话模型，WebUI 也只有一个内置样例。

### 7. 运行音频文件批量演示

```powershell
python -X utf8 demos\file_batch\_1702_ZASR_vosk_api_FileReader\transcribe_files.py --input samples --out-dir out_batch --language auto
```

批量演示需要 `127.0.0.1:8082` 上的 HTTP Bridge（由 WebUI 脚本启动），也可用 `--bridge` 指定地址。它接受单个音频文件或文件夹，并写出 JSON 报告与 Markdown 报告。

## 快速开始（Linux / macOS）

Python 服务、worker、下载器、WebUI 代理与批量客户端都是可移植的。随附 shell 辅助脚本：

```bash
export ASR_LAB_ROOT="$HOME/asr-lab"
python3 scripts/download_models.py
# 先在 $ASR_LAB_ROOT/envs/vosk 创建 worker 环境。
# 先把 liblingofuse.so 及其依赖库复制到 deploy/。
bash scripts/run_selftest.sh --audio samples/zh.mp3 --language auto
bash scripts/start_service.sh
bash demos/web/_1701_ZASR_vosk_api_WebUI/start_web_demo.sh
bash demos/web/_1701_ZASR_vosk_api_WebUI/start_web_demo.sh --stop
```

本次发布未验证 Linux 与 macOS 的运行时行为。确切测试范围见 `PLATFORM_COMPATIBILITY.md`。

## 架构

```mermaid
flowchart LR
  P["Pascal CLI 1700"] -->|"LingoFuse ipc:asr (App ASR)"| S["asr_lf_service.py (Python 控制进程)"]
  W["WebUI 1701 (桌面 / 手机浏览器)"] --> H["serve_web_demo.py :8092"]
  F["文件批量 1702 (transcribe_files.py)"] -->|"POST /ASR/asr.transcribe"| B["LingoFuse HTTP Bridge :8082"]
  H -->|"POST /ASR/asr.transcribe"| B
  B --> S
  S --> C["worker vosk_api.py (envs/vosk + vosk-api KaldiRecognizer，CPU int16)"]
  C --> D["models/vosk-model-small-cn-0.22 (13 个 Kaldi 文件，68 MB)"]
  C --> O["UTF-8 JSON 转写结果、zh 语言、逐词时间/置信度、分段、RTF"]
```

## 仓库结构

- `asr_lf_service.py`：服务入口（`--info`、`--models`、`--selftest --audio`、常驻服务）。
- `src/zasr/`：服务配置、协议、worker 管理、LingoFuse 传输，以及唯一的 worker `workers/vosk_api.py`。
- `config/service.json`：`vosk-model-small-cn-0.22` 的服务配置；`device` 为 `cpu`，语言列表为 `["auto", "zh"]`，备注说明了只支持普通话的行为。
- `scripts/download_models.py`：模型下载器与校验器。
- `requirements/model.txt`：worker 依赖。`requirements/service.txt`：HTTP Bridge 与可选下载辅助。
- `vendor/lingofuse/`：随仓的 LingoFuse Python 绑定与 HTTP Bridge（MIT）。
- `clients/pascal/`：Pascal 客户端单元（`ASR.Types.pas`、`ASR.Json.pas`、`ASR.Protocol.pas`、`ASR.Client.pas`、`ASR.Service.Manager.pas`、`ASR.ShellRunner.pas` 及 LingoFuse 绑定）。`ASR.ShellRunner.pas` 是兼容 FPC 的本地副本，修正了 UTF-8 到 UTF-16 的命令行转换。
- `demos/pascal/_1700_ZASR_vosk_api_CLI/`：Pascal CLI 演示源码；构建产物输出到 `demos/pascal/Binary/`，被 Git 忽略。
- `demos/web/_1701_ZASR_vosk_api_WebUI/`：自适应 WebUI 与移动端网页演示（`index.html`、`serve_web_demo.py`、Windows 与 Unix 启动脚本）。
- `demos/file_batch/_1702_ZASR_vosk_api_FileReader/`：音频文件批量转写演示（`transcribe_files.py`）。
- `demos/screenshots/`：真实运行的 JPG 截图，嵌在本 README 末尾。
- `samples/`：内置中文音频样例（`zh.mp3`）。
- `source-data/demo/`：CPU 检查、批量报告与模型校验的脱敏真实运行证据。
- `scripts/`：模型下载、运行时获取、服务启动、自检、Pascal 构建与 Unix shell 辅助脚本。
- `docs/`：依赖、模型、演示、构建/运行与 API 文档。
- `LICENSES/`、`THIRD_PARTY_NOTICES.md`、`LICENSE`：许可与第三方声明。

## 服务行为与限制

- **LingoFuse API**：`asr.info`、`asr.health`、`asr.list_models`、`asr.list_languages`、`asr.transcribe`、`asr.ping`、`asr.bye`、`asr.shutdown`。完整请求与响应字段见 `docs/API.md`。
- **支持的音频**：WAV、MP3、FLAC、OGG 等 `libsndfile` 支持的格式由 `soundfile` 在本地解码；`scipy.signal.resample_poly` 重采样为 16 kHz 单声道 PCM16。AAC、M4A、WMA 与 WebM 会通过控制服务的扩展名检查，但除非安装了合适的后端，不保证能解码。16 kHz 单声道 WAV 是最稳妥的输入。
- **音频大小**：服务接受最大 256 MB 的文件；WebUI 上传代理接受最大 128 MB。
- **长音频**：worker 以 4,000 采样点为块把整段音频流式送入同一个识别器，并返回合并后的转写结果及各分段逐词时间。交互演示请保持片段较短（几十秒以内），让浏览器只需等待数秒。
- **语言**：模型只支持普通话。请求可传 `auto` 或 `zh`；`cn`、`chinese`、`mandarin`、`zh-cn`、`detect` 等别名会被归一化。其他值返回 `LANGUAGE_UNSUPPORTED`。响应中的 `language` 始终为 `zh`，`requested_language` 回显归一化后的请求。
- **文本风格与 ITN**：Vosk 的原始输出是以空格分隔的词元，例如 `开放 时间 早上 九点 至 下午 五点`。`raw_text` 保留这一形式；`text` 只移除相邻 CJK 字符之间的空白，得到 `开放时间早上九点至下午五点`，拉丁单词或数字旁边的空格保留。Vosk 不返回标点也不做 ITN；`use_itn` 为兼容而接受，`itn` 为 `false`，`requested_itn` 回显调用方传入的值。
- **置信度与逐词计时**：当 Vosk 返回词条目时，每个分段携带 `words`，含 `word`、`start`、`end` 与 `conf`。`confidence` 是所有词置信度的平均值，保留四位小数（自检与 CLI 运行中随附片段为 0.9156；WebUI 运行显示 92.2% 与 92.0%）。若未返回词条目，`confidence` 为 0.0。由于模型没有语言检测器，`language_probability` 为 0.0。
- **情感与事件字段**：Vosk 不报告语音情感或音频事件标签。`emotion` 与 `event` 为空字符串，`tags` 为 `[]`，`segments` 只包含转写片段、起止时间与词条目。
- **网络**：安装权重后转写完全离线。下载器与 WebUI 服务器只在 localhost 上监听，除非用户为了手机演示把 WebUI 开放到局域网。

## 文档

- `docs/DEPENDENCIES.md`：Python 版本、包列表、CPU 配置与故障排查。
- `docs/MODELS.md`：模型仓库、文件、大小、校验和、下载、校验与许可。
- `docs/DEMOS.md`：演示 1700、1701、1702 的启动与验证。
- `docs/BUILD_AND_RUN.md`：从零构建、启动服务与编译 Pascal 演示。
- `docs/API.md`：LingoFuse API、错误码以及 HTTP Bridge / WebUI 路由。
- `PLATFORM_COMPATIBILITY.md`：已验证的平台与编译器范围。
- `demos/pascal/LEDGER.md`：演示编号与归属台账。

## 许可

- 本仓库原创代码与文档：Apache-2.0，见 `LICENSE`。
- 第三方依赖与模型条款：见 `THIRD_PARTY_NOTICES.md` 与 `LICENSES/`。
- 模型权重：`vosk-model-small-cn-0.22` 在 Vosk 模型目录中标为 Apache-2.0。`vosk-api`：Apache-2.0；NumPy：BSD-3-Clause；SciPy：BSD-3-Clause；python-soundfile：BSD-3-Clause；libsndfile：LGPL-2.1；LingoFuse：MIT；Flask：BSD-3-Clause。

## 演示截图

### 1700 · Pascal CLI 自检（`10/10 PASS`, CPU INT16)

![Pascal CLI 10/10 全部通过](demos/screenshots/1700_pascal_cli.jpg)

### 1701 · WebUI 桌面端 （LingoFuse HTTP Bridge 转发至 ipc:asr，CPU INT16）

![WebUI 桌面端](demos/screenshots/1701_webui_desktop.jpg)

### 1701 · WebUI 窄屏 / 移动端布局

![WebUI 移动端](demos/screenshots/1701_webui_mobile.jpg)

### 1702 · 音频文件批量转写演示（1/1 个中文文件，CPU INT16）

![文件批量演示](demos/screenshots/1702_file_batch.jpg)

## 授权与法律风险自评清单

> 本清单为工程自评，不构成法律意见，也不构成权利无瑕疵担保；使用或分发前请阅读根 `LICENSE`、`THIRD_PARTY_NOTICES.md` 与 `LICENSES/`。

- **根许可**：Apache-2.0（见根目录 `LICENSE`）；第三方组件保留其原许可。
- **源码再分发**：保留根 `LICENSE`、版权声明、源文件头归属与第三方许可提示；修改第三方文件须保留原声明并注明修改。
- **二进制与模型分发**：随包附带本仓库的许可与第三方声明；若 Release 附件包含第三方库/模型，按上游要求附带其许可全文与归属。
- **商业/闭源分发**：逐项核对根许可与每个第三方许可的署名、源码提供、专利与再分发义务。
- **专利与标准**：如涉及编解码、算法、模型或行业标准，仓库许可不授予专利许可，商业分发前自行做 FTO/专利评估。
- **无担保**：软件按“现状”提供，不附带适销性、特定用途适用性或不侵权担保，使用风险自担。
- **结论**：如不能接受上述任一残余风险，请先替换相关组件、取得授权或停止使用/分发。

<!-- ZMODELS:START -->
## 可用大模型（ModelScope PassByYou888）

本项目的本地大模型由 [PassByYou888](https://www.modelscope.cn/organization/PassByYou888) 托管在 ModelScope，共 15 个适用模型；每个模型在本项目中的作用、原始发源地（上游）、许可与下载命令见 [MODELS.md](MODELS.md)，网站存档见 [zpascal.net/models.html](https://zpascal.net/models.html)。

适用模型：`campplus-3dspeaker-16k`、`frcrn-ans-cirm-16k`、`emotion2vec-plus-large`、`zipformer-audio-tagging`、`dolphin-cn-dialect-base`、`dolphin-small`、`tele-speech-asr1.0-base`、`seaco-paraformer-large`、`belle-whisper-large-v3-turbo-zh-ct2`、`glm-asr-nano-2512`、`dolphin-cn-dialect-small`、`chinese-wav2vec2-base`、`speech-eres2netv2-sv-zh-cn-16k`、`speech-campplus-speaker-diarization-common`、`tele-speech-asr1.0-large-kespeech`
<!-- ZMODELS:END -->
