

import argparse
import csv
import io
import os
import sys
import zipfile
import urllib.request

try:
    import pyreadr
except ImportError:
    pyreadr = None

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import geopandas as gpd
from shapely.geometry import MultiPolygon, Polygon

# ---------------------------------------------------------------------------
# Paths (relative to the backend/ directory, one level up from scripts/)
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR_DEFAULT = os.path.join(BACKEND_DIR, 'data')
IMAGES_DIR = os.path.join(DATA_DIR_DEFAULT, 'kkk_images')
LABELS_CSV = os.path.join(DATA_DIR_DEFAULT, 'kkk_labels.csv')

# Harvard Dataverse public download URL for the replication archive.
# This is the stable persistent URL for the dataset zip.
KKK_DATAVERSE_URL = (
    'https://dataverse.harvard.edu/api/access/dataset/:persistentId/'
    '?persistentId=doi:10.7910/DVN/FA8FVF'
)

# The shapefile inside the zip — update this name if the archive structure
# differs from what was current when this script was written.
# Run with --list-files to inspect the archive without extracting.
SHAPEFILE_NAME_HINT = 'districts'  # case-insensitive substring to find the .shp

# Label binarization threshold (authors' recommended split, Table 1 of paper).
# Compactness scores in preds.RData are on a 0–100 scale.
# 50 is the midpoint (matches the 0.5 threshold in the original 0–1 framing).
COMPACTNESS_THRESHOLD = 50.0

# Rendered image size in pixels (square).
IMAGE_SIZE = 224


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def render_polygon(polygon: Polygon, out_path: str, size: int = IMAGE_SIZE) -> None:
    if isinstance(polygon, MultiPolygon):
        # Use the largest component (by area) for multi-part districts
        polygon = max(polygon.geoms, key=lambda p: p.area)

    xs, ys = polygon.exterior.xy

    fig, ax = plt.subplots(figsize=(1, 1), dpi=size)
    ax.fill(xs, ys, color='white')
    ax.set_aspect('equal')
    ax.axis('off')
    fig.patch.set_facecolor('black')
    ax.set_facecolor('black')

    plt.savefig(out_path, bbox_inches='tight', pad_inches=0, dpi=size)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Dataset helpers
# ---------------------------------------------------------------------------

def find_column(columns, hint: str) -> str | None:
    hint_lower = hint.lower()
    for col in columns:
        if hint_lower in col.lower():
            return col
    return None


def find_shapefile(root: str, hint: str) -> str | None:
    hint_lower = hint.lower()
    for dirpath, _, filenames in os.walk(root):
        for fname in filenames:
            if fname.endswith('.shp') and hint_lower in fname.lower():
                return os.path.join(dirpath, fname)
    # Fallback: return any .shp found
    for dirpath, _, filenames in os.walk(root):
        for fname in filenames:
            if fname.endswith('.shp'):
                return os.path.join(dirpath, fname)
    return None


def download_dataset(dest_dir: str) -> str:
    os.makedirs(dest_dir, exist_ok=True)
    zip_path = os.path.join(dest_dir, 'kkk_dataset.zip')

    if not os.path.exists(zip_path):
        print(f"Downloading KKK dataset from Harvard Dataverse...")
        print(f"  URL: {KKK_DATAVERSE_URL}")
        print("  This may take a few minutes depending on your connection.")
        print("  Alternatively, download manually from:")
        print("  https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/FA8FVF")
        print("  and pass --data-dir to point to the extracted folder.\n")

        try:
            urllib.request.urlretrieve(KKK_DATAVERSE_URL, zip_path)
        except Exception as e:
            print(f"ERROR: Download failed: {e}")
            print(
                "Please download the dataset manually from Harvard Dataverse "
                "(doi:10.7910/DVN/FA8FVF) and re-run with --data-dir pointing "
                "to the extracted directory."
            )
            sys.exit(1)
    else:
        print(f"Found existing archive at {zip_path}, skipping download.")

    extract_dir = os.path.join(dest_dir, 'kkk_extracted')
    if not os.path.exists(extract_dir):
        print(f"Extracting to {extract_dir}...")
        with zipfile.ZipFile(zip_path, 'r') as zf:
            zf.extractall(extract_dir)
    else:
        print(f"Already extracted at {extract_dir}.")

    return extract_dir


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------

