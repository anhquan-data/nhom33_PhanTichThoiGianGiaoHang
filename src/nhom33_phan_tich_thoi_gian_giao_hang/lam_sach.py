import pandas as pd

class LoiDuLieu(Exception) :
    """Ngoại lệ khi dữ liệu đầu vào vi phạm quy tắc (rỗng, thiếu cột, toàn NaN...)."""
    pass

class BoLamSach :
    """Lớp chịu trách nhiệm làm sạch, chuẩn hóa và hợp nhất dữ liệu."""
    def __init__(self, du_lieu, cot_bat_buoc = None) :
        # 1. Kiểm tra kiểu dữ liệu của đối số đầu vào có phải là đường dẫn hay không
        if isinstance(du_lieu, str) :
            df = pd.read_csv(du_lieu)
        else :
            df = du_lieu.copy() # Nếu không phải là đường dẫn, sao chép DataFrame để tránh thay đổi dữ liệu gốc

        # 2. Kiểm tra xem DataFrame có rỗng hay không
        if df.empty :
            raise LoiDuLieu("Bảng dữ liệu rỗng!")
        
        # 3. Kiểm tra xem DataFrame có thiếu cột bắt buộc hay không
        if cot_bat_buoc :
            for col in cot_bat_buoc :
                if col not in df.columns :
                    raise LoiDuLieu(f"Bảng dữ liệu thiếu cột bắt buộc: {col}")
                if df[col].isna().all() :
                    raise LoiDuLieu(f"Cột bắt buộc '{col}' toàn giá trị NaN!")

        self.so_luong_ban_dau = len(df)
        self.df = df

    def xu_ly_trung(self) :
        """Xử lý các giá trị trùng lặp trong DataFrame."""
        self.df = self.df.drop_duplicates()
        return self

    def xu_ly_thieu(self, mac_dinh = None) :
        """Xử lý các giá trị thiếu trong DataFrame."""
        if mac_dinh is not None :
            self.df = self.df.fillna(mac_dinh)
        else :
            self.df = self.df.dropna()
        return self

    def ep_kieu_ngay(self, ten_cot, dinh_dang = None) :
        """Ép kiểu dữ liệu của cột ngày tháng về định dạng chuẩn."""
        self.df[ten_cot] = pd.to_datetime(self.df[ten_cot], format = dinh_dang, errors = 'coerce')
        return self

    def chuan_hoa_chuoi(self, ten_cot, tu_dien_thay_the = None):
        """Chuẩn hóa chuỗi: cắt khoảng trắng hai đầu, viết thường và gộp khoảng trắng thừa."""
        # 1. Chuyển dữ liệu trong cột sang chuỗi, xóa khoảng trắng 2 đầu và viết thường
        chuoi = self.df[ten_cot].astype(str).str.strip().str.lower().str.replace(r"\s+", " ", regex=True)

        # 2. Nếu có từ điển có các mục thay thế (ví dụ: {"tp.hcm": "Hồ Chí Minh", "hcm": "Hồ Chí Minh"}), thì thay thế các mục trong chuỗi
        if tu_dien_thay_the:
            chuoi = chuoi.replace(tu_dien_thay_the)

        self.df[ten_cot] = chuoi
        return self

    def noi_bang(self, du_lieu_khac, cot_chung, kieu_noi = "inner") :
        """Hợp nhất 2 bảng (kiểu nối mặc định = "inner")."""
        # Nếu df_phu là đường dẫn file (chuỗi) thì đọc thành DataFrame, ngược lại thì copy
        if isinstance(du_lieu_khac, str) :
            df_khac = pd.read_csv(du_lieu_khac)
        else :
            df_khac = du_lieu_khac.copy()

        # Chuẩn hóa cột khóa ở CẢ HAI BẢNG trước khi nối
        self.df[cot_chung] = (
            self.df[cot_chung]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )
        df_khac[cot_chung] = (
            df_khac[cot_chung]
            .astype(str)
            .str.strip()
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
        )

        # Nối 2 bảng
        self.df = pd.merge(self.df, df_khac, on = cot_chung, how = kieu_noi)
        return self

    @property 
    def so_dong_sach(self) :
        """Số lượng dòng sau khi làm sạch."""
        return len(self.df)

    @property
    def ti_le_loai_bo(self) :
        """Tỷ lệ loại bỏ = (số lượng dòng ban đầu - số lượng dòng sau khi làm sạch) / số lượng dòng ban đầu."""
        return round(((self.so_luong_ban_dau - self.so_dong_sach) / self.so_luong_ban_dau) * 100, 2)


