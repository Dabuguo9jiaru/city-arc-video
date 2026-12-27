#!/usr/bin/env python3
"""
Deterministic Vibe-Coding Master Renderer for ANY 《一弧看城市 / 城市的弧度》 project.

Exports in one run:
  1. <prefix>_master_withtext.mp4  — 1920x1080 30fps H.264 (CRF 15) + AAC 192k with Source Han Serif titles
  2. <prefix>_master_clean.mp4     — Clean textless master
  3. <prefix>_cover_16x9.png       — Landscape cinema cover
  4. <prefix>_cover_3x4.png        — Vertical Douyin/Xiaohongshu cinema cover (seamless gradient extension)
  5. qa_titled_all_sheet.png       — All N rendered titled shots for instant overlap audit
  6. qa_finale_strip.png           — 6 timestamps across the final hero shot to audit moving-object clearance

Usage:
  python render_city_arc.py --project-dir ./chengdu_arc
  python render_city_arc.py --project-dir ./chengdu_arc --covers-only
"""

import argparse
import json
import math
import os
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter


FONT_FALLBACKS = [
    "C:/Windows/Fonts/NotoSerifSC-VF.ttf",
    "C:/Windows/Fonts/SourceHanSerifCN-Regular.otf",
    "C:/Windows/Fonts/simsun.ttc",
    "/System/Library/Fonts/Songti.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSerifCJK-Regular.ttc",
]


def resolve_font_path(configured: str) -> str:
    candidates = [configured] if configured else []
    candidates.extend(FONT_FALLBACKS)
    for p in candidates:
        if p and os.path.exists(p):
            return p
    raise FileNotFoundError(
        "No CJK serif font found. Set `font_path` in config/storyboard.json to a valid .ttf/.otf/.ttc font."
    )


def fit_frame(frame: np.ndarray, width: int, height: int, y_offset: int = 0, scale_override: float = 1.0, subtle_sharpen: bool = False) -> np.ndarray:
    h, w = frame.shape[:2]
    base_scale = max(width / w, height / h)
    shift_margin = 1.0 + (abs(y_offset) * 2.2) / height
    scale = base_scale * max(scale_override, shift_margin)
    nw = int(round(w * scale))
    nh = int(round(h * scale))
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LANCZOS4)

    x0 = (nw - width) // 2
    cy = max(0, min(nh - height, (nh - height) // 2 - int(y_offset)))
    out = resized[cy : cy + height, x0 : x0 + width]
    if subtle_sharpen and w < width:
        blur = cv2.GaussianBlur(out, (0, 0), 1.0)
        out = cv2.addWeighted(out, 1.18, blur, -0.18, 0)
    return out


def render_text_overlay(
    title: str,
    font_path: str,
    width: int,
    height: int,
    font_size: int = 74,
    watermark: str = "",
    title_y: int = 415,
    tracking: int = 18,
) -> np.ndarray:
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    sdraw = ImageDraw.Draw(shadow)

    font = ImageFont.truetype(font_path, font_size)
    try:
        font.set_variation_by_axes([520])
    except Exception:
        pass

    chars = list(title)
    widths = [draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0] for ch in chars]
    eff_tracking = tracking if len(chars) <= 4 else max(10, tracking - 6)
    total_w = sum(widths) + eff_tracking * max(0, len(chars) - 1)

    sample_box = draw.textbbox((0, 0), title, font=font)
    text_h = sample_box[3] - sample_box[1]
    cur_x = (width - total_w) / 2.0
    base_y = title_y - text_h / 2.0 - sample_box[1]

    for ch, cw in zip(chars, widths):
        sdraw.text((cur_x, base_y + 3), ch, font=font, fill=(0, 0, 0, 210))
        draw.text((cur_x, base_y), ch, font=font, fill=(255, 255, 255, 248))
        cur_x += cw + eff_tracking

    if watermark:
        wm_font = ImageFont.truetype(font_path, 26)
        wm_box = draw.textbbox((0, 0), watermark, font=wm_font)
        wm_w = wm_box[2] - wm_box[0]
        wx = (width - wm_w) / 2.0
        wy = height - 76
        sdraw.text((wx, wy + 2), watermark, font=wm_font, fill=(0, 0, 0, 180))
        draw.text((wx, wy), watermark, font=wm_font, fill=(255, 255, 255, 190))

    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=6))
    return np.array(Image.alpha_composite(shadow, canvas))


