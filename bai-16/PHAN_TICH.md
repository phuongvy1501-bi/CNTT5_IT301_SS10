# Phân tích và thiết kế: giải nén chuỗi lệnh robot

Chuỗi lệnh gồm `L`, `R`, `U`, `D`, chữ số và hai dấu ngoặc vuông; `k[...]` lặp k lần phần trong ngoặc (k là số nguyên dương, có thể nhiều chữ số, có thể lồng nhau). Chuỗi sai cú pháp bị từ chối bằng `ValueError("Chuỗi lệnh không hợp lệ")`. Trong bài này, n là độ dài chuỗi lệnh nén, m là độ dài chuỗi sau khi giải nén, d là độ sâu lồng.

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `decode_v1(commands)` | `commands`: `str` | `str`: chuỗi lệnh đầy đủ, ví dụ `"3[R]U"` cho `"RRRU"`, `"2[L3[R]]D"` cho `"LRRRLRRRD"`, `"10[U]"` cho `"UUUUUUUUUU"` | Bẫy 1: `"R2[]L"` cho `"RL"`; chuỗi rỗng cho chuỗi rỗng; số nhiều chữ số (`10[U]`) đúng. Bẫy 2, 3, 4: ném `ValueError("Chuỗi lệnh không hợp lệ")` với `"3[R"`, `"2]R"`, `"R]["`, `"[R]"`, `"0[R]"`, `"3R"`, `"2[R]3"`, `"2[x]"`. Bẫy 5: lồng từ khoảng 1.000 tầng trở lên ném `RecursionError` (chỉ `decode_v1`, xem mục 4) |
| `decode_v2(commands)` | `commands`: `str` | như `decode_v1` | Như `decode_v1` ở các bẫy 1 đến 4 (hai hàm cho cùng kết quả, kể cả khi từ chối). Bẫy 5: lồng 3.000 tầng cho `"R"`, không báo `RecursionError` (thử đến 100.000 tầng vẫn chạy) |
| `route_message(commands)` | `commands`: `str` | `str`: `"9 bước: LRRRLRRRD"`; dài quá 12 bước thì chỉ in 12 bước đầu và `...`: `"20 bước: RRRRRRRRRRRR..."` | Sai cú pháp: `"Từ chối: Chuỗi lệnh không hợp lệ"`. Bẫy 5, lồng 3.000 tầng: `"1 bước: R"` trong chưa đến 0,1 giây. Chuỗi rỗng: `"0 bước: "` |

Ghi chú quy ước: số lặp có số 0 đứng đầu (`01[R]`) tính theo giá trị (bằng 1) và hợp lệ; số lặp là `0` bị từ chối; dãy chữ số dài quá giới hạn đổi sang số của Python (hơn 4.300 chữ số) cũng bị từ chối bằng cùng thông báo. Không dùng `eval` và `re`.

## 2. Giải pháp 1: đệ quy

**Ý tưởng.** Mỗi cặp ngoặc là một bài toán con cùng dạng với cả chuỗi. Hàm `parse(index)` đọc từ vị trí `index` cho tới khi gặp `]` (hoặc hết chuỗi) và trả về chuỗi đã giải nén của đoạn đó cùng vị trí dừng; gặp `số[` thì gọi chính nó cho phần trong ngoặc, kiểm tra tiếp theo là `]`, rồi nhân kết quả với số. Cấu trúc lồng nhau được "cất" trong ngăn xếp lời gọi hàm của Python.

**Minh họa trên `2[L3[R]]D`.** `parse(0)` gặp `2[` thì gọi `parse(2)`; `parse(2)` đọc `L`, gặp `3[` thì gọi `parse(5)`; `parse(5)` đọc `R`, gặp `]` thì trả `("R", 6)`; `parse(2)` nhân `"R" * 3 = "RRR"`, ghép thành `"LRRR"`, gặp `]` thì trả `("LRRR", 7)`; `parse(0)` nhân `"LRRR" * 2 = "LRRRLRRR"`, đọc `D`, hết chuỗi, trả `"LRRRLRRRD"`.

