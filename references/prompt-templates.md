# 《一弧看城市 / 城市的弧度》通用提示词模板库（适配任意城市）

将 `<CITY_NAME>`、`<LANDMARK>`、`<DISH_NAME>`、`<CRAFT_NAME>` 替换为任意城市元素即可直接使用。所有生图均搭配 **纯黑+纯灰无白线标尺 `arc_ruler_16x9.png`**。

---

## 1. 导演策划总提示词（Step 1 · 生成任意城市 28 镜分镜）

```text
请作为世界顶级文旅纪录片导演，帮我为【<CITY_NAME>】设计一套 28 镜的《一弧看城市》圆弧卡点宣传片分镜脚本，画幅 16:9，总长约 19.13 秒，严格遵循以下结构与视觉铁律：

1. 三大品类交错穿插（不要同类扎堆）：
   - 城市地标（10–11 镜）：优先选择一眼可认的标志性正面/侧面视角（如古桥拱洞、城墙弧线、江湾、梯田、日出太阳圆弧、标志性阁楼/山峰）。
   - 地道美食（7–8 镜）：利用圆碗/铁锅/竹蒸笼/暗色陶盘边缘自然贴合下半圆弧；标出需要搭配真实实拍参考图的小众地方菜。
   - 千年非遗与风物（7–8 镜）：利用团扇/油纸伞/瓷器/酒坛肩部/织锦卷筒/古水利工程/渔火竹筏自然成弧。
   - 尾声回环（2 镜）：第 27 镜标题固定为「这里是」（1.23s 宏阔蓄力），第 28 镜标题固定为「<CITY_NAME>」（1.90s 史诗收尾）。

2. 视觉锚点与光影统一：
   - 全部镜头主体严格贴合画面下半部同一条上凸圆弧（弧顶 y=580 / 约 54% 高度），上方 54% 保持干净低饱和深色负空间（深碧江面 / 暮夜靛蓝 / 复古墨绿 #0D1E18 / 故宫暗红 #240C0D），严禁惨白平光与生硬纯色圆弧硬抠遮罩。
   - 全部镜头采用 45° 暖金侧逆光（《风味人间》/ 黑珍珠 / 国家地理纪录片质感）。

3. 动静分级省钱策略：
   - 仅标注 10–12 个含水/云/雾/火/热气/落叶/飞鸟的镜头为「3s 固定机位动态视频」；其余 16–18 个 0.3s–0.6s 刚体闪切镜头标注「2K 高清原图直出」。

4. 我后续使用的工具流为：生图用【Google Nano Banana / 豆包 / 即梦】，图生视频用【Google Flow Omni / 即梦 / 豆包】。请为每一镜输出：镜号、居中标题（2–5 字）、品类、动静策略、是否需要实拍参考图、英文生图提示词、以及（动态镜专属）以 `Static locked-off camera,` 开头的英文图生视频提示词。
```

---

## 2. 画面生图提示词 5 大母版（Step 2 · 避坑加强版）

### 母版 A · 经典侧面/近岸标志性地标（如名山、石拱桥、古建筑）
> 参考图：仅挂 `arc_ruler_16x9.png`（若地标极独特可双图挂 1 张经典实拍图）

```text
Classic eye-level / riverside editorial photography of <LANDMARK> in <CITY_NAME>, China at golden twilight. Strictly use the attached black-and-gray guide ONLY for natural composition balance (ABSOLUTELY NO black cutout mask or artificial circular vignette): the upper 54% is a completely real, continuous, uncluttered deep dusk indigo-teal sky (with subtle warm horizon glow or 3 tiny distant birds); the lower convex circular arc is formed NATURALLY and organically by <DESCRIBE_CURVED_SILHOUETTE_OF_LANDMARK> hugging the exact curvature, keeping full iconic details intact without cropping the bottom edge. Dramatic 45-degree warm golden sunset side-backlight, authentic National Geographic single-exposure photograph, razor-sharp 8K documentary cinematography, 16:9 widescreen, zero cutout borders, zero white lines, no text, no watermark.
```

### 母版 B · 航拍大景 / 梯田 / 江湾 / 溶洞（强防“纯色黑弧硬遮罩”）
> 参考图：仅挂 `arc_ruler_16x9.png`

```text
Authentic single-exposure National Geographic cinematic landscape photography of <SCENIC_LANDMARK> in <CITY_NAME>, China at deep blue-hour twilight. CRITICAL: This MUST be ONE completely real, seamless continuous photograph — ABSOLUTELY NO circular stencil mask, NO flat solid-black/navy semicircle slicing across bright sky or background! Follow the attached composition guide strictly through real physical terrain: the entire upper half is ONE real, continuous, natural deep <SKY_OR_WATER_OR_CAVERN_TONE> negative space with organic depth; the lower convex circular arc is formed organically by <CURVED_RIVER_BEND / TERRACE_RIDGE / DOMED_CANOPY / TRAVERTINE_MOUND> sweeping across the lower frame. Dramatic 45-degree warm golden side-backlight sculpting rich textures, editorial cinema grade 8K, 16:9 widescreen, zero cutout edges, zero white lines, no text, no watermark.
```

