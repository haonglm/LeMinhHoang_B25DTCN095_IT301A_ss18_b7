"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import bisect
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Tự chọn cách lưu lịch; items là các cặp (giờ, mã) đã theo thứ tự khám (dùng khi đổi giải pháp).
        self._items = []
        self._codes = set()
        for time_text, code in items:
            norm_code = check_code(code)
            norm_time = check_time(time_text)
            if norm_code in self._codes:
                raise ValueError(f"Mã hẹn đã có: {norm_code}")
            self._codes.add(norm_code)
            self._items.append((norm_time, norm_code))
        self._sort_all()

    def _sort_all(self):
        # Xếp lại toàn bộ lịch bằng insertion sort (không dùng sort/sorted)
        total = len(self._items)
        for i in range(1, total):
            current = self._items[i]
            j = i - 1
            while j >= 0 and self._items[j] > current:
                self._items[j + 1] = self._items[j]
                j -= 1
            self._items[j + 1] = current

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        norm_code = check_code(code)
        norm_time = check_time(time_text)
        if norm_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {norm_code}")

        entry = (norm_time, norm_code)
        self._codes.add(norm_code)
        self._items.append(entry)
        self._sort_all()
        return self._items.index(entry) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        time_text, code = self._items.pop(0)
        self._codes.discard(code)
        return (time_text, code)

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def __init__(self, items=()):
        self._items = []
        self._codes = set()
        for time_text, code in items:
            norm_code = check_code(code)
            norm_time = check_time(time_text)
            if norm_code in self._codes:
                raise ValueError(f"Mã hẹn đã có: {norm_code}")
            entry = (norm_time, norm_code)
            pos = bisect.bisect_left(self._items, entry)
            self._codes.add(norm_code)
            self._items.insert(pos, entry)

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        norm_code = check_code(code)
        norm_time = check_time(time_text)
        if norm_code in self._codes:
            raise ValueError(f"Mã hẹn đã có: {norm_code}")

        entry = (norm_time, norm_code)
        # Tìm vị trí bằng tìm kiếm nhị phân rồi chèn trực tiếp, không xếp lại cả lịch
        pos = bisect.bisect_left(self._items, entry)
        self._codes.add(norm_code)
        self._items.insert(pos, entry)
        return pos + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    choice = str(which).strip()
    current_items = schedule.snapshot()
    if choice == "1":
        return ScheduleV1(current_items)
    if choice == "2":
        return ScheduleV2(current_items)
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rows = []
    for n in sizes:
        rng_1 = random.Random(7)
        s1 = ScheduleV1()
        t_start_1 = timeit.default_timer()
        for k in range(n):
            code = f"VM{k:04d}"
            time_text = f"{rng_1.randint(7, 16):02d}:{rng_1.randint(0, 59):02d}"
            try:
                s1.add(code, time_text)
            except ValueError:
                pass
        ms_1 = (timeit.default_timer() - t_start_1) * 1000.0

        rng_2 = random.Random(7)
        s2 = ScheduleV2()
        t_start_2 = timeit.default_timer()
        for k in range(n):
            code = f"VM{k:04d}"
            time_text = f"{rng_2.randint(7, 16):02d}:{rng_2.randint(0, 59):02d}"
            try:
                s2.add(code, time_text)
            except ValueError:
                pass
        ms_2 = (timeit.default_timer() - t_start_2) * 1000.0

        rows.append((n, ms_1, ms_2))
    return rows