#!/usr/bin/env python3
"""
Place this file in the folder that contains images/ and labels/.
Run:  python split.py
Creates:  train/images, train/labels, valid/images, valid/labels
Random 70/30 split every run.
"""

import random
import shutil
import sys
from pathlib import Path

# ---------------- config ----------------
VALID_RATIO = 0.30          # 30% -> valid, 70% -> train
IMG_EXTS    = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}
SEED        = None          # None = fresh random each run; 42 = reproducible
MOVE        = False         # True = move files (delete originals), False = copy
# ----------------------------------------

# The folder this script sits in = the dataset root
ROOT       = Path(__file__).resolve().parent
IMAGES_DIR = ROOT / "images"
LABELS_DIR = ROOT / "labels"
TRAIN_DIR  = ROOT / "train"
VALID_DIR  = ROOT / "valid"


def collect_pairs():
    """Match images/<stem>.* with labels/<stem>.txt (case-insensitive)."""
    label_index = {
        p.stem.lower(): p
        for p in LABELS_DIR.iterdir()
        if p.is_file() and p.suffix.lower() == ".txt"
    }
    pairs, missing = [], []
    for img in sorted(IMAGES_DIR.iterdir()):
        if not img.is_file() or img.suffix.lower() not in IMG_EXTS:
            continue
        lbl = label_index.get(img.stem.lower())
        if lbl is not None:
            pairs.append((img, lbl))
        else:
            missing.append(img)
    return pairs, missing


def split(pairs, ratio, seed):
    rng = random.Random(seed)      # None -> random each run
    rng.shuffle(pairs)
    n_valid = max(1, int(round(len(pairs) * ratio))) if pairs else 0
    return pairs[n_valid:], pairs[:n_valid]      # (train, valid)


def write_split(items, split_name):
    img_out = ROOT / split_name / "images"
    lbl_out = ROOT / split_name / "labels"
    img_out.mkdir(parents=True, exist_ok=True)
    lbl_out.mkdir(parents=True, exist_ok=True)
    for img, lbl in items:
        if MOVE:
            shutil.move(str(img), img_out / img.name)
            shutil.move(str(lbl), lbl_out / lbl.name)
        else:
            shutil.copy2(img, img_out / img.name)
            shutil.copy2(lbl, lbl_out / lbl.name)
    return img_out


def main():
    if not IMAGES_DIR.is_dir() or not LABELS_DIR.is_dir():
        sys.exit(f"ERROR: expected folders next to this script:\n"
                 f"  {IMAGES_DIR}\n  {LABELS_DIR}")

    pairs, missing = collect_pairs()
    if not pairs:
        sys.exit("ERROR: no image/label pairs found.")

    if missing:
        print(f"[warn] {len(missing)} image(s) have no matching .txt (skipped):")
        for m in missing[:5]:
            print("       ", m.name)
        if len(missing) > 5:
            print(f"        ... and {len(missing) - 5} more")

    train, valid = split(pairs, VALID_RATIO, SEED)

    print(f"\nTotal pairs : {len(pairs)}")
    print(f"  train     : {len(train):5d}  ({len(train)/len(pairs):.1%})")
    print(f"  valid     : {len(valid):5d}  ({len(valid)/len(pairs):.1%})\n")

    write_split(train, "train")
    write_split(valid, "valid")

    print(f"[ok] train -> {TRAIN_DIR}")
    print(f"[ok] valid -> {VALID_DIR}")
    print("\nDone. Run again for a different random split.")


if __name__ == "__main__":
    main()