# Phân tích và thiết kế: giải nén chuỗi lệnh robot

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `decode_v1(commands)` | `str`; chỉ chứa `L`, `R`, `U`, `D`, chữ số ASCII `0-9`, `[` và `]` | Chuỗi lệnh đã giải nén, kể cả chuỗi rỗng | Ném `ValueError("Chuỗi lệnh không hợp lệ")` |
| `decode_v2(commands)` | Cùng yêu cầu với `decode_v1` | Cùng kết quả với `decode_v1` | Cùng lỗi với `decode_v1` |
| `route_message(commands)` | `str` theo cùng cú pháp | `"N bước: ..."`, với tối đa 12 bước và thêm `...` nếu dài hơn | `"Từ chối: Chuỗi lệnh không hợp lệ"` |

Các trường hợp cần xử lý:

- `10[U]` -> `UUUUUUUUUU`; `R2[]L` -> `RL`; `""` -> `""`.
- `3[R`, `2]R`, `R][` -> thiếu hoặc thừa ngoặc.
- `[R]`, `0[R]`, `3R`, `2[R]3` -> sai vị trí hoặc giá trị số lặp.
- `2[x]` và ký tự ngoài bảng chữ cái cho phép -> ký tự lạ.
- Đầu vào không phải `str` cũng bị từ chối bằng cùng thông báo.

## 2. Giải pháp 1

Ý tưởng:

Giải pháp 1 duyệt từ trái sang phải bằng một ngăn xếp các khung
`(số_lặp, phần_ngoài)`. Khi gặp số và dấu `[`, tạo khung mới; khi gặp `]`,
ghép phần trong ngoặc rồi chèn lại đúng số lần vào khung cha. Cách làm này
giải nén ngay trong lần duyệt và không dùng đệ quy, nên độ sâu 3.000 tầng
không làm tràn ngăn xếp lời gọi.

Minh họa trên ví dụ `2[L3[R]]D`:

- `2[` tạo khung lặp 2.
- `L` nằm trong khung ngoài.
- `3[` tạo khung lặp 3.
- `R` nằm trong khung trong.
- `]` đầu tiên biến `R` thành `RRR` và nối vào `L`.
- `]` thứ hai biến `LRRR` thành `LRRRLRRR`.
- `D` được nối ra ngoài; kết quả là `LRRRLRRRD`.

Mã giả:

```text
khung := ngăn xếp các (so_lan, danh_sach_phan)
phan := danh_sach ký tự của mức hiện tại
cho từng ky_tu:
    nếu ky_tu là L/R/U/D:
        thêm ky_tu vào phan
    nếu ky_tu là số:
        đọc cả cụm số
        yêu cầu ngay sau đó là '['
        so_lan > 0, nếu không thì lỗi
        đẩy (so_lan, phan) vào khung
        phan := danh_sach rỗng
    nếu ky_tu là ']':
        yêu cầu có khung
        lấy (so_lan, phan_ngoai) từ khung
        noi := ghép phan thành chuỗi
        thêm noi so_lan lần vào phan_ngoai
        phan := phan_ngoai
    ký tự khác -> lỗi
sau cùng yêu cầu khung rỗng
trả ghép phan
```

## 3. Giải pháp 2

Ý tưởng:

Giải pháp 2 làm hai pha. Pha một kiểm tra cú pháp và chuyển biểu thức sang
dạng hậu tố: số lặp được ghi trước phần thân và `REPEAT` được ghi khi đóng
ngoặc. Pha hai duyệt hậu tố, dùng ngăn xếp giá trị và gom phần thân từ dấu
số lặp gần nhất cho tới `REPEAT`. Cách này tách rõ kiểm tra cú pháp và tính
toán; nó cũng là thuật toán lặp, không dùng đệ quy.

Minh họa trên ví dụ `2[L3[R]]D`:

- Hậu tố: `COUNT(2), L, COUNT(3), R, REPEAT, REPEAT, D`.
- Gặp `COUNT(3)` và `R`, rồi `REPEAT` -> `RRR`.
- Gặp `COUNT(2)` và `LRRR`, rồi `REPEAT` -> `LRRRLRRR`.
- Gặp `D`, ghép toàn bộ -> `LRRRLRRRD`.

Mã giả:

```text
hậu_tố := danh_sach rỗng
khung_mo := ngăn xếp số lặp
cho từng ky_tu:
    nếu là L/R/U/D: thêm ky_tu vào hậu_tố
    nếu là số:
        đọc cụm số, yêu cầu '[' ngay sau
        số > 0, nếu không thì lỗi
        thêm COUNT(số) vào hậu_tố
        đẩy số vào khung_mo
    nếu là ']':
        yêu cầu khung_mo không rỗng
        pop khung_mo; thêm REPEAT
    ký tự khác -> lỗi
yêu cầu khung_mo rỗng

gia_tri := ngăn xếp rỗng
cho token trong hậu_tố:
    nếu token là lệnh hoặc COUNT:
        đẩy token vào gia_tri
    nếu token là REPEAT:
        tìm COUNT gần nhất trong gia_tri
        phần_thân := ghép các giá trị sau COUNT
        thay COUNT và phần_thân bằng phần_thân lặp số lần
trả ghép gia_tri
```

