"""Giải nén chuỗi lệnh di chuyển cho robot xếp hàng trong kho Tiki."""


INVALID_MESSAGE = "Chuỗi lệnh không hợp lệ"
MOVES = "LRUD"
DIGITS = "0123456789"
MAX_SHOWN = 12


def parse_count(number_text):
    """Số lần lặp từ chuỗi chữ số; bằng 0 hoặc quá lớn không đổi được sang số thì báo không hợp lệ."""
    try:
        count = int(number_text)
    except ValueError:
        # Chuỗi quá nhiều chữ số: Python từ chối đổi sang số, coi là chuỗi lệnh sai
        raise ValueError(INVALID_MESSAGE)
    if count == 0:
        raise ValueError(INVALID_MESSAGE)
    return count


def decode_v1(commands):
    """Chuỗi lệnh đầy đủ sau khi giải nén; k[...] nghĩa là lặp k lần phần trong ngoặc; sai cú pháp báo ValueError("Chuỗi lệnh không hợp lệ").

    Giải pháp 1: ĐỆ QUY. Mỗi cặp ngoặc là một lời gọi con: parse(index) đọc từ vị trí index tới khi gặp "]" hoặc hết chuỗi,
    gặp "số[" thì gọi parse cho phần trong ngoặc rồi nhân kết quả với số. Thời gian O(độ dài chuỗi lệnh + độ dài kết quả);
    bộ nhớ phụ O(độ sâu lồng) cho ngăn xếp lời gọi, nên chuỗi lồng quá khoảng 1.000 tầng sẽ báo RecursionError.
    """
    length = len(commands)

    def parse(index):
        # Trả về (chuỗi đã giải nén của đoạn bắt đầu ở index, vị trí dừng); dừng ở "]" (không đọc "]") hoặc ở cuối chuỗi
        parts = []
        while index < length:
            char = commands[index]
            if char in MOVES:
                parts.append(char)
                index += 1
            elif char in DIGITS:
                # Đọc cả dãy chữ số: số lần lặp có thể nhiều chữ số
                end = index
                while end < length and commands[end] in DIGITS:
                    end += 1
                count = parse_count(commands[index:end])
                # Sau số phải là "[": số không có ngoặc đi kèm là sai
                if end >= length or commands[end] != "[":
                    raise ValueError(INVALID_MESSAGE)
                inner, index = parse(end + 1)
                # Phần trong ngoặc phải kết thúc bằng "]": thiếu "]" (hết chuỗi) là sai
                if index >= length or commands[index] != "]":
                    raise ValueError(INVALID_MESSAGE)
                parts.append(inner * count)
                index += 1
            elif char == "]":
                return "".join(parts), index
            else:
                # "[" không có số đứng trước, hoặc ký tự lạ
                raise ValueError(INVALID_MESSAGE)
        return "".join(parts), index

    text, stop = parse(0)
    # Còn dừng giữa chừng nghĩa là gặp "]" thừa
    if stop != length:
        raise ValueError(INVALID_MESSAGE)
    return text


def decode_v2(commands):
    """Cùng kết quả với decode_v1, cài theo giải pháp thứ hai.

    Giải pháp 2: NGĂN XẾP TỰ QUẢN LÝ, một lượt duyệt, không đệ quy. Gặp "số[" thì cất đoạn đang xây dở cùng số lần lặp vào
    ngăn xếp rồi bắt đầu đoạn mới; gặp "]" thì lấy đoạn trên ngăn xếp, ghép đoạn vừa xây nhân số lần lặp vào cuối nó.
    Thời gian O(độ dài chuỗi lệnh + độ dài kết quả); bộ nhớ phụ O(độ sâu lồng) nằm trong list nên không bị giới hạn
    đệ quy, chịu được chuỗi lồng hàng nghìn tầng.
    """
    stack = []          # mỗi phần tử là (các mảnh của đoạn đang xây dở bên ngoài, số lần lặp của ngoặc đang mở)
    current = []        # các mảnh đã giải nén của đoạn hiện tại
    number_text = ""    # dãy chữ số đang đọc, chờ "["
    for char in commands:
        if char in DIGITS:
            number_text += char
        elif char == "[":
            # "[" phải có số đứng ngay trước
            if number_text == "":
                raise ValueError(INVALID_MESSAGE)
            stack.append((current, parse_count(number_text)))
            current = []
            number_text = ""
        elif char in MOVES:
            # Số đứng trước một lệnh (không có "[") là sai
            if number_text != "":
                raise ValueError(INVALID_MESSAGE)
            current.append(char)
        elif char == "]":
            # "]" thừa (ngăn xếp rỗng) hoặc số đứng ngay trước "]" đều sai
            if number_text != "" or not stack:
                raise ValueError(INVALID_MESSAGE)
            outer, count = stack.pop()
            outer.append("".join(current) * count)
            current = outer
        else:
            raise ValueError(INVALID_MESSAGE)
    # Số còn dở ở cuối, hoặc còn "[" chưa đóng
    if number_text != "" or stack:
        raise ValueError(INVALID_MESSAGE)
    return "".join(current)


def route_message(commands):
    """Thông báo cho bảng điều khiển robot, dùng giải pháp đã chọn."""
    # Dùng decode_v2 (ngăn xếp tự quản lý): chịu được chuỗi lồng 3.000 tầng, không bao giờ báo RecursionError
    try:
        steps = decode_v2(commands)
    except ValueError:
        return "Từ chối: " + INVALID_MESSAGE
    if len(steps) > MAX_SHOWN:
        return str(len(steps)) + " bước: " + steps[:MAX_SHOWN] + "..."
    return str(len(steps)) + " bước: " + steps


if __name__ == "__main__":
    for cmd in ("3[R]U", "2[L3[R]]D", "10[U]", "R2[]L", "3[R", "2]R", "0[R]", "2[x]"):
        print(f"{cmd!r:12} -> {route_message(cmd)}")
    print("Lồng 3.000 tầng:", route_message("1[" * 3000 + "R" + "]" * 3000))
