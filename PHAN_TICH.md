# Phân tích và thiết kế: sao kê BIDV

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem sao kê | Không cần nhập | Danh sách giao dịch gồm ngày, mã, số tiền, nội dung | Không có |
| Thêm giao dịch | Ngày (str), số tiền (str), nội dung (str) | Đã thêm GDxxxx ở vị trí i | Ngày sai định dạng; số tiền không phải số nguyên, bằng 0 hoặc vượt giới hạn; nội dung không đủ 1–30 ký tự |
| Tra theo khoảng ngày | Ngày bắt đầu (str), ngày kết thúc (str) | Danh sách giao dịch trong khoảng ngày và thống kê tiền vào, tiền ra | Ngày sai định dạng; khoảng ngày không hợp lệ |
| Đo so sánh | sizes (tuple), queries (int) | Bảng thời gian duyệt tuần tự và dùng bisect (ms) | Không có nếu tham số hợp lệ |
| Thoát | Lựa chọn menu (str) | Thông báo kết thúc chương trình | Lựa chọn không hợp lệ |

## 2. Luồng chương trình

**Bước 1: Khởi tạo dữ liệu**

- `make_rows()` tạo danh sách giao dịch ban đầu.
- `Statement(make_rows())` khởi tạo đối tượng quản lý sao kê.
- `rows` lưu thông tin giao dịch.
- `dates` lưu riêng ngày giao dịch để tìm kiếm nhanh.
- `next_no` quản lý mã giao dịch tiếp theo.

**Bước 2: Hiển thị menu**

Người dùng chọn một trong năm chức năng:

- Chức năng 1: Gọi `show_rows(bank.rows)` để xem toàn bộ sao kê.
- Chức năng 2: Nhập thông tin và gọi `bank.add()` để thêm giao dịch.
- Chức năng 3: Gọi `bank.period()` để lấy giao dịch trong khoảng ngày, sau đó gọi `bank.summary()` để thống kê.
- Chức năng 4: Gọi `benchmark()` để so sánh tốc độ hai cách tìm kiếm.
- Chức năng 5: Kết thúc chương trình.

**Bước 3: Xử lý thêm giao dịch**

1. Kiểm tra ngày bằng `check_date()`.
2. Chuyển số tiền thành số nguyên và kiểm tra giới hạn.
3. Kiểm tra nội dung từ 1 đến 30 ký tự.
4. Tạo mã giao dịch mới.
5. Dùng `bisect_right()` tìm vị trí chèn.
6. Chèn giao dịch vào `rows` và ngày vào `dates`.
7. Tăng mã giao dịch tiếp theo.

**Bước 4: Tra cứu và thống kê**

1. `bounds()` dùng `bisect_left()` và `bisect_right()` tìm hai vị trí giới hạn.
2. `period()` lấy danh sách giao dịch bằng các vị trí đó.
3. `summary()` đếm số giao dịch, tính tổng tiền vào và tiền ra.

**Bước 5: Đo hiệu năng**

1. Tạo các khoảng ngày truy vấn ngẫu nhiên.
2. Tạo dữ liệu với 20.000, 40.000 và 80.000 giao dịch.
3. Đo thời gian bằng `period_scan()`.
4. Đo thời gian bằng `bank.period()`.
5. Đổi kết quả sang mili giây và in thành bảng.

## 3. Chọn bisect_left / bisect_right; bảng hai mốc

Sử dụng hai hàm vì cần tìm khoảng giao dịch có ngày bắt đầu và ngày kết thúc đều được tính.

- `bisect_left(dates, start)`: tìm vị trí đầu tiên có ngày lớn hơn hoặc bằng ngày bắt đầu.
- `bisect_right(dates, end)`: tìm vị trí ngay sau phần tử cuối cùng có ngày nhỏ hơn hoặc bằng ngày kết thúc.

Ví dụ:

Danh sách ngày:

```python
dates = [
    "2026-12-01",
    "2026-12-03",
    "2026-12-03",
    "2026-12-05",
    "2026-12-08"
]
```

Tra từ `2026-12-03` đến `2026-12-05`.

| Index | Ngày | Ý nghĩa |
|---|---|---|
| 0 | 2026-12-01 | Trước khoảng tra cứu |
| 1 | 2026-12-03 | Vị trí bắt đầu (left) |
| 2 | 2026-12-03 | Giao dịch cùng ngày |
| 3 | 2026-12-05 | Ngày kết thúc |
| 4 | 2026-12-08 | Vị trí kết thúc (right), không lấy |

