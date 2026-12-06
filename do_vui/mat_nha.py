"""Mắt Nhà: dịch vụ duy nhất giữ webcam C920. Đếm người theo vùng bàn, ghi nhật ký và nhắc qua loa Pi.

- Một luồng ffmpeg đọc MJPEG từ /dev/video0 và giữ khung mới nhất trong bộ nhớ (không bao giờ ghi ảnh ra đĩa).
- Khoảng `chu_ky` giây một lần: giải mã khung, đếm người bằng YOLO (dem_nguoi), chia theo vùng, ghi SQLite,
  rồi hỏi các luật nhắc (đứng dậy, uống nước, đi ngủ).
- Phục vụ ở 127.0.0.1:8081 cho may_chu.py chuyển tiếp: /camera.mjpg, /anh.jpg, /hien-tai.

Chạy bằng vieneu-venv (có numpy + onnxruntime):  ../vieneu-venv/bin/python mat_nha.py
"""
import datetime, http.server, json, os, subprocess, threading, time

import cau_noi, loa, luat, so_nhat_ky, thiet_lap, vung

CONG = 8081
NHAT_KY = os.path.expanduser("~/hoc/log.txt")
GIU_MAU = datetime.timedelta(minutes=5)       # mẫu trong bộ nhớ cho luật nhắc
GIU_DU_LIEU = datetime.timedelta(days=365)
KHUNG_CU = 30                                 # giây: khung cũ hơn thế thì không đếm (camera đang hỏng)
CHAY_LAI_SAU = 5                              # giây chờ trước khi chạy lại ffmpeg
RONG, CAO = 640, 480                          # cỡ ảnh đưa vào YOLO
LENH_CAMERA = ["ffmpeg", "-v", "error", "-f", "v4l2", "-input_format", "mjpeg", "-video_size", "1280x720",
               "-framerate", "15", "-i", "/dev/video0", "-c:v", "copy", "-f", "mjpeg", "-"]
# Webcam rớt khỏi USB (lỗi -71) thì Pi không tự nhận lại, kể cả khi cắm lại: tắt rồi bật bộ chia USB 2.0
# bên trong Pi 4 (1-1, mọi cổng USB đều đi qua nó). Máy in, Arduino đang cắm cũng bị ngắt 2 giây.
RESET_USB_SAU = 60                            # giây không có khung thì khởi động lại bộ chia USB
RESET_USB_CACH = 30 * 60                      # giây tối thiểu giữa hai lần (webcam bị rút hẳn thì không reset mãi)
LENH_RESET_USB = ["sudo", "-n", "sh", "-c",
                  "echo 0 > /sys/bus/usb/devices/1-1/authorized; sleep 2; "
                  "echo 1 > /sys/bus/usb/devices/1-1/authorized"]
TEN_CAU = {getattr(cau_noi, ten): ten for ten in ("DUNG_DAY", "UONG_NUOC", "NHAC_NGU", "SAP_HET", "HET_GIO")}

_SOI, _EOI = b"\xff\xd8", b"\xff\xd9"


def ghi_log(dong, duong=None):
    """Một dòng "YYYY-MM-DD HH:MM:SS <dòng>" vào log.txt (như may_chu.ghi_nhat_ky), và in ra."""
    dong = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {dong}"
    try:
        with open(duong or NHAT_KY, "a", encoding="utf-8") as f:
            f.write(dong + "\n")
    except OSError:
        pass
    try:
        print(dong, flush=True)
    except (OSError, UnicodeError):  # bàn điều khiển không in được tiếng Việt thì thôi
        pass


