from pathlib import Path

import yaml

CAU_HINH_PATH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


def doc_cau_hinh():
    with open(CAU_HINH_PATH, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)["nap_du_lieu"]
    if not cfg.get("dataset"):
        raise ValueError("Thiếu 'dataset' trong cau_hinh.yaml")
    return cfg
