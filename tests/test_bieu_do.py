"""Kiem thu cho lop VeBieuDo va ham cong khai ve_bieu_do."""

import sys
from pathlib import Path

import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = GOC_DU_AN / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from nhom33_phan_tich_thoi_gian_giao_hang import (   # noqa: E402
    lam_sach,
    nap_du_lieu,
    ve_bieu_do,
)
from nhom33_phan_tich_thoi_gian_giao_hang.bieu_do import VeBieuDo    # noqa: E402
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import (     # noqa: E402
    BangRongError,
    DuLieuError,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _lay_bang_mau_sach() -> pd.DataFrame:
    """Nap va lam sach bo du lieu mau Olist 25 dong cho kiem thu."""
    return lam_sach(nap_du_lieu(THU_MUC_MAU))


def test_ve_bieu_do_tao_du_ba_tep_png(tmp_path: Path) -> None:
    """Truong hop thuong: xuat du 3 tep PNG hop le vao thu_muc_ra."""
    df_sach = _lay_bang_mau_sach()
    thu_muc_hinh = tmp_path / "hinh_kiem_thu"

    ds_tep = ve_bieu_do(df_sach, thu_muc_hinh)

    assert len(ds_tep) == 3
    for tep in ds_tep:
        assert isinstance(tep, Path)
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 1000
        assert tep.read_bytes()[:4] == b"\x89PNG"


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien 1: Bang du lieu rong phai phat BangRongError."""
    df_rong = _lay_bang_mau_sach().iloc[0:0].copy()
    with pytest.raises(BangRongError):
        ve_bieu_do(df_rong, tmp_path / "hinh_rong")


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien 2: Bang thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = _lay_bang_mau_sach().drop(columns=["product_category_name"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path / "hinh_thieu")


def test_ve_bieu_do_quan_he_chua_kiem_tra_kieu(tmp_path: Path) -> None:
    """Ca bien 3: Truyen sai doi tuong vao VeBieuDo phai phat DuLieuError."""
    with pytest.raises(DuLieuError):
        VeBieuDo("khong_phai_bo_phan_tich", tmp_path)  # type: ignore[arg-type]