def prepare(data_dir: str, scores_rdata: str = None,
            list_files: bool = False, list_columns: bool = False) -> None:
    os.makedirs(IMAGES_DIR, exist_ok=True)

    # ------------------------------------------------------------------
    # Locate the shapefile
    # ------------------------------------------------------------------
    shp_path = find_shapefile(data_dir, SHAPEFILE_NAME_HINT)
    if shp_path is None:
        print(f"ERROR: No shapefile found under {data_dir}")
        print("Inspect the archive contents with --list-files and adjust SHAPEFILE_NAME_HINT.")
        sys.exit(1)
    print(f"Using shapefile: {shp_path}")

    # ------------------------------------------------------------------
    # Load with geopandas
    # ------------------------------------------------------------------
    gdf = gpd.read_file(shp_path)
    print(f"Loaded {len(gdf)} districts.")
    print(f"Columns: {list(gdf.columns)}")

    if list_files:
        for dirpath, _, fnames in os.walk(data_dir):
            for f in fnames:
                print(os.path.join(dirpath, f))
        return

    if list_columns:
        print(gdf.dtypes)
        print(gdf.head())
        return

    # ------------------------------------------------------------------
    # Join compactness scores from preds.RData
    # ------------------------------------------------------------------
    if scores_rdata is None:
        print(
            "ERROR: --scores-rdata is required.\n"
            "Pass the path to preds.RData from the KKK replication archive.\n"
            "Example: --scores-rdata ~/Downloads/dataverse_files/preds.RData"
        )
        sys.exit(1)

    if pyreadr is None:
        print("ERROR: pyreadr is not installed. Run: pip install pyreadr")
        sys.exit(1)

    print(f"Loading compactness scores from: {scores_rdata}")
    rdata = pyreadr.read_r(scores_rdata)
    if 'finalpreds' not in rdata:
        print(f"ERROR: Expected 'finalpreds' data frame in {scores_rdata}. Found: {list(rdata.keys())}")
        sys.exit(1)

    preds_df = rdata['finalpreds'][['district', 'compactness']]
    gdf = gdf.merge(preds_df, left_on='NAME', right_on='district', how='inner')
    print(f"After joining scores: {len(gdf)} districts matched.")

    score_col = 'compactness'
    print(f"Score range: {gdf[score_col].min():.1f} – {gdf[score_col].max():.1f} (0–100 scale)")
    print(f"Binarization threshold: {COMPACTNESS_THRESHOLD} "
          f"(>= threshold → Fair/0, < threshold → Gerrymandered/1)")

    # ------------------------------------------------------------------
    # Drop rows with missing geometry or score
    # ------------------------------------------------------------------
    before = len(gdf)
    gdf = gdf.dropna(subset=[score_col, 'geometry'])
    after = len(gdf)
    if before != after:
        print(f"Dropped {before - after} rows with missing score or geometry.")

    # Reproject to a standard CRS for consistent rendering (equal-area)
    if gdf.crs is not None:
        gdf = gdf.to_crs('EPSG:5070')  # Albers Equal Area, contiguous US

    # ------------------------------------------------------------------
    # Render each district and collect labels
    # ------------------------------------------------------------------
    rows = []
    skipped = 0

    for idx, row in gdf.iterrows():
        geom = row.geometry
        score = float(row[score_col])
        label = 0 if score >= COMPACTNESS_THRESHOLD else 1

        # Build a stable image filename using the DataFrame index
        img_filename = f"district_{idx:06d}.png"
        img_path = os.path.join(IMAGES_DIR, img_filename)

        if not os.path.exists(img_path):
            try:
                render_polygon(geom, img_path)
            except Exception as e:
                print(f"  WARNING: Skipping district {idx} — render failed: {e}")
                skipped += 1
                continue

        rows.append({
            'image_path': img_path,
            'label': label,
            'kkk_score': round(score, 6),
        })

        if (len(rows) + skipped) % 500 == 0:
            print(f"  Processed {len(rows) + skipped} / {len(gdf)} districts "
                  f"({skipped} skipped)...")

    print(f"\nRendering complete: {len(rows)} districts saved, {skipped} skipped.")

    # ------------------------------------------------------------------
    # Write labels CSV
    # ------------------------------------------------------------------
    with open(LABELS_CSV, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['image_path', 'label', 'kkk_score'])
        writer.writeheader()
        writer.writerows(rows)

    label_counts = {0: sum(1 for r in rows if r['label'] == 0),
                    1: sum(1 for r in rows if r['label'] == 1)}
    print(f"Labels CSV written to: {LABELS_CSV}")
    print(f"  Fair (0):          {label_counts[0]:>6,}")
    print(f"  Gerrymandered (1): {label_counts[1]:>6,}")
    print(f"  Total:             {len(rows):>6,}")
    print("\nReady for training. Run: python backend/scripts/train.py")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Prepare King/Kaufman/Komisarchik dataset for CNN training."
    )
    parser.add_argument(
        '--data-dir',
        default=None,
        help=(
            'Path to the directory containing the KKK shapefile (or its parent '
            'extracted directory). If omitted, the script will attempt to download '
            'the dataset automatically from Harvard Dataverse.'
        )
    )
    parser.add_argument(
        '--scores-rdata',
        default=None,
        help=(
            'Path to preds.RData from the KKK replication archive. '
            'This file contains the human-survey compactness scores (0–100 scale) '
            'used as training labels. Required.'
        )
    )
    parser.add_argument(
        '--list-files',
        action='store_true',
        help='Print all files found under --data-dir and exit (for inspection).'
    )
    parser.add_argument(
        '--list-columns',
        action='store_true',
        help='Print shapefile attribute columns and exit (for inspection).'
    )
    args = parser.parse_args()

    if args.data_dir is None:
        # Auto-download into backend/data/kkk_raw/
        raw_dir = os.path.join(DATA_DIR_DEFAULT, 'kkk_raw')
        data_dir = download_dataset(raw_dir)
    else:
        data_dir = args.data_dir

    prepare(data_dir, scores_rdata=args.scores_rdata,
            list_files=args.list_files, list_columns=args.list_columns)


if __name__ == '__main__':
    main()
