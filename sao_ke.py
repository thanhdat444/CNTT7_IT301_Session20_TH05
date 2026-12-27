"""Sao kê tài khoản BIDV theo ngày: sổ giao dịch luôn xếp theo ngày; tra khoảng ngày bằng bisect; đo so với cách duyệt cả sổ."""
from bisect import bisect_left, bisect_right
import random
import timeit


def make_rows():
    """Có sẵn. Dữ liệu mẫu: list (ngày, mã, số tiền, nội dung) xếp theo ngày; cùng ngày theo thứ tự phát sinh."""
    return [("2026-12-01", "GD0001", 15000000, "Nhận lương"), ("2026-12-01", "GD0002", -350000, "Thanh toán điện"),
            ("2026-12-03", "GD0003", -1200000, "Chuyển khoản"), ("2026-12-05", "GD0004", -89000, "Mua sắm online"),
            ("2026-12-05", "GD0005", 2000000, "Nhận chuyển khoản"), ("2026-12-05", "GD0006", -45000, "Cà phê"),
            ("2026-12-08", "GD0007", -5000000, "Gửi tiết kiệm"), ("2026-12-10", "GD0008", -150000, "Nạp điện thoại")]


def money(value):
    """Có sẵn. -350000 -> "-350.000đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def check_date(text):
    """Có sẵn. Ngày dạng YYYY-MM-DD (tháng 01-12, ngày 01-31); trả chuỗi đã bỏ khoảng trắng."""
    t = text.strip()
    p = t.split("-")
    if len(t) != 10 or len(p) != 3 or not all(x.isdigit() for x in p) or len(p[0]) != 4 \
            or not 1 <= int(p[1]) <= 12 or not 1 <= int(p[2]) <= 31:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    return t


def period_scan(rows, start, end):
    """Có sẵn. Bản cũ: duyệt cả sổ, trả các giao dịch có start <= ngày <= end."""
    return [r for r in rows if start <= r[0] <= end]


class Statement:
    """Sổ giao dịch luôn xếp theo ngày; dates là list ngày song song với rows (dates[i] == rows[i][0])."""

    def __init__(self, rows=()):
        self.rows = list(rows)
        self.dates = [r[0] for r in self.rows]
        self.next_no = len(self.rows) + 1

    def add(self, date_text, amount_text, note):
        """Thêm giao dịch; cùng ngày thì đứng sau các giao dịch đã có của ngày đó. Trả (mã mới, vị trí đã chèn)."""
        try:
            amount = int(amount_text)
        except ValueError:
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")

        if (amount == 0 or not (-500000000 <= amount <= 500000000)):
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")

        date_text = check_date(date_text)

        if not isinstance(note, str) or not (1 <= len(note.strip()) <= 30):
            raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")

        code = f"GD{self.next_no:04d}"

        index = bisect_right(self.dates, date_text)

        row = (date_text, code, amount, note.strip())

        self.rows.insert(index, row)
        self.dates.insert(index, date_text)
        self.next_no += 1

        return code, index


    def bounds(self, start_text, end_text):
        """Trả (vị trí đầu, vị trí sau cuối) của khoảng ngày [start, end] (gồm cả hai đầu). Dùng bisect, không vòng lặp."""
        start = check_date(start_text)
        end = check_date(end_text)

        if (start > end):
            raise ValueError(f"Khoảng ngày không hợp lệ: {start} - {end}")

        left = bisect_left(self.dates, start)
        right = bisect_right(self.dates, end)

        return left, right
    

    def period(self, start_text, end_text):
        """Các giao dịch trong khoảng ngày (list MỚI)."""
        result = []

        left, right = self.bounds(start_text, end_text)

        for i in range(left, right):
            result.append(self.rows[i])

        return result

    def summary(self, start_text, end_text):
        """Trả (số giao dịch, tổng tiền vào, tổng tiền ra) trong khoảng ngày; tiền ra là số âm."""

        rows = self.period(start_text, end_text)

        count = len(rows)
        incoming = 0
        outgoing = 0

        for row in rows:
            amount = row[2]

            if (amount > 0):
                incoming += amount
            elif amount < 0:
                outgoing += amount

        return count, incoming, outgoing


def fake_rows(rng, count):
    """Có sẵn. Sổ giả: count giao dịch trong năm 2026, xếp theo ngày."""
    days = sorted("2026-%02d-%02d" % (rng.randint(1, 12), rng.randint(1, 28)) for _ in range(count))
    return [(d, "GD%06d" % k, rng.choice((-1, 1)) * rng.randint(1, 500) * 1000, "x") for k, d in enumerate(days)]


def benchmark(sizes=(20000, 40000, 80000), queries=200):
    """Mỗi n một dòng (n, ms duyệt cả sổ, ms bisect) cho cùng queries khoảng ngày ngẫu nhiên; hạt giống 20."""

    rng = random.Random(20)

    # Tạo các khoảng ngày cần tra cứu
    query_ranges = []

    for _ in range(queries):
        day1 = rng.randint(1, 28)
        day2 = rng.randint(1, 28)

        start = f"2026-12-{min(day1, day2):02d}"
        end = f"2026-12-{max(day1, day2):02d}"

        query_ranges.append((start, end))

    results = []

    for n in sizes:
        rows = fake_rows(rng, n)
        bank = Statement(rows)

        # Đo cách duyệt tuần tự
        scan_time = timeit.timeit(
            lambda: [
                period_scan(rows, start, end)
                for start, end in query_ranges
            ],
            number=1
        )

        # Đo cách dùng bisect
        bisect_time = timeit.timeit(
            lambda: [
                bank.period(start, end)
                for start, end in query_ranges
            ],
            number=1
        )

        results.append((n, scan_time, bisect_time))

    return results
