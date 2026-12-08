"""Kiem thu cho hai ham cong khai lam_sach va thong_ke_lam_sach."""

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from nhom33_phan_tich_thoi_gian_giao_hang.lam_sach import (  # noqa: E402
    LoiDuLieu,
    lam_sach,
    thong_ke_lam_sach,
)

TEP_MAU = Path(__file__).resolve().parent / "du_lieu_mau" / "don_hang_mau.csv"


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: Bang rong phai nem ngoai le LoiDuLieu."""
    df_rong = pd.DataFrame(
        columns=["order_id", "order_status", "order_purchase_timestamp"]
    )
    with pytest.raises(LoiDuLieu):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: Bang thieu mot cot bat buoc phai nem LoiDuLieu."""
    df_thieu_cot = pd.DataFrame(
        {
            "order_id": ["O1", "O2"],
            "order_status": ["delivered", "shipped"],
        }
    )
    with pytest.raises(LoiDuLieu):
        lam_sach(df_thieu_cot)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: Cot toan gia tri thieu (NaN) phai nem LoiDuLieu."""
    df_toan_nan = pd.DataFrame(
        {
            "order_id": ["O1", "O2"],
            "order_status": ["delivered", "shipped"],
            "order_purchase_timestamp": ["2026-01-01 08:00:00", "2026-01-02 08:00:00"],
            "order_delivered_customer_date": [None, None],
        }
    )
    with pytest.raises(LoiDuLieu):
        lam_sach(df_toan_nan)


def test_lam_sach_khong_sua_df_goc_va_goi_hai_lan() -> None:
    """Truong hop thuong: khong sua df goc va goi hai lan cho ket qua bang nhau."""
    df_goc = pd.read_csv(TEP_MAU)
    ban_sao = df_goc.copy(deep=True)

    lan_1 = lam_sach(df_goc)
    lan_2 = lam_sach(df_goc)

    pd.testing.assert_frame_equal(df_goc, ban_sao)
    pd.testing.assert_frame_equal(lan_1, lan_2)
    assert len(lan_1) == 2
    assert list(lan_1["order_id"]) == ["o1", "o2"]
    assert list(lan_1["order_status"]) == ["delivered", "shipped"]
    assert pd.api.types.is_datetime64_any_dtype(lan_1["order_purchase_timestamp"])


def test_thong_ke_lam_sach_bat_bien_tu_tep_mau() -> None:
    """Kiem thu bat bien: doi chieu thong_ke_lam_sach voi so lieu tinh tay."""
    df_truoc = pd.read_csv(TEP_MAU)
    df_sau = lam_sach(df_truoc)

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
    assert tk["kieu_sai"] == 1
    assert tk["danh_muc_chuan_hoa"] == 8


def test_thong_ke_lam_sach_bang_da_sach() -> None:
    """Truong hop bang da sach san: ca 4 chi so khuyet tat deu bang 0."""
    df_sach = lam_sach(pd.read_csv(TEP_MAU))
    tk = thong_ke_lam_sach(df_sach, lam_sach(df_sach))
    assert tk == {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_lam_sach_dau_vao_sai_kieu() -> None:
    """Ca bien: dau vao khong phai DataFrame phai nem LoiDuLieu."""
    df_hop_le = pd.read_csv(TEP_MAU)
    with pytest.raises(LoiDuLieu):
        thong_ke_lam_sach(None, df_hop_le)  # type: ignore[arg-type]
