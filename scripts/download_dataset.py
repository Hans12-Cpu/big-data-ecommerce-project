from pathlib import Path
import shutil

import kagglehub


DATASET = "olistbr/brazilian-ecommerce"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    source = Path(kagglehub.dataset_download(DATASET))
    for csv_file in source.glob("*.csv"):
        shutil.copy2(csv_file, RAW_DIR / csv_file.name)
    print(f"Downloaded {DATASET}")
    print(f"Copied CSV files to {RAW_DIR}")


if __name__ == "__main__":
    main()
