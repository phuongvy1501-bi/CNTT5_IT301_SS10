# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

Quy tắc: khách VIP được phục vụ trước, nhưng sau `VIP_STREAK` (= 3) khách VIP liên tiếp mà có khách thường đang chờ thì phục vụ **một** khách thường rồi đếm lại. Mỗi loại khách có một hàng `deque` riêng (`vip`, `normal`).

## 1. Input / Output

v là số khách VIP đang chờ, t là số khách thường đang chờ.

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, is_vip=False)` | `code`: `str` (mã khách); `is_vip`: `bool` | `True`: khách được thêm vào cuối hàng VIP (`is_vip=True`) hoặc hàng thường | Bẫy 4, mã đã có trong một trong hai hàng (kể cả gọi lại với loại khác): `False`, hai hàng giữ nguyên. Khách đã được phục vụ rồi thì không còn "đang chờ", thêm lại được (`True`) |
| `serve()` | Không có | `str`: mã khách được phục vụ tiếp theo (khách bị lấy khỏi hàng) | Bẫy 5, cả hai hàng rỗng: `None`. Bẫy 1, chỉ có một loại khách: phục vụ loại đó liên tục (VIP không dừng sau 3 khách). Bẫy 2, sau khách thường: đếm lại từ 0. Bẫy 3, đã phục vụ 3 VIP khi chưa có khách thường: khách thường vừa vào được phục vụ ngay ở lượt sau |
| `waiting()` | Không có | `tuple`: `(v, t)`, số khách VIP và số khách thường đang chờ (không lấy khách ra) | Hai hàng rỗng: `(0, 0)` |
| `serve_all(desk)` | `desk`: `PriorityDesk` | `list[str]`: mã khách theo thứ tự được phục vụ cho tới khi hết hàng (hai hàng rỗng sau đó) | Bẫy 5, rỗng: `[]`. Ví dụ mục 2.4: `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`. 8.000 khách phục vụ trong 1 giây |

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

Ngoài hai hàng `vip` và `normal`, lưu thêm:

- `streak`: số khách VIP đã phục vụ **liên tiếp** kể từ lần phục vụ khách thường gần nhất (tăng 1 sau mỗi khách VIP, về 0 sau mỗi khách thường). Không có thông tin này thì không biết khi nào đến lượt khách thường.
- `_waiting_codes`: tập (`set`) các mã khách đang chờ ở cả hai hàng, để kiểm tra trùng khi `add` trong O(1) thay vì quét cả hai hàng. Mã được thêm khi `add` thành công và xóa khi khách được phục vụ.

Bảng điều kiện chọn hàng trong `serve()`:

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp (`streak`) | Phục vụ |
|---|---|---|---|
| Rỗng | Rỗng | bất kỳ | `None` (không ai để phục vụ) |
| Không rỗng | Rỗng | bất kỳ | Khách VIP đầu hàng; `streak` tăng 1 (bẫy 1, bẫy 3: chuỗi VIP không dừng) |
| Rỗng | Không rỗng | bất kỳ | Khách thường đầu hàng; `streak` về 0 (bẫy 1: chỉ có khách thường) |
| Không rỗng | Không rỗng | nhỏ hơn 3 | Khách VIP đầu hàng; `streak` tăng 1 |
| Không rỗng | Không rỗng | lớn hơn hoặc bằng 3 | Khách thường đầu hàng; `streak` về 0 (đếm lại, bẫy 2) |

Bốn hàng cuối gọn thành một điều kiện: **phục vụ khách thường khi có khách thường và (hết VIP hoặc `streak >= VIP_STREAK`)**, ngược lại phục vụ VIP. So sánh bằng `>=` (không phải `==`) để bẫy 3 đúng: nếu đã phục vụ 3 VIP khi chưa có khách thường thì `streak` đã là 3 (hoặc hơn), khách thường vào sau được phục vụ ngay ở lượt kế.

## 3. Chạy tay ví dụ và bẫy 3

Ký hiệu: hàng viết từ đầu hàng (trái) ra cuối hàng (phải); "trước lượt" là trạng thái trước khi gọi `serve()`.

### Ví dụ mục 2.4: Thường `T1, T2`; VIP `V1..V5`

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp (trước lượt) | Phục vụ | Số VIP liên tiếp (sau lượt) |
|---|---|---|---|---|---|
| 1 | V1, V2, V3, V4, V5 | T1, T2 | 0 (nhỏ hơn 3) | V1 | 1 |
| 2 | V2, V3, V4, V5 | T1, T2 | 1 | V2 | 2 |
| 3 | V3, V4, V5 | T1, T2 | 2 | V3 | 3 |
| 4 | V4, V5 | T1, T2 | 3 (đủ 3, có khách thường) | **T1** | 0 (đếm lại) |
| 5 | V4, V5 | T2 | 0 | V4 | 1 |
| 6 | V5 | T2 | 1 | V5 | 2 |
| 7 | (rỗng) | T2 | 2 | T2 (hết VIP) | 0 |
| 8 | (rỗng) | (rỗng) | 0 | `None` | 0 |

Kết quả `serve_all`: `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']`, đúng ví dụ của đề.

