# Phân tích và thiết kế: lịch hẹn khám Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `1. Xem lịch hẹn` | Không nhập thêm | In danh sách theo `(giờ, mã)` dạng `<stt>. <HH:MM> \| <VMxxxx>` | Lịch trống -> `Không còn lịch hẹn`; không sửa lịch |
| `2. Thêm lịch hẹn` | `str` (`code` dạng `VM` + 4 số, `time_text` `07:00..17:00`) | `Đã thêm, đứng thứ <k> trong lịch` | Mã sai -> `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`; mã trùng -> `Lỗi: Mã hẹn đã có: <VMxxxx>`; giờ sai -> `Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00` |
| `3. Gọi bệnh nhân tiếp theo` | Không nhập thêm | `Mời bệnh nhân <VMxxxx> (hẹn <HH:MM>)` và gỡ lịch sớm nhất | Lịch trống -> `Lỗi: Không còn lịch hẹn` |
| `4. Chọn giải pháp` | `str` (`"1"` hoặc `"2"` ở menu phụ) | `Đang dùng giải pháp <1/2>`, giữ nguyên lịch và mã | Chọn sai -> `Lỗi: Giải pháp phải là 1 hoặc 2` |
| `5. Đo so sánh hai giải pháp` | Không nhập thêm (`100`, `200`, `400`, seed `7`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | `ScheduleV2` thêm `5.000` lịch `< 2s`, không dùng `sort()`/`sorted()` |
| `6. Thoát` | `str` (`"6"`) | `Tạm biệt!` rồi thoát vòng lặp | Chọn sai menu -> `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo lịch mẫu 4 bệnh nhân bằng `make_schedule(ScheduleV2)` và lặp menu chính `1..6` trong `main()`.
2. Với lựa chọn `1`: lấy bản chụp `snapshot()` (không sửa lịch) rồi in từng dòng theo thứ tự khám.
3. Với lựa chọn `2`: gọi `add(code, time_text)` trong khối `try/except ValueError` để kiểm tra mã, giờ `07:00..17:00`, trùng mã và trả vị trí đứng trong lịch.
4. Với lựa chọn `3`: gọi `pop_next()` để lấy và gỡ lịch sớm nhất; nếu rỗng thì in `Lỗi: Không còn lịch hẹn`.
5. Với lựa chọn `4`: gọi `switch(schedule, which)` để chuyển giữa `ScheduleV1` và `ScheduleV2` mà giữ nguyên lịch và mã; với `5`: gọi `benchmark((100, 200, 400))` và in bảng; với `6`: in `Tạm biệt!` và thoát.

## 3. Hai giải pháp và số phép so sánh mỗi lần thêm

- **Giải pháp 1 (`ScheduleV1`):** Thêm lịch hẹn vào cuối danh sách rồi xếp lại toàn bộ lịch theo `(giờ, mã)` bằng Insertion Sort (không dùng `sort()`/`sorted()`), kết hợp `set` lưu mã hẹn để kiểm tra trùng. Số phép so sánh mỗi lần thêm trong trường hợp xấu nhất là `O(n^2)` (chưa kể lượt tìm chỉ số trả về).
- **Giải pháp 2 (`ScheduleV2`):** Giữ danh sách luôn có thứ tự `(giờ, mã)`; mỗi lần `add()` chỉ dùng `bisect_left` để tìm vị trí chèn rồi `insert(pos, entry)` mà không xếp lại cả lịch. Số phép so sánh mỗi lần thêm là `O(log n)` (phần `list.insert` dời mảng nội bộ của Python là `O(n)` thao tác bộ nhớ).

## 4. Bảng so sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`ScheduleV1`) | Giải pháp 2 (`ScheduleV2`) |
|---|---|---|
| Tốc độ | Xếp lại cả lịch `O(n^2)` so sánh/lần thêm; chậm dần khi lịch dài | Tìm vị trí `O(log n)` so sánh/lần thêm; thêm `5.000` lịch `< 2s` |
| Bộ nhớ | `O(n)` (`list` lưu lịch + `set` mã hẹn) | `O(n)` (`list` lưu lịch + `set` mã hẹn) |
| Độ dễ đọc | Rất trực quan, dễ hình dung | Gọn, rõ ràng nhờ tách `bisect_left` |
| Dễ bảo trì | Dễ sửa nhưng kém ổn định khi dữ liệu lớn | Ổn định, giữ nguyên giao diện chung qua `switch()` |
| Phù hợp bối cảnh | Hợp với phòng khám nhỏ, ít lịch hẹn | Phù hợp cho khoa khám bệnh nhiều lượt trong ngày |

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
|100 | 1.8 | 0.6|
|200 | 4.2 | 0.8|
|400 | 21.9 | 1.5|

Phiên bản Python, máy đo: Python 3.14.6, Windows 11 Home Single Language 64-bit, AMD Ryzen 5 7235HS (Lenovo LOQ 83JC, 24GB RAM).

- Khi `n` gấp đôi, `ScheduleV1` tăng khoảng `2.33x` (`1.8 -> 4.2`) rồi `5.21x` (`4.2 -> 21.9`), trong khi `ScheduleV2` tăng chậm hơn nhiều (`0.6 -> 0.8 -> 1.5 ms`), nhanh hơn khoảng `14.6x` ở `n = 400`.

## 5. Lựa chọn và mã giả

- Chọn **Giải pháp 2 (`ScheduleV2`)** vì không phải xếp lại cả lịch sau mỗi lần thêm, giảm số phép so sánh xuống `O(log n)` và vẫn giữ nguyên kết quả, thông báo lỗi, mã đã dùng khi đổi giải pháp giữa chừng.
- Hình lịch mẫu sau khi thêm `VM1005` (`07:00`): `1. 07:00 | VM1005`, `2. 07:45 | VM1002`, `3. 08:30 | VM1001`, `4. 08:30 | VM1004`, `5. 10:15 | VM1003`.

```text
ScheduleV1.add(code, time_text):
    c = check_code(code); t = check_time(time_text)
    if c in _codes: raise ValueError("Mã hẹn đã có: " + c)
    _codes.add(c); _items.append((t, c))
    insertion_sort(_items)
    return _items.index((t, c)) + 1

ScheduleV2.add(code, time_text):
    c = check_code(code); t = check_time(time_text)
    if c in _codes: raise ValueError("Mã hẹn đã có: " + c)
    entry = (t, c)
    pos = bisect_left(_items, entry)
    _codes.add(c); _items.insert(pos, entry)
    return pos + 1