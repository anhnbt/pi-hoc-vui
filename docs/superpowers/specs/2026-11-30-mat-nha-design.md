# Mắt Nhà: Pi tự để ý phòng học và tự lên tiếng

Ngày: 2026-11-30 · Trạng thái: chờ bố duyệt (đã chốt giờ ngủ 21:00, dậy 6:30)

## Ý định và lý do

Pi 4 trong nhà đã có webcam Logitech C920 và loa ở jack 3,5 mm, đang chạy Đố vui, Bé tập nói, màn hình chờ trên TV, nhắc nghỉ buổi gia sư và nhắc uống nước. Hiện các phần này chạy theo giờ cố định hoặc tự đoán bằng cách đếm người, mỗi phần tự mở webcam.

Bố muốn Pi "thông minh hơn" theo ba hướng. Bản thiết kế này chỉ làm hai hướng đầu, hướng thứ ba là dự án riêng:

1. **Chăm bố khi ngồi làm việc:** nhắc đứng dậy, nhắc nghỉ, thống kê thời gian ngồi bàn.
2. **Chăm con:** theo dõi giờ học, giờ chơi, giờ ngủ, và **can thiệp luôn** (bố đã chọn: không chỉ ghi lại).
3. *(Dự án sau)* Cả nhà nói chuyện với Pi.

Ba sự thật từ log và cuộc trao đổi đã định hình thiết kế:

- **Đếm người để đoán có buổi học là không đáng tin.** Ngày 26/11 (T5) và 29/11 (CN) có học nhưng Pi báo không. Ngày 28/11 (T7) không học nhưng Pi báo có và nhắc nghỉ lúc 19:15. Nguyên nhân: webcam đặt trên màn hình làm việc của bố, bàn con ở xa, con và cô hay bị che. Đã sửa ngày 29/11: lịch gia sư là **cố định tối T4, T5, CN**, cron `30 18 * * 0,3,4 … nhac_nghi.py --co-hoc`, không đếm nữa.
- **Hai phần cùng mở webcam thì một phần lỗi.** Log có lặp lại dòng "Không chụp được webcam" vào các tối 26, 27, 29/11, khi nhắc nghỉ và nhắc uống nước chạy cùng lúc.
- **Nhắc uống nước nói xen vào giữa giờ học**, ví dụ 29/11 lúc 18:41 và 19:30.

## Hiện trạng liên quan

- `do_vui/may_chu.py`: máy chủ HTTP cổng 8080, dịch vụ systemd của người dùng tên `do-vui`. Nó phục vụ trang TV và các trang điện thoại (`/tay-cam`, `/be`, `/loi-nhan`, `/video`), đẩy sự kiện cho TV qua `/phim` (SSE), trả trạng thái màn hình chờ ở `/man-cho/trang-thai`, phát camera trực tiếp ở `/camera.mjpg` bằng ffmpeg mở thẳng `/dev/video0`, và đọc lời nhắn bằng Piper.
- `do_vui/lich.py`: lịch màn hình chờ, gồm việc buổi sáng, đi tắm 18:00, dọn đồ chơi 20:00, gia sư 18:30–20:00 với nghỉ 19:15–19:20, màn "Chúc cả nhà ngủ ngon" lúc 22:00 và tắt màn 22:05. Nó đã có cờ `khoa_do_vui`: Đố vui bị khoá lúc 7:05 buổi sáng, và trang TV `index.html` tự chuyển về màn hình chờ khi thấy cờ này.
- `do_vui/dem_nguoi.py`: YOLO11n ONNX ở `~/hoc/mo_hinh/yolo11n.onnx`. Chụp một khung hình mất khoảng 0,9 giây, đếm mất khoảng 0,5 giây.
- `do_vui/nhac_uong_nuoc.py`: cron chạy từ 14:00 tới 21:30, nhắc khi có người ở đó 30 phút.
- `do_vui/nhac_nghi.py`: cron nhắc nghỉ T4, T5, CN lúc 18:30 với cờ `--co-hoc`, ghi `~/hoc/gia_su.json` để màn hình chờ hiện "Đang học với cô".
- `chuc_ngu_ngon.py`: cron chạy lúc 20:28 mỗi ngày, không ghi log.
- Giọng nói: câu cố định được tạo sẵn thành file wav, phát bằng `aplay`. Câu tự do dùng Piper.
- Tests: `python -m unittest discover -s tests` trong `do_vui`, chạy trên máy Windows.

## Phòng và camera

Webcam đặt trên màn hình làm việc của bố, trong phòng học kiêm phòng làm việc. Bàn của bố và bàn học của con là **hai chỗ tách riêng**, cả hai đều nằm trong khung hình: bố ở gần ống kính, con ở xa hơn. Con ngủ và chơi ở chỗ khác, webcam không thấy được, trừ lúc chơi TV. Pi cắm vào TV, nên Pi biết chắc lúc nào con chơi trên TV.