### Bẫy 3: 3 VIP khi chưa có khách thường, rồi khách thường đến muộn

Ban đầu VIP `V1, V2, V3`, hàng thường rỗng. Sau lượt 3, thêm khách thường `T1` và khách VIP `V4`.

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp (trước lượt) | Phục vụ | Số VIP liên tiếp (sau lượt) |
|---|---|---|---|---|---|
| 1 | V1, V2, V3 | (rỗng) | 0 | V1 | 1 |
| 2 | V2, V3 | (rỗng) | 1 | V2 | 2 |
| 3 | V3 | (rỗng) | 2 | V3 | 3 |
| (thêm `T1` và `V4`) | | | | | |
| 4 | V4 | T1 | 3 (đủ 3, vừa có khách thường) | **T1** (ngay lượt sau) | 0 |
| 5 | V4 | (rỗng) | 0 | V4 | 1 |
| 6 | (rỗng) | (rỗng) | 1 | `None` | 1 |

Khách thường vừa vào được phục vụ ngay ở lượt kế tiếp vì `streak` đã là 3, đúng yêu cầu bẫy 3. Kết quả `['T1', 'V4']`.

## 4. Vì sao dùng deque

Lấy khách ở **đầu** hàng là thao tác chính của `serve()`. Với `list`, `pop(0)` phải dịch toàn bộ phần tử còn lại lên một ô để lấp chỗ trống: O(n) mỗi lần. Phục vụ hết n khách bằng `pop(0)` dịch tổng (n - 1) + (n - 2) + ... + 0 = n(n - 1) / 2 tham chiếu; với n = 8.000 khách (đúng bài kiểm tra tải) khoảng 32 triệu. Với `deque`, `append` (thêm cuối) và `popleft` (lấy đầu) đều là **O(1)**, không dịch phần tử nào, nên phục vụ hết n khách chỉ O(n) (đo: 8.000 khách trong khoảng 0,001 giây, trong khi giới hạn là 1 giây). `deque` cũng không cần tự giữ chỉ số đầu hàng như cách "list và con trỏ", vốn không giải phóng ô đã phục vụ.

## 5. Bộ dữ liệu thử

