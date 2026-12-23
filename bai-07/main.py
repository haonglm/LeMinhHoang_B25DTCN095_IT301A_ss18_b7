"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import ScheduleV1, ScheduleV2, make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def _current_solution_number(schedule):
    return 1 if isinstance(schedule, ScheduleV1) and not isinstance(schedule, ScheduleV2) else 2


def _xem_lich(schedule):
    items = schedule.snapshot()
    if not items:
        print("Không còn lịch hẹn")
        return
    for idx, (time_text, code) in enumerate(items, start=1):
        print(f"{idx}. {time_text} | {code}")


def _them_lich(schedule):
    code = input("Mã hẹn: ")
    time_text = input("Giờ khám (HH:MM): ")
    try:
        pos = schedule.add(code, time_text)
        print(f"Đã thêm, đứng thứ {pos} trong lịch")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _goi_benh_nhan(schedule):
    try:
        time_text, code = schedule.pop_next()
        print(f"Mời bệnh nhân {code} (hẹn {time_text})")
    except ValueError as err:
        print(f"Lỗi: {err}")


def _chon_giai_phap(schedule):
    print("1. Giải pháp 1 (thêm cuối rồi xếp lại)")
    print("2. Giải pháp 2 (chèn đúng vị trí bằng tìm kiếm nhị phân)")
    which = input("Chọn giải pháp (1-2): ").strip()
    try:
        new_schedule = switch(schedule, which)
        sol_num = _current_solution_number(new_schedule)
        print(f"Đang dùng giải pháp {sol_num}")
        return new_schedule
    except ValueError as err:
        print(f"Lỗi: {err}")
        return schedule


def _do_so_sanh():
    rows = benchmark((100, 200, 400))
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms_1, ms_2 in rows:
        print(f"{n} | {ms_1:.1f} | {ms_2:.1f}")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule(ScheduleV2)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            _xem_lich(schedule)
        elif choice == "2":
            _them_lich(schedule)
        elif choice == "3":
            _goi_benh_nhan(schedule)
        elif choice == "4":
            schedule = _chon_giai_phap(schedule)
        elif choice == "5":
            _do_so_sanh()
        elif choice == "6":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()