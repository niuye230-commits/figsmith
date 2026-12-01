# FigSmith

**面向科研人员的跨平台、零外部 API Key 学术配图 Agent Skill —— 从论文方法论出发，按需直出原生可编辑 PowerPoint（`.pptx`）、Figma 或出版级 SVG/PNG。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](pyproject.toml)
[![Agent Skills Standard](https://img.shields.io/badge/Agent%20Skills-agentskills.io-purple.svg)](skills/figsmith/SKILL.md)
[![Built-in Style Cards](https://img.shields.io/badge/Visual%20Gene%20Cards-42%20CV%2FML-teal.svg)](skills/figsmith/registries/manifest.json)
[![在线积木图鉴](https://img.shields.io/badge/在线交互图鉴-46%20个%20SVG%20积木-2563eb.svg)](https://niuye230-commits.github.io/figsmith/)

[English](README.md) | [简体中文](README_CN.md)

---

## 为什么做 FigSmith？

市面上大多数 AI 科研画图工具，要么需要你额外充值配置 `OPENAI_API_KEY` / `GOOGLE_API_KEY`，要么吐出一张文字拼错、公式粘连、审稿人让改一个字母就得重画的扁平 PNG。

**FigSmith** 从第一天起就坚持 **订阅原生（Subscription-Native）** 与 **原生可编辑优先（Editable-First）**：

- **零外部 API Key**：直接复用你已经订阅的 **Antigravity**、**OpenAI Codex** 或 **Claude Code**，由当前宿主大模型担任规划师、美学审校与视觉质检员，零额外账单。
- **内置 42 份高质量视觉基因卡 + 46 个模块化 SVG 积木（全库 < 1.5 MB，离线可用）**：含 **12 份经典 CV/ML 架构原型** + **30 份 CVPR/ICCV 2025 顶会视觉基因卡**，并默认打包安装 **[`figbricks`](skills/figbricks/SKILL.md) 模块化组件库**（**32 个 Layer-1 原子积木 + 14 个 Layer-2 组合配方**，缺口模块自动沉淀至 `~/.cache/figsmith/user_bricks/` 用户叠加层）。
- **按需单格式输出（不浪费算力）**：在蓝图确认阶段由你自由勾选只要 **`PPTX`**、**`Figma`** 还是 **`图片（SVG+PNG）`**，绝不默认强行三端全出。
- **真正的跨平台原生可编辑（macOS / Linux / Windows 全兼容）**：
  - **跨平台原生 `.pptx`**：卡片框、虚线分区、文本框（强制 `<a:noAutofit/>` 防缩字）、公式上下标 `runs` 与直线箭头编译为 PowerPoint 原生 DrawingML 形状；复杂矢量图通过微软官方 `[MS-ODRAWXML]` **`asvg:svgBlip`** 无损内嵌原始 SVG + 3× PNG 兜底——**彻底告别 Windows/COM 依赖**。
  - **Figma 原生矢量画布**：统一中间表示 `scene.json` (v1) 100% 兼容开源 [`paper-figure-to-figma`](https://github.com/sidiangongyuan/paper-figure-to-figma) 与官方 `figma-use` MCP。
  - **出版级 SVG 与高清 PNG**：独立无外链 SVG（自动隔离内部渐变 ID）+ 双尺度视觉自检闭环。

---

## 原创端到端示范案例（全部由 `scene.json` 直接编译）

### 1. CVPR 双栏风格 — 稀疏跨尺度查询目标检测器
> 采用基因卡：`cvf_det_001` · 源码与成品：[blueprint.md](examples/cv_query_detector/blueprint.md) · [scene.json](examples/cv_query_detector/scene.json) · [figure.svg](examples/cv_query_detector/figure.svg) · [figure.pptx](examples/cv_query_detector/figure.pptx)

![CVPR 目标检测架构图示例](examples/cv_query_detector/preview.png)

### 2. NeurIPS 通栏风格 — 两阶段 SFT 与 DPO 偏好对齐协议
> 采用基因卡：`nips_train_002` · 源码与成品：[blueprint.md](examples/ml_rlhf_protocol/blueprint.md) · [scene.json](examples/ml_rlhf_protocol/scene.json) · [figure.svg](examples/ml_rlhf_protocol/figure.svg) · [figure.pptx](examples/ml_rlhf_protocol/figure.pptx)

![NeurIPS SFT 与 DPO 对齐协议示例](examples/ml_rlhf_protocol/preview.png)

### 3. 内置 `figbricks` 模块化 SVG 组件库（46 个通用积木）
> **在线交互式积木图鉴**：**[https://niuye230-commits.github.io/figsmith/](https://niuye230-commits.github.io/figsmith/)**（支持关键词检索、5 套学术主题实时换肤、一键复制/下载 SVG）
>
> **32 个 Layer-1 原子原语 + 14 个 Layer-2 组合配方**：[模块手册 (`CATALOG.md`)](CATALOG.md) · [静态总览图](docs/catalog_preview.png) · [本地离线网页](docs/index.html)
>
> 当参考图或新论文架构出现库中暂未收录的通用原语时，可自动沉淀到用户叠加层 `~/.cache/figsmith/user_bricks/`，升级技能不丢自建积木。

---

## 60 秒安装教程

### 第一步：克隆仓库

```bash
git clone https://github.com/niuye230-commits/figsmith.git
cd figsmith
```

### 第二步：一键安装到你的 AI 宿主（零依赖，纯 Python 标准库）

安装器绝不会覆盖或触碰你原有的其他 Skill：

```bash
# 1. 先预演确认安装路径（dry-run 不修改任何文件）
python3 installers/install.py --target auto --scope global --dry-run

# 2. 自动探测本机已安装的宿主（Antigravity / Codex / Claude Code）并一键全局安装 figsmith + figbricks 套件
python3 installers/install.py --target auto --scope global

# 可选：也可以按需只安装其中任意一个 Skill
python3 installers/install.py --target auto --scope global --skill figsmith   # 或 --without-bricks
python3 installers/install.py --target auto --scope global --skill figbricks

# 或者指定单个宿主安装：
python3 installers/install.py --target antigravity --scope global
python3 installers/install.py --target codex --scope global
python3 installers/install.py --target claude --scope global

# 或者只安装到某篇论文的项目目录中（项目级）：
python3 installers/install.py --target all --scope project --project-dir /你的论文目录
```

> 仓库目录完全遵循 `agentskills.io` 开放标准（`skills/figsmith/SKILL.md`），同样支持 `npx skills add niuye230-commits/figsmith` 分发。

### 第三步：可选 Python 渲染环境（用于导出 `.pptx` 与 PNG 视觉自检）

检索（`search_refs.py`）、静态校验（`validate_scene.py`）和 SVG 编译（`scene_to_svg.py`）均只依赖系统自带 `python3`。

如需导出 **原生 `.pptx`** 及运行 **本地 PNG 视觉自检**：
- **最省心方式**：本机装有 [`uv`](https://docs.astral.sh/uv/) 时，Agent 会自动通过 `uv run --with python-pptx --with resvg-py --with Pillow --with lxml` 零配置按需运行，无需污染全局 Python；
- **或手动建一次虚拟环境**：
  ```bash
  uv sync --extra render
  # 或：pip install -e ".[render]"
  ```

| 宿主客户端 | 全局安装路径 | 项目级路径 | 对话唤起方式 |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/figsmith` | `.agents/skills/figsmith` | 对话中直接提及 `figsmith` |
| **OpenAI Codex** | `~/.codex/skills/figsmith` | `.agents/skills/figsmith` | 输入 `$figsmith` 或直接描述配图需求 |
| **Claude Code** | `~/.claude/skills/figsmith` | `.claude/skills/figsmith` | 输入 `/figsmith` 或直接描述配图需求 |

---

## 新手使用教程（直接复制以下话术）

安装完成后，在 **Antigravity**、**Codex** 或 **Claude Code** 中新开对话（推荐在你的论文目录下），直接复制改写以下任一指令即可：

### 场景 1：论文方法论 → 只导出原生可编辑 `.pptx`（最推荐）
> *“用 `figsmith` 为我下面这段方法论设计一张 **CVPR 双栏架构总览图**。先帮我检索最匹配的检测/分割基因卡并给出文本蓝图确认，确认后**只导出原生可编辑的 `.pptx`**，并做好双尺度视觉自检。*
> *[粘贴你的 Method 段落 / 核心公式 / 张量维度]”*

### 场景 2：融合两张内置基因卡 → 直接写入 Figma 画布
> *“用 `figsmith`，融合 `cvf25_det_04`（MI-DETR 的上下主干+解码器放大骨架）和 `cvf25_seg_02`（OmniSAM 的配色与 Frozen/Trainable 图例）来画我论文的 Figure 2。蓝图确认后**只写入 Figma**。”*

### 场景 3：只要出版级高清图片（SVG + 高分 PNG）
> *“用 `figsmith` 画一张 **NeurIPS 通栏的两阶段训练对齐流程图**，蓝图确认后**只导出 `.svg` 和 2× `.png`**（不需要 PPT 和 Figma）。”*

### 场景 4：遇到喜欢的顶会配图，收纳进你的个人参考库（Mode 1）
> *(直接把论文截图拖进对话框)*
> *“用 `figsmith` 模式 1 把这张参考图拆解成四维视觉基因卡，存入我的本地参考库（`~/.cache/figsmith/`），方便我后面复用它的骨架和配色。”*

### 场景 5：先看 2~3 套概念构图提案再定稿（Antigravity / Codex 专属加分项）
> *“用 `figsmith` 设计这张图。蓝图确认后，先帮我出 **2 张概念构图提案**供我挑布局，选中后再编译成 100% 可编辑的 `.pptx`。”*
> *(注：在无原生生图模型的 **Claude Code** 下，FigSmith 会零报错静默跳过位图阶段，直接走蓝图 → 纯矢量直出通道。)*

---

## 工作流拆解（每一步你会看到什么）

```mermaid
flowchart LR
    Input["论文方法论 / 参考图"] --> Retrieve["Mode 2 参考检索<br/>search_refs.py (L0) -> Top 1–2 基因卡"]
    Retrieve --> Blueprint["Mode 3 蓝图门禁<br/>核验论文符号 + 选择单一导出格式"]
    Blueprint --> Route{"运行时宿主能力探针"}
    Route -->|"Antigravity / Codex<br/>（可选构图探索）"| Raster["2–3 张概念提案图<br/>generate_image / $imagegen"]
    Route -->|"Claude Code 或<br/>直接出矢量"| SceneIR["统一中间表示 Scene IR v1<br/>scene.json + validate_scene.py"]
    Raster --> SceneIR
    SceneIR -->|"选 PPTX"| PPTX["scene_to_pptx.py<br/>DrawingML + asvg:svgBlip"]
    SceneIR -->|"选 Figma"| Figma["paper-figure-to-figma<br/>+ figma-use MCP"]
    SceneIR -->|"选图片"| SVG["scene_to_svg.py<br/>+ resvg-py 高分 PNG"]
    PPTX --> Critic["双尺度视觉自检 Visual Critic<br/>整图 + 局部放大裁切（≤3 轮）"]
    Figma --> Critic
    SVG --> Critic
```

1. **L0–L2 极省 Token 检索**：Agent 先运行 `scripts/search_refs.py` 在本地过滤出 Top-5，再只读最契合的 1~2 份 `specs/*.md`（每份 ~350 tokens），绝不把上百条 JSON 塞进上下文。
2. **强制蓝图门禁（Blueprint Gate）**：动笔前必须先给你一份纯文字蓝图——逐项核验你的论文符号、损失函数、维度标注（绝不编造实验数字），并请你拍板**只导出哪种格式**（`PPTX` / `Figma` / `Image`）。
3. **统一 `scene.json` + 静态溢出预检**：编写标准 `scene.json`（100% 兼容 `paper-figure-to-figma` v1），运行 `validate_scene.py` 提前拦截非法 SVG 标签、上下标越界以及中英文跨平台文字溢出（预留 ≥12% 安全裕度）。
4. **按需导出 + 双尺度视觉自检**：仅运行你选定的导出器；随后通过 `render_preview.py` + `crop_regions.py` 生成整图与 2~4 张局部放大图，由宿主大模型亲自读图核查文字截断、箭头方向与排版平衡（最多 3 轮自动修补），成品输出至当前工作区的 `local-outputs/<project-id>/`。

---

## 内置 42 份视觉基因卡一览

每份基因卡均为 MIT 协议的原创四维分析文本（**功能作用 · 布局骨架 · 真实采样 Hex 色板与排版 · 核心图元词汇表**）：

| 索引源 | 数量 | 覆盖方向 |
| :--- | :---: | :--- |
| `cvf` (`specs/cvf_*.md`) | 6 | 经典 CVPR/ICCV 原型：查询检测、编解码分割、VLM 对齐、3D BEV、单栏微模块放大、定性 ROI 对比网格 |
| `neurips` (`specs/nips_*.md`) | 6 | 经典 NeurIPS/ICML 原型：Transformer/SSM 模块、SFT/RLHF 训练协议、扩散/流匹配轨迹、Agent 闭环、表征几何、Benchmark 漏斗 |
| `cvf_2025` (`specs/cvf25_*.md`) | **30** | **15 份 CVPR/ICCV 2025 检测精拆卡**（DETR、半监督、开放词汇/开放世界、遥感旋转框与小目标、RAW 图像、持续适应、单目/雷达 3D BEV）+ **15 份 CVPR/ICCV 2025 分割精拆卡**（SAM/SAM 2、全景、视频指代、持续语义、开放词汇 CLIP、RGB-D、3D 医学、遥感时序与频域弱监督） |

你也可以随时在命令行检索基因卡或本地缓存图库：

```bash
# 检索内置 CV 基因卡
python3 skills/figsmith/scripts/search_refs.py --domain cv --query "sam video memory decoder" --top 5

# 筛选单栏微模块放大图风格
python3 skills/figsmith/scripts/search_refs.py --column-fit single --top 5

# 检索你本机 ~/.cache/figsmith/registries/ 下的私人参考图库
python3 skills/figsmith/scripts/search_refs.py --scope cache --query "segmentation" --top 5
```

---

## 独立 CLI 工具速查（进阶用户）

| 脚本（位于 `skills/figsmith/scripts/`） | 功能说明 | 依赖要求 |
| :--- | :--- | :--- |
| `search_refs.py` | L0 多维加权检索（自动合并本机 `~/.cache/figsmith/registries/`） | 纯 Python 标准库 |
| `validate_scene.py` | Schema v1 + SVG 安全审计 + 中英文文字溢出静态预警（支持 `--strict`） | 纯 Python 标准库 |
| `scene_to_svg.py` | `scene.json` → 独立出版级 `.svg`（自动渐变 ID 隔离与 `<tspan>` 上下标） | 纯 Python 标准库 |
| `scene_to_pptx.py` | `scene.json` → 跨平台原生可编辑 `.pptx`（DrawingML + `asvg:svgBlip`） | `python-pptx`, `lxml`, `Pillow` (+ `resvg-py`) |
| `render_preview.py` | 分级无头预览渲染（有 LibreOffice 走真机渲染，无则自动降级 `resvg-py`） | `resvg-py`, `Pillow` (+ `pypdfium2`) |
| `crop_regions.py` | 自动切出 2~4 张局部放大图供双尺度视觉自检 | `Pillow` |

---

## 常见问题（FAQ）

- **问：需要申请 `OPENAI_API_KEY` 或 `GOOGLE_API_KEY` 吗？**
  不需要。全程零外部 API Key，直接跑在你已有的 Antigravity / Codex / Claude 订阅里。
- **问：我电脑没装 LibreOffice，还能导出原生 `.pptx` 吗？**
  完全可以！`scene_to_pptx.py` 是纯 Python 跨平台生成，不依赖 Office 或 LibreOffice；视觉自检阶段会自动优雅降级为同源 SVG 光栅化预览（`qa_mode: "svg_proxy_only"`）。
- **问：我没配 Figma MCP，会报错卡死吗？**
  不会。你可以在蓝图阶段直接选 `PPTX` 或 `图片`；即使选了 Figma 但未连 MCP，也会正常输出校验通过的 `scene.json` 与 SVG 预览，并提示后续接入 Figma MCP 的具体步骤。
- **问：以后如何更新或卸载？**
  ```bash
  # 拉取仓库更新后，一键覆盖同步到本机已装宿主
  python3 installers/install.py --target auto --scope global --force

  # 安全卸载（绝不影响其他 Skill）
  python3 installers/install.py --target auto --scope global --uninstall
  ```
- **问：为什么仓库里不直接放几百张论文原图？**
  为了严守学术版权合规并保持仓库轻量（全库 < 1 MB）。Git 仓库仅托管 MIT 协议的原创代码与纯文本四维基因卡（`specs/*.md`）；用户个人收集的论文参考图统一存放在本地 `~/.cache/figsmith/` 中。

---

## 开发与自动化测试

```bash
uv run --extra render --extra dev pytest -v
```

---

## 开发路线图

- **`v0.1`（当前）**：三端兼容单入口 Skill + **42 份 CV/ML 内置基因卡** + 按需单格式导出路由 + L0 检索 + 静态校验 + SVG 导出 + 跨平台原生 `scene_to_pptx.py`（`asvg:svgBlip`）+ 双尺度视觉自检 + `paper-figure-to-figma` 实测互操作。
- **`v0.2`**：接入研图（`research-figure-library`）SVG 零件按需本地拉取 + 出版级统计图表（Matplotlib/Seaborn）通道 + 中文基金（NSFC）排版与字体风格包。
- **`v1.0`**：Nature/Science 与生物医学风格包、GitHub Actions 全自动校验 CI、社区基因卡 PR 贡献模板。

---

## 开源协议与版权声明

本项目所有原创代码、Schema、风格指南与纯文本视觉基因卡均采用 **MIT License**，详见 [LICENSE](LICENSE) 与 [ATTRIBUTION.md](ATTRIBUTION.md)。
