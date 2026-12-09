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
        """Tinh 4 bien thoi gian giao hang bang phep toan vector hoa NumPy.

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
        ban_sao["quy_mua"] = (
            ban_sao[self._cot_ngay_mua].dt.to_period("Q").astype(str)
        )
        return ban_sao.reset_index(drop=True)