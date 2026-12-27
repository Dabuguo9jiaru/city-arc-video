#!/usr/bin/env python3
"""
Visual arc-alignment & title-clearance QA contact sheet generator for ANY 《一弧看城市》 project.

Usage:
  python check_arc_alignment.py --project-dir ./chengdu_arc
"""

import argparse
import json
import math
import os
import cv2
import numpy as np


def compute_arc_circle(width: int, apex_y: int, edge_y: int):
    half_w = width / 2.0
    sagitta = float(edge_y - apex_y)
    radius = (half_w ** 2 + sagitta ** 2) / (2.0 * sagitta)
    return width // 2, apex_y + radius, radius


def load_shot_frame(project_dir: str, slug: str):
    vid_path = os.path.join(project_dir, "assets", "videos", f"{slug}.mp4")
    if os.path.exists(vid_path):
        cap = cv2.VideoCapture(vid_path)
        ok, frame = cap.read()
        cap.release()
        if ok and frame is not None:
            return frame, "video"

    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        img_path = os.path.join(project_dir, "assets", "images", f"{slug}{ext}")
        if os.path.exists(img_path):
            frame = cv2.imread(img_path)
            if frame is not None:
                return frame, "image"
    return None, None


def fit_frame(frame: np.ndarray, width: int, height: int, y_offset: int = 0, scale_override: float = 1.0) -> np.ndarray:
    h, w = frame.shape[:2]
    base_scale = max(width / w, height / h)
    shift_margin = 1.0 + (abs(y_offset) * 2.2) / height
    scale = base_scale * max(scale_override, shift_margin)
    nw = int(round(w * scale))
    nh = int(round(h * scale))
    resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    x0 = (nw - width) // 2
    cy = max(0, min(nh - height, (nh - height) // 2 - int(y_offset)))
    return resized[cy : cy + height, x0 : x0 + width]


def estimate_apex_y(frame: np.ndarray, center_x: int, apex_y: int) -> int:
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
    h = gray.shape[0]
    y_top, y_bot = int(h * 0.26), int(h * 0.80)
    strip = gray[y_top:y_bot, max(0, center_x - 100) : center_x + 100]
    row_mean = np.mean(strip, axis=1)
    bg_level = np.percentile(gray[int(h * 0.05) : int(h * 0.24), max(0, center_x - 240) : center_x + 240], 60)
    grad = np.abs(np.gradient(row_mean))
    diff = np.maximum(0.0, row_mean - bg_level)
    score = grad * 2.2 + diff * 0.25
    thresh = max(12.0, float(np.percentile(score, 85)) * 0.65)
    hits = np.where(score >= thresh)[0]
    if len(hits) == 0:
        return apex_y
    first = int(hits[0])
    window = score[first : min(len(score), first + 40)]
    return y_top + first + int(np.argmax(window))


def draw_guides(img: np.ndarray, center_x: int, center_y: float, radius: float, apex_y: int, title_y: int) -> np.ndarray:
    out = img.copy()
    width = out.shape[1]
    xs = np.arange(0, width, 4)
    inside = radius ** 2 - (xs - center_x) ** 2
    valid = inside >= 0
    xs = xs[valid]
    ys = np.round(center_y - np.sqrt(inside[valid])).astype(np.int32)
    pts = np.stack([xs, ys], axis=1).reshape(-1, 1, 2)
    cv2.polylines(out, [pts], False, (255, 220, 0), 4, cv2.LINE_AA)
    cv2.drawMarker(out, (center_x, apex_y), (0, 200, 255), cv2.MARKER_CROSS, 28, 2)
    # Subtle magenta horizontal line showing title vertical center
    cv2.line(out, (center_x - 320, title_y), (center_x + 320, title_y), (255, 110, 255), 2, cv2.LINE_AA)
    return out


def run_qa(project_dir: str, out_dir: str = None):
    sb_path = os.path.join(project_dir, "config", "storyboard.json")
    with open(sb_path, "r", encoding="utf-8") as f:
        sb = json.load(f)

    width, height = sb.get("resolution", [1920, 1080])
    apex_y = int(sb.get("arc_apex_y", 580))
    edge_y = int(sb.get("arc_edge_y", 980))

    beats_path = os.path.join(project_dir, "config", "beats.json")
    if os.path.exists(beats_path):
        with open(beats_path, "r", encoding="utf-8") as f:
            bcfg = json.load(f)
        geom = bcfg.get("arc_geometry", {})
        apex_y = int(geom.get("apex_y", apex_y))
        edge_y = int(geom.get("edge_y", edge_y))

    center_x, center_y, radius = compute_arc_circle(width, apex_y, edge_y)
    shots = sb["shots"]
    cols = 4
    rows = math.ceil(len(shots) / cols)
    tile_w, tile_h = 480, 270
    sheet = np.zeros((rows * tile_h, cols * tile_w, 3), dtype=np.uint8)

    report = []
    missing = []
    total = len(shots)
    for idx, shot in enumerate(shots):
        frame, kind = load_shot_frame(project_dir, shot["slug"])
        r, c = divmod(idx, cols)
        y0, x0 = r * tile_h, c * tile_w
        if frame is None:
            missing.append(shot["slug"])
            tile = np.full((tile_h, tile_w, 3), (30, 20, 20), dtype=np.uint8)
            cv2.putText(tile, f"#{shot['id']:02d} MISSING", (20, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (80, 80, 255), 2)
            sheet[y0 : y0 + tile_h, x0 : x0 + tile_w] = tile
            continue

        fitted = fit_frame(frame, width, height, int(shot.get("y_offset", 0)), float(shot.get("scale_override", 1.0)))
        apex_est = estimate_apex_y(fitted, center_x, apex_y)
        dy = apex_y - apex_est
        default_ty = 395 if shot["id"] >= total - 1 else 415
        title_y = int(shot.get("title_y", default_ty))
        guided = draw_guides(fitted, center_x, center_y, radius, apex_y, title_y)
        tile = cv2.resize(guided, (tile_w, tile_h), interpolation=cv2.INTER_AREA)

        status_col = (80, 255, 120) if abs(dy) <= 45 else (0, 165, 255)
        label = f"#{shot['id']:02d} [{kind[0].upper()}] apex~{apex_est} dy={dy:+d}"
        cv2.rectangle(tile, (0, 0), (tile_w, 30), (0, 0, 0), -1)
        cv2.putText(tile, label, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.56, status_col, 1, cv2.LINE_AA)
        sheet[y0 : y0 + tile_h, x0 : x0 + tile_w] = tile

        report.append({
            "id": shot["id"],
            "slug": shot["slug"],
            "title": shot["title"],
            "kind": kind,
            "raw_shape": list(frame.shape[:2]),
            "estimated_apex_y": apex_est,
            "dy_from_target": dy,
            "applied_y_offset": int(shot.get("y_offset", 0)),
            "title_y": title_y,
        })

    target_out = out_dir or os.path.join(project_dir, "output")
    os.makedirs(target_out, exist_ok=True)
    sheet_path = os.path.join(target_out, "qa_arc_contact_sheet.png")
    rep_path = os.path.join(target_out, "qa_arc_report.json")
    cv2.imwrite(sheet_path, sheet)
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump({"target_apex_y": apex_y, "missing": missing, "shots": report}, f, ensure_ascii=False, indent=2)

    print(f"[OK] Contact sheet: {sheet_path}")
    print(f"[OK] Present: {len(report)}/{total}, Missing: {len(missing)}")
    if missing:
        print("     Missing slugs:", missing)
    for item in report:
        flag = "OK" if abs(item["dy_from_target"]) <= 45 else "CHECK"
        print(f"  #{item['id']:02d} {item['slug']:26s} [{item['kind']:5s}] apex~{item['estimated_apex_y']:3d} dy={item['dy_from_target']:+4d}  {flag}")


def main():
    parser = argparse.ArgumentParser(description="Audit arc alignment and title clearance for a city-arc project.")
    parser.add_argument("--project-dir", required=True, help="Path to <city>_arc project directory")
    parser.add_argument("--out-dir", default=None, help="Optional override directory for QA outputs")
    args = parser.parse_args()
    run_qa(os.path.abspath(args.project_dir), args.out_dir)


if __name__ == "__main__":
    main()
