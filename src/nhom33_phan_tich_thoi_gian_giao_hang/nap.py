import logging
import shutil
from pathlib import Path
from typing import Any

import kagglehub

from .cau_hinh import doc_cau_hinh

logger = logging.getLogger(__name__)


def tai_du_lieu_neu_thieu(cfg: dict[str, Any] | None = None) -> list[Path]:
    """Tai du lieu Olist ve data/raw neu chua co du tep trong bo dem.

    Tham so:
        cfg: tu dien cau hinh (neu None thi tu dong doc tu cau_hinh.yaml).

    Tra ve:
        Danh sach duong dan cac tep CSV trong thu muc raw.
    """
    du_lieu_cfg = cfg or doc_cau_hinh()
    cfg_nap = du_lieu_cfg.get("nap_du_lieu", du_lieu_cfg)

    thu_muc_raw = Path(cfg_nap["thu_muc_raw"])
    danh_sach_tep = [thu_muc_raw / ten for ten in cfg_nap["file_can_lay"]]

    tep_con_thieu = [duong_dan for duong_dan in danh_sach_tep if not duong_dan.exists()]
    if not tep_con_thieu:
        logger.info(
            "Da co du %d tep trong %s, bo qua tai API.", len(danh_sach_tep), thu_muc_raw
        )
        return danh_sach_tep

    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    nguon = Path(kagglehub.dataset_download(cfg_nap["dataset"]))

    for dich in tep_con_thieu:
        shutil.copy(nguon / dich.name, dich)
        logger.info("Da luu tep moi vao bo dem: %s", dich)

    return danh_sach_tep
