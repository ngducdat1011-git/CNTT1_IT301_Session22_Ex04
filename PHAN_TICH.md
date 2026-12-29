# Phân tích và thiết kế: cước taxi Vinasun

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bảng cước | Không có (dùng loại xe hiện tại) | 4 dòng Bậc k (...): <giá>/km | Không có lỗi đầu vào |
| 2. Chọn loại xe | str ("4" hoặc "7", có thể kèm khoảng trắng) | Đang tính cho xe <4/7> chỗ | Lỗi: Loại xe phải là 4 hoặc 7 |
| 3. Tính cước một chuyến | str (số km 0.1–999.9, tối đa 1 chữ số thập phân) | <km> \| bậc <b> \| <cước> | Lỗi: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân |
| 4. Tính cước nhiều chuyến | str (danh sách km phân tách bởi ;, bỏ phần rỗng) | Từng dòng <km> \| bậc <b> \| <cước> và Tổng <n> chuyến: <cước> | Lỗi: Chuyến thứ <k>: <lỗi> hoặc Lỗi: Chưa nhập chuyến nào (không in tổng) |
| 5. Thoát | Không có | Tạm biệt! và dừng vòng lặp | Không có |
| Menu chính | str ("1"–"5") | Mở chức năng tương ứng | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |

## 2. Luồng chương trình và menu phụ

1. Khởi tạo car = "4" (xe 4 chỗ).
2. Vào vòng lặp while True:
   - Gọi show_menu(car) và đọc lựa chọn.
   - Nhánh 1: gọi show_table(car).
   - Nhánh 2: đọc loại xe qua menu phụ, gọi check_car(). Nếu hợp lệ cập nhật car và in Đang tính cho xe <4/7> chỗ; nếu lỗi in Lỗi: <thông báo>.
   - Nhánh 3: đọc quãng đường, gọi parse_km(), tier_of(), fare(), in <km> | bậc <b> | <cước>; lỗi thì in Lỗi: <thông báo>.
   - Nhánh 4: đọc chuỗi nhiều chuyến, gọi many_trips(). Nếu hợp lệ in từng chuyến và dòng Tổng <n> chuyến: <cước>; nếu có chuyến sai chỉ in Lỗi: Chuyến thứ <k>: <lỗi>.
   - Nhánh 5: in Tạm biệt! và break.
   - Khác: in Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5..

## 3. bisect_left hay bisect_right: bảng bậc

Chọn bisect_left vì quy tắc "đến X km" gồm cả X (ngưỡng thuộc bậc dưới): bisect_left(LIMITS, x) trả về chỉ số nhỏ nhất i sao cho LIMITS[i] >= x, nên x == LIMITS[i] vẫn nằm ở bậc i. Ngược lại, bisect_right đẩy x == LIMITS[i] sang bậc i + 1.

| Quãng đường (km) | tenths | bisect_left (chọn) -> bậc | bisect_right -> bậc |
|---:|---:|---:|---:|
| 1.0 | 10 | 0 (bậc 1) | 1 (bậc 2) |
| 1.1 | 11 | 1 (bậc 2) | 1 (bậc 2) |
| 10.0 | 100 | 1 (bậc 2) | 2 (bậc 3) |
| 10.1 | 101 | 2 (bậc 3) | 2 (bậc 3) |
| 30.0 | 300 | 2 (bậc 3) | 3 (bậc 4) |
| 30.1 | 301 | 3 (bậc 4) | 3 (bậc 4) |

## 4. Cước lũy tiến: giải thuật, chạy tay 12.5 km

- Giải thuật: Duyệt các mốc [0, 10, 100, 300, 10^9]. Với mỗi bậc k, phần quãng đường trong bậc là max(0, min(tenths, mốc_trên) - mốc_dưới), cộng dồn segment  RATES[car][k] // 10.
- Chạy tay chuyến 12.5 km (tenths = 125, xe 4 chỗ):
  - Bậc 1 (0..10): (10 - 0)  12000 // 10 = 12.000đ
  - Bậc 2 (10..100): (100 - 10)  15800 // 10 = 142.200đ
  - Bậc 3 (100..300): (125 - 100)  13600 // 10 = 34.000đ
  - Tổng: 12.000 + 142.200 + 34.000 = 188.200đ (bậc cao nhất có chuyến là bậc 3).
- Vì sao lưu theo 0,1 km thay vì số thực (float): Số thực nhị phân dễ gây sai số biểu diễn (ví dụ 12.55 hoặc phép nhân/chia thập phân) và làm lệch so sánh ngưỡng. Số nguyên theo đơn vị 0,1 km giúp kiểm tra chính xác tối đa 1 chữ số thập phân, so sánh ngưỡng không sai số và tính nhanh.

## 5. Thêm bậc mới; Big-O

- So với chuỗi if ... elif: Khi thêm bậc mới, chỉ cần cập nhật LIMITS và RATES (thay vì sửa/chèn thêm nhiều nhánh điều kiện và dễ gõ sai < / <=).
- Độ phức tạp tra bậc (tier_of): O(log B) với B = len(LIMITS) (ở đây B = 3, thao tác rất nhỏ, đáp ứng tốt 100.000 chuyến trong < 2 giây).