# Bàn học: "Từng bài một" trên màn hình điện thoại ở bàn

Ngày: 08/12/2026 · Nhánh: `feat/tieng-viet-lop-2`

## 1. Vì sao làm

Con (lớp 2) **ngồi ở bàn nhưng nghịch**, mất tập trung khi tự học. Mắt Nhà chỉ biết con
có ngồi ở bàn hay không, không biết con đang làm bài hay nghịch. Thay vì bắt lỗi lúc con nghịch,
ta làm cho **việc tiếp theo luôn nhỏ và rõ**: mỗi lúc chỉ một bài, có đồng hồ ngắn, xong thì
được sao. Bố nhìn thấy tiến độ ở bàn mình và tự nhắc con bằng lời. Người nhắc là bố, không phải máy.

Màn hình là chiếc Samsung A07 (máy test app) cắm sạc ở bàn. Nó chỉ mở một trang của Pi,
không chạy logic riêng, nên rút máy ra mang đi test thì không mất gì.

Cùng ý "chia con trùm thành miếng nhỏ" với ứng dụng `tieng-viet-lop-2` đang làm dở,
nên ứng dụng đó được mở rộng thành ứng dụng Bàn học.

## 2. Mục tiêu, ngoài phạm vi, điều phải tránh

**Mục tiêu**
- Buổi tối, bố mẹ soạn danh sách bài cho buổi học tới trên điện thoại của mình (có PIN).
- Ở bàn con, A07 hiện **một bài mỗi lần**, đồng hồ đếm ngược, nút "Con làm xong" và sao.
- Đồng hồ chỉ chạy khi Mắt Nhà thấy con ngồi ở bàn.
- Bài Tiếng Việt dạng viết đoạn văn thì mở thẳng Xưởng ghép câu đã có.
- Ở bàn bố, một dòng: "Con: Bài 2/3 · 14' (dự kiến 10')". Bấm vào mở kịch bản
  "Con ngồi nhưng nghịch" trong tab bố mẹ.
- Bài xong được ghi vào nhật ký, hiện trong báo cáo `/bao-cao-trang`.

**Ngoài phạm vi lần này** (để sau)
- Bàn bố dạng PhoneBox, rung nhắc đứng dậy thay cho loa.
- Lệnh chuyển A07 sang chế độ test.
- httpSMS, video hoạt hình làm phần thưởng.
- Phần thưởng mở Đố vui hoặc video: lần này chỉ có màn hình chúc mừng.

**Điều phải tránh** (dù chạy đúng vẫn là thất bại)
- Màn hình làm con mất tập trung hơn: chữ chạy, thông báo, âm thanh trong lúc làm bài.
- Con thấy mình bị theo dõi hay bị chê: không có chữ "chậm", không đỏ chói, không âm báo
  khi quá giờ. Hết giờ thì vòng tròn chỉ đổi màu nhẹ.
- Nhận dạng con nghịch bằng camera.
- Thêm camera, ảnh hay dữ liệu hình mới. Chỉ dùng số đếm Mắt Nhà đang có.
- Phá giờ học với cô (18:30–20:00 thứ Tư, thứ Năm, Chủ nhật).

## 3. Ràng buộc

- Pi 4, máy chủ `do_vui/may_chu.py` (Python thư viện chuẩn, `ThreadingHTTPServer` cổng 8080,
  chỉ trong mạng nhà, không mật khẩu; API bố mẹ dùng header `X-Ma-Pin`).
- Mắt Nhà trả số người theo vùng ở `/mat/hien-tai`, khoảng 10 giây một mẫu.
  `luat.co_nguoi()` và `luat.trong_gio_gia_su()` đã có.
- Ứng dụng React 19 + Vite 6 + Tailwind 4 ở `tieng-viet-lop-2/`. `dist` không đưa lên git.
- A07 là máy test: không root, không cài thêm app. Chỉ dùng trình duyệt có sẵn và cài đặt
  của Android.
