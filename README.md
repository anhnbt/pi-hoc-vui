# Pi Học Vui 🎈

Biến Raspberry Pi thành "trợ lý học tập" cho bé lớp 2: nói tiếng Việt qua loa, chơi đố vui trên TV,
nhắc giờ sáng tối. Toàn bộ chạy **trong nhà, không cần internet** sau khi cài.

![Màn hình bắt đầu trò Đố vui trên TV](docs/man-hinh-bat-dau.png)

## Có gì?

| | Mô tả |
|---|---|
| 🎮 **Đố vui trên TV** ([do_vui/](do_vui)) | Khoảng 250 câu Toán lớp 2 (Kết nối tri thức, nửa đầu học kì I: cộng trừ qua 10, tìm số còn thiếu, số đến 100, toán có lời văn, đơn vị đo), đổi đề mỗi tuần, giữ lại câu con hay sai; thêm chính tả và tìm vần. Hai chế độ: Ôn thi Toán và Đố vui trộn. Con chọn bạn đồng hành, trả lời đúng có pháo hoa. |
| 📱 **Tay cầm điện thoại** | Mở `http://<ip-của-pi>:8080/tay-cam` trên điện thoại: 4 nút màu to, nút OK, nút Nghe lại. |
| 👶 **Bé tập nói** (cho bé khoảng 2 tuổi) | Bé chạm hình trên điện thoại (`http://<ip-của-pi>:8080/be`) hoặc đập bàn phím: TV hiện hình to và đọc *"Con mèo. Meo meo! Mèo."*. Có 32 từ trong 5 nhóm: con vật, nhà mình, ăn uống, đồ chơi, cơ thể. |
| ☀️ **Chào buổi sáng** ([chao_sang.py](chao_sang.py)) | Đọc thứ, ngày tháng và một câu đố cộng, rồi đọc đáp án sau 15 giây. |
| 🌙 **Chúc ngủ ngon** ([chuc_ngu_ngon.py](chuc_ngu_ngon.py)) | Nhắc ngày mai đi học hay nghỉ, đọc một câu ca dao (2 lần), nhắc đánh răng. |

Giọng đọc dùng [VieNeu-TTS v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo), chạy ngay trên Pi.

## Phần cứng

- Raspberry Pi 4 (đã thử trên bản 4GB), Raspberry Pi OS Bookworm 64-bit có giao diện desktop
- Loa (cắm jack 3.5mm, USB hoặc qua HDMI của TV)
- TV hoặc màn hình HDMI, cho trò Đố vui
- Bàn phím hoặc điện thoại để chơi. Điều khiển TV qua HDMI-CEC cũng được hỗ trợ, nếu dây micro-HDMI có dây CEC.

## Cài đặt

Trên Pi:

```bash
git clone https://github.com/anhnbt/pi-hoc-vui.git ~/hoc
cd ~/hoc
python3 -m venv vieneu-venv
./vieneu-venv/bin/pip install vieneu "onnxruntime==1.22.1"
```

> `onnxruntime` phải ghim ở `1.22.1`: bản 1.31 từ chối nạp model từ bộ nhớ đệm HuggingFace
> (lỗi *External data path escapes model directory*).

Đặt múi giờ Việt Nam, để giờ hẹn chạy đúng:

```bash
sudo timedatectl set-timezone Asia/Ho_Chi_Minh
```

### Trò Đố vui

```bash
cd ~/hoc/do_vui
../vieneu-venv/bin/python tao_cau_hoi.py   # sinh đề tuần này và tạo giọng đọc, Pi 4 mất khoảng 30–60 phút
../vieneu-venv/bin/python tao_be.py        # tạo giọng đọc cho Bé tập nói, khoảng 5 phút
bash cai_dat.sh                            # máy chủ tự chạy + trò chơi tự mở khi bật Pi
./mo_tro_choi.sh                           # mở ngay, không cần khởi động lại
```

