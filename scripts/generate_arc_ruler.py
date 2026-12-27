#!/usr/bin/env python3
"""
Generate pixel-pure circular-arc composition rulers for 《一弧看城市 / 城市的弧度》 videos.

Outputs:
  1. arc_ruler_16x9.png     — Pure black (#000000) + pure neutral gray (#505050) solid block ONLY.
                              ZERO white guide lines (prevents image AI from stamping fake white strokes).
  2. arc_overlay_debug.png  — 30% transparent gray block + thin cyan guide curve + apex crosshair
                              for local QA or Jianying/CapCut T3 track alignment ONLY.
"""

import argparse
import os
import cv2
import numpy as np


def compute_arc_circle(width: int, apex_y: int, edge_y: int):
    half_w = width / 2.0
    sagitta = float(edge_y - apex_y)
    if sagitta <= 0:
        raise ValueError(f"edge_y ({edge_y}) must be greater than apex_y ({apex_y})")
    radius = (half_w ** 2 + sagitta ** 2) / (2.0 * sagitta)
    center_x = width // 2
    center_y = apex_y + radius
    return center_x, center_y, radius


def generate_rulers(out_dir: str, width: int = 1920, height: int = 1080, apex_y: int = 580, edge_y: int = 980) -> None:
    os.makedirs(out_dir, exist_ok=True)
    center_x, center_y, radius = compute_arc_circle(width, apex_y, edge_y)

    yy, xx = np.ogrid[:height, :width]
    dist_sq = (xx - center_x) ** 2 + (yy - center_y) ** 2
    inside_arc = dist_sq <= radius ** 2

    # 1. Pure black + pure gray solid block ruler (ZERO white lines!)
    ruler = np.zeros((height, width, 3), dtype=np.uint8)
    ruler[inside_arc] = (80, 80, 80)

    ruler_path = os.path.join(out_dir, "arc_ruler_16x9.png")
    cv2.imwrite(ruler_path, ruler)

    unique_vals = np.unique(ruler.reshape(-1, 3), axis=0)
    actual_apex_y = int(np.where(inside_arc[:, center_x])[0][0])
    actual_edge_y = int(np.where(inside_arc[:, 0])[0][0])

    assert len(unique_vals) == 2, f"Purity check failed! Found colors: {unique_vals.tolist()}"
    assert abs(actual_apex_y - apex_y) <= 1, f"Apex mismatch: {actual_apex_y} vs {apex_y}"

    print(f"[OK] Pure AI ruler: {ruler_path}")
    print(f"     Canvas={width}x{height}, center=({center_x}, {center_y:.1f}), R={radius:.1f}")
    print(f"     Verified apex_y={actual_apex_y}, edge_y={actual_edge_y}, unique_rgb={unique_vals.tolist()}")

    # 2. Semi-transparent calibration overlay (local QA / Jianying T3 track ONLY — NEVER feed to image AI)
    overlay = np.zeros((height, width, 4), dtype=np.uint8)
    overlay[inside_arc] = (140, 140, 140, 76)  # ~30% opacity
    dist = np.sqrt(dist_sq.astype(np.float32))
    curve_band = np.abs(dist - radius) <= 2.0
    overlay[curve_band] = (255, 220, 0, 210)
    cv2.line(overlay, (center_x - 24, apex_y), (center_x + 24, apex_y), (0, 200, 255, 230), 2)
    cv2.line(overlay, (center_x, apex_y - 24), (center_x, apex_y + 24), (0, 200, 255, 230), 2)

    overlay_path = os.path.join(out_dir, "arc_overlay_debug.png")
    cv2.imwrite(overlay_path, overlay)
    print(f"[OK] Debug / Jianying T3 overlay: {overlay_path}")


def main():
    parser = argparse.ArgumentParser(description="Generate pure-block 16:9 circular-arc rulers.")
    parser.add_argument("--out-dir", default="./ruler", help="Output directory for ruler PNG files")
    parser.add_argument("--width", type=int, default=1920, help="Canvas width (default: 1920)")
    parser.add_argument("--height", type=int, default=1080, help="Canvas height (default: 1080)")
    parser.add_argument("--apex-y", type=int, default=580, help="Target arc apex Y coordinate (default: 580)")
    parser.add_argument("--edge-y", type=int, default=980, help="Target arc edge Y at x=0/width (default: 980)")
    args = parser.parse_args()
    generate_rulers(args.out_dir, args.width, args.height, args.apex_y, args.edge_y)


if __name__ == "__main__":
    main()
