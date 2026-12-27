---
name: city-arc-video
description: >-
  Create viral "一弧看城市 / 城市的弧度" (City Arc Match-Cut) cinematic city promo videos for ANY city
  or hometown using the verified 4-step workflow: exact 16:9 lower convex circular arc geometry (apex_y=580,
  R=1352), 28-beat accelerating rhythm (19.13s), pure black+gray zero-white-line arc ruler, 3-category city
  storyboard (landmarks, authentic local cuisine with real reference photos, intangible cultural heritage),
  Black Pearl / Flavorful Origins low-key 45-degree warm golden rim lighting, selective 3-second static
  locked-off image-to-video animation, and one-command Python/FFmpeg rendering of all 4 deliverables
  (texted master, clean master, 16:9 & 3:4 cinema covers). Works in Solo Agent Mode or optional
  Antigravity → Codex Dual-Agent Mode. Use whenever the user asks to make a 城市的弧度, 一弧看城市,
  一弧千年, 弧线视频, 圆弧宣传片, 城市圆弧卡点视频, or city arc match-cut reel for any city.
---

# 《一弧看城市 / 城市的弧度》Reusable City Arc Video Skill

Produce a studio-grade **16:9, 28-shot, 19.13-second circular-arc match-cut city promo film** for **any city (`<CITY_NAME>`)** with reproducible geometry, verified authentic cuisine/landmarks, and one-command 4-deliverable export.

> **Execution Mode (Inherits `ai-video-production-workflow`)**:
> - **Mode A · Solo Agent (Default)**: One agent executes all 4 stages end-to-end.
> - **Mode B · Optional `Antigravity → Codex` Mode**: Identical 4 stages—Antigravity directs storyboard, operates browser studio (Google Flow / Jimeng), and visually audits contact sheets & rendered frames; Codex runs the bundled Python scripts (`generate_arc_ruler.py`, `check_arc_alignment.py`, `render_city_arc.py`), edits `storyboard.json`, fetches/crops reference photos, and verifies `ffprobe` specs. Falls back seamlessly to Mode A if Codex is unavailable.

---

## 1. Locked Visual & Structural Specification

Every shot locks onto the **exact same lower convex circular arc** so rapid hard cuts on strong beats create effortless visual match-cut hypnosis (`视觉锚点锁死`):

| Parameter | Locked Value | Notes |
|---|---|---|
| **Canvas / FPS** | `1920×1080` (`16:9`), `30 fps` | Export H.264 `yuv420p`, `CRF 15`, AAC `192k` |
| **Arc Geometry** | `center=(960, 1932)`, `R=1352`, `apex_y=580`, `edge_y=980` | Generated mathematically by `scripts/generate_arc_ruler.py` |
| **Rhythm Curve** | **28 shots / 19.133s** (`assets/beats_28_standard.json`) | Opens slow (`1.20s→0.80s`) → rapid mid-cuts (`0.30s–0.57s`) → climax hold (`这里是` `1.23s` → `<城市名>` `1.90s`) |
| **Lighting & Backdrops** | Low-key dark colored backdrops + **45° warm golden side-backlight** | Reject flat white light. Rotate deep tones: **复古墨绿 (`#0D1E18`)**, **故宫暗红 (`#240C0D`)**, **青黛灰蓝**, **深碧江面/暮夜玄蓝** |
| **Typography** | **思源宋体 / Noto Serif SC**, white, centered above arc (`y ≈ 415`, per-shot `title_y` override) | Clean dark negative space above arc; `这里是` (`86px`) → `<城市名>` (`112px`) |
| **Animation Budget** | **10–12 dynamic shots (3s)** + **16–18 crisp 2K stills** | Saves ~60% video credits; 0.3s–0.6s rigid shots are sharper as stills |

---

## 2. Step-by-Step Production Runbook (Any City)

### Step 1: Curate 28-Shot City Storyboard & Generate Pure Arc Ruler
1. **Scaffold `<city_slug>_arc/`** with folders: `config/`, `ruler/`, `refs/`, `audio/`, `prompts/`, `assets/images/`, `assets/videos/`, `output/`.
2. **Copy `assets/beats_28_standard.json`** to `<project>/config/beats.json` (or auto-detect beats if the user supplies custom BGM).
3. **Generate pixel-pure arc ruler** (ZERO white lines!):
   ```bash
   python "<skill_dir>/scripts/generate_arc_ruler.py" --out-dir "<project>/ruler"
   ```
   - Feed ONLY `arc_ruler_16x9.png` (pure `#000000` + `#505050`, verified 2 unique RGB values) to image AI.
   - Keep `arc_overlay_debug.png` strictly for local QA or optional Jianying/CapCut `T3` track calibration.