class TachJpeg:
    """Tách các ảnh JPEG trọn vẹn (từ FFD8 tới FFD9) ra khỏi luồng byte đến theo từng mảnh.

    Ảnh bị cụt (gặp FFD8 mới trước FFD9) thì bỏ. Phần đang chờ dài quá `toi_da` byte mà chưa có FFD9 thì
    nhảy tới FFD8 sau cùng, không có thì bỏ hết: bộ đệm không bao giờ phình mãi.
    """

    def __init__(self, toi_da=8 * 1024 * 1024):
        self.toi_da = toi_da
        self._dem = bytearray()

    def them(self, du_lieu):
        self._dem += du_lieu
        anh = []
        while True:
            dau = self._dem.find(_SOI)
            if dau < 0:
                # không có đầu ảnh: chỉ giữ byte cuối phòng khi nó là nửa đầu của FFD8
                del self._dem[:-1]
                return anh
            cuoi = self._dem.find(_EOI, dau + 2)
            if cuoi < 0:
                if len(self._dem) - dau <= self.toi_da:
                    del self._dem[:dau]
                    return anh
                sau = self._dem.rfind(_SOI, dau + 2)
                del self._dem[:sau if sau >= 0 else -1]
                continue
            dau = self._dem.rfind(_SOI, dau, cuoi)
            anh.append(bytes(self._dem[dau:cuoi + 2]))
            del self._dem[:cuoi + 2]


class GioiHanLog:
    """Lỗi lặp lại mỗi vòng thì không ghi tràn log: cùng một lỗi chỉ ghi mỗi giờ một lần, lỗi khác thì ghi ngay."""

    def __init__(self, cach=datetime.timedelta(hours=1)):
        self.cach = cach
        self.thong_diep = self.luc = None

    def loi(self, thong_diep, bay_gio):
        """Có nên ghi lỗi này không."""
        if thong_diep == self.thong_diep and bay_gio - self.luc < self.cach:
            return False
        self.thong_diep, self.luc = thong_diep, bay_gio
        return True

    def on(self):
        """Gọi sau một lần chạy được; True đúng một lần sau chuỗi lỗi (để ghi "đã chạy lại")."""
        dang_loi = self.thong_diep is not None
        self.thong_diep = self.luc = None
        return dang_loi


def them_mau(mau, t, n):
    """Thêm mẫu (t, n) vào danh sách của một vùng, bỏ các mẫu cũ hơn 5 phút."""
    mau.append((t, n))
    while mau and t - mau[0][0] > GIU_MAU:
        del mau[0]


class Bo_nhac:
    """Gom ba luật nhắc. Mỗi luật nhìn một vùng; chưa chia vùng thì chỉ còn nhắc uống nước (theo tổng)."""

    def __init__(self, cai):
        self.dung_day = luat.NhacDungDay(cai)
        self.uong_nuoc = luat.NhacUongNuoc()
        self.ngu = luat.NhacNgu(cai)

    def dat_cai(self, cai):
        """Áp thiết lập mới (bố đổi trên điện thoại) mà không xoá chuỗi ngồi hay số lần đã nhắc ngủ."""
        moi_dd, moi_ngu = luat.NhacDungDay(cai), luat.NhacNgu(cai)
        self.dung_day.ngoi_lau, self.dung_day.roi_ghe = moi_dd.ngoi_lau, moi_dd.roi_ghe
        self.ngu.gio_ngu = moi_ngu.gio_ngu

    def buoc(self, bay_gio, mau_bo, mau_con, mau_tong, co_vung):
        if co_vung:
            bo, con = luat.co_nguoi(mau_bo, bay_gio), luat.co_nguoi(mau_con, bay_gio)
        else:
            bo = con = None
        cau = []
        if self.dung_day.buoc(bay_gio, bo, con):
            cau.append(cau_noi.DUNG_DAY)
        if self.uong_nuoc.buoc(bay_gio, luat.co_nguoi(mau_tong, bay_gio)):
            cau.append(cau_noi.UONG_NUOC)
        if self.ngu.buoc(bay_gio, con):
            cau.append(cau_noi.NHAC_NGU)
        return cau


def giai_ma(jpeg):
    """JPEG -> mảng RGB (480, 640, 3) cho YOLO."""
    import numpy as np
    anh = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "mjpeg", "-i", "-", "-s", f"{RONG}x{CAO}", "-pix_fmt", "rgb24",
         "-f", "rawvideo", "-"],
        input=jpeg, capture_output=True, timeout=10, check=True).stdout
    return np.frombuffer(anh, np.uint8).reshape(CAO, RONG, 3)