def alpha_blend_bgr(frame_bgr: np.ndarray, overlay_rgba: np.ndarray) -> np.ndarray:
    alpha = overlay_rgba[:, :, 3:4].astype(np.float32) / 255.0
    ov_bgr = overlay_rgba[:, :, [2, 1, 0]].astype(np.float32)
    out = frame_bgr.astype(np.float32) * (1.0 - alpha) + ov_bgr * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def load_shot_frames(project_dir: str, shot: dict, n_frames: int, width: int, height: int, fps: int) -> list:
    slug = shot["slug"]
    y_off = int(shot.get("y_offset", 0))
    scale_ov = float(shot.get("scale_override", 1.0))

    vid_path = os.path.join(project_dir, "assets", "videos", f"{slug}.mp4")
    if os.path.exists(vid_path):
        cap = cv2.VideoCapture(vid_path)
        vid_fps = cap.get(cv2.CAP_PROP_FPS) or fps
        raw_frames = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            raw_frames.append(fr)
        cap.release()
        if raw_frames:
            frames = []
            total_src = len(raw_frames)
            start_sec = float(shot.get("video_start_sec", 0.0))
            for i in range(n_frames):
                src_t = start_sec + (i / fps)
                src_idx = min(total_src - 1, max(0, int(round(src_t * vid_fps))))
                frames.append(fit_frame(raw_frames[src_idx], width, height, y_off, scale_ov, subtle_sharpen=True))
            return frames

    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        img_path = os.path.join(project_dir, "assets", "images", f"{slug}{ext}")
        if os.path.exists(img_path):
            img = cv2.imread(img_path)
            if img is not None:
                fitted = fit_frame(img, width, height, y_off, scale_ov)
                return [fitted] * n_frames

    raise FileNotFoundError(f"No video or image asset found for shot '{slug}' in {project_dir}/assets/")


def encode_master(raw_frames_iter, audio_path: str, out_path: str, total_frames: int, width: int, height: int, fps: int, crf: int = 15):
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
    ]
    if audio_path and os.path.exists(audio_path):
        cmd.extend(["-i", audio_path, "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-shortest"])
    else:
        cmd.extend(["-map", "0:v:0"])
    cmd.extend([
        "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path,
    ])
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for fr in raw_frames_iter:
            proc.stdin.write(fr.tobytes())
    finally:
        proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg exited with code {rc} for {out_path}")
    print(f"[OK] Rendered {out_path} ({total_frames} frames)", flush=True)