- Code Pi theo kiểu sẵn có: tên tiếng Việt không dấu, logic thuần tách khỏi máy chủ để test
  bằng `unittest`.

## 4. Các cách đã cân nhắc

| Cách | Đổi lại | Kết quả |
|---|---|---|
| **A. Mở rộng ứng dụng React thành Bàn học**, Pi phục vụ bản build ở `/ban-hoc/` | Một giao diện, dùng lại Xưởng ghép câu; nhưng phải build trên Mac rồi chép sang Pi | **Đã chọn** |
| B. Trang HTML thường trong `do_vui/web`, sang React khi tới bài Tiếng Việt | Không cần build; nhưng con phải nhảy giữa hai giao diện ngay giữa buổi học | Bỏ: đi ngược mục tiêu giữ tập trung |
| C. Nhận ra con nghịch bằng camera | Hay nhầm, con thấy bị theo dõi | Bỏ: là điều phải tránh |

## 5. Thiết kế

### 5.1 Dữ liệu trên Pi: `do_vui/ban_hoc.py` (logic thuần) và `~/hoc/ban_hoc.json`

```json
{
  "hang": [
    {"id": "a1b2c3", "loai": "toan", "ten": "Toán – trang 34, bài 1–3",
     "phut": 10, "chu_de": null, "giay_ngoi": 0, "xong_luc": null}
  ],
  "dang_lam": "a1b2c3",
  "xuong": {"do-dung-hoc-tap": {"sentences": ["..."], "completed": false}}
}
```

- **Hàng bài** là một hàng đợi, không gắn với ngày. Bố mẹ thêm, xoá, sắp xếp.
  Bài chưa xong thì tự ở lại cho buổi sau. Bài đã xong hơn 7 ngày thì dọn khỏi tệp
  (đã có trong nhật ký).
- `loai`: `toan`, `chinh_ta`, `tap_doc`, `viet_doan` (có `chu_de` là id trong `writingTopics.ts`),
  `khac`. Mẫu thời gian mặc định: 10, 10, 5, 15, 10 phút. Bố mẹ sửa được.
- `xuong`: tiến độ ghép câu, chuyển từ `localStorage` lên Pi để báo cáo và bàn bố cùng thấy.
  **Khoá theo id bài, không theo chủ đề** (quyết định của người làm): cùng một chủ đề xếp hai lần
  thì mỗi lần con làm một đoạn mới. Lần đầu mở ứng dụng mới, nháp cũ trong `localStorage` được gửi
  lên Pi một lần, cất trong `xuong_cu`, rồi xoá khỏi máy.
- **Ai được sửa trường nào** (quyết định của người làm): khi `PUT` hàng bài, Pi giữ nguyên
  `giay_ngoi` và `xong_luc` theo `id` và bỏ qua giá trị trình duyệt gửi lên. Bố mẹ chỉ sửa
  `ten`, `phut`, `chu_de` và thứ tự. Bài đã xong thì không sửa được. Dời một bài làm dở xuống dưới
  thì bài đó giữ số giây đã ngồi.
- **"Hôm nay"** (quyết định của người làm) tính theo `gio_choi.ngay_choi()` như phần còn lại của Pi.
  "Bài 2/3" = số bài xong hôm nay + số bài chưa xong. Sao hôm nay = số bài xong hôm nay.
  Màn hình chúc mừng hiện khi hôm nay đã xong ít nhất một bài và hàng không còn bài chưa xong.
- Ghi tệp nguyên tử (ghi tệp tạm rồi đổi tên), như `thiet_lap.py`.

### 5.2 Đồng hồ bài

- **Buổi học do con mở** (quyết định của bạn): trên A07, con bấm "Bắt đầu học".
  Pi ghi `buoi: {"bat_dau": "<giờ>", "vang_tu": null}` vào `ban_hoc.json` và ghi sự kiện
  `ban_hoc_bat_dau`. Khi chưa có buổi, đồng hồ không chạy, dù con ngồi ở bàn.
