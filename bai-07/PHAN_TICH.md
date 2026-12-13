# Phân tích lỗi: hàng yêu cầu hỗ trợ dùng deque

## 1. Chạy tay kịch bản (mã hiện tại)

| Thao tác | waiting (trái → phải) | Trả về |
|---|---|---|
| `add("YC01")`, `add("YC02")`, `add("YC03")` | `['YC01', 'YC02', 'YC03']` | `None` |
| `add_urgent("GAP1")` | `['YC01', 'YC02', 'YC03', 'GAP1']` | `None` |
| `serve()` lần 1 | `['YC01', 'YC02', 'YC03']` | `'GAP1'` |
| `serve()` lần 2 | `['YC01', 'YC02']` | `'YC03'` |
| `serve()` lần 3 | `['YC01']` | `'YC02'` |
| `add("YC04")` | `['YC01', 'YC04']` | `None` |
| `serve()` lần 4 | `['YC01']` | `'YC04'` |
| `serve()` lần 5 | `[]` | `'YC01'` |
| `serve()` lần 6 | `[]` | Lỗi `IndexError: pop from an empty deque` (chương trình dừng) |

ADT đang hoạt động: **Ngăn xếp (Stack — LIFO)**, vì cả thêm (`append`) và lấy (`pop`) đều thao tác ở cùng một đầu bên phải nên ai vào sau lại ra trước.

## 2. Vì sao GAP1 vẫn ra đầu tiên

- Ở mã hiện tại, `add_urgent("GAP1")` chỉ gọi `append("GAP1")` giống `add`, nên `GAP1` thực chất bị xếp ở cuối hàng (bên phải). Nó ra trước chỉ vì tình cờ được thêm vào sau cùng ngay trước khi `serve()` gọi `pop()` lấy phần tử bên phải.
- Nếu thêm một yêu cầu thường (ví dụ `add("YC04")`) ngay sau `add_urgent("GAP1")`, thì `YC04` nằm ngoài cùng bên phải nên `serve()` sẽ lấy `YC04` trước, còn `GAP1` phải chờ phía sau.

## 3. Sửa serve, add_urgent; hai yêu cầu gấp

- Sửa `add_urgent(code)` dùng `self.waiting.appendleft(code)` để đưa yêu cầu gấp lên đầu trái.
- Sửa `serve()` dùng `self.waiting.popleft()` để luôn phục vụ người đứng đầu trái.
- Nếu có hai yêu cầu gấp `G1` rồi `G2`: `appendleft("G1")` đặt `G1` ở đầu (`['G1', ...]`), sau đó `appendleft("G2")` đặt `G2` lên trước `G1` (`['G2', 'G1', ...]`). Khi gọi `serve()` bằng `popleft()`, **`G2` được phục vụ trước `G1`** — đúng với đặc tả ("nhiều yêu cầu gấp thì cái đến sau đứng trước").

## 4. Hàng rỗng

- Trong `serve()`, kiểm tra `if len(self.waiting) == 0: return None` trước khi gọi `popleft()`.
- **Không nên** ghi `None` vào `self.recent`, vì lúc hàng rỗng không có yêu cầu nào được phục vụ; nếu ghi `None` vào sẽ làm hỏng danh sách 3 yêu cầu gần nhất và đẩy mất mã yêu cầu hợp lệ trước đó.

## 5. recent với maxlen

- Khi `recent = deque(maxlen=3)` đã đủ 3 mã và gọi `appendleft(code)` để thêm mã mới vào đầu trái, phần tử ở **đầu phải** (mã cũ nhất trong 3 mã) sẽ tự động bị bỏ ra.
- Nếu đổi sang dùng `append(code)` (thêm mã mới vào đầu phải, tự bỏ mã cũ nhất ở đầu trái) thì `recent` lưu theo thứ tự cũ nhất -> mới nhất, nên `recent_list()` phải đổi sang đảo ngược thứ tự (`list(reversed(self.recent))` hoặc `list(self.recent)[::-1]`) để vẫn trả về mới nhất trước.

## 6. Bộ dữ liệu thử

| Chuỗi thao tác | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Hàng rỗng: `add("A")`, `serve()`, `serve()`, `recent_list()` | Lần `serve()` thứ 2 trả `None`, `recent_list()` là `['A']` | Đúng: trả `None`, `['A']` |
| Chỉ có yêu cầu gấp: `add_urgent("G1")`, `add_urgent("G2")`, `serve()`, `serve()` | Trả lần lượt `'G2'`, `'G1'` | Đúng: `['G2', 'G1']` |
| Phục vụ 5 lượt rồi xem gần nhất: `add("A".."E")`, `serve()` 5 lần, `recent_list()` | `recent_list()` trả `['E', 'D', 'C']` | Đúng: `['E', 'D', 'C']` |
| Xen kẽ thêm và phục vụ: `add("A")`, `add("B")`, `serve()`, `add_urgent("G1")`, `add("C")`, `serve()` x3 | Các lần phục vụ trả `'A'`, `'G1'`, `'B'`, `'C'` | Đúng: `['A', 'G1', 'B', 'C']` |

## 7. Big-O của bốn thao tác sau khi sửa

| Thao tác | Big-O | Lý do |
|---|---|---|
| `add(code)` | `O(1)` | Gọi `deque.append` thêm ở đầu phải. |
| `add_urgent(code)` | `O(1)` | Gọi `deque.appendleft` thêm ở đầu trái. |
| `serve()` | `O(1)` | Kiểm tra rỗng, `popleft()` và `appendleft()` trên `deque` đều `O(1)`. |
| `recent_list()` | `O(1)` | `self.recent` có `maxlen = 3` (tối đa 3 phần tử cố định) nên tạo `list` luôn tốn số bước hằng số. |
