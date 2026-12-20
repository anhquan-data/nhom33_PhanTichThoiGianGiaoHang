"""Mo-dun truc quan hoa thoi gian giao hang va phi van chuyen Olist."""

from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .lop_co_so import DuLieuError, ThieuCotError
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

    @staticmethod
    def _tinh_tuong_quan(x: np.ndarray, y: np.ndarray) -> float:
        """Tinh he so tuong quan Pearson an toan cho hai mang so thuc."""
        if len(x) > 1 and np.std(x) > 0.0 and np.std(y) > 0.0:
            return float(np.corrcoef(x, y)[0, 1])
        return 0.0

    def ve_phan_bo_thoi_gian_va_chenh_lech(self) -> Path:
        """Ve phan bo thoi gian giao thuc te va chenh lech so voi du kien.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 4.
        """
        df = self._bo_phan_tich.du_lieu
        tg = df["thoi_gian_giao_thuc_te"].to_numpy(dtype=float)
        cl = df["chenh_lech_giao_hang"].to_numpy(dtype=float)

        tg_tb = float(np.mean(tg))
        tg_med = float(np.median(tg))
        tg_p90 = float(np.quantile(tg, 0.9))
        cl_med = float(np.median(cl))
        ty_le_tre = float(np.mean(cl > 0.0) * 100.0)

        gioi_han_tg = float(np.quantile(tg, 0.99)) if len(tg) >= 30 else float(np.max(tg))
        gioi_han_tg = max(gioi_han_tg, tg_p90, 1.0)
        tg_hien_thi = tg[(tg >= 0.0) & (tg <= gioi_han_tg)]
        if len(tg_hien_thi) == 0:
            tg_hien_thi = tg

        so_bin_tg = min(40, max(8, int(np.sqrt(len(tg_hien_thi)))))

        if len(cl) >= 30:
            cl_min = min(float(np.quantile(cl, 0.01)), -1.0)
            cl_max = max(float(np.quantile(cl, 0.99)), 1.0)
        else:
            cl_min = min(float(np.min(cl)), -1.0)
            cl_max = max(float(np.max(cl)), 1.0)

        buoc_bin = max((cl_max - cl_min) / 36.0, 0.5)
        bins_am = np.arange(0.0, cl_min - buoc_bin, -buoc_bin)[::-1]
        bins_duong = np.arange(0.0, cl_max + buoc_bin, buoc_bin)
        if len(bins_am) < 2:
            bins_am = np.array([cl_min, 0.0])
        if len(bins_duong) < 2:
            bins_duong = np.array([0.0, cl_max])

        cl_som = cl[(cl >= bins_am[0]) & (cl <= 0.0)]
        cl_tre = cl[(cl > 0.0) & (cl <= bins_duong[-1])]

        fig = Figure(figsize=(12, 5.5))
        ax1, ax2 = fig.subplots(nrows=1, ncols=2)

        ax1.hist(
            tg_hien_thi,
            bins=so_bin_tg,
            color="#2b5c8f",
            edgecolor="white",
            alpha=0.85,
        )
        ax1.axvline(
            tg_med,
            color="#1d3557",
            linestyle="--",
            linewidth=1.8,
            label=f"Trung vi: {tg_med:.1f} ngay",
        )
        ax1.axvline(
            tg_tb,
            color="#e07a5f",
            linestyle="-",
            linewidth=1.8,
            label=f"Trung binh: {tg_tb:.1f} ngay",
        )
        ax1.axvline(
            tg_p90,
            color="#d62828",
            linestyle=":",
            linewidth=2.0,
            label=f"Phan vi P90: {tg_p90:.1f} ngay",
        )
        ax1.set_xlim(left=0)
        ax1.set_xlabel("Thoi gian giao hang thuc te (ngay)")
        ax1.set_ylabel("So luong mat hang")
        ax1.set_title("Phan bo thoi gian giao thuc te (den P99)")
        ax1.grid(axis="y", linestyle="--", alpha=0.4)
        ax1.legend(loc="upper right")

        ax2.hist(
            cl_som,
            bins=bins_am,
            color="#2a9d8f",
            edgecolor="white",
            alpha=0.85,
            label=f"Giao som / dung han ({100.0 - ty_le_tre:.2f}%)",
        )
        ax2.hist(
            cl_tre,
            bins=bins_duong,
            color="#d62828",
            edgecolor="white",
            alpha=0.85,
            label=f"Giao tre han ({ty_le_tre:.2f}%)",
        )
        ax2.axvline(
            0.0,
            color="#111111",
            linestyle="--",
            linewidth=1.8,
            label="Moc cam ket (0 ngay)",
        )
        ax2.axvline(
            cl_med,
            color="#1d3557",
            linestyle=":",
            linewidth=1.8,
            label=f"Trung vi: {cl_med:.1f} ngay",
        )
        ax2.set_xlabel("Chenh lech = Thuc te - Du kien (ngay; <0: som, >0: tre)")
        ax2.set_ylabel("So luong mat hang")
        ax2.set_title("Phan bo chenh lech so voi ngay du kien (P01-P99)")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        ax2.legend(loc="upper right")

        fig.suptitle(
            "Phan bo thoi gian giao hang thuc te va do lech so voi cam ket",
            fontsize=13,
            fontweight="bold",
        )
        return self._luu_hinh(fig, "h4_phan_bo_thoi_gian_va_chenh_lech.png")

    def ve_ty_le_tre_va_phi_ship_top_danh_muc(self) -> Path:
        """Ve bieu do so sanh ty le giao tre va phi ship TB cua Top danh muc.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 5.
        """
        cot_dm = self._bo_phan_tich.cot_danh_muc
        cot_phi = self._bo_phan_tich.cot_phi_ship
        top_n = self._bo_phan_tich.so_danh_muc_top
        df = self._bo_phan_tich.du_lieu

        bang_top = (
            self._bo_phan_tich.tong_hop_theo_nhom([cot_dm])
            .head(top_n)
            .iloc[::-1]
            .reset_index(drop=True)
        )

        ty_le_tre_chung = float(np.mean(df["giao_tre"].to_numpy(dtype=float)) * 100.0)
        phi_tb_chung = float(np.mean(df[cot_phi].to_numpy(dtype=float)))

        vi_tri_y = np.arange(len(bang_top))
        ty_le_tre = bang_top["ty_le_giao_tre_phan_tram"].to_numpy(dtype=float)
        phi_tb = bang_top["phi_ship_tb_brl"].to_numpy(dtype=float)

        fig = Figure(figsize=(12, 6.4))
        ax1, ax2 = fig.subplots(nrows=1, ncols=2, sharey=True)
        nhan_bbox = {"facecolor": "white", "alpha": 0.78, "edgecolor": "none", "pad": 1.0}

        ax1.barh(vi_tri_y, ty_le_tre, height=0.62, color="#e76f51", alpha=0.9)
        ax1.axvline(
            ty_le_tre_chung,
            color="#1d3557",
            linestyle="--",
            linewidth=1.6,
            label=f"TB toan tap: {ty_le_tre_chung:.2f}%",
        )
        max_tre = max(float(np.max(ty_le_tre)), ty_le_tre_chung, 1.0)
        ax1.set_xlim(0, max_tre * 1.24)
        for y, val in zip(vi_tri_y, ty_le_tre, strict=True):
            ax1.text(
                val + max_tre * 0.02,
                y,
                f"{val:.1f}%",
                va="center",
                fontsize=8.5,
                bbox=nhan_bbox,
            )
        ax1.set_yticks(vi_tri_y)
        ax1.set_yticklabels(bang_top[cot_dm].astype(str))
        ax1.set_xlabel("Ty le giao tre (%)")
        ax1.set_ylabel("Nhom danh muc san pham")
        ax1.set_title("Ty le giao tre so voi cam ket (%)")
        ax1.grid(axis="x", linestyle="--", alpha=0.4)
        ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=True)

        ax2.barh(vi_tri_y, phi_tb, height=0.62, color="#2a9d8f", alpha=0.9)
        ax2.axvline(
            phi_tb_chung,
            color="#1d3557",
            linestyle="--",
            linewidth=1.6,
            label=f"TB toan tap: {phi_tb_chung:.2f} BRL",
        )
        max_phi = max(float(np.max(phi_tb)), phi_tb_chung, 1.0)
        ax2.set_xlim(0, max_phi * 1.24)
        for y, val in zip(vi_tri_y, phi_tb, strict=True):
            ax2.text(
                val + max_phi * 0.02,
                y,
                f"{val:.1f}",
                va="center",
                fontsize=8.5,
                bbox=nhan_bbox,
            )
        ax2.set_xlabel("Phi van chuyen trung binh (BRL)")
        ax2.set_title("Phi van chuyen trung binh (BRL)")
        ax2.grid(axis="x", linestyle="--", alpha=0.4)
        ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=True)

        fig.suptitle(
            f"Ty le giao tre va phi van chuyen trung binh theo Top {len(bang_top)} danh muc",
            fontsize=13,
            fontweight="bold",
        )
        return self._luu_hinh(fig, "h5_ty_le_tre_va_phi_ship_top_danh_muc.png")

    def ve_khoi_luong_phi_ship_va_thoi_gian(self) -> Path:
        """Ve quan he giua khoi luong san pham voi phi van chuyen va thoi gian giao.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 6.

        Ngoai le:
            ThieuCotError: khi du lieu khong co cot 'product_weight_g'.
            DuLieuError: khi khong co gia tri khoi luong hop le de ve bieu do.
        """
        df = self._bo_phan_tich.du_lieu
        cot_kl = "product_weight_g"
        if cot_kl not in df.columns:
            raise ThieuCotError(
                f"Bang du lieu thieu cot '{cot_kl}' de ve bieu do khoi luong."
            )

        cot_phi = self._bo_phan_tich.cot_phi_ship
        hop_le = df.copy()
        hop_le["khoi_luong_kg"] = pd.to_numeric(hop_le[cot_kl], errors="coerce") / 1000.0
        hop_le = hop_le.dropna(subset=["khoi_luong_kg"]).copy()
        hop_le = hop_le.loc[hop_le["khoi_luong_kg"] >= 0.0].copy()

        if hop_le.empty:
            raise DuLieuError(
                "Khong co gia tri khoi luong san pham hop le de ve bieu do."
            )

        kl_kg = hop_le["khoi_luong_kg"].to_numpy(dtype=float)
        phi = hop_le[cot_phi].to_numpy(dtype=float)
        tg = hop_le["thoi_gian_giao_thuc_te"].to_numpy(dtype=float)

        r_phi = self._tinh_tuong_quan(kl_kg, phi)
        r_tg = self._tinh_tuong_quan(kl_kg, tg)

        nguong_kl = [-0.01, 0.5, 1.0, 2.0, 5.0, 10.0, float("inf")]
        nhan_kl = ["<=0.5", "0.5-1", "1-2", "2-5", "5-10", ">10"]
        hop_le["nhom_khoi_luong"] = pd.cut(
            hop_le["khoi_luong_kg"],
            bins=nguong_kl,
            labels=nhan_kl,
        )
        bang_kl = (
            hop_le.groupby("nhom_khoi_luong", observed=True, as_index=False)
            .agg(
                so_dong=("thoi_gian_giao_thuc_te", "count"),
                thoi_gian_tb=("thoi_gian_giao_thuc_te", "mean"),
                thoi_gian_trung_vi=("thoi_gian_giao_thuc_te", "median"),
            )
            .reset_index(drop=True)
        )

        fig = Figure(figsize=(12, 5.5))
        ax1, ax2 = fig.subplots(nrows=1, ncols=2)

        ax1.plot(
            kl_kg,
            phi,
            linestyle="none",
            marker="o",
            markersize=3.0,
            alpha=0.25,
            color="#457b9d",
            label=f"Mat hang (n={len(hop_le)})",
        )
        if len(kl_kg) > 1 and np.std(kl_kg) > 0.0:
            he_so_goc, chan_y = np.polyfit(kl_kg, phi, 1)
            truc_xu_huong = np.linspace(float(np.min(kl_kg)), float(np.max(kl_kg)), 100)
            ax1.plot(
                truc_xu_huong,
                he_so_goc * truc_xu_huong + chan_y,
                color="#d62828",
                linewidth=2.0,
                label=f"Xu huong tuyen tinh (r = {r_phi:.3f})",
            )
        ax1.set_xlim(left=0)
        ax1.set_ylim(bottom=0)
        ax1.set_xlabel("Khoi luong san pham (kg)")
        ax1.set_ylabel("Phi van chuyen (BRL)")
        ax1.set_title("Khoi luong san pham vs Phi van chuyen")
        ax1.grid(True, linestyle="--", alpha=0.35)
        ax1.legend(loc="upper left")

        truc_x = np.arange(len(bang_kl))
        tg_tb_nhom = bang_kl["thoi_gian_tb"].to_numpy(dtype=float)
        tg_med_nhom = bang_kl["thoi_gian_trung_vi"].to_numpy(dtype=float)

        ax2.bar(
            truc_x,
            tg_tb_nhom,
            width=0.55,
            color="#2b5c8f",
            alpha=0.85,
            label="Thoi gian giao TB (ngay)",
        )
        ax2.plot(
            truc_x,
            tg_med_nhom,
            marker="s",
            linewidth=2.0,
            color="#e07a5f",
            label=f"Thoi gian giao trung vi (r = {r_tg:.3f})",
        )
        max_tg = max(float(np.max(tg_tb_nhom)), float(np.max(tg_med_nhom)), 1.0)
        ax2.set_ylim(0, max_tg * 1.22)
        for x, val in zip(truc_x, tg_tb_nhom, strict=True):
            ax2.text(
                x,
                val + max_tg * 0.025,
                f"{val:.1f}",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )
        ax2.set_xticks(truc_x)
        ax2.set_xticklabels(bang_kl["nhom_khoi_luong"].astype(str))
        ax2.set_xlabel("Nhom khoi luong san pham (kg)")
        ax2.set_ylabel("Thoi gian giao hang (ngay)")
        ax2.set_title("Thoi gian giao hang theo nhom khoi luong")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        ax2.legend(loc="upper left")

        fig.suptitle(
            "Anh huong cua khoi luong san pham toi phi van chuyen va thoi gian giao hang",
            fontsize=13,
            fontweight="bold",
        )
        return self._luu_hinh(fig, "h6_khoi_luong_phi_ship_va_thoi_gian_giao.png")

    def ve_xu_huong_theo_thang(self) -> Path:
        """Ve 3 bieu do con xep doc cho thoi gian giao, ty le tre va phi ship theo thang.

        Tra ve:
            Duong dan tep PNG cua bieu do Hinh 7.
        """
        bang_thang = self._bo_phan_tich.tong_hop_theo_thang()
        cac_thang = bang_thang["thang_mua"].astype(str).tolist()
        truc_x = np.arange(len(cac_thang))

        fig = Figure(figsize=(11.5, 8.8))
        ax1, ax2, ax3 = fig.subplots(nrows=3, ncols=1, sharex=True)

        ax1.plot(
            truc_x,
            bang_thang["thoi_gian_tb_ngay"],
            marker="o",
            markersize=4.5,
            linewidth=2.0,
            color="#1d3557",
            label="Thoi gian giao trung binh (ngay)",
        )
        ax1.plot(
            truc_x,
            bang_thang["thoi_gian_trung_vi_ngay"],
            marker="s",
            markersize=4.0,
            linestyle="--",
            linewidth=1.8,
            color="#457b9d",
            label="Thoi gian giao trung vi (ngay)",
        )
        ax1.set_ylim(bottom=0)
        ax1.set_ylabel("Thoi gian giao (ngay)")
        ax1.set_title(
            "Bien dong thoi gian giao hang, ty le giao tre va phi ship theo thang"
        )
        ax1.grid(True, linestyle="--", alpha=0.4)
        ax1.legend(loc="upper right")

        ax2.bar(
            truc_x,
            bang_thang["ty_le_giao_tre_phan_tram"],
            width=0.6,
            color="#e76f51",
            alpha=0.9,
            label="Ty le don giao tre (%)",
        )
        ax2.set_ylim(bottom=0)
        ax2.set_ylabel("Ty le giao tre (%)")
        ax2.grid(axis="y", linestyle="--", alpha=0.4)
        ax2.legend(loc="upper right")

        ax3.plot(
            truc_x,
            bang_thang["phi_ship_tb_brl"],
            marker="^",
            markersize=5.0,
            linewidth=2.0,
            color="#2a9d8f",
            label="Phi van chuyen trung binh (BRL)",
        )
        ax3.set_ylim(bottom=0)
        ax3.set_xticks(truc_x)
        ax3.set_xticklabels(cac_thang, rotation=45, ha="right")
        ax3.set_xlabel("Thang dat hang (Nam-Thang)")
        ax3.set_ylabel("Phi ship TB (BRL)")
        ax3.grid(True, linestyle="--", alpha=0.4)
        ax3.legend(loc="lower right")

        return self._luu_hinh(fig, "h7_xu_huong_giao_hang_theo_thang.png")

    def xuat_tat_ca(self) -> list[Path]:
        """Tao thu muc dich va xuat toan bo 7 bieu do phan tich ra tep PNG.

        Tra ve:
            Danh sach duong dan Path cua cac tep PNG da tao.
        """
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)
        return [
            self.ve_thoi_gian_top_danh_muc(),
            self.ve_tuong_quan_phi_ship_thoi_gian(),
            self.ve_xu_huong_theo_quy(),
            self.ve_phan_bo_thoi_gian_va_chenh_lech(),
            self.ve_ty_le_tre_va_phi_ship_top_danh_muc(),
            self.ve_khoi_luong_phi_ship_va_thoi_gian(),
            self.ve_xu_huong_theo_thang(),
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