Kết quả:

```python
left = 1
right = 4

rows[left:right]
```

Lấy được các giao dịch tại index 1, 2, 3.

**Lý do chọn:**

- Dùng `bisect_left()` cho ngày bắt đầu để không bỏ sót giao dịch trùng ngày.
- Dùng `bisect_right()` cho ngày kết thúc để lấy hết giao dịch trùng ngày.
- Kết hợp hai vị trí giúp sử dụng cú pháp cắt list `[left:right]`.

## 4. List dates song song

Trong `Statement`, sử dụng hai list song song:

- `rows`: lưu đầy đủ thông tin giao dịch.
- `dates`: chỉ lưu ngày giao dịch tương ứng.

Ví dụ:

```python
rows = [
    ("2026-12-01", "GD0001", 15000000, "Nhận lương"),
    ("2026-12-03", "GD0002", -500000, "Ăn uống"),
    ("2026-12-05", "GD0003", 2000000, "Thưởng")
]

dates = [
    "2026-12-01",
    "2026-12-03",
    "2026-12-05"
]
```

Quan hệ:

```python
dates[i] == rows[i][0]
```

**Lợi ích:**

- Không cần duyệt toàn bộ `rows` để tìm ngày.
- Có thể sử dụng `bisect_left()` và `bisect_right()` trực tiếp trên `dates`.
- Khi thêm giao dịch, phải chèn vào cả hai list tại cùng một vị trí để giữ dữ liệu đồng bộ.

**Độ phức tạp:**

- Tìm vị trí bằng bisect: O(log n).
- Chèn vào list Python: O(n) do có thể phải dịch chuyển phần tử.
- Hai list cần được duy trì cùng thứ tự.

## 5. Số đo và Big-O

### 5.1. Kết quả đo thực nghiệm

| Số giao dịch (n) | Duyệt cả sổ (ms) | Bisect (ms) |
|---:|---:|---:|
| 20.000 | 229.10 | 0.47 |
| 40.000 | 501.80 | 0.44 |
| 80.000 | 1108.50 | 0.76 |

Nhận xét:

- Khi số lượng giao dịch tăng, thời gian duyệt tuần tự tăng đáng kể.
- Cách dùng bisect có thời gian tra cứu thấp hơn nhiều.
- Bisect tìm vị trí trong danh sách đã sắp xếp bằng tìm kiếm nhị phân, nên không cần kiểm tra từng giao dịch.
- Kết quả thực tế có thể thay đổi tùy máy tính và môi trường chạy.

### 5.2. Phân tích Big-O

| Chức năng | Độ phức tạp | Giải thích |
|---|---|---|
| Khởi tạo `Statement` | O(n) | Tạo list rows và dates |
| `add()` | O(n) | Tìm vị trí O(log n), nhưng chèn list O(n) |
| `bounds()` | O(log n) | Hai lần tìm kiếm nhị phân |
| `period()` | O(log n + k) | Tìm vị trí và lấy k giao dịch |
| `summary()` | O(log n + k) | Lấy k giao dịch và duyệt để thống kê |
| `period_scan()` | O(n) | Duyệt toàn bộ danh sách |
| `benchmark()` | Phụ thuộc n và số truy vấn | Đo hai phương pháp trên nhiều kích thước dữ liệu |

Trong đó:
- `n`: tổng số giao dịch.
- `k`: số giao dịch nằm trong khoảng ngày cần tra cứu.

### 5.3. Kết luận

Sử dụng hai list `rows` và `dates` kết hợp với `bisect` giúp cải thiện đáng kể tốc độ tra cứu sao kê theo khoảng ngày.

Cách duyệt tuần tự có độ phức tạp O(n), trong khi tìm vị trí bằng bisect chỉ cần O(log n). Khi lấy kết quả, độ phức tạp là O(log n + k).

## Thông tin môi trường đo

- Phiên bản Python: Python 3.14
- Máy đo: Windows, chạy bằng VS Code
- Số khoảng truy vấn: 200
- Seed ngẫu nhiên: 20
- Kích thước dữ liệu: 20.000, 40.000, 80.000 giao dịch