- Buổi học kết thúc (`buoi = null`, ghi sự kiện `ban_hoc_ket_thuc`) khi hàng không còn bài
  chưa xong, hoặc khi Mắt Nhà thấy con vắng khỏi bàn liền hơn 30 phút.
  Không có Mắt Nhà thì không tính là vắng.
- Pi có một luồng nền chạy mỗi 10 giây. Nếu **đang có buổi học**, có bài đang làm, **không** trong
  giờ gia sư, và `co_nguoi(mau_con)` là đúng, thì cộng thêm 10 giây vào `giay_ngoi`.
  Luồng tự giữ một ít mẫu `/mat/hien-tai` gần nhất trong bộ nhớ để gọi `co_nguoi`
  (người làm có thể đọc bảng `dem` nếu thấy hợp hơn).
- Đồng hồ nằm trên Pi, không nằm trên A07, để bàn bố và báo cáo thấy cùng một số,
  và A07 tải lại trang hay mất mạng vẫn không sai.
- Mắt Nhà không có số (webcam mất, mẫu cũ hơn 3 phút): đồng hồ dừng, trang con không báo lỗi.
- Logic là một lớp thuần `DongHoBai.buoc(bay_gio, con_co_mat, gia_su)`, test được không cần camera.

### 5.3 API (thêm vào `may_chu.py`)

| Đường | PIN | Việc |
|---|---|---|
| `GET /ban-hoc/…` | không | Phục vụ `tieng-viet-lop-2/dist` (Vite `base: '/ban-hoc/'`). Đường không có tệp thì trả `index.html`. |
| `GET /api/ban-hoc` | không | Hàng bài, bài đang làm, `giay_ngoi`, `con_co_mat`, `gia_su`. Trang con và trang bố gọi mỗi 5 giây. |
| `POST /api/ban-hoc/bat-dau` | không | Con bấm "Bắt đầu học". Mở buổi học, nếu đang có buổi thì không làm gì. |
| `PUT /api/ban-hoc/hang` | **có** | Bố mẹ lưu cả hàng bài (thêm, sửa, xoá, đổi thứ tự). |
| `POST /api/ban-hoc/xong?id=` | không | Con bấm "Con làm xong". Ghi sự kiện `ban_hoc_xong` vào `so_nhat_ky` kèm tên bài, phút dự kiến, phút thật. Chuyển sang bài tiếp theo. |
| `PUT /api/ban-hoc/xuong/<chu_de>` | không | Lưu câu nháp hoặc đoạn đã xong của Xưởng. |

Bài đang làm là bài đầu tiên chưa xong trong hàng. `GET /api/ban-hoc` trả thêm `buoi`.
API không cần PIN chỉ đánh dấu xong hoặc lưu nháp. Ai trong mạng nhà cũng gọi được, chấp nhận được.

### 5.4 Ứng dụng React: các màn hình

Dùng hash route để Pi không phải hiểu đường dẫn con: `#/con`, `#/bo`, `#/bo-me` (mặc định).

**`#/bo-me`: tab bố mẹ** (điện thoại của bố mẹ)
- Giữ phần "tình huống" sẵn có, thêm tình huống thứ tư **"Con ngồi nhưng nghịch"**,
  cùng cấu trúc `ParentScenario` (câu ghi nhận, câu ngoại hoá, câu hỏi chẩn đoán A/B/C, câu đừng nói).
  Nội dung do người làm viết nháp, bố duyệt.
- Thêm thẻ **"Bài cho buổi học tới"**: nút mẫu `+ Toán`, `+ Chính tả`, `+ Tập đọc`,
  `+ Viết đoạn văn` (chọn chủ đề), `+ Tự gõ`; sửa phút, kéo đổi thứ tự, xoá, Lưu.
  Hỏi PIN một lần và giữ trong `sessionStorage`.

