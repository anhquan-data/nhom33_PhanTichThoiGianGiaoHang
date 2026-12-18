"""Kiem thu cho hai ham cong khai lam_sach va thong_ke_lam_sach."""

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from nhom33_phan_tich_thoi_gian_giao_hang import (
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
)
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    DuLieuError,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _lay_bang_mau_olist() -> pd.DataFrame:
    """Nap va hop nhat 3 tep mau Olist (25 dong) trong tests/du_lieu_mau/."""
    return nap_du_lieu(THU_MUC_MAU)


def _tao_bang_olist_co_khuyet_tat() -> pd.DataFrame:
    """Cay dung 4 khuyet tat vao ban sao bang mau Olist 25 dong de kiem thu."""
    df = _lay_bang_mau_olist().copy(deep=True)
    # 1. Tao 1 ban ghi trung lap (nhan doi dong dau tien)
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
    # 2. Tao 1 gia tri thieu (NaN/None) o dong 1
    df.loc[1, "order_status"] = None
    # 3. Tao 1 gia tri sai dinh dang ngay o dong 2
    df.loc[2, "order_purchase_timestamp"] = "sai_dinh_dang"
    # 4. Tao 1 o danh muc chua chuan hoa o dong 3
    df.loc[3, "product_category_name"] = "  TEST_CATEGORY  "
    return df


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: Bang rong phai nem ngoai le BangRongError."""
    df_rong = _lay_bang_mau_olist().iloc[0:0].copy()
    with pytest.raises(BangRongError):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: Bang thieu mot cot bat buoc phai nem ThieuCotError."""
    df_thieu_cot = _lay_bang_mau_olist().drop(
        columns=["order_purchase_timestamp"]
    )
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu_cot)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: Cot toan gia tri thieu (NaN) phai nem CotToanThieuError."""
    df_toan_nan = _lay_bang_mau_olist()
    df_toan_nan["order_delivered_customer_date"] = None
    with pytest.raises(CotToanThieuError):
        lam_sach(df_toan_nan)


def test_lam_sach_khong_sua_df_goc_va_goi_hai_lan() -> None:
    """Truong hop thuong: khong sua df goc va goi hai lan cho ket qua bang nhau."""
    df_goc = _lay_bang_mau_olist()
    ban_sao = df_goc.copy(deep=True)

    lan_1 = lam_sach(df_goc)
    lan_2 = lam_sach(df_goc)

    pd.testing.assert_frame_equal(df_goc, ban_sao)
    pd.testing.assert_frame_equal(lan_1, lan_2)
    assert len(lan_1) == 25
    assert pd.api.types.is_datetime64_any_dtype(
        lan_1["order_purchase_timestamp"]
    )
    # Cot co hau to _at cung phai duoc nhan dien la moc thoi gian.
    assert pd.api.types.is_datetime64_any_dtype(lan_1["order_approved_at"])


def test_thong_ke_lam_sach_bat_bien() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so lieu tinh tay."""
    df_truoc = _tao_bang_olist_co_khuyet_tat()
    df_sau = lam_sach(df_truoc)

    assert len(df_sau) == 23
    tk = thong_ke_lam_sach(df_truoc, df_sau)
    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(isinstance(v, int) for v in tk.values())
    assert tk["gia_tri_thieu"] == 1
    assert tk["ban_ghi_trung"] == 1
    cac_cot_ngay = [
        cot for cot in df_truoc.columns
        if any(tu_khoa in cot.lower() for tu_khoa in ("_timestamp", "_date", "_at", "ngay"))
    ]
    assert tk["kieu_sai"] == sum(
        int(df_truoc[cot].notna().sum()) for cot in cac_cot_ngay
    )
    assert tk["danh_muc_chuan_hoa"] == 1


def test_thong_ke_lam_sach_bang_da_sach() -> None:
    """Truong hop bang da sach san: ca 4 chi so khuyet tat deu bang 0."""
    df_sach = lam_sach(_lay_bang_mau_olist())
    tk = thong_ke_lam_sach(df_sach, lam_sach(df_sach))
    assert tk == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_lam_sach_dau_vao_sai_kieu() -> None:
    """Ca bien: dau vao khong phai DataFrame phai nem DuLieuError."""
    df_hop_le = _lay_bang_mau_olist()
    with pytest.raises(DuLieuError):
        thong_ke_lam_sach(None, df_hop_le)  # type: ignore[arg-type]


def test_lam_sach_chuan_hoa_don_canceled_co_ngay_giao() -> None:
    """Chuan hoa don co trang thai canceled nhung da co ngay giao khach hang."""
    df_truoc = _lay_bang_mau_olist().copy(deep=True)
    df_truoc.loc[0, "order_status"] = "canceled"

    df_sau = lam_sach(df_truoc)
    assert len(df_sau) == 25
    assert df_sau.loc[0, "order_status"] == "delivered"

    tk = thong_ke_lam_sach(df_truoc, df_sau)
    assert tk["danh_muc_chuan_hoa"] == 1
    assert thong_ke_lam_sach(df_sau, lam_sach(df_sau))["danh_muc_chuan_hoa"] == 0