def can_khoi_dong_lai(lan_cuoi, bay_gio, toi_da=KHUNG_CU):
    """Đã `toi_da` giây (đồng hồ monotonic) không có khung mới thì coi như ffmpeg treo."""
    return bay_gio - lan_cuoi >= toi_da


def nen_reset_usb(lan_khung_cuoi, lan_reset, bay_gio):
    """Mất khung từ RESET_USB_SAU giây, và lần reset trước (nếu có) đã cách RESET_USB_CACH giây (monotonic)."""
    if bay_gio - lan_khung_cuoi < RESET_USB_SAU:
        return False
    return lan_reset is None or bay_gio - lan_reset >= RESET_USB_CACH


def reset_usb():
    try:
        subprocess.run(LENH_RESET_USB, timeout=20, check=True, capture_output=True)
        ghi_log("Mắt Nhà: mất webcam quá 1 phút, đã khởi động lại bộ chia USB")
    except Exception as loi:
        ghi_log(f"Mắt Nhà: không khởi động lại được bộ chia USB: {loi!r}")


class Camera:
    """Chạy ffmpeg đọc webcam, giữ khung mới nhất. ffmpeg chết thì 5 giây sau chạy lại."""

    def __init__(self):
        self._doi = threading.Condition()
        self.khung, self.luc, self.so = None, 0.0, 0

    def _dat(self, jpeg):
        with self._doi:
            self.khung, self.luc, self.so = jpeg, time.monotonic(), self.so + 1
            self._doi.notify_all()

    def lay(self):
        """-> (khung mới nhất hoặc None, số giây từ lúc có khung đó)."""
        with self._doi:
            return self.khung, time.monotonic() - self.luc

    def doi_khung_moi(self, so_cu, toi_da):
        """Chờ khung sau khung số `so_cu` tối đa `toi_da` giây; hết giờ thì trả lại khung mới nhất."""
        with self._doi:
            self._doi.wait_for(lambda: self.so != so_cu, toi_da)
            return self.khung, self.so

    def _canh_gac(self, p, bat_dau):
        """ffmpeg treo (không chết, không ra khung) thì giết nó để chay() khởi động lại."""
        while p.poll() is None:
            time.sleep(5)
            with self._doi:
                lan_cuoi = max(self.luc, bat_dau)
            if p.poll() is None and can_khoi_dong_lai(lan_cuoi, time.monotonic()):
                p.kill()
                return

    def chay(self):
        dang_loi = False
        bat_dau, lan_reset = time.monotonic(), None
        while True:
            co_khung = False
            try:
                with subprocess.Popen(LENH_CAMERA, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as p:
                    threading.Thread(target=self._canh_gac, args=(p, time.monotonic()), daemon=True).start()
                    tach = TachJpeg()
                    while manh := p.stdout.read1(65536):
                        for jpeg in tach.them(manh):
                            self._dat(jpeg)
                            if not co_khung:
                                co_khung = True
                                if dang_loi:
                                    ghi_log("Mắt Nhà: webcam chạy lại")
                                    dang_loi = False
                ly_do = f"ffmpeg dừng (mã {p.returncode})"
            except Exception as loi:
                ly_do = f"không chạy được ffmpeg: {loi!r}"
            if not dang_loi:  # chỉ ghi lần đầu hỏng, không ghi mỗi 5 giây khi webcam bị rút
                ghi_log(f"Mắt Nhà: webcam lỗi, {ly_do}; {CHAY_LAI_SAU} giây sau chạy lại")
                dang_loi = True
            with self._doi:
                lan_khung_cuoi = max(self.luc, bat_dau)
            if nen_reset_usb(lan_khung_cuoi, lan_reset, time.monotonic()):
                reset_usb()
                lan_reset = time.monotonic()
            time.sleep(CHAY_LAI_SAU)


class TrangThai:
    """Số đếm mới nhất cho /hien-tai."""

    def __init__(self):
        self._khoa = threading.Lock()
        self._gia_tri = {"t": None, "bo": None, "con": None, "tong": None, "co_vung": False}

    def dat(self, t, bo, con, tong, co_vung):
        with self._khoa:
            self._gia_tri = {"t": t.strftime("%Y-%m-%dT%H:%M:%S"), "bo": bo, "con": con, "tong": tong,
                             "co_vung": co_vung}

    def lay(self):
        with self._khoa:
            return dict(self._gia_tri)


def noi(cn, bay_gio, cau):
    tep = cau_noi.tep(cau)
    if not os.path.exists(tep):
        ghi_log(f"Thiếu giọng đọc: {cau}")
        return
    try:
        loa.phat(tep)
    except Exception as loi:
        ghi_log(f"Lỗi phát loa: {loi!r}")
        return
    so_nhat_ky.ghi_su_kien(cn, bay_gio, "nhac", TEN_CAU.get(cau, cau))
    ghi_log(f"Mắt Nhà nhắc: {cau}")


def dem_mot_lan(camera, cn, mau, trang_thai):
    """Đếm khung mới nhất, ghi SQLite và thêm mẫu. Chưa chia vùng thì bo, con là None."""
    import dem_nguoi  # cần onnxruntime, chỉ có trong vieneu-venv
    vung_ban = vung.doc()
    co_vung = vung_ban is not None
    jpeg, tuoi = camera.lay()
    if jpeg is None or tuoi > KHUNG_CU:
        return  # không có số: mẫu cũ dần, luật tự chuyển sang "không biết"
    so = vung.chia(dem_nguoi.tim_nguoi(giai_ma(jpeg)), vung_ban)
    bo, con = (so["bo"], so["con"]) if co_vung else (None, None)
    bay_gio = datetime.datetime.now()
    so_nhat_ky.ghi_dem(cn, bay_gio, bo, con, so["tong"])
    trang_thai.dat(bay_gio, bo, con, so["tong"], co_vung)
    for ten, n in (("bo", bo), ("con", con), ("tong", so["tong"])):
        if n is not None:
            them_mau(mau[ten], bay_gio, n)


def vong_dem(camera, trang_thai, duong_db=so_nhat_ky.DB):
    """Luồng đếm và nhắc. Không mở được DB thì ghi log, 60 giây sau thử lại."""
    while True:
        try:
            _vong_dem(camera, trang_thai, duong_db)
        except Exception as loi:
            ghi_log(f"Mắt Nhà: luồng đếm dừng: {loi!r}; 60 giây sau chạy lại")
            time.sleep(60)


def _vong_dem(camera, trang_thai, duong_db):
    """Kết nối SQLite chỉ dùng trong luồng này. Lỗi trong một vòng thì ghi log rồi chạy tiếp."""
    try:
        da_tao = cau_noi.tao_neu_thieu()
        if da_tao:
            ghi_log(f"Mắt Nhà: đã tạo {len(da_tao)} giọng đọc")
    except Exception as loi:
        ghi_log(f"Mắt Nhà: không tạo được giọng đọc: {loi!r}")
    cn = so_nhat_ky.mo(duong_db)
    bay_gio = datetime.datetime.now()
    so_nhat_ky.don_cu(cn, bay_gio - GIU_DU_LIEU)
    ngay_don = bay_gio.date() if bay_gio.hour >= 3 else bay_gio.date() - datetime.timedelta(days=1)
    bo_nhac = Bo_nhac(thiet_lap.doc())
    mau = {"bo": [], "con": [], "tong": []}
    gioi_han = GioiHanLog()
    while True:
        bat_dau = time.monotonic()
        cai = thiet_lap.doc()
        try:
            dem_mot_lan(camera, cn, mau, trang_thai)
            if gioi_han.on():
                ghi_log("Mắt Nhà: đếm người chạy lại bình thường")
        except Exception as loi:
            if gioi_han.loi(repr(loi), datetime.datetime.now()):
                ghi_log(f"Mắt Nhà: lỗi đếm người: {loi!r}")
        try:  # luật vẫn bước khi đếm hỏng: mẫu cũ dần thành "không biết" và các chuỗi ngồi được xoá
            bo_nhac.dat_cai(cai)
            co_vung = vung.doc() is not None
            bay_gio = datetime.datetime.now()
            for cau in bo_nhac.buoc(bay_gio, mau["bo"], mau["con"], mau["tong"], co_vung):
                noi(cn, bay_gio, cau)
            if bay_gio.hour >= 3 and bay_gio.date() != ngay_don:
                so_nhat_ky.don_cu(cn, bay_gio - GIU_DU_LIEU)
                ngay_don = bay_gio.date()
        except Exception as loi:
            ghi_log(f"Mắt Nhà: lỗi luồng nhắc: {loi!r}")
        time.sleep(max(1, cai["chu_ky"] - (time.monotonic() - bat_dau)))


def tao_xu_ly(camera, trang_thai):
    class XuLy(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def tra(self, ma, loai, noi_dung):
            self.send_response(ma)
            self.send_header("Content-Type", loai)
            self.send_header("Content-Length", str(len(noi_dung)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(noi_dung)

        def khung_con_moi(self):
            """Khung mới nhất; chưa có, hoặc cũ hơn KHUNG_CU (camera chết) thì trả 503 và None."""
            jpeg, tuoi = camera.lay()
            if jpeg is None:
                return self.tra(503, "text/plain; charset=utf-8", "Chưa có khung hình".encode())
            if tuoi > KHUNG_CU:
                return self.tra(503, "text/plain; charset=utf-8", "Camera không gửi hình mới".encode())
            return jpeg

        def do_GET(self):
            duong = self.path.split("?")[0]
            if duong == "/hien-tai":
                gia_tri = trang_thai.lay()
                jpeg, tuoi = camera.lay()
                gia_tri["webcam"] = jpeg is not None and tuoi <= KHUNG_CU  # False: trang bố mẹ báo mất webcam
                return self.tra(200, "application/json", json.dumps(gia_tri).encode())
            if duong == "/anh.jpg":
                jpeg = self.khung_con_moi()
                if jpeg:
                    self.tra(200, "image/jpeg", jpeg)
                return
            if duong == "/camera.mjpg":
                return self.phat_luong()
            self.tra(404, "text/plain; charset=utf-8", b"Not found")

        def phat_luong(self):
            """Multipart MJPEG từ khung mới nhất. Không có khung mới thì cứ ~1 giây gửi lại khung cũ,
            để may_chu (chờ đọc tối đa 3 giây) không tưởng luồng đã chết khi ffmpeg đang chạy lại."""
            if not self.khung_con_moi():
                return
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=khung")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            so = None
            try:
                while True:
                    jpeg, so = camera.doi_khung_moi(so, 1.0)
                    self.wfile.write(b"--khung\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n"
                                     % len(jpeg) + jpeg + b"\r\n")
            except OSError:  # trang đã đóng
                pass

    return XuLy


def main():
    # Trên Linux nice tính theo từng luồng và chỉ truyền cho luồng/tiến trình con tạo sau đó,
    # nên phải gọi trước khi chạy luồng đếm (YOLO) và ffmpeg: nhường CPU cho máy chủ, trò chơi và TV.
    os.nice(19)
    ghi_log("Mắt Nhà khởi động")
    camera, trang_thai = Camera(), TrangThai()
    threading.Thread(target=camera.chay, daemon=True).start()
    threading.Thread(target=vong_dem, args=(camera, trang_thai), daemon=True).start()
    may = http.server.ThreadingHTTPServer(("127.0.0.1", CONG), tao_xu_ly(camera, trang_thai))
    may.daemon_threads = True
    may.serve_forever()


if __name__ == "__main__":
    main()