def export_cinema_covers(project_dir: str, sb: dict, font_path: str, out_dir: str, prefix: str, width: int, height: int):
    shots = sb["shots"]
    default_hero_slugs = [shots[-1]["slug"], shots[0]["slug"]]
    hero_slugs = sb.get("cover_hero_slugs") or default_hero_slugs
    hero = None
    for slug in hero_slugs:
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            p = os.path.join(project_dir, "assets", "images", f"{slug}{ext}")
            if os.path.exists(p):
                hero = cv2.imread(p)
                if hero is not None:
                    break
        if hero is not None:
            break
    if hero is None:
        print("[WARN] No hero image found for cinema covers.")
        return

    hero_16x9 = fit_frame(hero, width, height)
    hero_rgb = cv2.cvtColor(hero_16x9, cv2.COLOR_BGR2RGB)

    title_main = sb.get("project_title") or f"一弧看城市 · {shots[-1]['title']}"
    sub_en = sb.get("subtitle") or f"{shots[-1]['title']} · ONE ARC THROUGH MILLENNIA"
    city_name = sb.get("city_name") or shots[-1]["title"]
    cover_top_line = sb.get("cover_top_line") or (title_main.split("·")[0].strip() if "·" in title_main else "一弧看城市")
    cover_vsub = sb.get("cover_vsub") or f"{len(shots)} 镜圆弧史诗"
    cover_16_y = int(sb.get("cover_16x9_title_y", 190))

    # 1. 16:9 Cinema Cover
    cov16 = Image.fromarray(hero_rgb).convert("RGBA")
    grad = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grad)
    for y in range(460):
        a = int(125 * (1.0 - y / 460.0) ** 1.5)
        gdraw.line([(0, y), (width, y)], fill=(5, 10, 14, a))
    cov16 = Image.alpha_composite(cov16, grad)

    f_main = ImageFont.truetype(font_path, 110)
    f_sub = ImageFont.truetype(font_path, 26)
    try:
        f_main.set_variation_by_axes([600])
    except Exception:
        pass

    sh16 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    fg16 = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd, fd = ImageDraw.Draw(sh16), ImageDraw.Draw(fg16)

    chars = list(title_main)
    trk = 18 if len(chars) <= 8 else 10
    cws = [fd.textbbox((0, 0), ch, font=f_main)[2] - fd.textbbox((0, 0), ch, font=f_main)[0] for ch in chars]
    tw = sum(cws) + trk * max(0, len(chars) - 1)
    cx = (width - tw) / 2.0
    cy = cover_16_y
    for ch, cw in zip(chars, cws):
        sd.text((cx, cy + 4), ch, font=f_main, fill=(0, 0, 0, 210))
        fd.text((cx, cy), ch, font=f_main, fill=(255, 250, 240, 252))
        cx += cw + trk

    sb_box = fd.textbbox((0, 0), sub_en, font=f_sub)
    sw = sb_box[2] - sb_box[0]
    sx = (width - sw) / 2.0
    rule_y = cy + 128
    sy = cy + 145
    fd.line([(width // 2 - 220, rule_y), (width // 2 + 220, rule_y)], fill=(218, 182, 115, 180), width=2)
    sd.text((sx, sy + 2), sub_en, font=f_sub, fill=(0, 0, 0, 190))
    fd.text((sx, sy), sub_en, font=f_sub, fill=(235, 222, 195, 225))

    sh16 = sh16.filter(ImageFilter.GaussianBlur(radius=8))
    cov16 = Image.alpha_composite(Image.alpha_composite(cov16, sh16), fg16).convert("RGB")
    p16 = os.path.join(out_dir, f"{prefix}_cover_16x9.png")
    cov16.save(p16, quality=98)
    print(f"[OK] Exported 16:9 cover: {p16}", flush=True)

    # 2. 3:4 Vertical Cinema Cover (1200x1600) with seamless upper sky/water extension
    cw_v, ch_v = 1200, 1600
    top_strip = hero_rgb[:140, :, :]
    top_color = tuple(int(v) for v in np.median(top_strip.reshape(-1, 3), axis=0))
    cov34 = Image.new("RGBA", (cw_v, ch_v), (*top_color, 255))
    bgd = ImageDraw.Draw(cov34)
    for y in range(ch_v):
        ratio = y / ch_v
        bgd.line([(0, y), (cw_v, y)], fill=(
            int(top_color[0] * (0.45 + 0.55 * ratio)),
            int(top_color[1] * (0.45 + 0.55 * ratio)),
            int(top_color[2] * (0.45 + 0.55 * ratio)),
            255,
        ))

    crop_x0 = (width - cw_v) // 2
    hero_center = Image.fromarray(hero_rgb[:, crop_x0 : crop_x0 + cw_v]).convert("RGBA")
    mask = Image.new("L", (cw_v, height), 255)
    md = ImageDraw.Draw(mask)
    for y in range(260):
        md.line([(0, y), (cw_v, y)], fill=int(255 * (y / 260.0) ** 1.4))
    hero_center.putalpha(mask)
    cov34.alpha_composite(hero_center, dest=(0, ch_v - height))

    sh34 = Image.new("RGBA", (cw_v, ch_v), (0, 0, 0, 0))
    fg34 = Image.new("RGBA", (cw_v, ch_v), (0, 0, 0, 0))
    sd3, fd3 = ImageDraw.Draw(sh34), ImageDraw.Draw(fg34)

    f_v1 = ImageFont.truetype(font_path, 78)
    f_v2 = ImageFont.truetype(font_path, 168 if len(city_name) <= 3 else 132)
    f_vsub = ImageFont.truetype(font_path, 28)
    try:
        f_v1.set_variation_by_axes([450])
        f_v2.set_variation_by_axes([650])
    except Exception:
        pass

    c1 = list(cover_top_line)
    t1 = 26
    w1 = [fd3.textbbox((0, 0), ch, font=f_v1)[2] - fd3.textbbox((0, 0), ch, font=f_v1)[0] for ch in c1]
    x1 = (cw_v - (sum(w1) + t1 * max(0, len(c1) - 1))) / 2.0
    for ch, w in zip(c1, w1):
        sd3.text((x1, 314), ch, font=f_v1, fill=(0, 0, 0, 190))
        fd3.text((x1, 310), ch, font=f_v1, fill=(232, 206, 152, 240))
        x1 += w + t1

    c2 = list(city_name)
    t2 = 64 if len(c2) <= 2 else 28
    w2 = [fd3.textbbox((0, 0), ch, font=f_v2)[2] - fd3.textbbox((0, 0), ch, font=f_v2)[0] for ch in c2]
    x2 = (cw_v - (sum(w2) + t2 * max(0, len(c2) - 1))) / 2.0
    for ch, w in zip(c2, w2):
        sd3.text((x2, 436), ch, font=f_v2, fill=(0, 0, 0, 220))
        fd3.text((x2, 430), ch, font=f_v2, fill=(255, 255, 255, 255))
        x2 += w + t2

    fd3.line([(cw_v // 2 - 180, 648), (cw_v // 2 + 180, 648)], fill=(218, 182, 115, 185), width=2)
    vb = fd3.textbbox((0, 0), cover_vsub, font=f_vsub)
    vx = (cw_v - (vb[2] - vb[0])) / 2.0
    sd3.text((vx, 674), cover_vsub, font=f_vsub, fill=(0, 0, 0, 180))
    fd3.text((vx, 672), cover_vsub, font=f_vsub, fill=(235, 224, 200, 230))

    sh34 = sh34.filter(ImageFilter.GaussianBlur(radius=9))
    cov34 = Image.alpha_composite(Image.alpha_composite(cov34, sh34), fg34).convert("RGB")
    p34 = os.path.join(out_dir, f"{prefix}_cover_3x4.png")
    cov34.save(p34, quality=98)
    print(f"[OK] Exported 3:4 cover: {p34}", flush=True)


def export_final_qa_sheets(withtext_path: str, beats: list, fps: int, out_dir: str):
    cap = cv2.VideoCapture(withtext_path)
    if not cap.isOpened():
        return

    def grab(t_sec: float):
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(round(t_sec * fps))))
        ok, fr = cap.read()
        return fr if ok else None

    # 1. All-shots titled QA sheet (catches ANY title-on-subject overlap)
    cols = 4
    rows = math.ceil(len(beats) / cols)
    tw, th = 480, 270
    sheet = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
    for idx, b in enumerate(beats):
        fr = grab((b["start"] + b["end"]) / 2.0)
        if fr is None:
            continue
        r, c = divmod(idx, cols)
        tile = cv2.resize(fr, (tw, th), interpolation=cv2.INTER_AREA)
        cv2.rectangle(tile, (0, 0), (88, 28), (0, 0, 0), -1)
        cv2.putText(tile, f"#{idx + 1:02d}", (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (80, 255, 120), 2)
        sheet[r * th : (r + 1) * th, c * tw : (c + 1) * tw] = tile
    p_all = os.path.join(out_dir, "qa_titled_all_sheet.png")
    cv2.imwrite(p_all, sheet)

    # 2. 6-frame strip across final hero shot (catches birds/moving elements crossing finale title)
    last_b = beats[-1]
    span = max(0.2, last_b["end"] - last_b["start"])
    ts = [last_b["start"] + span * (k / 5.0) * 0.96 for k in range(6)]
    fw, fh = 640, 360
    grid = np.zeros((2 * fh, 3 * fw, 3), dtype=np.uint8)
    for idx, t in enumerate(ts):
        fr = grab(t)
        if fr is None:
            continue
        r, c = divmod(idx, 3)
        tile = cv2.resize(fr, (fw, fh), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, f"t={t:.2f}s", (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (80, 255, 120), 2)
        grid[r * fh : (r + 1) * fh, c * fw : (c + 1) * fw] = tile
    p_fin = os.path.join(out_dir, "qa_finale_strip.png")
    cv2.imwrite(p_fin, grid)
    cap.release()
    print(f"[OK] Exported final visual QA sheets: {p_all}, {p_fin}", flush=True)


def render_project(project_dir: str, out_dir: str = None, crf: int = 15, covers_only: bool = False, skip_qa_sheets: bool = False):
    with open(os.path.join(project_dir, "config", "storyboard.json"), "r", encoding="utf-8") as f:
        sb = json.load(f)
    with open(os.path.join(project_dir, "config", "beats.json"), "r", encoding="utf-8") as f:
        beats_cfg = json.load(f)

    width, height = sb.get("resolution", [1920, 1080])
    fps = int(sb.get("fps", beats_cfg.get("fps", 30)))
    font_path = resolve_font_path(sb.get("font_path", ""))
    watermark = sb.get("watermark", "")
    prefix = sb.get("output_prefix") or os.path.basename(project_dir).replace("_arc", "") or "city_arc"

    target_out = out_dir or os.path.join(project_dir, "output")
    os.makedirs(target_out, exist_ok=True)

    if covers_only:
        export_cinema_covers(project_dir, sb, font_path, target_out, prefix, width, height)
        return

    audio_path = os.path.join(project_dir, sb.get("audio_path", "audio/bgm.mp3"))
    shots = sb["shots"]
    beats = beats_cfg["beats"]
    assert len(shots) == len(beats), f"Shot count ({len(shots)}) != beat count ({len(beats)})"

    frame_spans = []
    for b in beats:
        f_start = int(round(b["start"] * fps))
        f_end = int(round(b["end"] * fps))
        frame_spans.append((f_start, f_end, max(1, f_end - f_start)))
    total_frames = frame_spans[-1][1]
    print(f"[INFO] Project={project_dir}, font={font_path}, timeline={total_frames} frames ({total_frames / fps:.3f}s @ {fps}fps)", flush=True)

    total_shots = len(shots)

    def clean_stream():
        for shot, (_, _, nf) in zip(shots, frame_spans):
            for fr in load_shot_frames(project_dir, shot, nf, width, height, fps):
                yield fr

    def texted_stream():
        for shot, (_, _, nf) in zip(shots, frame_spans):
            frames = load_shot_frames(project_dir, shot, nf, width, height, fps)
            t_size = int(shot.get("title_size", 74))
            default_y = 395 if shot["id"] >= total_shots - 1 else 415
            t_y = int(shot.get("title_y", default_y))
            tracking = int(shot.get("tracking", 26 if shot["id"] == total_shots else 18))
            overlay = render_text_overlay(
                shot["title"], font_path, width, height,
                font_size=t_size, watermark=watermark, title_y=t_y, tracking=tracking,
            )
            for fr in frames:
                yield alpha_blend_bgr(fr, overlay)

    withtext_path = os.path.join(target_out, f"{prefix}_master_withtext.mp4")
    clean_path = os.path.join(target_out, f"{prefix}_master_clean.mp4")

    encode_master(texted_stream(), audio_path, withtext_path, total_frames, width, height, fps, crf=crf)
    encode_master(clean_stream(), audio_path, clean_path, total_frames, width, height, fps, crf=crf)
    export_cinema_covers(project_dir, sb, font_path, target_out, prefix, width, height)
    if not skip_qa_sheets:
        export_final_qa_sheets(withtext_path, beats, fps, target_out)
    print("[DONE] ALL DELIVERABLES EXPORTED SUCCESSFULLY!", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Render 《一弧看城市》 master videos, cinema covers, and QA sheets.")
    parser.add_argument("--project-dir", required=True, help="Path to <city>_arc project directory")
    parser.add_argument("--out-dir", default=None, help="Optional override output directory")
    parser.add_argument("--crf", type=int, default=15, help="x264 CRF quality (default: 15)")
    parser.add_argument("--covers-only", action="store_true", help="Only re-export 16:9 and 3:4 covers")
    parser.add_argument("--skip-qa-sheets", action="store_true", help="Skip generating final titled QA sheets")
    args = parser.parse_args()
    render_project(os.path.abspath(args.project_dir), args.out_dir, args.crf, args.covers_only, args.skip_qa_sheets)


if __name__ == "__main__":
    main()