```text
decode_v1(commands):
    parse(index):
        parts = []
        trong khi index < độ dài:
            ch = commands[index]
            nếu ch là L, R, U, D: thêm ch vào parts; index += 1
            nếu ch là chữ số:
                đọc cả dãy chữ số thành k; k = 0 hoặc không đổi được sang số thì lỗi
                nếu sau dãy chữ số không phải "[": lỗi
                inner, index = parse(vị trí sau "[")
                nếu index đã hết chuỗi hoặc commands[index] khác "]": lỗi    # thiếu "]"
                thêm inner * k vào parts; index += 1
            nếu ch là "]": trả về (nối parts, index)                       # không đọc "]"
            ngược lại ("[" không có số, ký tự lạ): lỗi
        trả về (nối parts, index)
    text, stop = parse(0)
    nếu stop khác độ dài chuỗi: lỗi                                      # "]" thừa
    trả về text
```

## 3. Giải pháp 2: ngăn xếp tự quản lý (lặp)

**Ý tưởng.** Duyệt chuỗi một lượt từ trái sang phải, tự dùng một `list` làm ngăn xếp thay cho ngăn xếp lời gọi. Gặp `số[` thì cất vào ngăn xếp đoạn đang xây dở cùng số lần lặp rồi bắt đầu đoạn mới (rỗng); gặp `]` thì lấy đoạn xây dở khỏi ngăn xếp, ghép (đoạn vừa xây nhân số lần lặp) vào cuối nó và coi đó là đoạn hiện tại. Cuối chuỗi, ngăn xếp phải rỗng và không còn số đang đọc dở.

**Minh họa trên `2[L3[R]]D`.** `2` rồi `[`: đẩy (đoạn hiện tại rỗng, 2), đoạn mới rỗng. `L`: đoạn hiện tại `["L"]`. `3` rồi `[`: đẩy (`["L"]`, 3), đoạn mới rỗng. `R`: `["R"]`. `]`: lấy (`["L"]`, 3), ghép `"R" * 3 = "RRR"`, đoạn hiện tại `["L", "RRR"]`. `]`: lấy (rỗng, 2), ghép `"LRRR" * 2`, đoạn hiện tại `["LRRRLRRR"]`. `D`: `["LRRRLRRR", "D"]`. Kết quả `"LRRRLRRRD"`.

```text
decode_v2(commands):
    stack = []; current = []; number_text = ""
    với mỗi ký tự ch trong commands:
        nếu ch là chữ số: number_text += ch
        nếu ch là "[":
            number_text rỗng: lỗi                                     # "[" không có số
            đẩy (current, số từ number_text) vào stack (số bằng 0 thì lỗi)
            current = []; number_text = ""
        nếu ch là L, R, U, D:
            number_text khác rỗng: lỗi                                # số không có ngoặc: "3R"
            thêm ch vào current
        nếu ch là "]":
            number_text khác rỗng hoặc stack rỗng: lỗi                # "2[3]" hoặc "]" thừa
            (outer, k) = lấy khỏi stack
            thêm (nối current) * k vào outer; current = outer
        ngược lại: lỗi (ký tự lạ)
    nếu number_text khác rỗng hoặc stack khác rỗng: lỗi              # "2[R]3" hoặc thiếu "]"
    trả về nối current
```

## 4. Đo thời gian và số thao tác

Chuỗi có d tầng là `"1[" * d + "R" + "]" * d`; chuỗi phẳng là `"LRUD" * 25000` (100.000 ký tự). Thời gian là trung bình một lần gọi của `timeit` (20 lần). "Số thao tác" đếm bằng biến đếm trên bản sao có đếm của hai thuật toán (không nằm trong bài nộp): GP1 đếm số lời gọi đệ quy `parse` và số ký tự phải sao chép khi nối (`join`) và nhân chuỗi; GP2 đếm số lần đẩy và lấy ngăn xếp và số ký tự sao chép.

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số thao tác GP1 | Số thao tác GP2 |
|---|---|---|---|---|
| 200 tầng | 0,000095 | 0,000050 | 201 lời gọi; 401 ký tự sao chép | 200 đẩy, 200 lấy; 401 ký tự sao chép |
| 500 tầng | 0,000234 | 0,000122 | 501 lời gọi; 1.001 ký tự | 500 đẩy, 500 lấy; 1.001 ký tự |
| 900 tầng | 0,000422 | 0,000224 | 901 lời gọi; 1.801 ký tự | 900 đẩy, 900 lấy; 1.801 ký tự |
| 1.000 tầng | **RecursionError** | 0,000242 | không chạy được | 1.000 đẩy, 1.000 lấy; 2.001 ký tự |
| 2.000 tầng | **RecursionError** | 0,000479 | không chạy được | 2.000 đẩy, 2.000 lấy; 4.001 ký tự |
| 4.000 tầng | **RecursionError** | 0,000980 | không chạy được | 4.000 đẩy, 4.000 lấy; 8.001 ký tự |
| Phẳng 100.000 ký tự | 0,004417 | 0,004838 | 1 lời gọi; 100.000 ký tự | 0 đẩy, 0 lấy; 100.000 ký tự |

