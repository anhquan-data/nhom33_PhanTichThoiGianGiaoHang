"""Mo-dun truc quan hoa thoi gian giao hang va phi van chuyen Olist."""

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import DuLieuError
from .phan_tich import BoPhanTich


class VeBieuDo:
    """Xuat bo bieu do PNG phuc vu phan tich thoi gian giao hang va phi ship."""

    def __init__(
        self,
        bo_phan_tich: BoPhanTich,
        thu_muc_ra: str | Path,
        dpi: int = 150,
    ) -> None:
        """Khoi tao bo ve bieu do su dung quan he chua voi BoPhanTich.

        Tham so:
            bo_phan_tich: doi tuong BoPhanTich chua du lieu da xu ly.
            thu_muc_ra: duong dan thu muc xuat cac tep hinh .png.
            dpi: do phan giai anh xuat ra (toi thieu 150 dpi).

        Ngoai le:
            DuLieuError: khi bo_phan_tich sai kieu hoac dpi nho hon 150.
        """
        if not isinstance(bo_phan_tich, BoPhanTich):
            raise DuLieuError(
                "VeBieuDo yeu cau mot doi tuong BoPhanTich hop le."
            )
        if dpi < 150:
            raise DuLieuError("Do phan giai bieu do phai dat tu 150 dpi tro len.")

        self._bo_phan_tich = bo_phan_tich
        self._thu_muc_ra = Path(thu_muc_ra)
        self._dpi = dpi

    @classmethod
    def tu_dataframe(
        cls,
        df: pd.DataFrame,
        thu_muc_ra: str | Path,
        dpi: int = 150,
    ) -> "VeBieuDo":
        """Tao nhanh doi tuong VeBieuDo truc tiep tu DataFrame da lam sach.

        Tham so:
            df: bang du lieu don hang da lam sach.
            thu_muc_ra: duong dan thu muc xuat cac tep hinh .png.
            dpi: do phan giai anh xuat ra (mac dinh 150 dpi).

        Tra ve:
            Doi tuong VeBieuDo da khoi tao kem BoPhanTich ben trong.
        """
        return cls(BoPhanTich(df), thu_muc_ra=thu_muc_ra, dpi=dpi)

    @property
    def thu_muc_ra(self) -> Path:
        """Duong dan thu muc xuat cac tep bieu do PNG."""
        return self._thu_muc_ra

    def __repr__(self) -> str:
        """Chuoi mo ta trang thai cua doi tuong VeBieuDo."""
        return (
            f"VeBieuDo(thu_muc_ra='{self._thu_muc_ra.as_posix()}', "
            f"dpi={self._dpi}, so_dong={len(self._bo_phan_tich)})"
        )

    def _luu_hinh(self, fig: Figure, ten_tep: str) -> Path:
        """Luu Figure ra tep PNG trong thu_muc_ra va xoa noi dung hinh sau khi luu."""
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)
        tep_ra = self._thu_muc_ra / ten_tep
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self._dpi)
        fig.clear()
        return tep_ra

    def ve_thoi_gian_top_danh_muc(self) -> Path:
        """Ve bieu do so sanh thoi gian giao TB va P90 cua Top danh muc.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 1.
        """
        cot_dm = self._bo_phan_tich.cot_danh_muc
        top_n = self._bo_phan_tich.so_danh_muc_top
        bang_top = (
            self._bo_phan_tich.tong_hop_theo_nhom([cot_dm])
            .head(top_n)
            .iloc[::-1]
            .reset_index(drop=True)
        )

        vi_tri_y = np.arange(len(bang_top))
        do_rong = 0.38

        fig = Figure(figsize=(10, 6))
        ax = fig.subplots()
        ax.barh(
            vi_tri_y - do_rong / 2,
            bang_top["thoi_gian_tb_ngay"],
            height=do_rong,
            label="Trung binh (ngay)",
            color="#2b5c8f",
        )
        ax.barh(
            vi_tri_y + do_rong / 2,
            bang_top["thoi_gian_p90_ngay"],
            height=do_rong,
            label="Phan vi P90 (ngay)",
            color="#e07a5f",
        )

        ax.set_yticks(vi_tri_y)
        ax.set_yticklabels(bang_top[cot_dm].astype(str))
        ax.set_xlim(left=0)
        ax.set_xlabel("Thoi gian giao hang (don vi: ngay)")
        ax.set_ylabel("Nhom danh muc san pham")
        ax.set_title(
            f"Thoi gian giao hang trung binh va P90 theo Top {len(bang_top)} danh muc"
        )
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        ax.legend(loc="lower right")

        return self._luu_hinh(fig, "h1_thoi_gian_giao_top_danh_muc.png")


    def ve_tuong_quan_phi_ship_thoi_gian(self) -> Path:
        """Ve bieu do phan tan giua phi van chuyen va thoi gian giao thuc te.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 2.
        """
        df = self._bo_phan_tich.du_lieu
        cot_phi = self._bo_phan_tich.cot_phi_ship
        dung_han = df.loc[~df["giao_tre"]]
        giao_tre = df.loc[df["giao_tre"]]

        fig = Figure(figsize=(9, 5.5))
        ax = fig.subplots()
        ax.plot(
            dung_han[cot_phi].to_numpy(dtype=float),
            dung_han["thoi_gian_giao_thuc_te"].to_numpy(dtype=float),
            linestyle="none",
            marker="o",
            markersize=3.5,
            alpha=0.35,
            color="#2a9d8f",
            label=f"Giao dung han (n={len(dung_han)})",
        )
        ax.plot(
            giao_tre[cot_phi].to_numpy(dtype=float),
            giao_tre["thoi_gian_giao_thuc_te"].to_numpy(dtype=float),
            linestyle="none",
            marker="^",
            markersize=4.0,
            alpha=0.5,
            color="#d62828",
            label=f"Giao tre cam ket (n={len(giao_tre)})",
        )

        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        ax.set_xlabel("Phi van chuyen (don vi: BRL)")
        ax.set_ylabel("Thoi gian giao hang thuc te (don vi: ngay)")
        ax.set_title(
            "Phan bo phi van chuyen va thoi gian giao hang theo trang thai cam ket"
        )
        ax.grid(True, linestyle="--", alpha=0.35)
        ax.legend(loc="upper right")

        return self._luu_hinh(fig, "h2_phi_ship_va_thoi_gian_giao.png")


    def ve_xu_huong_theo_quy(self) -> Path:
        """Ve 2 bieu do con xep doc cho thoi gian giao va ty le tre theo quy.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 3.
        """
        bang_quy = self._bo_phan_tich.tong_hop_theo_nhom(["quy_mua"])
        cac_quy = bang_quy["quy_mua"].astype(str).tolist()
        truc_x = np.arange(len(cac_quy))

        fig = Figure(figsize=(10, 7))
        ax1, ax2 = fig.subplots(nrows=2, ncols=1, sharex=True)

        ax1.plot(
            truc_x,
            bang_quy["thoi_gian_tb_ngay"],
            marker="o",
            linewidth=2.0,
            color="#1d3557",
            label="Thoi gian giao trung binh (ngay)",
        )
        ax1.plot(
            truc_x,
            bang_quy["thoi_gian_trung_vi_ngay"],
            marker="s",
            linestyle="--",
            linewidth=1.8,
            color="#457b9d",
            label="Thoi gian giao trung vi (ngay)",
        )
        ax1.set_ylim(bottom=0)
        ax1.set_ylabel("Thoi gian giao (ngay)")
        ax1.set_title("Bien dong thoi gian giao hang va ty le giao tre theo quy")
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(loc="upper left")

        ax2.bar(
            truc_x,
            bang_quy["ty_le_giao_tre_phan_tram"],
            width=0.55,
            color="#e76f51",
            label="Ty le don giao tre (%)",
        )
        ax2.set_ylim(bottom=0)
        ax2.set_xticks(truc_x)
        ax2.set_xticklabels(cac_quy, rotation=30, ha="right")
        ax2.set_xlabel("Quy dat hang (Nam-Quy)")
        ax2.set_ylabel("Ty le giao tre (%)")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        ax2.legend(loc="upper left")

        return self._luu_hinh(fig, "h3_xu_huong_giao_hang_theo_quy.png")

    def xuat_tat_ca(self) -> list[Path]:
        """Tao thu muc dich va xuat toan bo 3 bieu do phan tich ra tep PNG.

        Tra ve:
            Danh sach duong dan Path cua cac tep PNG da tao.
        """
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)
        return [
            self.ve_thoi_gian_top_danh_muc(),
            self.ve_tuong_quan_phi_ship_thoi_gian(),
            self.ve_xu_huong_theo_quy(),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va luu cac bieu do phan tich giao hang Olist vao thu muc chi dinh.

    Tham so:
        df: bang du lieu don hang da lam sach.
        thu_muc_ra: duong dan thu muc xuat cac tep hinh .png.

    Tra ve:
        Danh sach duong dan Path toi cac tep bieu do PNG da sinh ra.

    Ngoai le:
        DuLieuError: khi dau vao khong hop le.
        BangRongError: khi bang du lieu khong co dong nao.
        ThieuCotError: khi bang thieu cot bat buoc cho phan tich.
        CotToanThieuError: khi mot cot bat buoc chua toan gia tri NaN.
    """
    return VeBieuDo.tu_dataframe(df, thu_muc_ra).xuat_tat_ca()
