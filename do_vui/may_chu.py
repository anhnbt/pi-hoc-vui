"""Máy chủ cho trò Đố vui: phục vụ trang web, và chuyển phím từ điều khiển TV (HDMI-CEC)
hoặc tay cầm điện thoại (/tay-cam) sang trang. Đếm giờ chơi TV, khoá khi hết giờ / giờ ngủ,
chuyển tiếp hình webcam từ Mắt Nhà, và các API bố mẹ (cần PIN)."""
import array, collections, copy, datetime, glob, http.client, http.server, json, math, os, queue, re, socket, sqlite3, subprocess, tempfile, threading, time
import urllib.parse, urllib.request
from urllib.parse import urlparse, parse_qs

import serial  # pyserial, có sẵn trên Raspberry Pi OS

import ban_hoc
import bao_cao
import cau_noi
import gio_choi
import lich
import loa
import luat
import so_nhat_ky
import thiet_lap
import video
import vung
from tao_be import CANH_BAO_KHOC
from tao_cau_hoi import AM_THANH, KET_QUA, ten_file

THU_MUC = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(THU_MUC, "web")
CEC = "/dev/cec0"
PHIM_CEC = {  # mã nút điều khiển theo chuẩn CEC
    "0x00": "chon", "0x01": "len", "0x02": "xuong", "0x03": "trai", "0x04": "phai",
    "0x0d": "nghe_lai",  # nút Back/Exit: đọc lại câu hỏi
    "0x71": "xanh_duong", "0x72": "do", "0x73": "xanh_la", "0x74": "vang",
}

PHIM_HOP_LE = set(PHIM_CEC.values()) | {"camera", "man_cho", "dong_ho"}

# Webcam do Mắt Nhà (mat_nha.py) giữ một mình, nghe ở 127.0.0.1:8081. Máy chủ này chỉ chuyển tiếp.
MAT_NHA = "http://127.0.0.1:8081"
DUONG_MAT_NHA = {"/camera.mjpg": "/camera.mjpg", "/mat/anh.jpg": "/anh.jpg", "/mat/hien-tai": "/hien-tai"}
_mo_mat_nha = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # không đi qua proxy

TRO_HOP_LE = {"do_vui", "be"}  # trò gửi nhịp giờ chơi lên /choi
THEM_PHUT = 15                  # nút "cho thêm" của bố mẹ
# Bàn học: hàng bài tập, đồng hồ ngồi học (luồng dem_ban_hoc) và trang web tieng-viet-lop-2 đã build
BAN_HOC_TEP = ban_hoc.TEP
BAN_HOC_DIST = os.path.join(THU_MUC, "..", "tieng-viet-lop-2", "dist")
khoa_ban_hoc = threading.Lock()
con_co_mat_gan_nhat = None  # True/False/None (chưa rõ), do luồng dem_ban_hoc cập nhật
TRANG_CON = {"/con": "/bo_me.html", "/bao-cao-trang": "/bao_cao.html", "/chia-vung": "/chia_vung.html"}

# Báo khi em bé khóc: đo độ to micro webcam mỗi nửa giây (chỉ đo, không ghi âm lại).
# Mặc định TẮT: webcam đặt chỗ người lớn nói chuyện, tiếng nói đo được -13 đến -33 dBFS nên độ to
# không phân biệt được tiếng khóc. Đặt webcam gần chỗ bé ngủ rồi bật bằng BAO_KHOC=1 trong service.
BAO_KHOC = os.environ.get("BAO_KHOC") == "1"
NGUONG_KHOC = float(os.environ.get("NGUONG_KHOC", -25))  # dBFS, to hơn mức này là "ồn"
SO_LAN_ON = 6                # 6 trong 10 lần đo gần nhất (khoảng 3 giây) đều ồn thì báo
NGHI_GIUA_HAI_LAN = 120      # giây, để không báo dồn dập khi bé khóc lâu
NHAT_KY = os.path.expanduser("~/hoc/log.txt")

# Màn hình chờ: nút "nghỉ học" bật tay, buổi gia sư do nhac_nghi.py ghi lúc 18:50
NGHI_HOC = os.path.expanduser("~/hoc/nghi_hoc.txt")
GIA_SU = os.path.expanduser("~/hoc/gia_su.json")

# Lời nhắn từ trang /loi-nhan: câu có sẵn thì phát giọng VieNeu đã đọc trước (tao_loi_nhan.py),
# câu gõ tay thì đọc ngay bằng Piper chạy thường trực (doc_nhanh.py, trong ~/hoc/venv)
PIPER_PY = os.path.expanduser("~/hoc/venv/bin/python")
LOA_HOP_LE = {"camera", "pi", "ca_hai"}  # đã rút camera: cả ba đều phát ra loa Pi (trang cũ vẫn gửi "camera")
DAI_TOI_DA = 200  # ký tự

nguoi_nghe = []  # mỗi trang đang mở có một hàng đợi phím
khoa_noi = threading.Lock()  # mỗi lúc chỉ đọc một lời nhắn
doc_nhanh = None