## 4. Đo thời gian và số thao tác

Phương pháp đo: `timeit.repeat(..., repeat=5, number=10)`; bảng ghi thời gian
trung bình mỗi lần gọi và giá trị nhỏ nhất trong 5 lần lặp. Biến đếm được
tăng khi thêm một tham chiếu vào danh sách, khi ghép một danh sách tham
chiếu, hoặc khi nhân chuỗi để tạo các bản sao. Đây là số tham chiếu được
dịch/copy, không phải số byte của chuỗi.

| Kích thước | GP1: nhỏ nhất | GP1: trung bình | GP2: nhỏ nhất | GP2: trung bình | Tham chiếu GP1 | Tham chiếu GP2 |
|---|---:|---:|---:|---:|---:|---:|
| 1.000 tầng `1[...]` | 0.00048747 s | 0.00051104 s | 0.00101422 s | 0.00106077 s | 2.002 | 5.003 |
| 2.000 tầng `1[...]` | 0.00097405 s | 0.00107187 s | 0.00198786 s | 0.00213901 s | 4.002 | 10.003 |
| 4.000 tầng `1[...]` | 0.00198631 s | 0.00209391 s | 0.00424381 s | 0.00439845 s | 8.002 | 20.003 |
| Chuỗi phẳng 100.000 `R` | 0.00691005 s | 0.00701045 s | 0.01010257 s | 0.01049135 s | 200.000 | 300.000 |

Phiên bản Python và máy đo:

- Python 3.13.13, bản 64-bit.
- Windows 11, build 10.0.26300.
- CPU `Intel64 Family 6 Model 183 Stepping 1`.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | `O(n + m)`, với `m` là độ dài chuỗi sau giải nén | `O(n + m)`; có thêm pha biên dịch và đánh giá |
| Bộ nhớ phụ (Big-O) | `O(n + m)` | `O(n + m)` |
| Kết quả đo | Nhanh hơn mọi mẫu; 3.000 tầng vẫn hoàn tất dưới 2 giây | Chậm hơn nhưng vẫn xử lý được các mẫu đo |
| Dễ đọc, dễ bảo trì | Trực tiếp, ít pha, dễ theo dõi trạng thái | Rõ ràng theo hai pha nhưng mã đánh giá hậu tố dài hơn |
| Phù hợp với bối cảnh | Cao: một lần duyệt, ít dữ liệu trung gian, tránh đệ quy | Trung bình: rõ về cấu trúc nhưng tốn thêm danh sách/token |

Giải pháp được chọn: **Giải pháp 1** cho `route_message`.

Lý do: bảng đo cho thấy giải pháp 1 nhanh hơn và chuyển ít tham chiếu hơn
ở cả chuỗi lồng sâu lẫn chuỗi phẳng. Nó cũng chỉ duyệt một lần, không cần
giữ hậu tố rồi đánh giá lại; điều này giảm độ trễ và bộ nhớ trung gian trên
robot. Việc dùng ngăn xếp lặp trực tiếp cũng loại bỏ rủi ro `RecursionError`
và đáp ứng yêu cầu không dừng giữa chừng khi gặp chuỗi 3.000 tầng.

## 6. Chạy tay

| Ký tự | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| `2` | `stack=[(2, [])]`, `parts=[]` | `postfix=[COUNT(2)]`, `open=[2]` |
| `[` | Đang ở khung lặp 2 | Đang ở khung lặp 2 |
| `L` | `parts=["L"]` | `postfix=[COUNT(2), L]` |
| `3` | `stack=[(2, []), (3, ["L"])]`, `parts=[]` | `postfix=[COUNT(2), L, COUNT(3)]`, `open=[2,3]` |
| `[` | Đang ở khung lặp 3 | Đang ở khung lặp 3 |
| `R` | `parts=["R"]` | `postfix=[COUNT(2), L, COUNT(3), R]` |
| `]` | `stack=[(2, [])]`, `parts=["L","R","R","R"]` | Thêm `REPEAT`; `open=[2]` |
| `]` | `stack=[]`, `parts=["L","R","R","R","L","R","R","R"]` | Thêm `REPEAT`; `open=[]` |
| `D` | `parts=...,"D"` | Thêm `D` vào hậu tố |
| Kết thúc | Ghép: `LRRRLRRRD` | Tính `RRR`, rồi `LRRRLRRR`, rồi ghép `D` -> `LRRRLRRRD` |

Độ sâu lồng lớn nhất mỗi giải pháp chịu được trong kiểm thử: 3.000 tầng;
cả hai đều không dùng đệ quy và trả `R` cho chuỗi `1[` lặp 3.000 lần.
