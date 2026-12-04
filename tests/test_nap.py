from pathlib import Path
import sys

import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = GOC_DU_AN / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from nhom33_phan_tich_thoi_gian_giao_hang import nap_du_lieu
from nhom33_phan_tich_thoi_gian_giao_hang.lop_co_so import (
    BangRongError,
    CotToanThieuError,
    KhongTimThayTepError,
    ThieuCotError,
)
from nhom33_phan_tich_thoi_gian_giao_hang.nap import NapCsv

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def test_nap_du_lieu_hop_nhat_thu_muc_mau() -> None:
    """Kiem tra nap va hop nhat 3 bang mau Olist khong can thu muc data/."""
    df = nap_du_lieu(THU_MUC_MAU)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 25
    for cot in ["order_id", "product_id", "order_status", "freight_value"]:
        assert cot in df.columns


def test_nap_du_lieu_tep_json_hop_le(tmp_path: Path) -> None:
    """Kiem tra lop con NapJson doc dung tep JSON don le."""
    tep_json = tmp_path / "mau.json"
    tep_json.write_text(
        '[{"order_id": "dh_01", "freight_value": 15.5}]',
        encoding="utf-8",
    )
    df = nap_du_lieu(tep_json)
    assert len(df) == 1
    assert df.loc[0, "order_id"] == "dh_01"


def test_nap_du_lieu_khong_tim_thay_tep(tmp_path: Path) -> None:
    """Kiem tra phat ngoai le KhongTimThayTepError khi duong dan sai."""
    with pytest.raises(KhongTimThayTepError):
        nap_du_lieu(tmp_path / "khong_ton_tai.csv")


def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Ca bien 1: Bang co tieu de cot nhung 0 dong du lieu."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("order_id,order_status\n", encoding="utf-8")
    with pytest.raises(BangRongError):
        nap_du_lieu(tep_rong)


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien 2: Bang thieu mot cot trong danh sach bat buoc."""
    tep_thieu = tmp_path / "thieu_cot.csv"
    tep_thieu.write_text("order_id\ndh_01\n", encoding="utf-8")
    bo_nap = NapCsv(tep_thieu, cot_bat_buoc=["order_id", "order_status"])
    with pytest.raises(ThieuCotError):
        bo_nap.doc_du_lieu()


def test_nap_du_lieu_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien 3: Mot cot bat buoc chi chua toan gia tri thieu (NaN)."""
    tep_nan = tmp_path / "toan_nan.csv"
    tep_nan.write_text(
        "order_id,order_status\ndh_01,\ndh_02,\n",
        encoding="utf-8",
    )
    bo_nap = NapCsv(tep_nan, cot_bat_buoc=["order_id", "order_status"])
    with pytest.raises(CotToanThieuError):
        bo_nap.doc_du_lieu()