## Mục tiêu

1. **Con mắt chung:** chỉ một dịch vụ được giữ webcam. Dịch vụ này đếm người theo **vùng** (bàn bố, bàn con) khoảng 10 giây một lần và ghi nhật ký số người theo thời gian. Mọi phần khác lấy dữ liệu từ đây, không còn tự mở webcam.
2. **Chia vùng trên điện thoại:** một trang hiện hình webcam. Bố kéo hai khung "Bàn làm việc" và "Bàn học của con" rồi lưu. Khi dời bàn hay xoay webcam thì kéo lại.
3. **Chăm bố:**
   - Ngồi ở bàn bố liền 50 phút thì loa nhắc đứng dậy, âm lượng nhỏ. Rời ghế quá 3 phút thì đếm lại từ đầu.
   - Nếu lúc đó bàn con đang có người thì Pi chờ tới khi bàn con trống rồi mới nói.
   - Có thống kê thời gian ngồi bàn theo ngày.
4. **Chăm con, ghi lại:**
   - Giờ học: thời gian có người ở bàn con. Các tối T4, T5, CN từ 18:30 tới 20:00 tính là học với cô.
   - Giờ chơi: thời gian chơi Đố vui và Bé tập nói trên TV, kèm số câu đúng của Đố vui.
   - Giờ ngủ: lấy từ hai nút "Con đi ngủ" và "Con dậy" trên điện thoại. Hôm quên bấm thì Pi tự đoán: sau 20:28, lần đầu bàn con trống liền 15 phút thì coi đó là giờ đi ngủ, và đánh dấu là "đoán".
5. **Chăm con, can thiệp.** Nguyên tắc: **Pi biết chắc thì được làm mạnh, phải đoán thì chỉ nhắc nhẹ.**
   - Giới hạn giờ chơi TV mỗi ngày. Còn 5 phút thì loa báo. Hết giờ thì TV chuyển màn "Hôm nay chơi đủ rồi" và các trò bị khoá đến sáng hôm sau.
   - Giờ đi ngủ: TV chuyển màn tối "Đi ngủ thôi" và các trò bị khoá.
   - Quá giờ ngủ mà bàn con còn người thì loa nhắc nhẹ, tối đa 2 lần, cách nhau 10 phút. Pi không khoá gì cả, vì người đang ngồi có thể không phải con.
   - Bố mẹ luôn có quyền cuối: trên điện thoại có nút "Cho thêm 15 phút" và "Mở khoá hôm nay".
6. **Nhắc uống nước** chuyển vào con mắt chung, giữ luật cũ (14:00–21:30, có người ở đó 30 phút thì nhắc), nhưng **im lặng trong giờ học với cô**. Cron `nhac_uong_nuoc.py` bỏ.
7. **Trang báo cáo trên điện thoại:**
   - Dòng thời gian của một ngày: học, chơi, ngủ của con, và thời gian ngồi bàn của bố.
   - Tổng theo tuần.
   - Nhật ký can thiệp: lúc nào bị khoá, ai bấm mở khoá, Pi đã nhắc gì.
8. **Trang cài đặt** cho các con số.

   | | T2–T6 | T7, CN |
   |---|---|---|
   | Chơi TV mỗi ngày (Claude chọn) | 30 phút | 60 phút |
   | **Giờ đi ngủ (bố chốt)** | **21:00** | **21:00** |
   | **Giờ dậy (bố chốt)** | **6:30** | **6:30** |

   - Đúng 21:00 TV khoá trò chơi và hiện màn "Đi ngủ thôi". Nếu bàn con còn người thì loa nhắc nhẹ.
   - Hôm không ai bấm "Con dậy" thì tính con dậy lúc 6:30.
   - Câu chúc ngủ ngon lúc 20:28 giữ nguyên, coi như lời báo trước khi đi ngủ. Màn "Chúc cả nhà ngủ ngon" lúc 22:00 và tắt màn lúc 22:05 cũng giữ nguyên, đó là giờ của cả nhà. Hai điều này do Claude chọn.
   - **Mã PIN 4 số** cho các nút và trang của bố mẹ: mở khoá, cho thêm giờ, con ngủ hay dậy, cài đặt, chia vùng. Các trang trò chơi không cần PIN. Điện thoại đã nhập đúng PIN thì được nhớ, không phải nhập lại mỗi lần. Phần này do Claude chọn vì con có thể tự bấm mở khoá.

   Các số khác: nhắc đứng dậy sau 50 phút, rời ghế 3 phút thì đếm lại, chu kỳ đếm 10 giây.

## Không làm