### 母版 C · 破晓日出「太阳本身成圆弧」（超强视觉记忆点！）
> 参考图：仅挂 `arc_ruler_16x9.png`

```text
Epic National Geographic telephoto sunrise photography from <VIEWPOINT> overlooking <CITY_NAME>'s iconic <SILHOUETTE_SKYLINE_OR_PEAKS>. Strictly use the attached black-and-gray guide for natural arc geometry (NO artificial black cutout mask): the upper half is a completely real, seamless, uncluttered deep pre-dawn midnight-indigo sky; the lower convex circular arc is formed dramatically by the GIGANTIC glowing golden-amber dome of the RISING SUN emerging majestically from behind silhouetted <PEAKS_OR_TOWERS> and flowing golden mist — the upper blazing circular rim of the giant sun disc traces the exact sweeping lower circular arc curvature across the frame, casting ethereal golden rays across the misty foreground. Single seamless real telephoto dawn photograph, 16:9 widescreen, zero cutout borders, zero white lines, no text, no watermark.
```

### 母版 D · 地道地方美食（双图参考防画错 + 拉远景防碗沿顶标题）
> 参考图：**必须双图** — 第 1 张 `arc_ruler_16x9.png` + 第 2 张 `<真实实拍菜图.jpg>`

```text
High-end Black Pearl / Flavorful Origins (Fengwei Renjian) culinary photography of authentic <DISH_NAME> from <CITY_NAME>, shot slightly pulled back so the ENTIRE upper 54% of the 16:9 frame strictly matches the pure black empty zone of the first reference arc guide. The upper 54% MUST remain completely empty, uncluttered dark low-saturation <BACKDROP_COLOR: vintage forest green (#0D1E18) OR Forbidden City crimson (#240C0D)> moody studio backdrop with only delicate wisps of rising warm steam; NOTHING of the bowl, wok, or garnish may rise above the 54% middle arc apex. Strictly inside the lower gray convex circular arc sits the smooth curved top rim of a <DARK_STONEWARE_BOWL / SEASONED_IRON_WOK / BAMBOO_STEAMER> brimming with authentic <DISH_INGREDIENTS_DETAILS> faithfully matching the second attached real photograph. Dramatic 45-degree warm golden side-backlight highlighting glossy oil sheen and translucent steam, 8K cinema food photography, 16:9 widescreen, zero white lines, no text, no watermark.
```

### 母版 E · 千年非遗 / 器物 / 织锦 / 瓷器 / 纸伞 / 团扇
> 参考图：仅挂 `arc_ruler_16x9.png`

```text
Editorial 8K museum-grade craft macro photography of <CITY_NAME>'s intangible cultural heritage <CRAFT_NAME>. Strictly follow the attached black-and-gray arc composition guide: the upper 54% is a clean deep dark low-saturation <vintage forest green (#0D1E18) OR Forbidden City crimson (#220B0C)> uncluttered studio backdrop; the lower convex circular arc is formed precisely by the gracefully curved <RIM / CANOPY / SHOULDER / ROLLED_CYLINDER> of <CRAFT_DETAILS>. Dramatic 45-degree warm golden side-backlight grazing fine textures and rim highlights, ultra-sharp editorial still life, 16:9 widescreen, zero white lines, no text, no watermark.
```

---

## 3. 首帧图生视频提示词母版（Step 3 · 绝对锁死机位）

> 设置：`首帧图生视频（不填尾帧）` · `16:9` · `720p/1080p` · `3 秒` · 仅对水/云/雾/火/蒸汽/落叶/飞鸟等 10–12 镜生成！

```text
Static locked-off camera, zero camera movement, no zoom, no pan, no tilt, no shake. Strictly keep <CURVED_MAIN_SUBJECT> completely locked and motionless in exact position. Only <NATURAL_INTERNAL_MOTION: e.g., gentle shimmering ripples glide across the dark water / soft wisps of fragrant hot steam curl slowly upward / luminous dawn mist drifts like silk between the peaks / sunlit autumn leaves drift gently downward / warm lantern light flickers softly / tiny white birds glide smoothly across the upper space> in warm golden rim light.
```

---

## 4. 零代码替代方案：剪映 / CapCut 3 步卡点

如果不使用 Python 脚本，只需 3 步也能在剪映里复刻同样效果：
1. **A1 音频轨**：导入卡点 BGM 原曲 → 点击「自动踩点 / 踩节拍」。
2. **T3 顶层校准轨**：导入本技能生成的 `arc_overlay_debug.png` 放最顶层（已自带 30% 透明灰弧 + 细辅助弧线），逐镜把 `T1` 素材缩放平移对齐到弧线上（**导出前务必隐藏/删除 T3 轨！**）。
3. **T2 字幕轨**：添加居中白色 **思源宋体** 标题，置于弧顶上方暗部负空间，避开屋檐、飞鸟、酒坛封口等凸起物即可导出 `1080p 30fps` 高码率成片。
