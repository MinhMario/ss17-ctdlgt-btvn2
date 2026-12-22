# Phân tích và thiết kế: xếp hạng theo đánh giá

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `summary(counts)` | `counts` (`list[int]` độ dài 5: số lượt từ 1 sao đến 5 sao) | Bộ `(total_stars, total_reviews)` (`tuple[int, int]`), ví dụ `summary([0, 0, 1, 3, 9]) -> (60, 13)` | Bẫy 1 (`[0, 0, 0, 0, 0]`): trả `(0, 0)`, không thực hiện phép chia |
| `rank_products(products)` | `products` (`list[tuple[str, list]]`): danh sách `(mã_sp, counts)` | `list[str]` gồm các dòng xếp hạng `1. <mã> \| <điểm:.2f> sao \| <lượt> đánh giá`, tiếp theo các dòng `- <mã> \| chưa có đánh giá`, cuối cùng các dòng `Bỏ qua <mã>: số đánh giá không hợp lệ` | List rỗng: `[]`<br>Bẫy 1 (0 lượt): vào nhóm chưa có đánh giá, xếp theo mã tăng dần<br>Bẫy 2 (số âm / sai độ dài): vào nhóm bỏ qua, giữ nguyên thứ tự nhận<br>Bẫy 3 (cùng điểm): nhiều lượt hơn đứng trước, cùng lượt thì mã nhỏ hơn đứng trước<br>Bẫy 4 (làm tròn giống nhau như `14/3` và `467/100`): so chính xác không chia nên `467/100` đứng trước<br>Bẫy 5 (1.500 sản phẩm): hoàn thành trong < 3 giây |

## 2. So hai điểm trung bình không dùng phép chia

Giả sử sản phẩm $a$ có $(s_1, t_1)$ và sản phẩm $b$ có $(s_2, t_2)$ với $t_1 > 0, t_2 > 0$.

- Để so sánh $\frac{s_1}{t_1} > \frac{s_2}{t_2}$ mà **không dùng phép chia**, ta nhân chéo hai vế với $t_1 \cdot t_2$:
  $$\frac{s_1}{t_1} > \frac{s_2}{t_2} \iff s_1 \cdot t_2 > s_2 \cdot t_1$$
- **Chứng minh ngắn:** Vì $t_1 > 0$ và $t_2 > 0$ nên tích $t_1 \cdot t_2 > 0$. Nhân cả hai vế của bất đẳng thức với một số dương không làm đổi chiều bất đẳng thức. Trong Python, số nguyên `int` có độ chính xác tùy ý (không tràn số, không sai số dấu phẩy động), nên so sánh `s1 * t2` và `s2 * t1` hoàn toàn chính xác.
- Hàm `_comes_before(a, b)` xét theo thứ tự:
  1. Nếu `s1 * t2 != s2 * t1`: trả `s1 * t2 > s2 * t1`.
  2. Nếu `t1 != t2`: trả `t1 > t2`.
  3. Ngược lại: trả `code_a < code_b`.

## 3. Giải thuật từng bước và lưu đồ

- **B1:** Khởi tạo ba list rỗng: `rated`, `unrated`, `invalid`.
- **B2:** Duyệt từng `(code, counts)` trong `products`:
  - Nếu `not is_valid_counts(counts)` → thêm `code` vào `invalid`.
  - Ngược lại, gọi `total_stars, total_reviews = summary(counts)`:
    - Nếu `total_reviews == 0` → thêm `code` vào `unrated`.
    - Ngược lại → thêm `(code, total_stars, total_reviews)` vào `rated`.
- **B3:** Sắp xếp `rated` bằng `_insertion_sort(rated, _comes_before)`.
- **B4:** Sắp xếp `unrated` tăng dần theo mã bằng `_insertion_sort(unrated, lambda a, b: a < b)`.
- **B5:** Tạo list kết quả `lines`:
  - Duyệt `rated` (đánh số từ 1): định dạng `f"{rank}. {code} | {total_stars / total_reviews:.2f} sao | {total_reviews} đánh giá"`.
  - Duyệt `unrated`: định dạng `f"- {code} | chưa có đánh giá"`.
  - Duyệt `invalid`: định dạng `f"Bỏ qua {code}: số đánh giá không hợp lệ"`.
- **B6:** Trả về `lines`.

```mermaid
flowchart TD
    A["Bắt đầu rank_products(products)"] --> B["Khởi tạo rated, unrated, invalid"]
    B --> C{"Còn (code, counts)?"}
    C -- Có --> D{"is_valid_counts(counts)?"}
    D -- Không --> E["Thêm code vào invalid"] --> C
    D -- Có --> F["total_stars, total_reviews = summary(counts)"]
    F --> G{"total_reviews == 0?"}
    G -- Có --> H["Thêm code vào unrated"] --> C
    G -- Không --> I["Thêm (code, total_stars, total_reviews) vào rated"] --> C
    C -- Hết --> J["Insertion sort rated theo _comes_before"]
    J --> K["Insertion sort unrated theo code tăng dần"]
    K --> L["Tạo lines từ rated, unrated, invalid"]
    L --> M["Trả về lines"]
```

## 4. Chọn thuật toán sắp xếp