**`#/con`: A07 ở bàn con**, nền ấm và yên như ứng dụng hiện có:
```
        Bài 1 / 3
   Toán – trang 34, bài 1–3
          ◯  7:42
      [ ✓ Con làm xong ]
       ⭐ ☆ ☆
```
- Chưa có buổi học: màn hình yên, chỉ có "Hôm nay có 3 bài" và một nút to **"Bắt đầu học"**.
- Vòng tròn đếm ngược `phut*60 − giay_ngoi`. Con rời bàn thì vòng tròn mờ đi và dừng.
  Hết giờ thì vòng tròn đổi sang màu nhạt khác, số đếm tiếp tục lên lặng lẽ, không âm thanh.
- Bài `viet_doan` thì hiện Xưởng ghép câu ngay trong màn hình này. Bấm hoàn thành đoạn văn
  là xong bài.
- Bấm "Con làm xong" thì có tia sáng hoặc canvas-confetti nhỏ, thêm một sao, rồi chuyển bài.
- Hết hàng bài: màn hình chúc mừng với số sao hôm nay.
- Hàng trống: "Hôm nay chưa có bài, con hỏi bố mẹ nhé".
- Giờ gia sư: "Giờ học với cô". Đồng hồ không chạy.
- Chữ to, chạm dễ, không menu, không link ra ngoài.

**`#/bo`: A07 hoặc màn hình bất kỳ ở bàn bố**
- Một dòng: `Con: Bài 2/3 · Toán · 14' (dự kiến 10')`, kèm chấm cho biết con có ở bàn hay không.
- Quá 1,5 lần thời gian dự kiến thì dòng đó đậm lên, có nút "Mở câu gợi ý" dẫn tới
  `#/bo-me` với tình huống "ngồi nhưng nghịch" đã chọn sẵn.

### 5.5 Báo cáo

`bao_cao.py` thêm các dòng `ban_hoc_xong` vào báo cáo ngày (tên bài, phút thật so với dự kiến)
và tổng số bài trong báo cáo tuần.

### 5.6 Đưa lên Pi và cài A07

- Trên Mac: `npm run build` trong `tieng-viet-lop-2`, rồi `rsync` thư mục `dist` sang
  `~/hoc/tieng-viet-lop-2/dist` trên Pi. Viết một script nhỏ `tieng-viet-lop-2/dua-len-pi.sh`.
- A07: mở `http://<ip-pi>:8080/ban-hoc/#/con` trong Chrome, "Thêm vào màn hình chính"
  (`manifest` với `display: fullscreen`). Bật "Luôn sáng khi sạc" trong Tùy chọn nhà phát triển.
  Bật Bảo vệ pin (giới hạn 80%). Ghi các bước vào README.

## 6. Quyết định của bạn

- Cách A (React). A07 ở cùng phòng với webcam Mắt Nhà. Bố mẹ soạn bài vào buổi tối.
- Con bấm "Bắt đầu học" để mở buổi học. Đồng hồ chỉ chạy trong buổi học.
- Tập trung vào bàn con trước. Ở bàn bố, lần này chỉ có dòng trạng thái `#/bo` (mục 5.4).
  PhoneBox, rung nhắc, chế độ test, httpSMS và video để sau.
- **Màn chọn chủ đề tự do** của tab con hiện nay (quyết định của người làm): chuyển vào `#/bo-me`
  để bố mẹ xem trước và chọn chủ đề khi soạn bài. Con chỉ viết qua bài `viet_doan` trong hàng,
  để màn hình con không có thêm lối đi khác.

## 7. Phần để người làm tự quyết

- Kiểu chữ, màu, chuyển động cụ thể (giữ tông ấm của ứng dụng hiện có).
- Có thêm Vitest cho các hàm thuần phía React hay không. Phía Pi bắt buộc có `unittest`
  cho `ban_hoc.py` và các API mới, theo kiểu `test_may_chu_con.py`.
- Cách đặt id bài, định dạng lỗi trả về.
