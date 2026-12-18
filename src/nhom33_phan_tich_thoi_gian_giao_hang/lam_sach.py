"""Mo-dun lam sach, chuan hoa va hop nhat du lieu don hang Olist."""

import logging
from pathlib import Path

import pandas as pd
import yaml

from .lop_co_so import (
    BangRongError,
    CotToanThieuError,
    DuLieuError,
    ThieuCotError,
)

_LOGGER = logging.getLogger(__name__)
_CAU_HINH_PATH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
_TU_KHOA_NGAY_MAC_DINH = ("_timestamp", "_date", "ngay")


class BoLamSach:
    """Lop chiu trach nhiem lam sach, chuan hoa va hop nhat du lieu."""

    def __init__(
        self,
        du_lieu: pd.DataFrame | str,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        """Khoi tao doi tuong BoLamSach va kiem tra rang buoc dau vao.

        Tham so:
            du_lieu: DataFrame hoac duong dan tep CSV dau vao.
            cot_bat_buoc: danh sach ten cot bat buoc phai co va khong toan NaN.

        Ngoai le:
            BangRongError : khi bang rong
            ThieuCotError : khi thieu cot bat buoc
            CotToanThieuError : khi cot toan NaN

        """
        # 1. Kiem tra kieu du lieu cua doi so dau vao co phai la duong dan hay khong
        if isinstance(du_lieu, str):
            df = pd.read_csv(du_lieu)
        else:
            df = du_lieu.copy()  # Sao chep DataFrame de tranh thay doi du lieu goc

        # 2. Kiem tra xem DataFrame co rong hay khong
        if df.empty:
            raise BangRongError("Bảng dữ liệu rỗng!")

        # 3. Kiem tra xem DataFrame co thieu cot bat buoc hay khong
        if cot_bat_buoc:
            for col in cot_bat_buoc:
                if col not in df.columns:
                    raise ThieuCotError(f"Bảng dữ liệu thiếu cột bắt buộc: {col}")
                if df[col].isna().all():
                    raise CotToanThieuError(f"Cột bắt buộc '{col}' toàn giá trị NaN!")

        self.so_luong_ban_dau = len(df)
        self.df = df

    def xu_ly_trung(self) -> "BoLamSach":
        """Xu ly cac gia tri trung lap trong DataFrame.

        Tra ve:
            Chinh doi tuong BoLamSach (self) de ho tro goi noi chuoi.
        """
        self.df = self.df.drop_duplicates()
        return self

    def xu_ly_thieu(self, mac_dinh: object = None) -> "BoLamSach":
        """Xu ly cac gia tri thieu trong DataFrame.

        Tham so:
            mac_dinh: gia tri dien thay the neu khac None; nguoc lai xoa dong thieu.

        Tra ve:
            Chinh doi tuong BoLamSach (self) de ho tro goi noi chuoi.
        """
        if mac_dinh is not None:
            self.df = self.df.fillna(mac_dinh)
        else:
            self.df = self.df.dropna()
        return self

    def ep_kieu_ngay(self, ten_cot: str, dinh_dang: str | None = None) -> "BoLamSach":
        """Ep kieu du lieu cua cot ngay thang ve dinh dang chuan.

        Tham so:
            ten_cot: ten cot ngay/gio can ep kieu.
            dinh_dang: chuoi dinh dang thoi gian (tuy chon).

        Tra ve:
            Chinh doi tuong BoLamSach (self) de ho tro goi noi chuoi.
        """
        self.df[ten_cot] = pd.to_datetime(
            self.df[ten_cot], format=dinh_dang, errors="coerce"
        )
        return self

    def chuan_hoa_chuoi(
        self,
        ten_cot: str,
        tu_dien_thay_the: dict[str, str] | None = None,
    ) -> "BoLamSach":
        """Chuan hoa chuoi: cat khoang trang hai dau, viet thuong va gop khoang trang thua.

        Tham so:
            ten_cot: ten cot chuoi can chuan hoa.
            tu_dien_thay_the: tu dien anh xa tu dong nghia (tuy chon).

        Tra ve:
            Chinh doi tuong BoLamSach (self) de ho tro goi noi chuoi.
        """
        chuoi = (
            self.df[ten_cot]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )

        if tu_dien_thay_the:
            chuoi = chuoi.replace(tu_dien_thay_the)

        self.df[ten_cot] = chuoi
        return self

    def noi_bang(
        self,
        du_lieu_khac: pd.DataFrame | str,
        cot_chung: str,
        kieu_noi: str = "inner",
    ) -> "BoLamSach":
        """Hop nhat 2 bang (kieu noi mac dinh = 'inner').

        Tham so:
            du_lieu_khac: DataFrame hoac duong dan tep CSV cua bang phu.
            cot_chung: ten cot khoa chung dung de ghep hai bang.
            kieu_noi: kieu hop nhat bang (inner, left, right, outer).

        Tra ve:
            Chinh doi tuong BoLamSach (self) sau khi da hop nhat bang.
        """
        if isinstance(du_lieu_khac, str):
            df_khac = pd.read_csv(du_lieu_khac)
        else:
            df_khac = du_lieu_khac.copy()

        # Chuan hoa cot khoa o CA HAI BANG truoc khi noi
        self.df[cot_chung] = (
            self.df[cot_chung]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )
        df_khac[cot_chung] = (
            df_khac[cot_chung]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )

        # Noi 2 bang
        self.df = pd.merge(self.df, df_khac, on=cot_chung, how=kieu_noi)
        return self

    @property
    def so_dong_sach(self) -> int:
        """So luong dong sau khi lam sach."""
        return len(self.df)

    @property
    def ti_le_loai_bo(self) -> float:
        """Ty le loai bo (%) so voi so luong dong ban dau."""
        return round(
            ((self.so_luong_ban_dau - self.so_dong_sach) / self.so_luong_ban_dau) * 100,
            2,
        )


class QuyTrinhLamSach(BoLamSach):
    """Dieu phoi quy trinh lam sach du lieu ke thua tu BoLamSach."""

    def __init__(
        self,
        du_lieu: pd.DataFrame | str,
        cau_hinh: dict[str, object] | None = None,
    ) -> None:
        """Khoi tao quy trinh lam sach tu DataFrame va cau hinh YAML.

        Tham so:
            du_lieu: DataFrame hoac duong dan tep CSV dau vao.
            cau_hinh: tu dien cau hinh lam sach (neu None thi doc tu cau_hinh.yaml).

        Ngoai le:
            BangRongError : khi bang rong
            ThieuCotError : khi thieu cot bat buoc
            CotToanThieuError : khi cot toan NaN
        """
        cfg = cau_hinh if cau_hinh is not None else self._doc_cau_hinh()
        cot_bat_buoc = cfg.get("cot_bat_buoc")
        super().__init__(du_lieu, cot_bat_buoc=cot_bat_buoc)

        for col in self.df.columns:
            if self.df[col].isna().all():
                raise CotToanThieuError(f"Cot '{col}' toan gia tri thieu (NaN)!")

        self._tu_khoa_ngay = tuple(
            cfg.get("tu_khoa_cot_ngay") or _TU_KHOA_NGAY_MAC_DINH
        )
        self._cot_ngay = cfg.get("cot_ngay")
        self._cot_chuoi = cfg.get("cot_chuoi")
        self._tu_dien_thay_the = cfg.get("tu_dien_thay_the") or None
        self._mac_dinh_thieu = cfg.get("mac_dinh_thieu")
        quy_tac_tt = cfg.get("chuan_hoa_trang_thai_da_giao")
        self._chuan_hoa_trang_thai = (
            quy_tac_tt if isinstance(quy_tac_tt, dict) else None
        )

    @staticmethod
    def _doc_cau_hinh() -> dict[str, object]:
        """Doc muc lam_sach tu tep cau_hinh.yaml neu ton tai.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien cau hinh cho khau lam sach (rong neu chua khai bao).

        Ngoai le:
            Khong phat ngoai le khi tep chua co muc lam_sach.
        """
        if not _CAU_HINH_PATH.exists():
            return {}
        with open(_CAU_HINH_PATH, encoding="utf-8") as tep:
            du_lieu_yaml = yaml.safe_load(tep) or {}
        muc = du_lieu_yaml.get("lam_sach")
        return muc if isinstance(muc, dict) else {}

    @staticmethod
    def _la_cot_ngay(
        ten_cot: str,
        series: pd.Series,
        tu_khoa_ngay: tuple[str, ...],
    ) -> bool:
        """Kiem tra cot co phai cot ngay/gio can ep kieu hay khong."""
        if pd.api.types.is_datetime64_any_dtype(series):
            return False
        ten_thuong = str(ten_cot).lower()
        return any(tu_khoa in ten_thuong for tu_khoa in tu_khoa_ngay)

    @staticmethod
    def _la_cot_chuoi(series: pd.Series) -> bool:
        """Kiem tra Series co kieu chuoi (tuong thich pandas 2.x va 3.x)."""
        return bool(
            pd.api.types.is_string_dtype(series) or series.dtype == object
        )

    def _chuan_hoa_trang_thai_don(self) -> None:
        """Chuan hoa trang thai don hang khi da co ngay giao khach hang."""
        if not self._chuan_hoa_trang_thai:
            return
        cot_tt = str(self._chuan_hoa_trang_thai.get("cot_trang_thai", ""))
        cot_ngay = str(self._chuan_hoa_trang_thai.get("cot_ngay_giao", ""))
        tt_cu = str(self._chuan_hoa_trang_thai.get("trang_thai_cu", "")).strip().lower()
        tt_moi = str(self._chuan_hoa_trang_thai.get("trang_thai_moi", "")).strip().lower()
        if (
            not cot_tt
            or not cot_ngay
            or not tt_cu
            or not tt_moi
            or cot_tt not in self.df.columns
            or cot_ngay not in self.df.columns
        ):
            return

        dieu_kien = (self.df[cot_tt] == tt_cu) & self.df[cot_ngay].notna()
        so_dong_doi = int(dieu_kien.sum())
        if so_dong_doi > 0:
            self.df.loc[dieu_kien, cot_tt] = tt_moi
            _LOGGER.info(
                "Chuan hoa trang thai '%s' -> '%s' cho %d dong da co ngay giao",
                tt_cu,
                tt_moi,
                so_dong_doi,
            )

    def chay(self) -> pd.DataFrame:
        """Thuc thi day du cac buoc lam sach va ghi nhat ky.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame da duoc lam sach, chi so danh lai tu 0.

        Ngoai le:
            BangRongError : khi bang rong
            ThieuCotError : khi thieu cot bat buoc
            CotToanThieuError : khi cot toan NaN
        """
        _LOGGER.info("Bat dau lam sach: %d dong vao", self.so_luong_ban_dau)

        ds_cot_ngay = (
            [c for c in self._cot_ngay if c in self.df.columns]
            if self._cot_ngay is not None
            else [
                c
                for c in self.df.columns
                if self._la_cot_ngay(c, self.df[c], self._tu_khoa_ngay)
            ]
        )
        for col in ds_cot_ngay:
            self.ep_kieu_ngay(col)

        self.xu_ly_thieu(mac_dinh=self._mac_dinh_thieu)

        ds_cot_chuoi = (
            [c for c in self._cot_chuoi if c in self.df.columns]
            if self._cot_chuoi is not None
            else [
                c
                for c in self.df.columns
                if c not in ds_cot_ngay and self._la_cot_chuoi(self.df[c])
            ]
        )
        for col in ds_cot_chuoi:
            self.chuan_hoa_chuoi(col, tu_dien_thay_the=self._tu_dien_thay_the)

        self._chuan_hoa_trang_thai_don()
        self.xu_ly_trung()

        so_bi_loai = self.so_luong_ban_dau - self.so_dong_sach
        _LOGGER.info(
            "Xong lam sach: %d dong ra, loai %d dong (%.2f%%)",
            self.so_dong_sach,
            so_bi_loai,
            self.ti_le_loai_bo,
        )
        return self.df.reset_index(drop=True)

    @staticmethod
    def thong_ke(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tinh so luong khuyet tat da xu ly giua hai bang truoc va sau.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.
            sau: bang du lieu sau khi lam sach.

        Tra ve:
            Tu dien gom dung 4 khoa: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa. Chi so kieu_sai dem so o co du lieu
            trong cac cot ma kieu dau vao la chuoi/object va kieu sau lam sach
            la datetime hoac so; day la so o duoc chuyen kieu, khong phai so
            gia tri chuyen doi that bai.

        Ngoai le:
            DuLieuError : khi truoc hoac sau khong phai pandas DataFrame.
        """
        if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
            raise DuLieuError("Dau vao thong_ke phai la pandas DataFrame!")

        thieu_truoc = int(truoc.isna().sum().sum())
        thieu_sau = int(sau.isna().sum().sum())
        gia_tri_thieu = max(0, thieu_truoc - thieu_sau)

        trung_truoc = int(truoc.duplicated().sum())
        trung_sau = int(sau.duplicated().sum())
        ban_ghi_trung = max(0, trung_truoc - trung_sau)

        kieu_sai = 0
        chi_tiet_kieu_sai: dict[str, int] = {}
        danh_muc_chuan_hoa = 0

        for col in truoc.columns:
            if col not in sau.columns:
                continue

            cot_truoc = truoc[col]
            cot_sau = sau[col]
            sau_la_ngay = pd.api.types.is_datetime64_any_dtype(cot_sau)
            truoc_la_ngay = pd.api.types.is_datetime64_any_dtype(cot_truoc)
            sau_la_so = pd.api.types.is_numeric_dtype(cot_sau)
            truoc_la_so = pd.api.types.is_numeric_dtype(cot_truoc)

            if sau_la_ngay and not truoc_la_ngay:
                # Cot ngay dang luu bang chuoi/object van la sai kieu du lieu,
                # ke ca khi cac gia tri co the chuyen doi thanh datetime.
                so_o_chuyen = int(cot_truoc.notna().sum())
                kieu_sai += so_o_chuyen
                chi_tiet_kieu_sai[col] = so_o_chuyen
            elif sau_la_so and not truoc_la_so:
                # Tuong tu, dem cac o co du lieu trong cot da duoc chuyen sang so.
                so_o_chuyen = int(cot_truoc.notna().sum())
                kieu_sai += so_o_chuyen
                chi_tiet_kieu_sai[col] = so_o_chuyen
            elif col == "product_category_name" and QuyTrinhLamSach._la_cot_chuoi(cot_sau):
                hop_le = cot_truoc.dropna().astype(str)
                da_chuan = (
                    hop_le.str.strip()
                    .str.lower()
                    .str.replace(r"\s+", " ", regex=True)
                )
                chua_chuan = hop_le != da_chuan
                danh_muc_chuan_hoa += int(chua_chuan.sum())

        cfg_ls = QuyTrinhLamSach._doc_cau_hinh()
        quy_tac_tt = cfg_ls.get("chuan_hoa_trang_thai_da_giao")
        if isinstance(quy_tac_tt, dict):
            cot_tt = str(quy_tac_tt.get("cot_trang_thai", ""))
            cot_ngay = str(quy_tac_tt.get("cot_ngay_giao", ""))
            tt_cu = str(quy_tac_tt.get("trang_thai_cu", "")).strip().lower()
            if (
                cot_tt
                and cot_ngay
                and tt_cu
                and cot_tt in truoc.columns
                and cot_ngay in truoc.columns
                and cot_tt in sau.columns
                and cot_ngay in sau.columns
            ):
                truoc_du = truoc.loc[truoc.notna().all(axis=1)]
                cu_truoc = int(
                    (
                        (truoc_du[cot_tt].astype(str).str.strip().str.lower() == tt_cu)
                        & pd.to_datetime(truoc_du[cot_ngay], errors="coerce").notna()
                    ).sum()
                )
                cu_sau = int(
                    (
                        (sau[cot_tt].astype(str).str.strip().str.lower() == tt_cu)
                        & pd.to_datetime(sau[cot_ngay], errors="coerce").notna()
                    ).sum()
                )
                danh_muc_chuan_hoa += max(0, cu_truoc - cu_sau)

        if chi_tiet_kieu_sai:
            _LOGGER.info(
                "Chi tiet so o duoc chuyen kieu du lieu: %s (tong: %d)",
                chi_tiet_kieu_sai,
                kieu_sai,
            )

        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }


def lam_sach(
    df: pd.DataFrame,
    cau_hinh: dict[str, object] | None = None,
) -> pd.DataFrame:
    """Lam sach bang du lieu va tra ve DataFrame moi khong sua bang goc.

    Tham so:
        df: bang du lieu tho can lam sach.
        cau_hinh: cau hinh cho viec lam sach.

    Tra ve:
        DataFrame da duoc lam sach, chi so danh lai tu 0.

    Ngoai le:
        BangRongError : khi bang rong
        ThieuCotError : khi thieu cot bat buoc
        CotToanThieuError : khi cot toan NaN
    """
    return QuyTrinhLamSach(df, cau_hinh=cau_hinh).chay()


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke so luong khuyet tat da xu ly giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung 4 khoa: gia_tri_thieu, ban_ghi_trung,
        kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        DuLieuError : khi truoc hoac sau khong phai pandas DataFrame.
    """
    return QuyTrinhLamSach.thong_ke(truoc, sau)