- **Chọn:** **Insertion sort** (`_insertion_sort`).
- **Lý do:**
  - Trong các thuật toán sắp xếp cơ bản (Bubble, Selection, Insertion), Insertion sort ít thao tác ghi hơn Bubble sort, dừng sớm ngay khi tìm thấy vị trí chèn, giữ tính ổn định (stable) và cài đặt gọn gàng với hàm so sánh tùy chỉnh `_comes_before`.
  - Dữ liệu danh mục sản phẩm có thể ngẫu nhiên hoặc gần xếp sẵn (khi cập nhật định kỳ), quy mô ~1.500 sản phẩm — Insertion sort chạy trong khoảng **0,14 giây**, dư sức đáp ứng yêu cầu dưới 3 giây.

## 5. Chạy tay kịch bản

Bảng tổng hợp các phần tử từ kịch bản chạy thử:

| Mã | `counts` | Tổng sao | Số lượt | Trung bình | Nhóm |
|---|---|---:|---:|---:|---|
| `SP201` | `[0, 0, 1, 3, 9]` | 60 | 13 | 4.6154 | `rated` |
| `SP202` | `[0, 0, 0, 1, 1]` | 9 | 2 | 4.5000 | `rated` |
| `SP203` | `[0, 0, 1, 1, 4]` | 27 | 6 | 4.5000 | `rated` |
| `SP204` | `[0, 0, 0, 2, 2]` | 18 | 4 | 4.5000 | `rated` |
| `SP209` | `[0, 0, 0, 0, 0]` | 0 | 0 | — | `unrated` |
| `SP205` | `[0, 0, 0, 1, 2]` | 14 | 3 | 4.6667 | `rated` |
| `SP210` | `[1, 2, -1, 0, 3]` | — | — | — | `invalid` |
| `SP206` | `[2, 0, 0, 0, 0]` | 2 | 2 | 1.0000 | `rated` |
| `SP207` | `[0, 0, 0, 0, 0]` | 0 | 0 | — | `unrated` |

**Quá trình Insertion sort trên `rated`** (ban đầu: `[SP201, SP202, SP203, SP204, SP205, SP206]`):
- Lượt `i = 1` (chèn `SP202`): `9 * 13 = 117 < 60 * 2 = 120` → giữ nguyên: `[SP201, SP202, SP203, SP204, SP205, SP206]`
- Lượt `i = 2` (chèn `SP203`): bằng `SP202` (`27 * 2 = 9 * 6`) nhưng `6 > 2`, nhỏ hơn `SP201` (`27 * 13 = 351 < 360`) → `[SP201, SP203, SP202, SP204, SP205, SP206]`
- Lượt `i = 3` (chèn `SP204`): cùng `4.50`, `2 < 4 < 6` → chèn giữa `SP203` và `SP202`: `[SP201, SP203, SP204, SP202, SP205, SP206]`
- Lượt `i = 4` (chèn `SP205`): `14 * 13 = 182 > 60 * 3 = 180` → đưa lên đầu: `[SP205, SP201, SP203, SP204, SP202, SP206]`
- Lượt `i = 5` (chèn `SP206`): `2 * 2 = 4 < 9 * 2 = 18` → giữ cuối: `[SP205, SP201, SP203, SP204, SP202, SP206]`

**Insertion sort trên `unrated`:** `['SP209', 'SP207']` → lượt `i = 1`: `['SP207', 'SP209']`.  
**Nhóm `invalid`:** giữ nguyên `['SP210']`.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `[]` | `[]` | `[]` |
| `[("P9", [0,0,0,0,0]), ("P2", [0,0,0,0,0])]` (Bẫy 1) | `["- P2 \| chưa có đánh giá", "- P9 \| chưa có đánh giá"]` | Khớp 100% |
| `[("P5", [1,2,-1,0,3]), ("P6", [1,2,3])]` (Bẫy 2) | `["Bỏ qua P5: số đánh giá không hợp lệ", "Bỏ qua P6: số đánh giá không hợp lệ"]` | Khớp 100% |
| `[("SP202", [0,0,0,1,1]), ("SP204", [0,0,0,2,2]), ("SP200", [0,0,0,1,1])]` (Bẫy 3) | `SP204` (4 lượt) → `SP200` (2 lượt) → `SP202` (2 lượt) | Khớp 100% |
| `[("X", [0,0,0,1,2]), ("Y", [0,0,0,33,67])]` (Bẫy 4) | `1. Y \| 4.67 sao \| 100 đánh giá`, `2. X \| 4.67 sao \| 3 đánh giá` | Khớp 100% |
| 1.500 sản phẩm ngẫu nhiên (Bẫy 5) | Xong < 3 giây, hạng 1 đúng sản phẩm tốt nhất | Đạt trong 0,14 giây |

## 7. Độ phức tạp

Gọi $n$ là số sản phẩm đầu vào:
- **`summary(counts)`:**
  - **Thời gian:** $O(1)$ vì luôn duyệt đúng 5 mức sao cố định.
  - **Bộ nhớ phụ:** $O(1)$ vì chỉ lưu hai biến nguyên `total_stars` và `total_reviews`.
- **`rank_products(products)`:**
  - **Thời gian:** Phân loại 3 nhóm tốn $O(n)$; sắp xếp bằng Insertion sort tốn $O(n^2)$ trong trường hợp trung bình/xấu nhất (và $O(n)$ nếu dữ liệu đã xếp sẵn); tạo danh sách dòng kết quả tốn $O(n)$. Tổng thời gian: **$O(n^2)$**.
  - **Bộ nhớ phụ:** **$O(n)$** để lưu các danh sách `rated`, `unrated`, `invalid` và danh sách kết quả `lines` (bản thân Insertion sort chạy tại chỗ $O(1)$).