- Nói chuyện với Pi bằng giọng nói (dự án sau).
- Nhận mặt, phân biệt ai là ai bằng khuôn mặt. Pi chỉ dựa vào vị trí trong khung hình.
- Tắt hẳn TV: dây micro-HDMI hiện tại không hỗ trợ CEC.
- Theo dõi ngoài phòng học, theo dõi giấc ngủ bằng camera.
- Gửi bất cứ thứ gì ra ngoài mạng nhà.
- Đếm thời gian cầm điện thoại, nhắc tư thế (đã bàn, chưa chọn).

## Không được xảy ra

- **Lưu ảnh hoặc video xuống thẻ nhớ.** Khung hình chỉ nằm trong bộ nhớ. Nhật ký chỉ có giờ và số người.
- **Khoá trò chơi của con vì Pi đoán.** Chỉ được khoá theo thứ Pi biết chắc: giờ chơi đã đếm, và đồng hồ.
- Nói xen vào giờ học với cô, trừ hai câu nhắc nghỉ và học tiếp đã có.
- Bố mẹ không gỡ được khoá.
- Webcam lỗi hoặc treo làm Đố vui và Bé tập nói chết theo.
- Mở cổng ra Internet. Cổng 8080 và cổng mới chỉ dùng trong mạng nhà.
- Đưa dữ liệu gia đình, ảnh, nhật ký hay tên lên repo GitHub công khai `anhnbt/pi-hoc-vui`.

## Cách đã chọn (bố chọn B)

| Cách | Mô tả | Được | Mất |
|---|---|---|---|
| A | Nhét hết vào `may_chu.py` | Ít thứ phải quản nhất | Webcam treo thì trò chơi chết theo; tệp vốn đã lớn |
| **B** ✅ | Dịch vụ riêng "Mắt Nhà" giữ webcam, đếm, ghi nhật ký và lo các lời nhắc dựa vào camera. `may_chu.py` giữ phần nó biết chắc: giờ chơi, khoá TV, nút bố mẹ, trang báo cáo, trang chia vùng | Camera lỗi thì trò chơi vẫn chạy; mỗi phần nhỏ | Thêm một dịch vụ phải theo dõi |
| C | Giữ nguyên, thêm khoá để các phần lần lượt dùng webcam | Rẻ nhất | Không có nhật ký liên tục nên không có thống kê; đã loại |

## Cách làm đã quyết

- **Dịch vụ mới `do_vui/mat_nha.py`**, dịch vụ systemd của người dùng tên `mat-nha`, khởi động lại khi lỗi, chạy ưu tiên thấp (giống cách sinh đề đang làm).
  - Đây là chương trình duy nhất mở `/dev/video0`.
  - Nó phục vụ ở một cổng nội bộ (`127.0.0.1`): ảnh hiện tại cho trang chia vùng, luồng MJPEG cho trang camera, và số người theo vùng hiện tại.
  - `may_chu.py` chuyển tiếp các thứ đó ra điện thoại qua cổng 8080. Nếu Mắt Nhà không chạy, các trang đó báo "Camera chưa sẵn sàng" chứ không lỗi cả máy chủ.
- **Nhật ký đếm:** SQLite tại `~/hoc/mat_nha.db`.
  - Mỗi lần đếm một dòng: thời gian, số người vùng bố, số người vùng con, tổng.
  - Cùng tệp này còn có bảng sự kiện: nhắc gì, khoá hay mở khoá, ai bấm, giờ ngủ hay dậy và nguồn (bấm hay đoán), các phiên chơi.
  - Giữ dữ liệu 1 năm. Đây là đề xuất của Claude.
- **Vùng:** lưu ở `~/hoc/vung.json` dạng toạ độ tỉ lệ 0–1. Một người thuộc vùng nào là do **điểm giữa cạnh dưới** khung bao người nằm trong vùng đó: chỗ người ngồi tiếp xúc ghế, ổn định hơn tâm khung khi người ta cúi hay ngả. Đây là lựa chọn của Claude. Người không thuộc vùng nào chỉ được tính vào tổng.
- **Chống nhiễu:** trạng thái "có người" của một vùng không lấy từ một lần đếm đơn lẻ. Pi dùng đa số trong khoảng 1 phút gần nhất. Khoảng vắng dưới 3 phút không làm gián đoạn chuỗi ngồi.
- **Giờ chơi** do `may_chu.py` đếm.
  - Trang TV của Đố vui và Bé tập nói gửi tín hiệu "đang chơi thật" khoảng 30 giây một lần khi đang ở trong lượt chơi, không tính lúc đang ở màn chọn bạn hay màn chờ.
  - Tổng phút trong ngày tính từ các tín hiệu đó.
  - Khi hết giờ, `lich.trang_thai` trả về một chế độ khoá mới, theo cùng cách `khoa_do_vui` đang làm. `may_chu.py` gửi sự kiện `man_cho` để cả hai trang TV tự rời trò chơi.
  - Bé tập nói hiện bỏ qua sự kiện `man_cho`, nên phải sửa để nó cũng rời trò chơi khi bị khoá.