Phiên bản Python và máy đo: Python 3.12.3, Linux; giới hạn đệ quy mặc định `sys.getrecursionlimit()` = 1000. Số đo mỗi lần chạy lại lệch chút ít.

Nhận xét: ở chuỗi lồng, GP2 nhanh gần gấp đôi GP1 (ví dụ 900 tầng: 0,000224 so với 0,000422 giây) vì mỗi tầng của GP1 là một lời gọi hàm (tạo và huỷ khung ngăn xếp), còn GP2 chỉ `append`/`pop` trên list. Ở chuỗi phẳng hai giải pháp cùng bậc (4,4 và 4,8 ms) vì không có lồng nhau. Thời gian của GP2 tăng đúng tuyến tính theo độ sâu (0,000242 → 0,000479 → 0,000980, mỗi bước gấp đôi). Từ **1.000 tầng** GP1 thất bại với `RecursionError`: độ sâu lồng tối đa GP1 đo được là **997 tầng**.

## 5. So sánh

| Tiêu chí | Giải pháp 1 (đệ quy) | Giải pháp 2 (ngăn xếp tự quản lý) |
|---|---|---|
| Thời gian (Big-O) | O(n + m): duyệt chuỗi nén một lần, ghép và nhân chuỗi tạo ra m ký tự (lý thuyết nếu các tầng lồng đều có nhiều mảnh thì phải ghép lại chuỗi bên trong ở mỗi tầng, tệ nhất O(n + d × m)) | O(n + m): một lượt duyệt, cùng cách ghép chuỗi; cùng cận trên như GP1 |
| Bộ nhớ phụ (Big-O) | O(d): mỗi tầng lồng là một khung trong ngăn xếp lời gọi của Python (khung nặng hơn một phần tử list), bị giới hạn bởi giới hạn đệ quy | O(d): một phần tử (đoạn xây dở, số lần lặp) cho mỗi tầng, nằm trong list trên bộ nhớ động, không có giới hạn đệ quy |
| Kết quả đo | Nhanh vừa phải; **thất bại từ 1.000 tầng** (`RecursionError`, tối đa 997 tầng); chuỗi phẳng 100.000 ký tự: 4,4 ms | Nhanh gần gấp đôi ở chuỗi lồng (0,000224 so với 0,000422 giây ở 900 tầng); chạy đến 4.000 tầng trong 0,98 ms và đến 100.000 tầng; chuỗi phẳng: 4,8 ms |
| Dễ đọc, dễ bảo trì | Dễ đọc hơn: cấu trúc code giống cấu trúc chuỗi (ngoặc nào, lời gọi đó), cú pháp sai bắt ngay ở chỗ gặp; cần cẩn thận vị trí `index` trả về giữa các lời gọi | Hơi khó đọc hơn: phải hình dung ngăn xếp (đoạn dở, số lần lặp); đổi lại luồng thẳng, không có vị trí truyền qua lại, dễ kiểm tra từng trạng thái cuối chuỗi |
| Phù hợp với bối cảnh | **Không phù hợp**: robot có bộ nhớ hạn chế, chuỗi gửi tới có thể lồng 3.000 tầng; báo lỗi giữa chừng khiến robot đứng yên chặn lối đi | **Phù hợp**: chịu được chuỗi lồng sâu, không bao giờ dừng giữa chừng vì lỗi của chính bộ giải nén; từ chối chuỗi sai ngay bằng thông báo rõ ràng |

