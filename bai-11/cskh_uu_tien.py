"""Hàng chờ chăm sóc khách hàng Tiki có ưu tiên khách TikiNOW (VIP) nhưng không bỏ quên khách thường."""


from collections import deque

VIP_STREAK = 3


class PriorityDesk:
    """Hai hàng chờ: khách VIP (TikiNOW) và khách thường; VIP được phục vụ trước, nhưng sau 3 khách VIP liên tiếp mà có khách thường đang chờ thì phục vụ một khách thường."""

    def __init__(self):
        self.vip = deque()
        self.normal = deque()
        # Số khách VIP đã được phục vụ liên tiếp kể từ lần phục vụ khách thường gần nhất (đếm lại từ 0 sau mỗi khách thường)
        self.streak = 0
        # Tập mã khách đang chờ ở cả hai hàng: kiểm tra trùng O(1) thay vì quét cả hai hàng (O(v + t)) mỗi lần add
        self._waiting_codes = set()

    def add(self, code, is_vip=False):
        """Thêm khách vào cuối hàng tương ứng; mã đã có trong một trong hai hàng thì trả False."""
        # Mã đã có (ở hàng nào cũng vậy, kể cả đổi loại) thì giữ chỗ cũ, không thêm
        if code in self._waiting_codes:
            return False
        if is_vip:
            self.vip.append(code)
        else:
            self.normal.append(code)
        self._waiting_codes.add(code)
        return True

    def serve(self):
        """Mã khách được phục vụ tiếp theo theo quy tắc ưu tiên; cả hai hàng rỗng trả None."""
        if not self.vip and not self.normal:
            return None
        # Phục vụ khách thường khi: có khách thường và (hết VIP, hoặc đã đủ VIP_STREAK khách VIP liên tiếp)
        if self.normal and (not self.vip or self.streak >= VIP_STREAK):
            code = self.normal.popleft()      # popleft O(1): không dịch phần tử như list.pop(0)
            self.streak = 0                   # sau một khách thường, đếm lại chuỗi VIP từ 0
        else:
            code = self.vip.popleft()
            self.streak += 1
        self._waiting_codes.discard(code)     # khách đã được phục vụ thì không còn "đang chờ", gọi lại được
        return code

    def waiting(self):
        """Bộ (số khách VIP đang chờ, số khách thường đang chờ)."""
        return len(self.vip), len(self.normal)


def serve_all(desk):
    """List mã khách theo thứ tự được phục vụ cho tới khi hết hàng."""
    order = []
    code = desk.serve()
    # serve trả None khi cả hai hàng rỗng; mỗi lượt lấy một khách nên vòng lặp chạy đúng v + t lần
    while code is not None:
        order.append(code)
        code = desk.serve()
    return order


if __name__ == "__main__":
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    print("Thêm trùng V2:", desk.add("V2", is_vip=True), "| đang chờ (VIP, thường):", desk.waiting())
    print("Thứ tự phục vụ:", serve_all(desk))
    only_vip = PriorityDesk()
    for k in range(5):
        only_vip.add(f"V{k}", is_vip=True)
    print("Chỉ có VIP:", serve_all(only_vip))
