import shutil
from pathlib import Path

import kagglehub

from .cau_hinh import doc_cau_hinh
from .lop_co_so import LopNapCoSo


class NapDuLieu(LopNapCoSo):
    def __init__(self, cfg=None):
        self.cfg = cfg or doc_cau_hinh()

    def chay(self):
        thu_muc_raw = Path(self.cfg["thu_muc_raw"])
        thu_muc_raw.mkdir(parents=True, exist_ok=True)

        nguon = Path(kagglehub.dataset_download(self.cfg["dataset"]))

        for ten_file in self.cfg["file_can_lay"]:
            dich = thu_muc_raw / ten_file
            if dich.exists():
                print(f"Bỏ qua {ten_file}: đã có trong raw")
                continue
            shutil.copy(nguon / ten_file, dich)
            print(f"Đã lưu {dich}")


def tai_du_lieu():
    NapDuLieu().chay()