Đề đổi theo tuần: cron chạy `tao_cau_hoi.py` lúc 0:30 sáng thứ Hai
(`30 0 * * 1 /home/wanbi/hoc/vieneu-venv/bin/python /home/wanbi/hoc/do_vui/tao_cau_hoi.py`).
Mỗi lần con trả lời, TV báo về máy chủ (`~/hoc/ket_qua.jsonl`), câu con làm sai trong 7 ngày được giữ sang đề mới.
Thêm dạng câu: viết thêm một hàm trong `tao_cau_hoi.py` và khai báo số câu trong `SO_CAU`.

Bạn đồng hành lấy từ [viettyping](https://github.com/anhnbt/viettyping) (`web/ban/`), pháo hoa dùng
[canvas-confetti](https://github.com/catdad/canvas-confetti) (giấy phép ISC, `web/thu_vien/`).

| Điều khiển | Chọn ô | Trả lời | Nghe lại |
|---|---|---|---|
| Bàn phím | phím số 1–4 (hàng số hoặc bàn phím số bên phải, kể cả khi tắt Num Lock), hoặc mũi tên | Enter | R hoặc 0 |
| Điện thoại | nút màu 1–4 | OK ▶ | 🔊 |
| Hộp nút Arduino | nút 1–4 | OK | Nghe lại |
| Điều khiển TV (CEC) | nút màu, hoặc mũi tên | OK | Back |

### Hộp nút bấm Arduino Nano

Hộp gồm 6 nút và 1 còi, nối với Arduino Nano cắm USB vào Pi. Mỗi lần bấm, Nano kêu "bíp" và gửi phím cho máy chủ, giống tay cầm điện thoại.
Mỗi nút nối từ chân Dx xuống GND, không cần điện trở. Với nút 4 chân, dùng hai chân chéo nhau.

| Chân Nano | D2 | D3 | D4 | D5 | D6 | D7 | D8 |
|---|---|---|---|---|---|---|---|
| Nối với | nút 1 (đỏ) | nút 2 (xanh lá) | nút 3 (vàng) | nút 4 (xanh dương) | OK | Nghe lại | chân + của còi |

Nạp chương trình từ Pi (cài [arduino-cli](https://github.com/arduino/arduino-cli/releases) trước, rồi chạy `arduino-cli core install arduino:avr`).
Nano bản CH340 giá rẻ thường cần `cpu=atmega328old`:

```bash
systemctl --user stop do-vui   # máy chủ đang giữ cổng USB của Nano
arduino-cli compile -u -p /dev/ttyUSB0 -b arduino:avr:nano:cpu=atmega328old ~/hoc/arduino/hop_nut
systemctl --user start do-vui
```

**Hai bé dùng chung một TV:** chạm hình trên tay cầm của em thì TV chuyển sang Bé tập nói. Bấm tay cầm Đố vui thì TV quay về trò của anh. Nếu anh đang chơi dở một lượt, TV không chuyển sang trò của em.

### Xem camera trên TV

Hiện camera Imou (hoặc Dahua) trong nhà lên TV: bấm **📷 Xem camera trên TV** trên tay cầm điện thoại, bấm OK để quay về.
Cần lưu mật khẩu thiết bị của camera (mặc định là Safety Code in trên tem) vào `~/hoc/camera.env`:

```bash
printf 'CAM_MAT_KHAU=%s\n' 'MAT_KHAU' > ~/hoc/camera.env && chmod 600 ~/hoc/camera.env
```

Địa chỉ camera đặt trong `CAM_IP` ở đầu `may_chu.py`. Máy chủ dùng ffmpeg đổi luồng phụ 640×480 sang MJPEG cho trình duyệt,
và chỉ chạy ffmpeg khi đang có màn hình xem camera.

**Báo em bé khóc:** máy chủ nghe micro camera và đo độ to mỗi nửa giây. Pi chỉ đo, không ghi âm lại.
Khi có tiếng to khoảng 3 giây liền, loa Pi đọc *"Bố mẹ ơi! Em bé đang khóc đấy!"*, TV tự chuyển sang camera
(trừ khi anh đang chơi dở một lượt) và `~/hoc/log.txt` ghi lại giờ báo. Sau mỗi lần báo, máy chủ nghỉ 2 phút.
Ngưỡng mặc định là -25 dBFS (`NGUONG_KHOC` trong `may_chu.py`): báo nhầm nhiều thì tăng lên (ví dụ -20), không báo thì hạ xuống (ví dụ -30).

**Nói qua loa camera:** `python3 do_vui/loa_camera.py <file.wav>` phát một file âm thanh ra loa camera,
qua kênh âm thanh ngược của RTSP theo chuẩn ONVIF (G.711 A-law 8 kHz).

**Gửi lời nhắn từ điện thoại:** mở `http://<ip-của-pi>:8080/loi-nhan`, chọn loa camera, loa Pi hoặc cả hai, rồi bấm một câu có sẵn
hoặc tự gõ (tối đa 200 ký tự). Câu có sẵn dùng giọng VieNeu đọc trước (`../vieneu-venv/bin/python tao_loi_nhan.py`).
Câu gõ tay được Piper đọc ngay, mất khoảng 1 giây. Piper chạy thường trực trong `~/hoc/venv`, cùng giọng `vi_VN-vais1000-medium` ở `~/hoc`.
Mỗi lời nhắn được ghi vào `log.txt`.

**Video lên TV:** mở `http://<ip-của-pi>:8080/video`, bấm **📤 Chọn video gửi lên Pi** để gửi video từ thư viện điện thoại
(chọn được nhiều video, tối đa 500 MB mỗi video, Pi từ chối khi thẻ nhớ còn dưới 1 GB trống).
Bấm ▶ ở một video để phát toàn màn hình trên TV bằng VLC (trình duyệt trên Pi không phát được video HEVC của iPhone),
TV phát video đó rồi lần lượt các video bên dưới; **▶ Phát tất cả** phát từ video đầu, **🔁 Lặp** phát lại từ đầu khi hết.
⏭ bỏ qua video đang chiếu, ⏹ dừng cả hàng, 🗑 xoá hẳn. Video nằm trong `~/hoc/video`, ngoài thư mục web và không đưa lên git
([do_vui/video.py](do_vui/video.py)). Cần VLC: `sudo apt install vlc`.

### Dùng từ xa (4G, công ty)

Máy chủ không có mật khẩu, nên **đừng mở cổng 8080 trên router**: ai dò được IP nhà bạn cũng sẽ xem được camera và nói vào loa.
Hãy dùng [Tailscale](https://tailscale.com), một mạng riêng ảo giữa các thiết bị cùng một tài khoản:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --hostname=pi-hoc-vui   # mở link nó in ra và đăng nhập
```

Cài app Tailscale trên điện thoại, đăng nhập cùng tài khoản và bật VPN.
Sau đó mở `http://pi-hoc-vui:8080/loi-nhan` (hoặc dùng IP `100.x.y.z` mà lệnh `tailscale ip -4` in ra).

### Nhắc nghỉ giữa buổi học gia sư

Cô dạy 18:30–20:00 tối thứ Tư, thứ Năm và Chủ nhật. Cron chạy [do_vui/nhac_nghi.py](do_vui/nhac_nghi.py) với `--co-hoc` vào đúng ba tối đó
(không đếm người để đoán nữa, vì đếm hay nhầm). Loa nhắc cô cho con nghỉ 5 phút lúc 19:15 và nhắc học tiếp lúc 19:20.

```bash
mkdir -p ~/hoc/mo_hinh
curl -L -o ~/hoc/mo_hinh/yolo11n.onnx https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.onnx
```

Thêm vào `crontab -e`:

```
30 18 * * 0,3,4 XDG_RUNTIME_DIR=/run/user/1000 $HOME/hoc/vieneu-venv/bin/python $HOME/hoc/do_vui/nhac_nghi.py --co-hoc >> $HOME/hoc/log.txt 2>&1
```

`nhac_nghi.py --thu` tự mở webcam để đếm, nên sẽ tranh webcam với Mắt Nhà. Muốn thử thì dừng Mắt Nhà trước:
`systemctl --user stop mat-nha`, thử xong thì `systemctl --user start mat-nha`.

### Mắt Nhà: đếm người qua webcam, nhắc đứng dậy, uống nước, đi ngủ

Dịch vụ `mat-nha` ([do_vui/mat_nha.py](do_vui/mat_nha.py)) giữ webcam, cứ 10 giây đếm người ở bàn con và bàn bố một lần
(YOLO11n, chỉ đếm, không nhận mặt, không lưu ảnh), ghi số đếm vào `~/hoc/mat_nha.db` và nhắc qua loa theo luật trong
[do_vui/luat.py](do_vui/luat.py): bố ngồi lâu thì nhắc đứng dậy, chiều tối nhắc uống nước, 21:00 nhắc đi ngủ.
Không nhắc chen vào giờ học với cô. Trang `/camera` lấy hình từ Mắt Nhà, chỉ mở được trong mạng nhà.

`cai_dat.sh` cài cả hai dịch vụ `do-vui` và `mat-nha`. Lần đầu, mở `http://<ip-pi>:8080/con` để đặt mã PIN của bố mẹ,
chia vùng hai bàn ở trang "Chia vùng", và đặt giới hạn giờ chơi. Báo cáo ngày, tuần ở `/bao-cao-trang`.

```bash
systemctl --user status mat-nha     # xem dịch vụ
journalctl --user -u mat-nha -n 50  # xem log
```

Thoát trò chơi bằng **Alt+F4**. Muốn tắt tự mở: xoá file `~/.config/autostart/do-vui.desktop`.

### Chào buổi sáng và chúc ngủ ngon

Chạy `crontab -e` và thêm hai dòng sau. Đổi `1000` thành kết quả của lệnh `id -u` nếu khác.

```
44 6 * * 1-5 XDG_RUNTIME_DIR=/run/user/1000 $HOME/hoc/vieneu-venv/bin/python $HOME/hoc/chao_sang.py >> $HOME/hoc/log.txt 2>&1
28 20 * * *  XDG_RUNTIME_DIR=/run/user/1000 $HOME/hoc/vieneu-venv/bin/python $HOME/hoc/chuc_ngu_ngon.py >> $HOME/hoc/log.txt 2>&1
```

- Cron chạy sớm hơn giờ đọc 1–2 phút, vì Pi 4 cần khoảng 1 phút để tạo giọng.
- Thiếu `XDG_RUNTIME_DIR` thì chạy tay có tiếng nhưng chạy bằng cron sẽ im lặng.

### Màn hình chờ

TV tự hiện màn hình chờ theo giờ (cron cũ không đổi), đọc nhắc bằng giọng đã tạo sẵn:

- **Sáng, thứ Hai đến thứ Sáu, 6:30–7:15:** 8 việc cần làm trước khi đi học. Uống nước được nhắc lại lúc 6:54.
  Đố vui bị khoá từ 7:05 đến 7:15 để bé kịp chuẩn bị.
- **Tối:** 18:00 nhắc đi tắm, 20:00 nhắc dọn đồ chơi, 22:00 chúc ngủ ngon rồi màn hình chuyển sang đen.
- **Nghỉ học:** trên `http://<ip-của-pi>:8080/loi-nhan` có nút **nghỉ học / đi học lại** cho buổi sáng đi học kế tiếp
  (trước 7:15 là hôm nay, sau đó là ngày đi học tiếp theo, bỏ qua thứ Bảy, Chủ nhật). Bật nghỉ thì sáng đó không hiện việc, không nhắc.

Tạo giọng đọc một lần (mất vài phút trên Pi 4):

```bash
cd ~/hoc/do_vui && ../vieneu-venv/bin/python tao_man_cho.py
```

Mọi mốc giờ nằm trong [do_vui/lich.py](do_vui/lich.py). Chạy test: `python -m unittest discover -s do_vui/tests`.

### Bàn học trên điện thoại ở bàn

Ứng dụng `tieng-viet-lop-2` (trang `/ban-hoc/`) chạy trên một điện thoại đặt ở bàn học của con (Galaxy A07), kèm dòng trạng thái cho bố và gợi ý cho bố mẹ.
Dữ liệu buổi học lưu ở `~/hoc/ban_hoc.json`, cùng chỗ với `ket_qua.jsonl`.

Build và đưa lên Pi (từ máy dev, đổi đích ssh bằng biến `PI` nếu cần):

```bash
./tieng-viet-lop-2/dua-len-pi.sh
PI=user@192.168.1.50 ./tieng-viet-lop-2/dua-len-pi.sh
```

Script chỉ chép bản build (`dist/`). Khi phần Pi (`do_vui/`) có đổi, cập nhật mã và khởi động lại máy chủ trên Pi:

```bash
cd ~/hoc && git pull
systemctl --user restart do-vui
```

Cài trên A07:

1. Mở `http://<ip-của-pi>:8080/ban-hoc/#/con` trong Chrome, chọn menu ⋮ → **Thêm vào màn hình chính**. Lần sau mở từ biểu tượng, app chạy toàn màn hình.
   Lúc con bấm **Bắt đầu học**, trang cũng tự xin toàn màn hình.
   Nếu mở từ biểu tượng mà vẫn còn thanh địa chỉ (Chrome chỉ cài app thật sự trên HTTPS), mở `chrome://flags/#unsafely-treat-insecure-origin-as-secure`,
   điền `http://<ip-của-pi>:8080`, bật **Enabled**, khởi động lại Chrome, rồi xoá biểu tượng cũ và thêm lại vào màn hình chính.
2. Bật Tùy chọn nhà phát triển (Cài đặt → Giới thiệu điện thoại → bấm 7 lần vào Số bản dựng), rồi bật **Luôn bật màn hình khi sạc** (Stay awake) để màn hình không tắt.
3. Cài đặt → Pin → **Bảo vệ pin**, giới hạn sạc 80% vì máy cắm sạc liên tục.

Các trang khác:

- Bàn của bố mở `http://<ip-của-pi>:8080/ban-hoc/#/bo`: một dòng cho biết con đang làm bài nào, ngồi bao lâu. Ngồi quá 1,5 lần giờ dự kiến thì chữ đậm và có nút **Mở câu gợi ý**.
- Bố mẹ mở `http://<ip-của-pi>:8080/ban-hoc/#/bo-me` (bài của con và câu gợi ý). Mã PIN giống trang bố mẹ `/con` của Pi.

Cũng dùng được từ xa qua Tailscale như các trang khác: thay `<ip-của-pi>:8080` bằng `pi-hoc-vui:8080`.

## Cấu trúc

```
chao_sang.py          lời chào buổi sáng
chuc_ngu_ngon.py      lời chúc ngủ ngon
do_vui/
  tao_cau_hoi.py      kho câu hỏi + tạo giọng đọc → web/cau_hoi.js, web/am_thanh/
  tao_be.py           từ vựng Bé tập nói + giọng đọc → web/be_du_lieu.js
  tao_man_cho.py      giọng đọc cho màn hình chờ
  lich.py             các mốc giờ sáng, tối của màn hình chờ
  tests/              test (python -m unittest discover -s do_vui/tests)
  may_chu.py          máy chủ web (cổng 8080), nhận phím từ điều khiển TV và điện thoại
  cai_dat.sh          cài dịch vụ systemd + tự mở khi bật Pi
  web/index.html      trò chơi trên TV
  web/tay_cam.html    tay cầm điện thoại
  web/man_cho.html    màn hình chờ trên TV
  web/be_tv.html      Bé tập nói trên TV
  web/be_tay_cam.html bảng hình cho bé chạm trên điện thoại
```

## Giấy phép

[MIT](LICENSE)