Kết quả mong đợi tính tay trước khi chạy, bằng quy tắc ở mục 2; kết quả chạy thật lấy từ bài làm (khớp hoàn toàn). `T` là khách thường, `V` là khách VIP.

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Ví dụ mục 2.4: thường `T1, T2`; VIP `V1..V5`; `serve_all` | `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']` | `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']` |
| Bẫy 1: chỉ VIP `V1..V7`; chỉ thường `T1..T3`; `serve_all` | `['V1', ..., 'V7']` (không dừng sau 3 VIP); `['T1', 'T2', 'T3']` | `['V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7']`; `['T1', 'T2', 'T3']` |
| Bẫy 2: thường `T1`; VIP `V1..V3`; `serve` 3 lần; thêm VIP `V4..V7` và thường `T2`; `serve_all` | 3 lần đầu `V1, V2, V3`; sau `T1` đếm lại: `['T1', 'V4', 'V5', 'V6', 'T2', 'V7']` | `['V1', 'V2', 'V3']`; `['T1', 'V4', 'V5', 'V6', 'T2', 'V7']` |
| Bẫy 3: VIP `V1..V3`, hàng thường rỗng; `serve` 3 lần; thêm thường `T1` và VIP `V4`; `serve_all` | `['V1', 'V2', 'V3']` rồi `['T1', 'V4']` (khách thường được phục vụ ngay lượt sau) | `['V1', 'V2', 'V3']`; `['T1', 'V4']` |
| Bẫy 4: thường `T1`, VIP `V1`; `add("T1")`, `add("T1", is_vip=True)`, `add("V1")`; `waiting()` | `False`, `False`, `False`, `(1, 1)` (hàng giữ nguyên, kể cả đổi loại) | `False`, `False`, `False`, `(1, 1)` |
| Bẫy 5: hàng rỗng; `serve()`, `waiting()`, `serve_all` | `None`, `(0, 0)`, `[]` | `None`, `(0, 0)`, `[]` |
| Bẫy 5: VIP `V1, V2`, `serve_all`; sau đó thêm VIP `V3, V4` và thường `T9`; `serve_all` | `['V1', 'V2']`; `streak` còn 2 nên: `V3` (streak 3), `T9`, `V4`: `['V3', 'T9', 'V4']` | `['V1', 'V2']`; `['V3', 'T9', 'V4']` |
| Bẫy 5: 2.000 khách thường `T0..T1999` + 6.000 VIP `V0..V5999`; `serve_all` | 8.000 khách; 5 khách đầu `['V0', 'V1', 'V2', 'T0', 'V3']`; khách cuối `T1999`; dưới 1 giây | 8.000 khách; đúng thứ tự; khoảng 0,001 giây |
| Kịch bản chạy thử (`python cskh_uu_tien.py`) | 3 dòng như mục 3 của đề | Khớp từng chữ; `pytest` xanh cả 8 test |

## 6. Độ phức tạp

v là số khách VIP, t là số khách thường đang chờ.

| Hàm | Thời gian | Lý do |
|---|---|---|
| `add` (gồm kiểm tra trùng) | O(1) trung bình | Kiểm tra trùng bằng `set` O(1) và `append` O(1). Nếu kiểm tra bằng `code in deque` thì phải quét cả hai hàng: O(v + t) mỗi lần thêm |
| `serve` | O(1) | Một lần chọn hàng, một lần `popleft`, cập nhật `streak` và tập mã |
| `waiting` | O(1) | Hai lần `len` |
| `serve_all` | O(v + t) | Gọi `serve` đúng v + t lần (cộng một lần cuối trả `None`), mỗi lần O(1) |

Bộ nhớ phụ: O(v + t) cho tập mã `_waiting_codes`.

## 7. Nếu đổi quy tắc thành "5 VIP rồi 2 khách thường"

Với quy tắc **hiện tại** (một khách thường sau mỗi chuỗi VIP), đổi "3 VIP" thành "5 VIP" chỉ cần sửa **hằng số `VIP_STREAK` từ 3 lên 5**: logic trong `serve()` dùng `self.streak >= VIP_STREAK` nên không phải sửa gì. Đó là lý do dùng hằng số có tên thay vì viết thẳng số 3 trong điều kiện.

Nhưng "5 VIP rồi **2** khách thường" là thay đổi **cấu trúc** của quy tắc, phải sửa ba chỗ:

1. Thêm hằng số `NORMAL_BATCH = 2`, số khách thường liên tiếp mỗi lần "đến lượt".
2. Thêm một thuộc tính đếm số khách thường đã phục vụ trong đợt này (thay vì chỉ `streak` đếm VIP), và `streak` chỉ về 0 khi đã đủ `NORMAL_BATCH` khách thường (hoặc hết khách thường).
3. Sửa điều kiện trong `serve()`: đang ở "đợt khách thường" (đã đủ `VIP_STREAK` VIP và chưa đủ `NORMAL_BATCH` khách thường) thì lấy khách thường nếu còn, ngược lại lấy VIP.

Cách để về sau chỉ đổi con số mà không sửa logic: viết `serve()` theo **hai hằng số** `VIP_STREAK` và `NORMAL_BATCH` ngay từ đầu (chu kỳ gồm `VIP_STREAK` lượt VIP rồi `NORMAL_BATCH` lượt thường, mỗi lượt lấy từ hàng tương ứng, hàng rỗng thì lấy từ hàng còn lại). Khi đó "3 VIP, 1 thường" là `VIP_STREAK = 3, NORMAL_BATCH = 1` và "5 VIP, 2 thường" chỉ là đổi hai hằng số. Bài này chỉ cài đúng quy tắc "3 VIP rồi 1 thường" nên giữ một hằng số và một bộ đếm.
