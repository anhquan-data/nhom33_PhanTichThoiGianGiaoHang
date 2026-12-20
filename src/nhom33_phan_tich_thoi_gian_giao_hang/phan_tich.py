"""Mo-dun phan tich thoi gian giao hang va phi van chuyen Olist."""

from typing import Any

import numpy as np
import pandas as pd

from .cau_hinh import doc_cau_hinh
from .lop_co_so import (
    BangRongError,
    CotToanThieuError,
    DuLieuError,
    ThieuCotError,
)

_COT_BAT_BUOC_MAC_DINH = [
    "order_id",
    "product_category_name",
    "freight_value",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


class BoPhanTich:
    """Phan tich thong ke mo ta thoi gian giao hang va phi van chuyen."""

    def __init__(
        self,
        df: pd.DataFrame,
        cau_hinh: dict[str, Any] | None = None,
    ) -> None:
        """Khoi tao bo phan tich va tinh cac bien dan xuat vector hoa.

        Tham so:
            df: bang du lieu don hang da lam sach.
            cau_hinh: tu dien cau hinh muc phan_tich (tuy chon).

        Ngoai le:
            DuLieuError: khi dau vao khong phai DataFrame.
            BangRongError: khi bang du lieu khong co dong nao.
            ThieuCotError: khi bang thieu cot bat buoc cho phan tich.
            CotToanThieuError: khi mot cot bat buoc chua toan gia tri NaN.
        """
        if not isinstance(df, pd.DataFrame):
            raise DuLieuError("Dau vao cua BoPhanTich phai la pandas DataFrame.")

        cfg_day_du = cau_hinh if cau_hinh is not None else self._tai_cau_hinh()
        self._cfg = cfg_day_du.get("phan_tich", cfg_day_du)

        self._cot_danh_muc = str(
            self._cfg.get("cot_danh_muc", "product_category_name")
        )
        self._cot_phi_ship = str(
            self._cfg.get("cot_phi_ship", "freight_value")
        )
        self._cot_ngay_mua = str(
            self._cfg.get("cot_ngay_mua", "order_purchase_timestamp")
        )
        self._cot_ngay_giao = str(
            self._cfg.get(
                "cot_ngay_giao_thuc_te", "order_delivered_customer_date"
            )
        )
        self._cot_ngay_hen = str(
            self._cfg.get(
                "cot_ngay_giao_du_kien", "order_estimated_delivery_date"
            )
        )
        self._top_n = int(self._cfg.get("top_danh_muc", 10))
        self._phan_vi_cao = float(self._cfg.get("phan_vi_cao", 0.9))

        cot_bat_buoc = list(
            self._cfg.get("cot_bat_buoc", _COT_BAT_BUOC_MAC_DINH)
        )
        self._kiem_tra_dau_vao(df, cot_bat_buoc)
        self._df = self._tao_bien_dan_xuat(df.copy())

    @staticmethod
    def _tai_cau_hinh() -> dict[str, Any]:
        """Doc tep cau_hinh.yaml neu co, nguoc lai tra ve tu dien rong.

        Tra ve:
            Tu dien cau hinh cua du an.
        """
        try:
            return doc_cau_hinh()
        except DuLieuError:
            return {}

    @staticmethod
    def _kiem_tra_dau_vao(df: pd.DataFrame, cot_bat_buoc: list[str]) -> None:
        """Kiem tra bang rong, thieu cot va cot toan gia tri thieu.

        Tham so:
            df: bang du lieu can kiem tra.
            cot_bat_buoc: danh sach ten cot bat buoc phai co.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu it nhat mot cot bat buoc.
            CotToanThieuError: khi mot cot bat buoc toan gia tri NaN.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dua vao phan tich dang rong.")

        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang phan tich thieu cot bat buoc: {cot_thieu}"
            )

        for cot in cot_bat_buoc:
            if df[cot].isna().all():
                raise CotToanThieuError(
                    f"Cot bat buoc '{cot}' chua toan gia tri thieu (NaN)."
                )

    def _tao_bien_dan_xuat(self, ban_sao: pd.DataFrame) -> pd.DataFrame:
        """Tinh cac bien thoi gian giao hang, thang_mua va quy_mua vector hoa.

        Tham so:
            ban_sao: ban sao cua DataFrame dau vao.

        Tra ve:
            DataFrame da bo sung cac cot dan xuat phuc vu phan tich.

        Ngoai le:
            DuLieuError: khi khong con dong hop le sau khi ep kieu ngay/so.
        """
        for cot_ngay in (
            self._cot_ngay_mua,
            self._cot_ngay_giao,
            self._cot_ngay_hen,
        ):
            if not pd.api.types.is_datetime64_any_dtype(ban_sao[cot_ngay]):
                ban_sao[cot_ngay] = pd.to_datetime(
                    ban_sao[cot_ngay], errors="coerce"
                )

        ban_sao[self._cot_phi_ship] = pd.to_numeric(
            ban_sao[self._cot_phi_ship], errors="coerce"
        )
        ban_sao = ban_sao.dropna(
            subset=[
                self._cot_ngay_mua,
                self._cot_ngay_giao,
                self._cot_ngay_hen,
                self._cot_phi_ship,
                self._cot_danh_muc,
            ]
        ).copy()

        if ban_sao.empty:
            raise DuLieuError(
                "Khong con ban ghi hop le sau khi chuan hoa moc thoi gian."
            )

        giay_thuc_te = (
            ban_sao[self._cot_ngay_giao] - ban_sao[self._cot_ngay_mua]
        ).dt.total_seconds().to_numpy(dtype=float)
        giay_du_kien = (
            ban_sao[self._cot_ngay_hen] - ban_sao[self._cot_ngay_mua]
        ).dt.total_seconds().to_numpy(dtype=float)

        ngay_thuc_te = giay_thuc_te / 86400.0
        ngay_du_kien = giay_du_kien / 86400.0
        chenh_lech = ngay_thuc_te - ngay_du_kien

        ban_sao["thoi_gian_giao_thuc_te"] = ngay_thuc_te
        ban_sao["thoi_gian_du_kien"] = ngay_du_kien
        ban_sao["chenh_lech_giao_hang"] = chenh_lech
        ban_sao["giao_tre"] = np.greater(chenh_lech, 0.0)
        ban_sao["thang_mua"] = (
            ban_sao[self._cot_ngay_mua].dt.to_period("M").astype(str)
        )
        ban_sao["quy_mua"] = (
            ban_sao[self._cot_ngay_mua].dt.to_period("Q").astype(str)
        )
        return ban_sao.reset_index(drop=True)

    @property
    def du_lieu(self) -> pd.DataFrame:
        """Ban sao DataFrame da tinh san cac bien dan xuat phan tich."""
        return self._df.copy()

    @property
    def danh_sach_danh_muc(self) -> list[str]:
        """Danh sach cac nhom danh muc san pham duy nhat da sap xep."""
        cac_nhom = self._df[self._cot_danh_muc].dropna().astype(str).unique()
        return sorted(cac_nhom.tolist())

    def __len__(self) -> int:
        """Tra ve tong so dong mat hang hop le dang duoc phan tich."""
        return len(self._df)

    def __repr__(self) -> str:
        """Chuoi mo ta ngan gon trang thai cua doi tuong BoPhanTich."""
        return (
            f"BoPhanTich(so_dong={len(self._df)}, "
            f"so_danh_muc={len(self.danh_sach_danh_muc)})"
        )

    def __getitem__(self, danh_muc: str) -> dict[str, float | int]:
        """Truy xuat nhanh thong ke giao hang cua mot danh muc san pham.

        Tham so:
            danh_muc: ten nhom danh muc san pham can tra cuu.

        Tra ve:
            Tu dien chua so dong, thoi gian giao TB/trung vi, phi ship TB
            va ty le giao tre (%) cua danh muc do.

        Ngoai le:
            DuLieuError: khi danh_muc khong ton tai trong du lieu.
        """
        khoa = str(danh_muc).strip().lower()
        cot_dm = (
            self._df[self._cot_danh_muc].astype(str).str.strip().str.lower()
        )
        nhom = self._df.loc[cot_dm == khoa]
        if nhom.empty:
            raise DuLieuError(f"Khong tim thay danh muc san pham: '{danh_muc}'")

        tg = nhom["thoi_gian_giao_thuc_te"].to_numpy(dtype=float)
        phi = nhom[self._cot_phi_ship].to_numpy(dtype=float)
        tre = nhom["giao_tre"].to_numpy(dtype=float)

        return {
            "so_dong": len(nhom),
            "thoi_gian_tb_ngay": round(float(np.mean(tg)), 2),
            "thoi_gian_trung_vi_ngay": round(float(np.median(tg)), 2),
            "phi_ship_tb_brl": round(float(np.mean(phi)), 2),
            "ty_le_giao_tre_phan_tram": round(float(np.mean(tre) * 100.0), 2),
        }

    @property
    def cot_danh_muc(self) -> str:
        """Ten cot danh muc san pham dang su dung."""
        return self._cot_danh_muc

    @property
    def cot_phi_ship(self) -> str:
        """Ten cot phi van chuyen dang su dung."""
        return self._cot_phi_ship

    @property
    def so_danh_muc_top(self) -> int:
        """So luong danh muc hang dau dung cho thong ke va bieu do."""
        return self._top_n

    def tong_hop_theo_nhom(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop cac chi so thoi gian giao va phi ship theo nhom cot.

        Tham so:
            theo: danh sach ten cot dung de gom nhom.

        Tra ve:
            DataFrame thong ke mo ta cho tung nhom.

        Ngoai le:
            DuLieuError: khi theo khong phai danh sach hoac danh sach rong.
            ThieuCotError: khi mot ten cot trong theo khong co trong bang.
        """
        if not isinstance(theo, list) or not theo:
            raise DuLieuError(
                "Tham so 'theo' phai la danh sach ten cot khong rong."
            )

        cot_thieu = [cot for cot in theo if cot not in self._df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Cot gom nhom khong co trong bang du lieu: {cot_thieu}"
            )

        phan_vi = self._phan_vi_cao
        nhom_gb = self._df.groupby(theo, as_index=False, observed=True)
        ket_qua = nhom_gb.agg(
            so_dong=("thoi_gian_giao_thuc_te", "count"),
            thoi_gian_tb_ngay=("thoi_gian_giao_thuc_te", "mean"),
            thoi_gian_trung_vi_ngay=("thoi_gian_giao_thuc_te", "median"),
            thoi_gian_p90_ngay=(
                "thoi_gian_giao_thuc_te",
                lambda s: float(np.quantile(s.to_numpy(dtype=float), phan_vi)),
            ),
            thoi_gian_do_lech_chuan_ngay=(
                "thoi_gian_giao_thuc_te",
                lambda s: float(np.std(s.to_numpy(dtype=float), ddof=0)),
            ),
            phi_ship_tb_brl=(self._cot_phi_ship, "mean"),
            tong_phi_ship_brl=(self._cot_phi_ship, "sum"),
            ty_le_giao_tre_phan_tram=(
                "giao_tre",
                lambda s: float(np.mean(s.to_numpy(dtype=float)) * 100.0),
            ),
        )

        cot_so_thuc = [
            "thoi_gian_tb_ngay",
            "thoi_gian_trung_vi_ngay",
            "thoi_gian_p90_ngay",
            "thoi_gian_do_lech_chuan_ngay",
            "phi_ship_tb_brl",
            "tong_phi_ship_brl",
            "ty_le_giao_tre_phan_tram",
        ]
        ket_qua[cot_so_thuc] = ket_qua[cot_so_thuc].round(2)

        if theo in (["quy_mua"], ["thang_mua"]):
            return ket_qua.sort_values(theo[0]).reset_index(drop=True)
        return ket_qua.sort_values(
            "so_dong", ascending=False
        ).reset_index(drop=True)

    def tong_hop_theo_thang(self) -> pd.DataFrame:
        """Tong hop thoi gian giao, phi ship TB va ty le giao tre theo thang.

        Tra ve:
            DataFrame thong ke theo thang_mua sap xep tang dan theo thoi gian.
        """
        return self.tong_hop_theo_nhom(["thang_mua"])

    def tra_loi(self) -> dict[str, object]:
        """Tinh cac chi so tong hop tra loi cau hoi nghien cuu cua nhom.

        Tra ve:
            Tu dien chua cac con so va chuoi ket luan chinh cua de tai.
        """
        tg = self._df["thoi_gian_giao_thuc_te"].to_numpy(dtype=float)
        phi = self._df[self._cot_phi_ship].to_numpy(dtype=float)
        tre = self._df["giao_tre"].to_numpy(dtype=float)

        if len(self) > 1 and np.std(tg) > 0.0 and np.std(phi) > 0.0:
            tuong_quan = float(np.corrcoef(phi, tg)[0, 1])
        else:
            tuong_quan = 0.0

        bang_dm = self.tong_hop_theo_nhom([self._cot_danh_muc])
        dm_lon_nhat = str(bang_dm.loc[0, self._cot_danh_muc])
        tk_dm_nhieu_don = self[dm_lon_nhat]

        vi_tri_cham = bang_dm["thoi_gian_tb_ngay"].idxmax()
        dm_cham_nhat = str(bang_dm.loc[vi_tri_cham, self._cot_danh_muc])
        tk_dm_cham_nhat = self[dm_cham_nhat]

        vi_tri_phi_cao = bang_dm["phi_ship_tb_brl"].idxmax()
        dm_phi_cao = str(bang_dm.loc[vi_tri_phi_cao, self._cot_danh_muc])

        bang_quy = self.tong_hop_theo_nhom(["quy_mua"])
        vi_tri_quy_tre = bang_quy["ty_le_giao_tre_phan_tram"].idxmax()
        quy_tre_nhat = str(bang_quy.loc[vi_tri_quy_tre, "quy_mua"])

        bang_thang = self.tong_hop_theo_thang()
        vi_tri_thang_nhieu = bang_thang["so_dong"].idxmax()
        thang_nhieu_don = str(bang_thang.loc[vi_tri_thang_nhieu, "thang_mua"])
        vi_tri_thang_cham = bang_thang["thoi_gian_tb_ngay"].idxmax()
        thang_giao_cham = str(bang_thang.loc[vi_tri_thang_cham, "thang_mua"])
        vi_tri_thang_tre = bang_thang["ty_le_giao_tre_phan_tram"].idxmax()
        thang_tre_nhat = str(bang_thang.loc[vi_tri_thang_tre, "thang_mua"])

        return {
            "so_dong_phan_tich": len(self),
            "so_nhom_danh_muc": len(self.danh_sach_danh_muc),
            "so_thang_phan_tich": len(bang_thang),
            "thoi_gian_giao_tb_ngay": round(float(np.mean(tg)), 2),
            "thoi_gian_giao_trung_vi_ngay": round(float(np.median(tg)), 2),
            "thoi_gian_giao_p90_ngay": round(
                float(np.quantile(tg, self._phan_vi_cao)), 2
            ),
            "phi_ship_tb_brl": round(float(np.mean(phi)), 2),
            "ty_le_giao_tre_phan_tram": round(float(np.mean(tre) * 100.0), 2),
            "tuong_quan_phi_ship_thoi_gian": round(tuong_quan, 4),
            "danh_muc_nhieu_don_nhat": dm_lon_nhat,
            "thoi_gian_tb_danh_muc_nhieu_don_nhat_ngay": tk_dm_nhieu_don[
                "thoi_gian_tb_ngay"
            ],
            "danh_muc_giao_cham_nhat": dm_cham_nhat,
            "thoi_gian_tb_danh_muc_giao_cham_nhat_ngay": tk_dm_cham_nhat[
                "thoi_gian_tb_ngay"
            ],
            "danh_muc_phi_ship_cao_nhat": dm_phi_cao,
            "quy_ty_le_tre_cao_nhat": quy_tre_nhat,
            "thang_nhieu_don_nhat": thang_nhieu_don,
            "thang_giao_cham_nhat": thang_giao_cham,
            "thang_ty_le_tre_cao_nhat": thang_tre_nhat,
        }


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu giao hang va phi van chuyen theo cac cot chi dinh.

    Tham so:
        df: bang du lieu don hang da lam sach.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom kem cac cot thong ke mo ta.

    Ngoai le:
        DuLieuError: khi tham so dau vao sai kieu hoac danh sach theo rong.
        BangRongError: khi bang du lieu khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc hoac cot trong theo.
        CotToanThieuError: khi mot cot bat buoc chua toan gia tri NaN.
    """
    return BoPhanTich(df).tong_hop_theo_nhom(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich chinh cua de tai bang cac chi so cu the.

    Tham so:
        df: bang du lieu don hang da lam sach.

    Tra ve:
        Tu dien anh xa ten chi so sang gia tri so hoac chuoi ket qua.

    Ngoai le:
        DuLieuError: khi dau vao khong phai DataFrame hop le.
        BangRongError: khi bang du lieu khong co dong nao.
        ThieuCotError: khi bang thieu cot bat buoc cho phan tich.
        CotToanThieuError: khi mot cot bat buoc chua toan gia tri NaN.
    """
    return BoPhanTich(df).tra_loi()