# === Phan cai dat quy trinh va 2 ham cong khai (duy-thanh) ===
import logging  # noqa: E402
from pathlib import Path  # noqa: E402

import yaml  # noqa: E402

_LOGGER = logging.getLogger(__name__)
_CAU_HINH_PATH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
_TU_KHOA_NGAY_MAC_DINH = ("_timestamp", "_date", "ngay")


class QuyTrinhLamSach(BoLamSach):
    """Dieu phoi quy trinh lam sach du lieu ke thua tu BoLamSach."""

    def __init__(
        self,
        du_lieu: pd.DataFrame | str,
        cau_hinh: dict[str, object] | None = None,
    ) -> None:
        cfg = cau_hinh if cau_hinh is not None else self._doc_cau_hinh()
        cot_bat_buoc = cfg.get("cot_bat_buoc")
        super().__init__(du_lieu, cot_bat_buoc=cot_bat_buoc)

        for col in self.df.columns:
            if self.df[col].isna().all():
                raise LoiDuLieu(f"Cot '{col}' toan gia tri thieu (NaN)!")

        self._tu_khoa_ngay = tuple(
            cfg.get("tu_khoa_cot_ngay") or _TU_KHOA_NGAY_MAC_DINH
        )
        self._cot_ngay = cfg.get("cot_ngay")
        self._cot_chuoi = cfg.get("cot_chuoi")
        self._tu_dien_thay_the = cfg.get("tu_dien_thay_the") or None
        self._mac_dinh_thieu = cfg.get("mac_dinh_thieu")

    @staticmethod
    def _doc_cau_hinh() -> dict[str, object]:
        """Doc muc lam_sach tu tep cau_hinh.yaml neu ton tai.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien cau hinh cho khau lam sach (rong neu chua khai bao).

        Ngoai le:
            Khong phat ngoai le khi tep chua co muc lam_sach.
        """
        if not _CAU_HINH_PATH.exists():
            return {}
        with open(_CAU_HINH_PATH, encoding="utf-8") as tep:
            du_lieu_yaml = yaml.safe_load(tep) or {}
        muc = du_lieu_yaml.get("lam_sach")
        return muc if isinstance(muc, dict) else {}

    @staticmethod
    def _la_cot_ngay(
        ten_cot: str,
        series: pd.Series,
        tu_khoa_ngay: tuple[str, ...],
    ) -> bool:
        """Kiem tra cot co phai cot ngay/gio can ep kieu hay khong."""
        if pd.api.types.is_datetime64_any_dtype(series):
            return False
        ten_thuong = str(ten_cot).lower()
        return any(tu_khoa in ten_thuong for tu_khoa in tu_khoa_ngay)

    @staticmethod
    def _la_cot_chuoi(series: pd.Series) -> bool:
        """Kiem tra Series co kieu chuoi (tuong thich pandas 2.x va 3.x)."""
        return bool(
            pd.api.types.is_string_dtype(series) or series.dtype == object
        )

    def chay(self) -> pd.DataFrame:
        """Thuc thi day du cac buoc lam sach va ghi nhat ky.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame da duoc lam sach, chi so danh lai tu 0.

        Ngoai le:
            LoiDuLieu: khi du lieu vi pham rang buoc cua BoLamSach.
        """
        _LOGGER.info("Bat dau lam sach: %d dong vao", self.so_luong_ban_dau)

        ds_cot_ngay = (
            [c for c in self._cot_ngay if c in self.df.columns]
            if self._cot_ngay is not None
            else [
                c
                for c in self.df.columns
                if self._la_cot_ngay(c, self.df[c], self._tu_khoa_ngay)
            ]
        )
        for col in ds_cot_ngay:
            self.ep_kieu_ngay(col)

        self.xu_ly_thieu(mac_dinh=self._mac_dinh_thieu)

        ds_cot_chuoi = (
            [c for c in self._cot_chuoi if c in self.df.columns]
            if self._cot_chuoi is not None
            else [
                c
                for c in self.df.columns
                if c not in ds_cot_ngay and self._la_cot_chuoi(self.df[c])
            ]
        )
        for col in ds_cot_chuoi:
            self.chuan_hoa_chuoi(col, tu_dien_thay_the=self._tu_dien_thay_the)

        self.xu_ly_trung()

        so_bi_loai = self.so_luong_ban_dau - self.so_dong_sach
        _LOGGER.info(
            "Xong lam sach: %d dong ra, loai %d dong (%.2f%%)",
            self.so_dong_sach,
            so_bi_loai,
            self.ti_le_loai_bo,
        )
        return self.df.reset_index(drop=True)

    @staticmethod
    def thong_ke(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tinh so luong khuyet tat da xu ly giua hai bang truoc va sau.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.
            sau: bang du lieu sau khi lam sach.

        Tra ve:
            Tu dien gom dung 4 khoa: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            LoiDuLieu: khi truoc hoac sau khong phai pandas DataFrame.
        """
        if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
            raise LoiDuLieu("Dau vao thong_ke phai la pandas DataFrame!")

        thieu_truoc = int(truoc.isna().sum().sum())
        thieu_sau = int(sau.isna().sum().sum())
        gia_tri_thieu = max(0, thieu_truoc - thieu_sau)

        trung_truoc = int(truoc.duplicated().sum())
        trung_sau = int(sau.duplicated().sum())
        ban_ghi_trung = max(0, trung_truoc - trung_sau)

        kieu_sai = 0
        danh_muc_chuan_hoa = 0

        for col in truoc.columns:
            if col not in sau.columns:
                continue

            cot_truoc = truoc[col]
            cot_sau = sau[col]
            sau_la_ngay = pd.api.types.is_datetime64_any_dtype(cot_sau)
            truoc_la_ngay = pd.api.types.is_datetime64_any_dtype(cot_truoc)
            sau_la_so = pd.api.types.is_numeric_dtype(cot_sau)
            truoc_la_so = pd.api.types.is_numeric_dtype(cot_truoc)

            if sau_la_ngay and not truoc_la_ngay:
                ep_thu = pd.to_datetime(cot_truoc, errors="coerce")
                kieu_sai += int((cot_truoc.notna() & ep_thu.isna()).sum())
            elif sau_la_so and not truoc_la_so:
                ep_thu = pd.to_numeric(cot_truoc, errors="coerce")
                kieu_sai += int((cot_truoc.notna() & ep_thu.isna()).sum())
            elif QuyTrinhLamSach._la_cot_chuoi(cot_sau):
                hop_le = cot_truoc.dropna().astype(str)
                chua_chuan = hop_le != hop_le.str.strip().str.lower()
                danh_muc_chuan_hoa += int(chua_chuan.sum())

        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu va tra ve DataFrame moi khong sua bang goc.

    Tham so:
        df: bang du lieu tho can lam sach.

    Tra ve:
        DataFrame da duoc lam sach, chi so danh lai tu 0.

    Ngoai le:
        LoiDuLieu: khi bang rong, thieu cot bat buoc hoac co cot toan NaN.
    """
    return QuyTrinhLamSach(df).chay()


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke so luong khuyet tat da xu ly giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung 4 khoa: gia_tri_thieu, ban_ghi_trung,
        kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        LoiDuLieu: khi truoc hoac sau khong phai pandas DataFrame.
    """
    return QuyTrinhLamSach.thong_ke(truoc, sau)
