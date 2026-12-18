"""Kiem thu cho lop BoPhanTich va hai ham cong khai tong_hop, tra_loi_cau_hoi."""

import sys
from pathlib import Path

import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = GOC_DU_AN / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from nhom33_phan_tich_thoi_gian_giao_hang import (
    lam_sach,
    nap_du_lieu,
    tong_hop,
    tra_loi_cau_hoi,
)
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    DuLieuError,
    ThieuCotError,
)
from nhom33_phan_tich_thoi_gian_giao_hang.phan_tich import BoPhanTich

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _lay_bang_mau_sach() -> pd.DataFrame:
    """Nap va lam sach bo du lieu mau Olist 25 dong cho kiem thu."""
    return lam_sach(nap_du_lieu(THU_MUC_MAU))


def test_tong_hop_theo_danh_muc_hop_le() -> None:
    """Truong hop thuong: tong hop theo danh muc khong sua df goc."""
    df_sach = _lay_bang_mau_sach()
    ban_sao = df_sach.copy(deep=True)

    bang_kq = tong_hop(df_sach, ["product_category_name"])

    pd.testing.assert_frame_equal(df_sach, ban_sao)
    assert isinstance(bang_kq, pd.DataFrame)
    assert int(bang_kq["so_dong"].sum()) == 25
    for cot in [
        "product_category_name",
        "so_dong",
        "thoi_gian_tb_ngay",
        "thoi_gian_p90_ngay",
        "phi_ship_tb_brl",
        "ty_le_giao_tre_phan_tram",
    ]:
        assert cot in bang_kq.columns


def test_tong_hop_bang_rong() -> None:
    """Ca bien 1: Bang rong phai phat ngoai le BangRongError."""
    df_rong = _lay_bang_mau_sach().iloc[0:0].copy()
    with pytest.raises(BangRongError):
        tong_hop(df_rong, ["product_category_name"])


def test_tong_hop_thieu_cot_bat_buoc() -> None:
    """Ca bien 2: Bang thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = _lay_bang_mau_sach().drop(columns=["freight_value"])
    with pytest.raises(ThieuCotError):
        tong_hop(df_thieu, ["product_category_name"])


def test_tong_hop_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: Cot bat buoc toan gia tri NaN phai phat CotToanThieuError."""
    df_nan = _lay_bang_mau_sach()
    df_nan["freight_value"] = float("nan")
    with pytest.raises(CotToanThieuError):
        tong_hop(df_nan, ["product_category_name"])


def test_tong_hop_cot_gom_nhom_khong_ton_tai() -> None:
    """Ca bien 4: Ten cot trong tham so theo khong co trong df."""
    df_sach = _lay_bang_mau_sach()
    with pytest.raises(ThieuCotError):
        tong_hop(df_sach, ["cot_khong_he_ton_tai"])


def test_tra_loi_cau_hoi_hop_le() -> None:
    """Truong hop thuong: tra_loi_cau_hoi tra ve du cac chi so vo huong."""
    df_sach = _lay_bang_mau_sach()
    dap_an = tra_loi_cau_hoi(df_sach)

    assert isinstance(dap_an, dict)
    assert dap_an["so_dong_phan_tich"] == 25
    assert dap_an["ty_le_giao_tre_phan_tram"] == 12.0
    for khoa in [
        "thoi_gian_giao_tb_ngay",
        "thoi_gian_giao_trung_vi_ngay",
        "thoi_gian_giao_p90_ngay",
        "phi_ship_tb_brl",
        "danh_muc_nhieu_don_nhat",
        "thoi_gian_tb_danh_muc_nhieu_don_nhat_ngay",
        "danh_muc_giao_cham_nhat",
        "thoi_gian_tb_danh_muc_giao_cham_nhat_ngay",
        "quy_ty_le_tre_cao_nhat",
    ]:
        assert khoa in dap_an
        assert isinstance(dap_an[khoa], int | float | str)

    bo_pt = BoPhanTich(df_sach)
    bang_dm = bo_pt.tong_hop_theo_nhom(["product_category_name"])
    dong_cham_nhat = bang_dm.loc[bang_dm["thoi_gian_tb_ngay"].idxmax()]
    assert dap_an["danh_muc_giao_cham_nhat"] == dong_cham_nhat[
        "product_category_name"
    ]
    assert dap_an["thoi_gian_tb_danh_muc_giao_cham_nhat_ngay"] == dong_cham_nhat[
        "thoi_gian_tb_ngay"
    ]
    assert "thoi_gian_tb_danh_muc_lon_nhat_ngay" not in dap_an


def test_tra_loi_cau_hoi_dau_vao_sai_kieu() -> None:
    """Ca bien: Dau vao khong phai DataFrame phai phat DuLieuError."""
    with pytest.raises(DuLieuError):
        tra_loi_cau_hoi(None)  # type: ignore[arg-type]


def test_bo_phan_tich_phuong_thuc_dac_biet() -> None:
    """Kiem tra __len__, __repr__ va __getitem__ cua lop BoPhanTich."""
    bo_pt = BoPhanTich(_lay_bang_mau_sach())

    assert len(bo_pt) == 25
    assert "BoPhanTich(so_dong=25" in repr(bo_pt)

    tk_cool = bo_pt["cool_stuff"]
    assert tk_cool["so_dong"] == 3
    assert tk_cool["thoi_gian_tb_ngay"] > 0

    with pytest.raises(DuLieuError):
        _ = bo_pt["danh_muc_khong_co"]