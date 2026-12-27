"""Chương trình menu dòng lệnh sao kê BIDV. Chạy: python main.py"""
from sao_ke import Statement, make_rows, money, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== BIDV - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê")
    print("2. Thêm giao dịch")
    print("3. Tra giao dịch theo khoảng ngày")
    print("4. Đo so sánh hai cách tra")
    print("5. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "2026-12-01 | GD0001 | 15.000.000đ | Nhận lương"."""
    for date, code, amount, note in rows:
        print("%s | %s | %s | %s" % (date, code, money(amount), note))

def add_row(row):
    date = input("Ngày (YYYY-MM-DD): ")
    money = input("Số tiền (âm là tiền ra): ")
    note = input("Nội dung: ")

    try:
        code, index = row.add(date, money, note)

        print(f"Đã thêm {code} ở vị trí {index}")

    except ValueError as e:
        print(f"Lỗi: {e}")

def search_row(row = Statement(make_rows())):
    start = input("Từ ngày (YYYY-MM-DD): ")
    end = input("Đến ngày (YYYY-MM-DD): ")

    try:
        rows = row.period(start, end)

        show_rows(rows)

        count, incoming, outgoing = row.summary(start, end)

        print(f"Số giao dịch: {count}")
        print(f"Tổng tiền vào: {money(incoming)}")
        print(f"Tổng tiền ra: {money(outgoing)}")

    except ValueError as e:
        print(f"Lỗi: {e}")

def show_benchmark():
    results = benchmark()

    print("\nn | duyệt cả sổ (ms) | bisect (ms)")

    for n, scan_time, bisect_time in results:
        print(f"{n} | {scan_time * 1000:.2f} | {bisect_time * 1000:.2f}")

def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    bank = Statement(make_rows())

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                show_rows(bank.rows)
            case "2":
                add_row(bank)
            case "3":
                search_row(bank)
            case "4":
                show_benchmark()
            case "5":
                print("Cảm ơn vì đã dùng chương trình!!")
                break
            case _:
                print("Lỗi: Lựa chọn của bạn không hợp lệ!!!")


if __name__ == "__main__":
    main()
