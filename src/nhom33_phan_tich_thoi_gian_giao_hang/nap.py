import logging
import shutil
from pathlib import Path
from typing import Any

import kagglehub
import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import BangRongError, LopNapCoSo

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

    tep_con_thieu = [p for p in danh_sach_tep if not p.exists()]
    if not tep_con_thieu:
        logger.info(
            "Da co du %d tep trong %s, bo qua tai API.",
            len(danh_sach_tep),
            thu_muc_raw,
        )
        return danh_sach_tep

    thu_muc_raw.mkdir(parents=True, exist_ok=True)
    nguon = Path(kagglehub.dataset_download(cfg_nap["dataset"]))

    for dich in tep_con_thieu:
        shutil.copy(nguon / dich.name, dich)
        logger.info("Da luu tep moi vao bo dem: %s", dich)

    return danh_sach_tep


class NapCsv(LopNapCoSo):
    """Bo nap du lieu cho dinh dang tep bang phang CSV."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        phan_cach: str = ",",
    ) -> None:
        """Khoi tao bo nap CSV voi ky tu phan cach cot.

        Tham so:
            duong_dan: duong dan toi tep CSV.
            cot_bat_buoc: danh sach ten cot bat buoc phai co.
            phan_cach: ky tu ngan cach giua cac cot (mac dinh la dau phay).
        """
        super().__init__(duong_dan, cot_bat_buoc)
        self.phan_cach = phan_cach

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tep CSV va kiem tra cac ca bien du lieu.

        Tra ve:
            Bang du lieu DataFrame doc tu tep CSV.

        Ngoai le:
            KhongTimThayTepError: khi tep CSV khong ton tai.
            BangRongError: khi tep CSV rong hoac khong co du lieu.
            ThieuCotError: khi thieu cot trong danh sach bat buoc.
            CotToanThieuError: khi mot cot bat buoc chua toan NaN.
        """
        self.kiem_tra_duong_dan()
        logger.info("Bat dau doc CSV bang %r", self)
        try:
            df = pd.read_csv(
                self.duong_dan,
                sep=self.phan_cach,
                encoding="utf-8",
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tep CSV khong co du lieu: {self.duong_dan}") from loi

        return self.kiem_tra_bang(df)


class NapJson(LopNapCoSo):
    """Bo nap du lieu cho dinh dang tep JSON."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
        dinh_dang_json: str = "records",
    ) -> None:
        """Khoi tao bo nap JSON voi kieu cau truc ban ghi.

        Tham so:
            duong_dan: duong dan toi tep JSON.
            cot_bat_buoc: danh sach ten cot bat buoc phai co.
            dinh_dang_json: kieu cau truc orient khi doc JSON bang pandas.
        """
        super().__init__(duong_dan, cot_bat_buoc)
        self.dinh_dang_json = dinh_dang_json

    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc tep JSON va kiem tra cac ca bien du lieu.

        Tra ve:
            Bang du lieu DataFrame doc tu tep JSON.

        Ngoai le:
            KhongTimThayTepError: khi tep JSON khong ton tai.
            BangRongError: khi tep JSON rong hoac sai cau truc.
            ThieuCotError: khi thieu cot trong danh sach bat buoc.
            CotToanThieuError: khi mot cot bat buoc chua toan NaN.
        """
        self.kiem_tra_duong_dan()
        logger.info("Bat dau doc JSON bang %r", self)
        try:
            df = pd.read_json(
                self.duong_dan,
                orient=self.dinh_dang_json,
                encoding="utf-8",
            )
        except ValueError as loi:
            raise BangRongError(
                f"Tep JSON rong hoac sai dinh dang: {self.duong_dan}"
            ) from loi

        return self.kiem_tra_bang(df)