- **Giờ đi ngủ** dùng cùng cơ chế khoá, với một màn tối "Đi ngủ thôi" trên màn hình chờ.
- **Nút bố mẹ** đặt trên trang điện thoại hiện có, ví dụ trang lời nhắn hoặc một trang "Con" mới. Gồm "Cho thêm 15 phút", "Mở khoá hôm nay", "Con đi ngủ", "Con dậy". Mỗi lần bấm đều ghi vào nhật ký sự kiện.
- **Lời nói:** các câu cố định (đứng dậy, sắp hết giờ, hết giờ, nhắc ngủ, uống nước) tạo sẵn file wav bằng giọng đang dùng, phát bằng `aplay`. Không bao giờ hai câu phát chồng lên nhau: dùng một khoá phát chung giữa Mắt Nhà và máy chủ.
- **Cài đặt:** lưu ở `~/hoc/cai_dat.json`, đổi trên trang điện thoại, có hiệu lực ngay không cần khởi động lại.
- `nhac_nghi.py` giữ nguyên như đã sửa ngày 29/11, không còn dùng `dem_nguoi`. Cron `nhac_uong_nuoc.py` bỏ. Mã đếm của `dem_nguoi.py` được Mắt Nhà dùng lại.
- **Tests:** phần luật nằm trong các hàm thuần, nhận nhật ký đếm, giờ và cài đặt, trả về việc cần làm. Có test bằng `unittest` như các test hiện có. Phần webcam và loa không test tự động mà kiểm tra trên Pi.

## Quyết định sau khi soát (Claude chọn, bố có thể đổi)

- **Đếm giờ chơi thà thiếu còn hơn thừa.**
  - Mỗi tín hiệu "đang chơi thật" cộng thêm khoảng thời gian từ tín hiệu trước, nhưng tối đa 30 giây.
  - Mất tín hiệu thì không cộng: TV tắt, trang bị treo hay tải lại đều không làm con bị khoá sớm.
- **Trạng thái khoá nằm trong `may_chu.py`.**
  - Phút đã chơi, phút được cho thêm và cờ "mở khoá hôm nay" lưu trong `mat_nha.db` hoặc `~/hoc`.
  - Các giá trị này được truyền vào `lich.trang_thai` dưới dạng tham số, nên `lich` vẫn là hàm thuần và dễ test.
- **"Khoá đến sáng hôm sau" hết lúc 6:30**, giờ bắt đầu buổi sáng. Phút đã chơi, phút cho thêm và cờ mở khoá cũng đặt lại lúc 6:30.
- **Live camera chuyển hết sang Mắt Nhà.**
  - Mắt Nhà chạy một luồng ffmpeg MJPEG duy nhất. Khoảng 10 giây một lần nó lấy một khung từ chính luồng đó để đếm, nên xem trực tiếp không làm dừng việc đếm.
  - `/camera.mjpg` trên `may_chu.py` chỉ chuyển tiếp luồng này.
  - Báo khóc dùng micro, không dùng camera, vẫn tắt như hiện nay.
- **Khoá phát loa** dùng chung một file khoá (`flock`) trong `~/hoc` cho mọi chương trình phát tiếng.
- **Mắt Nhà không chạy, hoặc nhật ký có khoảng trống quá 3 phút, thì tính là "không biết"**, không phải "không có ai".
  - Lúc "không biết": không nhắc, không đoán giờ ngủ.
  - Báo cáo vẽ khoảng đó màu xám.
- **Đoán giờ ngủ** chỉ dùng khi hôm đó không ai bấm nút. Bấm nút lúc nào cũng thắng, kể cả bấm muộn.

## Để người làm tự quyết

- Cổng nội bộ của Mắt Nhà, tên bảng và tên cột SQLite, tên đường dẫn API.
- Cách trang chia vùng vẽ và kéo khung trên điện thoại.
- Hình thức trang báo cáo, miễn là có dòng thời gian một ngày và tổng tuần như mẫu:

  ```
  Thứ Năm 26/11
   18:30 ███████ học với cô (1g30)
   20:05 ██ chơi Đố vui (15 phút, 8/10 đúng)
   21:10 ── ngủ ── 6:40
  Tuần này: học 5g10 · chơi 1g20 · ngủ TB 9g30
  ```

- Độ phân giải để đếm (hiện là 640x480) và để phát trực tiếp (hiện là 1280x720), miễn là Pi không quá tải trong lúc TV đang chạy trò chơi.
- Câu chữ của các lời nhắc, giữ giọng điệu nhẹ nhàng như các câu hiện có.