**Giải pháp được chọn cho `route_message`: giải pháp 2 (ngăn xếp tự quản lý).** Lý do, dựa trên bảng so sánh: hai giải pháp cùng thời gian O(n + m) và bộ nhớ O(d) trên giấy, nhưng ở tiêu chí quyết định là phù hợp với bối cảnh thì khác hẳn. Chuỗi lồng 3.000 tầng gửi tới robot (do lỗi của phần mềm sinh lệnh cũ) làm giải pháp 1 vượt giới hạn đệ quy (chỉ chịu được khoảng 997 tầng) và báo `RecursionError` ngay giữa chừng, đúng điều nhóm vận hành cấm vì robot sẽ đứng yên chặn lối đi. Giải pháp 2 chuyển độ sâu lồng sang một list nên chịu được hàng nghìn tầng (đo đến 100.000), đồng thời còn nhanh hơn gần gấp đôi ở chuỗi lồng. Cái giá chấp nhận được là code hơi khó đọc hơn; giải pháp 1 vẫn được giữ làm cách kiểm chứng chéo (hai hàm cho cùng kết quả trên 200 chuỗi ngẫu nhiên của test, và trên 60.000 chuỗi ngẫu nhiên khác gồm cả chuỗi sai).

## 6. Chạy tay `2[L3[R]]D`

Chuỗi gồm 9 ký tự, chỉ số 0 tới 8. Giải pháp 1 ghi lời gọi `parse(vị trí bắt đầu)` đang xử lý; giải pháp 2 ghi ngăn xếp (khung `(đoạn xây dở bên ngoài, số lần lặp)`), đoạn hiện tại và số đang đọc sau khi xử lý ký tự đó.

| Ký tự | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| `2` (0) | `parse(0)`: đọc số 2 (chỉ số 0), kế tiếp là `[` ở chỉ số 1 | Số đang đọc `"2"`; ngăn xếp rỗng; đoạn hiện tại `[]` |
| `[` (1) | Gọi `parse(2)` (độ sâu lời gọi 2); `parse(0)` chờ | Đẩy (`[]`, 2); ngăn xếp `[([], 2)]`; đoạn hiện tại `[]`; số đang đọc `""` |
| `L` (2) | `parse(2)`: parts `["L"]` | Đoạn hiện tại `["L"]` |
| `3` (3) | `parse(2)`: đọc số 3, kế tiếp là `[` ở chỉ số 4 | Số đang đọc `"3"` |
| `[` (4) | Gọi `parse(5)` (độ sâu lời gọi 3); `parse(2)` chờ | Đẩy (`["L"]`, 3); ngăn xếp `[([], 2), (["L"], 3)]`; đoạn hiện tại `[]` |
| `R` (5) | `parse(5)`: parts `["R"]` | Đoạn hiện tại `["R"]` |
| `]` (6) | `parse(5)` gặp `]`, trả `("R", 6)`; `parse(2)` kiểm tra `commands[6] == "]"` đúng, thêm `"R" * 3 = "RRR"`, parts `["L", "RRR"]`, index 7 | Lấy (`["L"]`, 3); ghép `"R" * 3 = "RRR"` vào cuối; đoạn hiện tại `["L", "RRR"]`; ngăn xếp `[([], 2)]` |
| `]` (7) | `parse(2)` gặp `]`, trả `("LRRR", 7)`; `parse(0)` kiểm tra `commands[7] == "]"` đúng, thêm `"LRRR" * 2 = "LRRRLRRR"`, index 8 | Lấy (`[]`, 2); ghép `"LRRR" * 2 = "LRRRLRRR"`; đoạn hiện tại `["LRRRLRRR"]`; ngăn xếp `[]` |
| `D` (8) | `parse(0)`: parts `["LRRRLRRR", "D"]`; hết chuỗi, trả `("LRRRLRRRD", 9)`; `9 == độ dài` nên hợp lệ | Đoạn hiện tại `["LRRRLRRR", "D"]` |
| Hết chuỗi | Trả `"LRRRLRRRD"` | Số đang đọc `""` và ngăn xếp rỗng, hợp lệ; trả `"LRRRLRRRD"` |

Độ sâu lồng lớn nhất mỗi giải pháp chịu được: **Giải pháp 1: khoảng 997 tầng** (mỗi tầng lồng một lời gọi `parse`, giới hạn đệ quy mặc định là 1000 khung, đã trừ các khung của chương trình gọi nó; 1.000 tầng trở lên báo `RecursionError`). **Giải pháp 2: không bị giới hạn bởi đệ quy**, chỉ bị giới hạn bởi bộ nhớ; đã thử 100.000 tầng vẫn cho kết quả đúng, và 3.000 tầng của bẫy 5 xử lý trong chưa đến 0,1 giây.
