import logging
import shutil
from pathlib import Path
from typing import Any

import kagglehub
import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import (
    BangRongError,
    DuLieuError,
    KhongTimThayTepError,
    LopNapCoSo,
)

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


class BoHopNhatOlist:
    """Hop nhat ba nguon don hang, chi tiet mat hang va san pham theo khoa."""

    def __init__(
        self,
        nap_don_hang: LopNapCoSo,
        nap_chi_tiet: LopNapCoSo,
        nap_san_pham: LopNapCoSo,
        khoa_don_hang: str = "order_id",
        khoa_san_pham: str = "product_id",
    ) -> None:
        """Khoi tao bo hop nhat tu ba doi tuong bo nap (quan he chua).

        Tham so:
            nap_don_hang: doi tuong nap bang don hang.
            nap_chi_tiet: doi tuong nap bang chi tiet mat hang.
            nap_san_pham: doi tuong nap bang san pham.
            khoa_don_hang: ten cot khoa ghep giua chi tiet va don hang.
            khoa_san_pham: ten cot khoa ghep giua chi tiet va san pham.
        """
        self.nap_don_hang = nap_don_hang
        self.nap_chi_tiet = nap_chi_tiet
        self.nap_san_pham = nap_san_pham
        self.khoa_don_hang = khoa_don_hang
        self.khoa_san_pham = khoa_san_pham

    @classmethod
    def tu_thu_muc(
        cls,
        thu_muc: str | Path,
        cfg: dict[str, Any] | None = None,
    ) -> "BoHopNhatOlist":
        """Tao BoHopNhatOlist tu duong dan thu muc va cau_hinh.yaml.

        Tham so:
            thu_muc: thu muc chua ba tep CSV Olist (vi du data/raw).
            cfg: tu dien cau hinh (neu None thi doc tu cau_hinh.yaml).

        Tra ve:
            Doi tuong BoHopNhatOlist da gan san ba bo nap CSV.
        """
        goc = Path(thu_muc)
        du_lieu_cfg = cfg or doc_cau_hinh()
        cfg_nap = du_lieu_cfg.get("nap_du_lieu", du_lieu_cfg)
        bang = cfg_nap["bang"]
        khoa = cfg_nap["khoa_ghep"]

        return cls(
            nap_don_hang=NapCsv(
                goc / bang["don_hang"]["ten_tep"],
                bang["don_hang"]["cot_bat_buoc"],
            ),
            nap_chi_tiet=NapCsv(
                goc / bang["chi_tiet"]["ten_tep"],
                bang["chi_tiet"]["cot_bat_buoc"],
            ),
            nap_san_pham=NapCsv(
                goc / bang["san_pham"]["ten_tep"],
                bang["san_pham"]["cot_bat_buoc"],
            ),
            khoa_don_hang=khoa["don_hang"],
            khoa_san_pham=khoa["san_pham"],
        )

    def hop_nhat(self) -> pd.DataFrame:
        """Doc ba bang va ghep theo khoa, dong thoi ghi log dong lech khoa.

        Tra ve:
            Bang du lieu sau khi hop nhat o muc chi tiet mat hang.
        """
        df_don = self.nap_don_hang.doc_du_lieu()
        df_ct = self.nap_chi_tiet.doc_du_lieu()
        df_sp = self.nap_san_pham.doc_du_lieu()

        don_khong_mat_hang = set(df_don[self.khoa_don_hang]) - set(
            df_ct[self.khoa_don_hang]
        )
        logger.info(
            "Doi chieu khoa %s: co %d don hang khong co dong mat hang.",
            self.khoa_don_hang,
            len(don_khong_mat_hang),
        )

        df_ghep = pd.merge(
            df_ct,
            df_don,
            on=self.khoa_don_hang,
            how="left",
            indicator="_kiem_don",
        )
        lech_don = int((df_ghep["_kiem_don"] == "left_only").sum())
        if lech_don > 0:
            logger.warning("Co %d dong mat hang khong khop bang don hang.", lech_don)
        df_ghep = df_ghep.drop(columns=["_kiem_don"])

        df_cuoi = pd.merge(
            df_ghep,
            df_sp,
            on=self.khoa_san_pham,
            how="left",
            indicator="_kiem_sp",
        )
        lech_sp = int((df_cuoi["_kiem_sp"] == "left_only").sum())
        if lech_sp > 0:
            logger.warning("Co %d dong mat hang khong khop bang san pham.", lech_sp)
        df_cuoi = df_cuoi.drop(columns=["_kiem_sp"])

        logger.info(
            "Hop nhat hoan tat: %d dong, %d cot.",
            len(df_cuoi),
            len(df_cuoi.columns),
        )
        return df_cuoi


class TrinhDieuPhoiNap:
    """Chon bo nap phu hop cho duong dan tep don le hoac thu muc Olist."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao voi duong dan tep hoac thu muc can nap.

        Tham so:
            duong_dan: duong dan toi tep (.csv/.json) hoac thu muc chua CSV.
        """
        self.duong_dan = Path(duong_dan)

    def thuc_thi(self) -> pd.DataFrame:
        """Nap va tra ve DataFrame tu duong dan da cung cap.

        Tra ve:
            Bang du lieu doc tu tep don le hoac hop nhat tu thu muc.

        Ngoai le:
            KhongTimThayTepError: khi duong dan khong ton tai.
            DuLieuError: khi dinh dang tep khong duoc ho tro.
        """
        if not self.duong_dan.exists():
            raise KhongTimThayTepError(f"Duong dan khong ton tai: {self.duong_dan}")

        if self.duong_dan.is_dir():
            return BoHopNhatOlist.tu_thu_muc(self.duong_dan).hop_nhat()

        duoi = self.duong_dan.suffix.lower()
        if duoi == ".csv":
            return NapCsv(self.duong_dan).doc_du_lieu()
        if duoi == ".json":
            return NapJson(self.duong_dan).doc_du_lieu()

        raise DuLieuError(f"Dinh dang tep khong ho tro: {duoi}")


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tu thu muc nguon Olist hoac mot tep du lieu don le.

    Tham so:
        duong_dan: duong dan toi thu muc (vi du 'data/raw') hoac tep (.csv/.json).

    Tra ve:
        Bang du lieu DataFrame da kiem tra hop le (khong ghi tep ra dia).

    Ngoai le:
        KhongTimThayTepError: khi duong dan khong ton tai.
        BangRongError: khi bang du lieu rong.
        ThieuCotError: khi thieu cot bat buoc.
        CotToanThieuError: khi mot cot bat buoc chua toan gia tri NaN.
    """
    return TrinhDieuPhoiNap(duong_dan).thuc_thi()
