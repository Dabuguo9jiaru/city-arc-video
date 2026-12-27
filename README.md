# city-arc-video · 《一弧看城市 / 城市的弧度》AI 视频 Skill

> 一套可复用的 **16:9 · 28 镜 · 19.13 秒** 圆弧匹配剪辑（City Arc Match-Cut）城市宣传片制作 Skill 与自动化渲染工具包。支持 **Antigravity、Claude Code、Codex、Cursor、Gemini** 等 AI Agent，也附带零代码剪映复用指南。

---

## 核心特性

- **数学锁死圆弧几何锚点**：`1920×1080` 下弧顶固定 `y = 580`、半径 `R = 1352 px`、圆心 `(960, 1932)`，纯黑 `#000000` + 纯灰 `#505050` **零白线标尺**，彻底杜绝 AI 把白线印进天空或弧度乱跳。
- **28 镜黄金节奏曲线（19.13s）**：开篇慢入建立惯性（`1.20s → 0.80s`）→ 中后段高频卡点硬切（`0.30s–0.57s`）→ 尾声 `这里是`（`1.23s`）→ `<城市名>`（`1.90s`）史诗收尾。
- **三类交错分镜模板**：10–11 处城市地标 + 7–8 道地道美食（支持真实菜图双图参考防画串味）+ 7–8 项非遗工艺 + 2 镜尾声回环。
- **省 60% 视频积分策略**：仅对含水波、云雾、火焰、热气、飞鸟等动态元素的 10–12 镜生成 3 秒锁死机位图生视频，其余刚体镜头用 2K 原图直出更锐利。
- **像素级质检 + 一键四件套渲染**：
  1. `master_withtext.mp4`（有字成片，1080p · 30fps · CRF 15 · 思源宋体居中白字）
  2. `master_clean.mp4`（无字纯净版）
  3. `cover_16x9.png`（16:9 横屏电影封面）
  4. `cover_3x4.png`（3:4 竖屏电影封面）
  - 同时自动导出 `qa_arc_contact_sheet.png`（全镜弧线对齐体检）和 `qa_titled_28_sheet.png`（28 镜带字防遮挡检查表）。

---

## 目录结构

```text
city-arc-video/
├── SKILL.md                         # AI Agent Skill 主指令（支持单智能体 / 双智能体模式）
├── SHAREABLE_GUIDE.md               # 零门槛复用指南（含 6 大避坑 & 剪映 3 步方案）
├── assets/
│   └── beats_28_standard.json       # 标准 28 镜强拍时间轴（19.133s）
├── references/
│   └── prompt-templates.md          # 地标 / 美食 / 非遗 / 动态视频提示词模板
└── scripts/
    ├── generate_arc_ruler.py        # 生成零白线纯色圆弧标尺图
    ├── check_arc_alignment.py       # 批量生成全镜弧线对齐质检板
    └── render_city_arc.py           # 一键渲染四件套成片与终审拼图
```

---

## 安装方式（作为 Agent Skill）

将本仓库克隆到你的 Agent Skills 目录即可自动识别：

```bash
# 通用 Agent Skills 目录（Antigravity / Codex / Claude Code / Gemini CLI 等）
git clone https://github.com/Dabuguo9jiaru/city-arc-video.git ~/.agents/skills/city-arc-video
```

或直接在对话中把本仓库链接 / `SKILL.md` + `SHAREABLE_GUIDE.md` 丢给你的 AI 助手。

---

## 环境依赖

- Python 3.9+
- `Pillow`、`numpy`
- `ffmpeg` & `ffprobe`（需在 `PATH` 中）
- 字体：推荐安装 **思源宋体 / Noto Serif SC**

---

## 快速开始

### 1. 生成零白线圆弧标尺
```bash
python scripts/generate_arc_ruler.py --out-dir ./my_city_arc/ruler
```
将生成的 `arc_ruler_16x9.png`（纯 `#000000` + `#505050`）作为唯一几何参考图喂给生图模型；`arc_overlay_debug.png` 仅用于本地或剪映对齐核对。

### 2. 分镜策划与出图
按 [`references/prompt-templates.md`](./references/prompt-templates.md) 策划 28 镜并生成 `16:9` 图片放入 `./my_city_arc/assets/images/`：
- 每 2–3 张重置一次对话上下文，防止参考图污染；
- 小众特色菜务必双图上传：`[arc_ruler_16x9.png]` + `[真实实拍菜图]`。

### 3. 弧线对齐质检
```bash
python scripts/check_arc_alignment.py --project-dir ./my_city_arc
```
先人工确认全部底图与弧线位置，再只对 10–12 镜生成 3 秒锁死机位图生视频（提示词开头务必加上 `Static locked-off camera, zero camera movement, no zoom, no pan, no tilt, no shake.`）。

### 4. 一键渲染四件套
```bash
python scripts/render_city_arc.py --project-dir ./my_city_arc
```

---

## 一键启动口令（复制给 AI 智能体）

```text
请使用 city-arc-video 工作流，帮我制作一部【<你的城市名>】的《一弧看城市》28 镜圆弧卡点宣传片：
- 画幅与输出：16:9，1080p 30fps，导出有字成片、无字纯净版、16:9 封面、3:4 封面四件套
- 底部署名：<无水印 / — 你的名字 —>
请先输出 28 镜策划方案（11 地标 + 8 美食 + 7 非遗 + 2 尾声回环），经我确认后再生成标尺、拉取真实美食参考图、分批出图、跑全镜弧线质检、精选动态化并一键渲染验收。
```

---

## License

[MIT License](./LICENSE)
