from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhError

CAU_HINH_PATH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


def doc_cau_hinh(duong_dan: str | Path | None = None) -> dict[str, Any]:
    """Doc va kiem tra tep cau hinh YAML cua du an.

    Tham so:
        duong_dan: duong dan toi tep YAML (mac dinh la cau_hinh.yaml o goc kho).

    Tra ve:
        Tu dien chua toan bo tham so cau hinh cua du an.

    Ngoai le:
        CauHinhError: khi tep khong ton tai hoac thieu khoa bat buoc.
    """
    tep = Path(duong_dan) if duong_dan is not None else CAU_HINH_PATH
    if not tep.exists():
        raise CauHinhError(f"Khong tim thay tep cau hinh: {tep}")

    with open(tep, encoding="utf-8") as f:
        du_lieu = yaml.safe_load(f)

    if not isinstance(du_lieu, dict) or "nap_du_lieu" not in du_lieu:
        raise CauHinhError(f"Tep {tep} thieu muc 'nap_du_lieu'.")

    if not du_lieu["nap_du_lieu"].get("dataset"):
        raise CauHinhError(f"Thieu khoa 'dataset' trong muc nap_du_lieu cua {tep}.")

    return du_lieu
