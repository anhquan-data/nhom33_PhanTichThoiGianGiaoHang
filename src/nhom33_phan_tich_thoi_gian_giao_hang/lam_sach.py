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
        """Chuẩn hóa chuỗi cơ bản không dùng regex."""
        # 1. Chuyển dữ liệu trong cột sang chuỗi, xóa khoảng trắng 2 đầu và viết thường
        chuoi = self.df[ten_cot].astype(str).str.strip().str.lower()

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

        # Chuẩn hóa cột khóa
        df_khac[cot_chung] = df_khac[cot_chung].astype(str).str.strip().str.lower()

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