def dia_chi_ip():
    """IP của Pi trong mạng nhà (không gửi gì ra ngoài, chỉ hỏi hệ điều hành đi đường nào)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("192.168.1.1", 80))
        return s.getsockname()[0]


def gui_phim(phim):
    for q in list(nguoi_nghe):
        q.put(phim)


def ghi_nhat_ky(dong):
    try:
        with open(NHAT_KY, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {dong}\n")
    except OSError:
        pass


# --- Giờ chơi TV: một đồng hồ chung, mọi lần dùng đều giữ khoa_dong_ho ---
khoa_dong_ho = threading.Lock()
_dong_ho = None


def dong_ho():
    """Gọi khi đang giữ khoa_dong_ho. Mở lần đầu khi cần (import may_chu không đọc tệp)."""
    global _dong_ho
    if _dong_ho is None:
        _dong_ho = gio_choi.DongHo(gio_choi.TEP)
    return _dong_ho


class _DongHoXem(gio_choi.DongHo):
    """Bản sao chỉ để xem: không ghi tệp."""
    def _ghi(self):
        pass


def doc_cai():
    return thiet_lap.doc(thiet_lap.TEP)


def an_pin(cai):
    """Thiết lập gửi ra trang: không bao giờ kèm mã PIN (kể cả bản băm)."""
    return {k: v for k, v in cai.items() if k != "pin"}


def lam_an_toan(viec, *a):
    """Chạy một việc có ghi tệp giờ chơi; ghi hỏng thì chỉ ghi log (đồng hồ trong bộ nhớ vẫn đúng)."""
    try:
        return viec(*a)
    except OSError as loi:
        ghi_nhat_ky(f"Không ghi được giờ chơi: {loi!r}")


def khoa_luc(bay_gio, cai):
    """gio_choi.trang_thai_khoa trên đồng hồ chung. Gọi khi đang giữ khoa_dong_ho."""
    dh = dong_ho()
    kq = lam_an_toan(gio_choi.trang_thai_khoa, bay_gio, dh, cai)
    return kq if kq is not None else gio_choi.trang_thai_khoa(bay_gio, dh, cai)  # lần 2 không ghi nữa


def ghi_vao_so(viec, *a):
    """Mở SQLite cho một lần ghi rồi đóng (kết nối không dùng chung giữa các luồng được)."""
    try:
        cn = so_nhat_ky.mo(so_nhat_ky.DB)
        try:
            viec(cn, *a)
        finally:
            cn.close()
    except (OSError, sqlite3.Error) as loi:
        ghi_nhat_ky(f"Không ghi được nhật ký Mắt Nhà: {loi!r}")


def ghi_su_kien(loai, chi_tiet="", bay_gio=None):
    ghi_vao_so(so_nhat_ky.ghi_su_kien, bay_gio or datetime.datetime.now(), loai, chi_tiet)


def trang_thai_con(bay_gio):
    cai = doc_cai()
    with khoa_dong_ho:
        kq = khoa_luc(bay_gio, cai)
        dh = dong_ho()
        da_choi, them = dh.giay, dh.them_phut
    return {"khoa": kq["khoa"], "con_phut": kq["con_phut"], "da_choi_phut": int(da_choi // 60),
            "gioi_han_phut": gio_choi._gioi_han(bay_gio, cai) + them, "co_pin": bool(cai["pin"])}


def trang_thai_bay_gio(bay_gio):
    """Màn hình chờ. Xem trên bản sao của đồng hồ, để /man-cho/trang-thai?gio=<ngày khác> không đặt lại
    giờ chơi hôm nay."""
    cai = doc_cai()
    with khoa_dong_ho:
        xem = copy.copy(dong_ho())
    xem.__class__ = _DongHoXem
    khoa = gio_choi.trang_thai_khoa(bay_gio, xem, cai)["khoa"]
    ngay = bay_gio.date()
    return lich.trang_thai(bay_gio, lich.doc_nghi_hoc(NGHI_HOC, ngay), lich.doc_gia_su(GIA_SU, ngay),
                           khoa=khoa)


def phat_cau(cau):
    """Phát một câu trong cau_noi qua loa chung. Chưa có giọng đọc thì ghi log và bỏ qua."""
    tep = cau_noi.tep(cau)
    if not os.path.exists(tep):
        ghi_nhat_ky(f"Thiếu giọng đọc: {cau}")
        return
    try:
        loa.phat(tep)
    except Exception as loi:
        ghi_nhat_ky(f"Lỗi phát loa: {loi!r}")


def canh_khoa_mot_lan(bay_gio, nho):
    """nho giữ lần trước: {"khoa": ..., "sap_het_ngay": ngày chơi đã báo sắp hết}."""
    cai = doc_cai()
    with khoa_dong_ho:
        tt = khoa_luc(bay_gio, cai)
        ngay = dong_ho().ngay
    khoa = tt["khoa"]
    if khoa and nho.get("khoa") is None:
        gui_phim("man_cho")
        ghi_su_kien("khoa", khoa, bay_gio)
        ghi_nhat_ky(f"Khoá trò chơi: {khoa}")
        if khoa == "het_gio":
            phat_cau(cau_noi.HET_GIO)
    nho["khoa"] = khoa
    if tt["sap_het"] and nho.get("sap_het_ngay") != ngay:
        nho["sap_het_ngay"] = ngay
        ghi_su_kien("sap_het", str(tt["con_phut"]), bay_gio)
        phat_cau(cau_noi.SAP_HET)


def canh_khoa():
    """15 giây một lần: vừa khoá thì đưa TV về màn hình chờ; sắp hết giờ thì nhắc một lần trong ngày."""
    nho = {}
    while True:
        try:
            canh_khoa_mot_lan(datetime.datetime.now(), nho)
        except Exception as loi:
            ghi_nhat_ky(f"Lỗi luồng canh khoá: {loi!r}")
        time.sleep(15)


def nhac_theo_lich():
    """Cứ 15 giây xem có câu nhắc nào đến giờ chưa: đọc bằng loa Pi rồi báo trang màn hình chờ cập nhật."""
    da_doc = set()
    while True:
        try:
            bay_gio = datetime.datetime.now()
            da_doc = {k for k in da_doc if k[0] == bay_gio.date()}  # chỉ giữ khóa của hôm nay
            nghi = lich.doc_nghi_hoc(NGHI_HOC, lich.ngay_ap_dung_nghi(bay_gio))
            cau = lich.cau_dung_phut(bay_gio, nghi)
            khoa = (bay_gio.date(), bay_gio.hour, bay_gio.minute)
            if cau and khoa not in da_doc:
                da_doc.add(khoa)
                gui_phim("man_cho")  # đổi màn hình cùng lúc với giọng đọc
                tep = os.path.join(AM_THANH, ten_file(cau))
                if os.path.exists(tep):
                    loa.phat(tep)
                else:
                    ghi_nhat_ky(f"Thiếu giọng đọc cho màn hình chờ: {cau}")
        except Exception as loi:
            ghi_nhat_ky(f"Lỗi luồng nhắc theo lịch: {loi!r}")
        time.sleep(15)


# --- Bàn học ---
def tom_tat_ban_hoc(bay_gio):
    """Đọc tệp, dọn bài cũ (ghi lại chỉ khi có đổi), trả tóm tắt."""
    cai = doc_cai()
    with khoa_ban_hoc:
        du = ban_hoc.doc(BAN_HOC_TEP)
        truoc = json.dumps(du, sort_keys=True)
        ban_hoc.don_cu(du, bay_gio)
        if json.dumps(du, sort_keys=True) != truoc:
            ban_hoc.ghi(du, BAN_HOC_TEP)
        return ban_hoc.tom_tat(du, bay_gio, cai["gio_day"], con_co_mat_gan_nhat,
                               luat.trong_gio_gia_su(bay_gio))


def nhip_ban_hoc(bay_gio, mau_con):
    """Một nhịp 10 giây: lấy mẫu từ Mắt Nhà, cộng giờ ngồi học, ghi tệp khi có đổi."""
    global con_co_mat_gan_nhat
    try:
        with _mo_mat_nha.open(MAT_NHA + "/hien-tai", timeout=3) as tl:
            tra = json.loads(tl.read().decode("utf-8"))
        con = tra.get("con") if isinstance(tra, dict) else None
        if isinstance(con, int) and not isinstance(con, bool):
            try:
                t = datetime.datetime.strptime(tra.get("t"), ban_hoc.DINH_DANG)
            except (TypeError, ValueError):
                t = bay_gio
            mau_con.append((t, con))
    except (OSError, http.client.HTTPException, ValueError):
        pass  # Mắt Nhà không trả lời: không thêm mẫu
    co_mat = luat.co_nguoi(list(mau_con), bay_gio) if mau_con else None
    con_co_mat_gan_nhat = co_mat
    gia_su = luat.trong_gio_gia_su(bay_gio)
    with khoa_ban_hoc:
        du = ban_hoc.doc(BAN_HOC_TEP)
        truoc = json.dumps(du, sort_keys=True)
        su_kien = ban_hoc.buoc(du, bay_gio, co_mat, gia_su)
        if json.dumps(du, sort_keys=True) != truoc:
            ban_hoc.ghi(du, BAN_HOC_TEP)
    for loai in su_kien:
        ghi_su_kien("ban_hoc_" + loai, "", bay_gio)


def dem_ban_hoc():
    mau_con = collections.deque(maxlen=12)
    while True:
        try:
            nhip_ban_hoc(datetime.datetime.now(), mau_con)
        except Exception as loi:
            ghi_nhat_ky(f"Lỗi luồng bàn học: {loi!r}")
        time.sleep(ban_hoc.NHIP)


def mo_piper():
    """Gọi khi đang giữ khoa_noi. Nạp giọng mất khoảng 10 giây nên máy chủ mở sẵn ngay lúc khởi động."""
    global doc_nhanh
    if doc_nhanh is None or doc_nhanh.poll() is not None:
        doc_nhanh = subprocess.Popen([PIPER_PY, os.path.join(THU_MUC, "doc_nhanh.py")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        doc_nhanh.stdout.readline()  # "san_sang"


def doc_bang_piper(chu, tep):
    mo_piper()
    doc_nhanh.stdin.write(json.dumps({"chu": chu, "tep": tep}) + "\n")
    doc_nhanh.stdin.flush()
    if doc_nhanh.stdout.readline().strip() != "xong":
        raise RuntimeError("Piper không đọc được")


def noi_loi_nhan(chu, ten_loa):
    with khoa_noi:
        tep = os.path.join(AM_THANH, ten_file(chu))
        tam = None
        if not os.path.exists(tep):
            tam = tep = tempfile.mktemp(suffix=".wav")
            doc_bang_piper(chu, tep)
        try:
            loa.phat(tep, timeout=60)
        except (subprocess.TimeoutExpired, OSError) as loi:
            ghi_nhat_ky(f"Lỗi phát loa: {loi!r}")
            raise RuntimeError("Loa không phát được") from loi
        finally:
            if tam:
                os.remove(tam)
    with open(NHAT_KY, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} Lời nhắn ({ten_loa}): {chu}\n")


def phat_tep(tep):
    """Phát một tệp qua loa chung trong luồng phụ: loa hỏng thì chỉ ghi log."""
    try:
        loa.phat(tep)
    except Exception as loi:
        ghi_nhat_ky(f"Lỗi phát loa: {loi!r}")


def bao_khoc(db):
    gui_phim("camera")  # TV chuyển sang camera, trừ khi anh đang chơi dở một lượt
    threading.Thread(target=phat_tep, args=(os.path.join(AM_THANH, ten_file(CANH_BAO_KHOC)),),
                     daemon=True).start()  # như Popen cũ: không chặn luồng nghe khóc
    with open(NHAT_KY, "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} Báo em bé khóc (to nhất {db:.0f} dBFS)\n")


def nghe_khoc():
    lan_truoc = 0
    while True:
        p = subprocess.Popen(  # "default" của PipeWire là micro webcam
            ["ffmpeg", "-v", "error", "-f", "pulse", "-i", "default",
             "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        gan_day = collections.deque(maxlen=10)
        to_nhat = -100
        while len(khoi := p.stdout.read(8000)) == 8000:  # nửa giây: 4000 mẫu 16-bit
            mau = array.array("h", khoi)
            db = 20 * math.log10(math.sqrt(sum(x * x for x in mau) / len(mau)) / 32768 or 1e-9)
            gan_day.append(db > NGUONG_KHOC)
            to_nhat = max(to_nhat, db) if any(gan_day) else -100
            if sum(gan_day) >= SO_LAN_ON and time.time() - lan_truoc > NGHI_GIUA_HAI_LAN:
                lan_truoc = time.time()
                bao_khoc(to_nhat)
                gan_day.clear()
        p.kill()
        p.wait()
        time.sleep(10)  # webcam bị rút ra: đợi rồi nghe lại


def nghe_hop_nut():
    """Hộp nút bấm Arduino Nano cắm USB (arduino/hop_nut): mỗi dòng nó gửi là tên một phím.
    Rút ra cắm lại lúc nào cũng được, cứ 5 giây tìm lại một lần."""
    while True:
        cong = sorted(glob.glob("/dev/serial/by-id/*1a86*"))  # 1a86 = chip USB CH340 của Nano
        if cong:
            try:
                with serial.Serial(cong[0], 115200) as s:
                    for dong in s:
                        phim = dong.decode(errors="ignore").strip()
                        if phim in PHIM_HOP_LE:
                            gui_phim(phim)
            except (serial.SerialException, OSError):
                pass
        time.sleep(5)


def nghe_cec():
    # Đăng ký Pi với TV là "đầu phát" để TV chuyển phím điều khiển sang
    subprocess.run(["cec-ctl", "-d", CEC, "--playback", "--osd-name", "Do vui"], capture_output=True)
    p = subprocess.Popen(["cec-ctl", "-d", CEC, "--monitor"], stdout=subprocess.PIPE, text=True)
    for dong in p.stdout:
        m = re.search(r"ui-cmd:.*\((0x[0-9a-f]{2})\)\s*$", dong)
        if m and m.group(1) in PHIM_CEC:
            gui_phim(PHIM_CEC[m.group(1)])


class XuLy(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=WEB, **k)

    tep_tinh = False

    def end_headers(self):
        # Trang web trên TV phải lấy bản mới sau mỗi lần cập nhật, không dùng bản Chromium lưu tạm
        if self.tep_tinh:
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def tra_loi_chu(self, ma, noi_dung=""):
        self.send_response(ma)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(noi_dung.encode())

    def tra_json(self, du_lieu):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(json.dumps(du_lieu, ensure_ascii=False).encode())

    def tra_nghi_hoc(self):
        ngay = lich.ngay_ap_dung_nghi(datetime.datetime.now())
        self.tra_json({"ngay": ngay.isoformat(), "nghi": lich.doc_nghi_hoc(NGHI_HOC, ngay)})

    def xu_ly_video(self, url):
        """Trang /video: gửi video từ điện thoại lên Pi, phát trên TV, dừng, xoá."""
        ten = parse_qs(url.query).get("ten", [""])[0]
        if url.path == "/video/tai-len":
            if not video.ten_an_toan(ten):
                return self.tra_loi_chu(400, "Chỉ nhận video .mov, .mp4, .m4v")
            do_dai = int(self.headers.get("Content-Length", 0))
            ly_do = video.ly_do_tu_choi(do_dai, video.con_trong())
            if ly_do:
                return self.tra_loi_chu(400, ly_do)
            try:
                return self.tra_json({"ten": video.luu(self.rfile, do_dai, ten)})
            except Exception as loi:
                return self.tra_loi_chu(500, f"Không lưu được: {loi}")
        if url.path == "/video/phat":
            return self.tra_json(video.danh_sach()) if video.phat(ten) else self.tra_loi_chu(404, "Không thấy video")
        if url.path == "/video/dung":
            video.dung()
            return self.tra_json(video.danh_sach())
        if url.path == "/video/tiep":
            video.tiep()
            time.sleep(0.5)  # để danh sách trả về đã sang video sau
            return self.tra_json(video.danh_sach())
        if url.path == "/video/lap":
            video.dat_lap(parse_qs(url.query).get("bat", ["0"])[0] == "1")
            return self.tra_json(video.danh_sach())
        if url.path == "/video/xoa":
            return self.tra_json(video.danh_sach()) if video.xoa(ten) else self.tra_loi_chu(404, "Không thấy video")
        return self.tra_loi_chu(404)

    # --- Giờ chơi và API bố mẹ ---
    def dung_pin(self):
        """PIN trong header X-Ma-Pin. Sai, thiếu hoặc chưa đặt PIN thì trả 403 luôn."""
        if thiet_lap.dung_pin(doc_cai(), self.headers.get("X-Ma-Pin", "")):
            return True
        self.tra_loi_chu(403, "Sai mã PIN")
        return False

    def doc_json(self):
        do_dai = int(self.headers.get("Content-Length") or 0)
        if not 0 <= do_dai <= 65536:
            raise ValueError("dữ liệu quá lớn")
        return json.loads(self.rfile.read(do_dai).decode("utf-8"))

    def xu_ly_choi(self, url):
        """Trò đang chơi gửi nhịp mỗi vài giây: cộng giờ chơi, trả trạng thái khoá."""
        tro = parse_qs(url.query).get("tro", [""])[0]
        if tro not in TRO_HOP_LE:
            return self.tra_loi_chu(400, "tro phải là do_vui hoặc be")
        bay_gio = datetime.datetime.now()
        cai = doc_cai()
        with khoa_dong_ho:
            dh = dong_ho()
            ngay, truoc = dh.ngay, dh.giay
            lam_an_toan(dh.nhip, bay_gio, cai)
            cong = dh.giay - (truoc if dh.ngay == ngay else 0)  # sang ngày mới thì giây đã về 0
            kq = khoa_luc(bay_gio, cai)
        ghi_vao_so(so_nhat_ky.ghi_nhip_choi, bay_gio, tro, cong)
        return self.tra_json(kq)

    def xu_ly_bo_me(self, url):
        duong = url.path
        if duong == "/con/dat-pin":  # chỉ đặt được lần đầu; đổi PIN thì sửa tay thiet_lap.json trên Pi
            if doc_cai()["pin"]:
                return self.tra_loi_chu(403, "Đã có mã PIN")
            try:
                thiet_lap.dat_pin(parse_qs(url.query).get("pin", [""])[0], thiet_lap.TEP)
            except ValueError as loi:
                return self.tra_loi_chu(400, str(loi))
            return self.tra_json({"ok": True})
        if duong not in ("/con/them", "/con/mo-khoa", "/con/ngu", "/con/day", "/cai-dat", "/vung"):
            return self.tra_loi_chu(404)
        if not self.dung_pin():
            return
        bay_gio = datetime.datetime.now()
        if duong in ("/cai-dat", "/vung"):
            try:
                du_lieu = self.doc_json()
                if not isinstance(du_lieu, dict):
                    raise ValueError("cần một đối tượng JSON")
                if duong == "/vung":
                    vung.ghi(du_lieu, vung.TEP)
                    return self.tra_json({"ok": True})
                return self.tra_json(an_pin(thiet_lap.ghi(du_lieu, thiet_lap.TEP)))
            except ValueError as loi:
                return self.tra_loi_chu(400, str(loi))
        cai = doc_cai()
        if duong == "/con/them":
            with khoa_dong_ho:
                lam_an_toan(dong_ho().them, THEM_PHUT, bay_gio, cai)
            ghi_su_kien("them", f"bo_me {THEM_PHUT}", bay_gio)
        elif duong == "/con/mo-khoa":
            with khoa_dong_ho:
                lam_an_toan(dong_ho().mo_khoa_hom_nay, bay_gio, cai)
            ghi_su_kien("mo_khoa", "bo_me", bay_gio)
        else:  # /con/ngu, /con/day: bố mẹ bấm giờ ngủ, giờ dậy cho báo cáo
            ghi_su_kien(duong[len("/con/"):], "bo_me", bay_gio)
        return self.tra_json(trang_thai_con(bay_gio))

    def tra_bao_cao(self, query):
        q = parse_qs(query)
        kieu = q.get("kieu", ["ngay"])[0]
        try:
            ngay = (datetime.date.fromisoformat(q["ngay"][0]) if "ngay" in q
                    else gio_choi.ngay_choi(datetime.datetime.now()))
        except ValueError:
            return self.tra_loi_chu(400, "ngay phải dạng YYYY-MM-DD")
        if kieu not in ("ngay", "tuan"):
            return self.tra_loi_chu(400, "kieu phải là ngay hoặc tuan")
        try:
            cn = so_nhat_ky.mo(so_nhat_ky.DB)
            try:
                kq = (bao_cao.ngay if kieu == "ngay" else bao_cao.tuan)(cn, ngay, KET_QUA)
            finally:
                cn.close()
        except (OSError, sqlite3.Error) as loi:
            ghi_nhat_ky(f"Không đọc được nhật ký Mắt Nhà: {loi!r}")
            return self.tra_loi_chu(500, "Không đọc được nhật ký")
        return self.tra_json(kq)

    def chuyen_tiep(self, duong):
        """Lấy từ Mắt Nhà rồi gửi nguyên cho trang. Luồng MJPEG chảy qua tới khi trang đóng."""
        try:
            tl = _mo_mat_nha.open(MAT_NHA + duong, timeout=3)
        except (OSError, http.client.HTTPException, ValueError):  # gồm cả URLError, HTTPError
            return self.tra_loi_chu(503, "Camera chưa sẵn sàng")
        with tl:
            self.send_response(tl.status)
            self.send_header("Content-Type", tl.headers.get("Content-Type", "application/octet-stream"))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            try:
                while khoi := tl.read1(65536):
                    self.wfile.write(khoi)
            except (OSError, http.client.HTTPException):  # trang đã đóng, hoặc Mắt Nhà dừng
                pass

    def phuc_vu_ban_hoc(self, duong):
        goc = os.path.realpath(BAN_HOC_DIST)
        try:
            tep = os.path.realpath(os.path.join(goc, urllib.parse.unquote(duong[len("/ban-hoc/"):])))
        except ValueError:  # ví dụ có ký tự null
            tep = os.path.join(goc, "index.html")
        if os.path.commonpath([goc, tep]) != goc or not os.path.isfile(tep):
            tep = os.path.join(goc, "index.html")
        try:
            with open(tep, "rb") as f:
                du_lieu = f.read()
        except OSError:
            return self.tra_loi_chu(404, "Chưa build tieng-viet-lop-2")
        self.send_response(200)
        self.send_header("Content-Type", self.guess_type(tep))
        self.send_header("Content-Length", str(len(du_lieu)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(du_lieu)

    def xu_ly_ban_hoc(self, phuong_thuc, url):
        duong = url.path
        bay_gio = datetime.datetime.now()
        if phuong_thuc == "GET" and duong == "/api/ban-hoc":
            return self.tra_json(tom_tat_ban_hoc(bay_gio))
        if phuong_thuc == "POST" and duong == "/api/ban-hoc/bat-dau":
            with khoa_ban_hoc:
                du = ban_hoc.doc(BAN_HOC_TEP)
                mo = ban_hoc.bat_dau(du, bay_gio)
                if mo:
                    ban_hoc.ghi(du, BAN_HOC_TEP)
            if mo:
                ghi_su_kien("ban_hoc_bat_dau", "", bay_gio)
            return self.tra_json(tom_tat_ban_hoc(bay_gio))
        if phuong_thuc == "POST" and duong == "/api/ban-hoc/xong":
            ma = parse_qs(url.query).get("id", [""])[0]
            with khoa_ban_hoc:
                du = ban_hoc.doc(BAN_HOC_TEP)
                co_buoi = du["buoi"] is not None
                bai = ban_hoc.danh_dau_xong(du, ma, bay_gio)
                if bai is not None:
                    ban_hoc.ghi(du, BAN_HOC_TEP)
                het_buoi = co_buoi and du["buoi"] is None
            if bai is None:
                return self.tra_loi_chu(409, "Đây không phải bài đang làm")
            ghi_su_kien("ban_hoc_xong", f"{bai['ten']}|{bai['phut']}|{round(bai.get('giay_ngoi', 0) / 60)}", bay_gio)
            if het_buoi:
                ghi_su_kien("ban_hoc_ket_thuc", "", bay_gio)
            return self.tra_json(tom_tat_ban_hoc(bay_gio))
        if phuong_thuc == "PUT" and duong == "/api/ban-hoc/hang":
            # Đọc hết thân trước khi kiểm PIN: trả 403 khi chưa đọc thân thì trình duyệt
            # có thể nhận lỗi mạng (kết nối bị đóng) thay vì 403 "Sai mã PIN".
            try:
                moi = self.doc_json()
            except ValueError as loi:  # gồm cả JSON hỏng
                moi = loi
            if not self.dung_pin():
                return
            try:
                if isinstance(moi, ValueError):
                    raise moi
                if not isinstance(moi, dict):
                    raise ValueError("cần đối tượng JSON")
                with khoa_ban_hoc:
                    du = ban_hoc.doc(BAN_HOC_TEP)
                    co_buoi = du["buoi"] is not None
                    ban_hoc.luu_hang(du, moi.get("hang"))
                    ban_hoc.ghi(du, BAN_HOC_TEP)
                    het_buoi = co_buoi and du["buoi"] is None
            except ValueError as loi:  # gồm cả JSON hỏng
                return self.tra_loi_chu(400, str(loi))
            if het_buoi:
                ghi_su_kien("ban_hoc_ket_thuc", "", bay_gio)
            return self.tra_json(tom_tat_ban_hoc(bay_gio))
        if phuong_thuc == "PUT" and duong.startswith("/api/ban-hoc/xuong/"):
            ma = urllib.parse.unquote(duong[len("/api/ban-hoc/xuong/"):])
            try:
                moi = self.doc_json()
                if not isinstance(moi, dict):
                    raise ValueError("cần đối tượng JSON")
                with khoa_ban_hoc:
                    du = ban_hoc.doc(BAN_HOC_TEP)
                    ban_hoc.luu_xuong(du, ma, moi.get("sentences"), moi.get("completed"))
                    ban_hoc.ghi(du, BAN_HOC_TEP)
            except ValueError as loi:
                return self.tra_loi_chu(400, str(loi))
            return self.tra_json({"ok": True})
        if phuong_thuc == "POST" and duong == "/api/ban-hoc/xuong-cu":
            try:
                moi = self.doc_json()
                if not isinstance(moi, dict):
                    raise ValueError("cần đối tượng JSON")
            except ValueError as loi:
                return self.tra_loi_chu(400, str(loi))
            with khoa_ban_hoc:
                du = ban_hoc.doc(BAN_HOC_TEP)
                if du["xuong_cu"] is None:
                    du["xuong_cu"] = moi
                    ban_hoc.ghi(du, BAN_HOC_TEP)
            return self.tra_json({"ok": True})
        return self.tra_loi_chu(404)

    def do_PUT(self):
        url = urlparse(self.path)
        if url.path == "/api/ban-hoc/hang" or url.path.startswith("/api/ban-hoc/xuong/"):
            return self.xu_ly_ban_hoc("PUT", url)
        self.tra_loi_chu(404)

    def do_POST(self):
        url = urlparse(self.path)
        if url.path.startswith("/api/ban-hoc/"):
            return self.xu_ly_ban_hoc("POST", url)
        if url.path.startswith("/video/"):
            return self.xu_ly_video(url)
        if url.path == "/choi":
            return self.xu_ly_choi(url)
        if url.path.startswith("/con/") or url.path in ("/cai-dat", "/vung"):
            return self.xu_ly_bo_me(url)
        if url.path == "/ket-qua":
            # Đố vui báo con trả lời đúng hay sai: tối Chủ nhật sinh đề mới thì giữ lại câu con hay sai
            q = parse_qs(url.query)
            ma = q.get("id", [""])[0]
            if not re.fullmatch(r"[0-9a-f]{12}", ma):
                return self.tra_loi_chu(400, "id không hợp lệ")
            with open(KET_QUA, "a", encoding="utf-8") as f:
                f.write(json.dumps({"id": ma, "dung": q.get("dung", [""])[0] == "1",
                                    "ngay": datetime.date.today().isoformat()}) + "\n")
            return self.tra_json({"ok": True})
        if url.path == "/nghi-hoc":
            nghi = parse_qs(url.query).get("nghi", [""])[0]
            if nghi not in ("0", "1"):
                return self.tra_loi_chu(400, "nghi phải là 0 hoặc 1")
            if nghi == "1":
                ngay = lich.ngay_ap_dung_nghi(datetime.datetime.now())
                with open(NGHI_HOC, "w", encoding="utf-8") as f:
                    f.write(ngay.isoformat())
            else:
                try:
                    os.remove(NGHI_HOC)
                except FileNotFoundError:
                    pass
            gui_phim("man_cho")
            return self.tra_nghi_hoc()
        if url.path == "/noi":
            loa = parse_qs(url.query).get("loa", ["camera"])[0]
            do_dai = int(self.headers.get("Content-Length", 0))
            chu = self.rfile.read(min(do_dai, 4 * DAI_TOI_DA)).decode("utf-8", "replace").strip()
            if loa not in LOA_HOP_LE or not chu or len(chu) > DAI_TOI_DA:
                return self.tra_loi_chu(400, "Lời nhắn trống hoặc quá dài")
            try:
                noi_loi_nhan(chu, loa)
            except Exception as loi:
                return self.tra_loi_chu(500, f"Không đọc được: {loi}")
            return self.tra_loi_chu(200, "Đã đọc")
        phim = parse_qs(url.query).get("phim", [""])[0]
        # Phím Đố vui, hoặc "be:<mã hình>" từ tay cầm Bé tập nói
        hop_le = phim in PHIM_HOP_LE or re.fullmatch(r"be:[a-z_]+", phim)
        if url.path != "/bam" or not hop_le:
            return self.tra_loi_chu(400)
        gui_phim(phim)
        self.tra_loi_chu(200)

    def do_GET(self):
        duong_ban_hoc = urlparse(self.path).path
        if duong_ban_hoc == "/api/ban-hoc":
            return self.xu_ly_ban_hoc("GET", urlparse(self.path))
        if duong_ban_hoc == "/ban-hoc":
            self.send_response(301)
            self.send_header("Location", "/ban-hoc/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if duong_ban_hoc.startswith("/ban-hoc/"):
            return self.phuc_vu_ban_hoc(duong_ban_hoc)
        if self.path == "/tay-cam":
            self.path = "/tay_cam.html"
        if self.path == "/be":
            self.path = "/be_tay_cam.html"
        if self.path == "/loi-nhan":
            self.path = "/loi_nhan.html"
        if self.path == "/video":
            self.path = "/video.html"
        if self.path == "/dia-chi":
            return self.tra_loi_chu(200, f"http://{dia_chi_ip()}:8080/tay-cam")
        duong = urlparse(self.path).path
        if duong in TRANG_CON:
            self.path = duong = TRANG_CON[duong]
        if duong in DUONG_MAT_NHA:
            return self.chuyen_tiep(DUONG_MAT_NHA[duong])
        if duong == "/con/trang-thai":
            return self.tra_json(trang_thai_con(datetime.datetime.now()))
        if duong in ("/cai-dat", "/bao-cao", "/vung"):
            if not self.dung_pin():
                return
            if duong == "/vung":
                return self.tra_json(vung.doc(vung.TEP) or {"bo": None, "con": None})
            if duong == "/cai-dat":
                return self.tra_json(an_pin(doc_cai()))
            return self.tra_bao_cao(urlparse(self.path).query)
        if duong == "/nghi-hoc":
            return self.tra_nghi_hoc()
        if duong == "/man-cho/trang-thai":
            gio = parse_qs(urlparse(self.path).query).get("gio", [None])[0]
            try:
                bay_gio = datetime.datetime.fromisoformat(gio) if gio else datetime.datetime.now()
            except ValueError:
                return self.tra_loi_chu(400, "gio phải dạng YYYY-MM-DDTHH:MM")
            return self.tra_json(trang_thai_bay_gio(bay_gio))
        if duong == "/video/danh-sach":
            return self.tra_json(video.danh_sach())
        if duong == "/video/anh":
            return self.tra_anh_nho(parse_qs(urlparse(self.path).query).get("ten", [""])[0])
        if self.path != "/phim":
            self.tep_tinh = True
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        q = queue.Queue()
        nguoi_nghe.append(q)
        try:
            while True:
                try:
                    self.wfile.write(f"data: {q.get(timeout=15)}\n\n".encode())
                except queue.Empty:
                    self.wfile.write(b": con song\n\n")  # giữ kết nối, và phát hiện trang đã đóng
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            nguoi_nghe.remove(q)

    def tra_anh_nho(self, ten):
        p = video.duong_dan(ten)
        anh = p and video.tao_anh_nho(os.path.basename(p))
        if not anh:
            return self.tra_loi_chu(404)
        with open(anh, "rb") as f:
            du_lieu = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg")
        self.send_header("Content-Length", str(len(du_lieu)))
        self.end_headers()
        self.wfile.write(du_lieu)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    threading.Thread(target=nghe_cec, daemon=True).start()
    if BAO_KHOC:
        threading.Thread(target=nghe_khoc, daemon=True).start()
    threading.Thread(target=nghe_hop_nut, daemon=True).start()
    threading.Thread(target=nhac_theo_lich, daemon=True).start()
    threading.Thread(target=canh_khoa, daemon=True).start()
    threading.Thread(target=dem_ban_hoc, daemon=True).start()

    def mo_san_piper():
        with khoa_noi:
            mo_piper()
    threading.Thread(target=mo_san_piper, daemon=True).start()
    http.server.ThreadingHTTPServer(("0.0.0.0", 8080), XuLy).serve_forever()