4. **Design 28 city shots** in `<project>/config/storyboard.json` using the **3-Category Interleaved Formula** (never group all food or all landmarks consecutively—alternate textures for rhythmic contrast):
   - **10–11 City Landmarks (`城市地标`)**: Iconic instantly recognizable silhouettes (prefer classic textbook/side-profile angles for iconic peaks/bridges/towers rather than unrecognizable top-down angles; sunrise/sunset shots can form the arc with the **rising sun disc itself**!).
   - **7–8 Authentic Local Dishes (`地道美食`)**: Curved stoneware bowls, iron woks, bamboo steamers, slate plates. Mark niche dishes for **real reference photo sourcing** (`refs/`).
   - **7–8 Intangible Cultural Heritage & Crafts (`千年非遗`)**: Curved silk fans, porcelain rims, brocade rolls, oil-paper umbrellas, ancient bridges/canals, tea/liquor vessels.
   - **2 Epic Finale Bookends (`#27 这里是` + `#28 <城市名>`)**: Grand wide horizon build-up (`1.23s`) → iconic city landmark finale echoing the opening mood (`1.90s`).
5. Consult [`references/prompt-templates.md`](./references/prompt-templates.md) for all ready-to-fill prompt archetypes.

### Step 2: Source Real References & Batch Generate 28 Images (Anti-Drift)
1. **Fetch & visually inspect real reference photos** for niche regional dishes (and any hyper-iconic landmark silhouette) into `<project>/refs/`. Render a verification grid, visually reject wrong dishes, and crop away corner watermarks/text before feeding them to image AI.
2. **Generate 28 16:9 images** (`Nano Banana 3` in Google Flow / Gemini / Doubao / Jimeng):
   - **Context hygiene**: Reset/clear attached references every 2–3 images (`refChips === 1` for scenery/crafts; `refChips === 2` `[arc_ruler + real_dish_photo]` for local dishes).
   - **Anti-cutout guardrail**: Explicitly instruct **"single seamless real continuous photograph — ABSOLUTELY NO flat solid black/dark circular cutout mask slicing across sky or cave ceilings"**.
   - **Pulled-back framing for bowls/woks**: Keep the entire upper 54% clean dark empty backdrop so steam rises cleanly without bowls intruding into the `y=415` title band.
3. Archive all 28 images into `<project>/assets/images/XX_<slug>.png`.

### Step 3: Visual Arc-Alignment Audit, Multi-Candidate Picks & User Approval Gate
Never spend video credits before the user inspects and approves the generated still images!
1. **Generate `x2` candidates (`A / B`) for high-recognition or ambiguous shots** (e.g., iconic gates, campus/city landmark buildings without exact photos, stylized monuments, or key hero openers/closers) and keep all candidate cards in the studio library so the winning pick can be animated directly.
2. **Run the bundled QA script** to generate `<project>/output/qa_arc_contact_sheet.png` (and assemble side-by-side `A / B` candidate boards for every multi-option shot):
   ```bash
   python "<skill_dir>/scripts/check_arc_alignment.py" --project-dir "<project>"
   ```
3. **Pre-filter technical defects, then PAUSE for User Visual Review**:
   - Auto-note cheap `y_offset` / `scale_override` calibrations and eliminate obvious defects (cutout borders, white lines, cramped bowls).
   - Present the clean visual contact sheet + labeled `A / B` comparison boards to the user so they can verify landmark authenticity, choose `A` vs `B` for ambiguous shots, and flag any shot to regenerate or swap.
   - Lock the user-approved final image set in `assets/images/` before proceeding to Step 4 (Video Animation).

### Step 4: Selective 3-Second Locked-Off Animation (10–12 Shots Only)
Animate ONLY shots with organic internal motion (**water ripples, flowing mist/clouds, sizzling wok/boiling soup, rising steam, flickering lantern fire, drifting leaves, gliding birds**), plus `#01`, `#26`, `#27`, `#28`:
- **Tool settings** (e.g., Google Flow `Omni 1.2 Flash` / Jimeng / Doubao): **First Frame only (`开始帧`)**, `16:9`, `720p`/`1080p`, **3 seconds**, `x1`.
- **Mandatory prompt prefix**:
  ```text
  Static locked-off camera, zero camera movement, no zoom, no pan, no tilt, no shake.
  ```
- Save clips to `<project>/assets/videos/XX_<slug>.mp4`. Leave the remaining 16–18 static shots as 2K stills in `assets/images/`.

### Step 5: One-Command Master Render & Final Multi-Frame QA
Render all 4 deliverables (texted master, clean master, 16:9 cover, 3:4 cover) in one pass:
```bash
python "<skill_dir>/scripts/render_city_arc.py" --project-dir "<project>"
```
Then run **mandatory final verification**:
1. Check `ffprobe` specs (`1920×1080`, `30fps`, `574` frames, `19.13s`, H.264 + AAC).
2. Inspect the auto-generated `<project>/output/qa_titled_28_sheet.png` (all 28 rendered titled frames!) and `<project>/output/qa_finale_strip.png` (6 timestamps across Shot `#28`!).
3. If any tall spire/roof/bird/cap approaches or touches text, adjust `title_y` or `video_start_sec` in `storyboard.json` and re-run `render_city_arc.py` (~45s).

> Need a zero-code NLE alternative or a copy-paste guide to share with friends? See [`SHAREABLE_GUIDE.md`](./SHAREABLE_GUIDE.md) and [`references/prompt-templates.md`](./references/prompt-templates.md).
