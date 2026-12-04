from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class DuLieuError(Exception):
    """Ngoai le goc cho cac loi du lieu va cau hinh trong du an."""


class CauHinhError(DuLieuError):
    """Phat ra khi tep cau hinh khong ton tai hoac sai dinh dang."""


class KhongTimThayTepError(DuLieuError):
    """Phat ra khi khong tim thay tep hoac thu muc du lieu dau vao."""


class BangRongError(DuLieuError):
    """Phat ra khi bang du lieu khong co dong nao."""


class ThieuCotError(DuLieuError):
    """Phat ra khi bang du lieu thieu mot hoac nhieu cot bat buoc."""


class CotToanThieuError(DuLieuError):
    """Phat ra khi mot cot bat buoc chi chua toan gia tri thieu (NaN)."""


class LopNapCoSo(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac bo nap du lieu."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str] | None = None,
    ) -> None:
        """Khoi tao bo nap voi duong dan nguon va danh sach cot bat buoc.

        Tham so:
            duong_dan: duong dan toi tep du lieu can doc.
            cot_bat_buoc: danh sach ten cot bat buoc phai co trong bang.
        """
        self._duong_dan = Path(duong_dan)
        self.cot_bat_buoc = cot_bat_buoc or []

    @property
    def duong_dan(self) -> Path:
        """Lay duong dan tep du lieu nguon.

        Tra ve:
            Doi tuong Path tro toi tep du lieu.
        """
        return self._duong_dan

    def __repr__(self) -> str:
        """Tao chuoi mo ta doi tuong bo nap phuc vu ghi nhat ky."""
        return (
            f"{self.__class__.__name__}" f"(duong_dan='{self._duong_dan.as_posix()}')"
        )

    def kiem_tra_duong_dan(self) -> None:
        """Kiem tra tep nguon co ton tai tren dia hay khong.

        Ngoai le:
            KhongTimThayTepError: khi duong dan tep khong ton tai.
        """
        if not self._duong_dan.exists():
            raise KhongTimThayTepError(f"Khong tim thay tep du lieu: {self._duong_dan}")

    def kiem_tra_bang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra cac ca bien tren bang du lieu vua doc.

        Tham so:
            df: bang du lieu tho vua doc tu nguon.

        Tra ve:
            Chinh bang du lieu dau vao neu hop le.

        Ngoai le:
            BangRongError: khi bang khong co dong nao.
            ThieuCotError: khi bang thieu bat ky cot nao trong cot_bat_buoc.
            CotToanThieuError: khi mot cot bat buoc chua toan gia tri NaN.
        """
        if df.empty:
            raise BangRongError(f"Bang du lieu rong: {self._duong_dan}")

        cot_thieu = [cot for cot in self.cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Tep {self._duong_dan.name} thieu cot bat buoc: {cot_thieu}"
            )

        for cot in self.cot_bat_buoc:
            if df[cot].isna().all():
                raise CotToanThieuError(
                    f"Cot '{cot}' trong {self._duong_dan.name} toan NaN."
                )

        return df

    @abstractmethod
    def doc_du_lieu(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve DataFrame da kiem tra hop le.

        Tra ve:
            Bang du lieu doc tu nguon.
        """
