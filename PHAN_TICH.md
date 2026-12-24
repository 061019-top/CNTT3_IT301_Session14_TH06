# Phân tích và thiết kế: giỏ hàng Hasaki

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem giỏ** | Không nhập thêm (`cart`: `dict[str, int]`) | Danh sách sản phẩm theo thứ tự thêm lần đầu: `<SKU> x<số>, ...` | - **Bẫy 1:** `srm0101` gộp vào `SRM0101` vẫn đứng đầu giỏ<br>- Giỏ rỗng: `Giỏ hàng đang trống.` |
| **2. Thêm sản phẩm** | `line` (`str`, dạng `"SKU xSỐ"`, SKU 4–10 chữ cái/số, số lượng `1..50`) | `Giỏ có <SKU> x<số mới>.` | - **Bẫy 1:** `srm0101 x3` cộng vào `SRM0101`<br>- **Bẫy 2 (tổng > 50):** `Lỗi: Mỗi sản phẩm tối đa 50 cái: <SKU>`, giỏ giữ nguyên<br>- **Bẫy 4 (sai dạng / 0 / 51 / thập phân / rỗng):** `Lỗi: Dòng sản phẩm sai dạng: <dòng>` |
| **3. Bỏ sản phẩm** | `sku_text` (`str`, không phân biệt hoa thường) | Xóa khỏi `cart`, in `Đã bỏ 1 sản phẩm.` | - Không có trong giỏ: `Lỗi: Giỏ không có <SKU>` |
| **4. Dán nhiều dòng từ bảng tính** | `pasted` (`str`, các dòng cách nhau bằng `;`) | `Đã gộp <số dòng> dòng. Giỏ có <số sản phẩm> sản phẩm.` | - **Bẫy 3 (có dòng sai dạng hoặc tổng vượt 50):** báo `Lỗi: ...` và **giỏ không đổi** (kể cả dòng đúng đứng trước)<br>- **Bẫy 5:** 100.000 lần thêm vào giỏ 20.000 sản phẩm xong `< 2s` |
| **5. Đo bộ nhớ list, set, dict** | Không nhập thêm (`SIZES = (1000, 10000, 100000)`) | Bảng 4 cột `n \| list (byte) \| set (byte) \| dict (byte)` | — |
| **Menu & Thoát (6)** | `choice` (`str`, `"1"`–`"6"`) | `"6"` in `Đã lưu giỏ hàng. Tạm biệt!` và dừng | Menu sai (`"0"`, `"x"`, `""`): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
HÀM main():
    cart <- {"SRM0101": 2, "TONER22": 1}
    LẶP VÔ HẠN:
        In menu chính (1-6)
        choice <- strip(input("Chọn chức năng (1-6): "))
        NẾU choice == "1":
            Nếu cart rỗng -> In "Giỏ hàng đang trống."
            Ngược lại -> In ", ".join("<SKU> x<qty>" cho từng cặp trong cart)
        NGƯỢC LẠI NẾU choice == "2":
            Thử sku, qty <- add_item(cart, input("Sản phẩm: "))
                -> In "Giỏ có <sku> x<qty>."
            Bắt ValueError err -> In "Lỗi: " + err
        NGƯỢC LẠI NẾU choice == "3":
            Thử remove_item(cart, input("Mã SKU: "))
                -> In "Đã bỏ 1 sản phẩm."
            Bắt ValueError err -> In "Lỗi: " + err
        NGƯỢC LẠI NẾU choice == "4":
            Thử count <- merge_lines(cart, input("Dán các dòng (cách nhau dấu ;): "))
                -> In "Đã gộp <count> dòng. Giỏ có <len(cart)> sản phẩm."
            Bắt ValueError err -> In "Lỗi: " + err
        NGƯỢC LẠI NẾU choice == "5":
            In tiêu đề "n | list (byte) | set (byte) | dict (byte)"
            Với mỗi dòng từ memory_report((1000, 10000, 100000)) -> In "<n> | <b_list> | <b_set> | <b_dict>"
        NGƯỢC LẠI NẾU choice == "6":
            In "Đã lưu giỏ hàng. Tạm biệt!"
            THOÁT VÒNG LẶP
        NGƯỢC LẠI:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
```

## 3. Số đo bộ nhớ trên máy của bạn

Đo trên Windows 11, Python 3.14.5 (`sys.getsizeof` riêng vùng chứa, chưa tính kích thước các chuỗi SKU):

| `n` | `list` (byte) | `set` (byte) | `dict` (byte) | `set / list` | `dict / list` |
|---:|---:|---:|---:|---:|---:|
| `1000` | `8856` | `32984` | `26032` | `3,72x` | `2,94x` |
| `10000` | `85176` | `524504` | `207616` | `6,16x` | `2,44x` |
| `100000` | `800984` | `4194520` | `3844864` | `5,24x` | `4,80x` |

## 4. Dict so với list các cặp

- **Vì sao `dict` vừa gộp trùng $O(1)$ vừa giữ thứ tự thêm?**
  - `dict` dùng bảng băm (hash table): khóa `sku` được băm trực tiếp ra vị trí tra cứu nên kiểm tra sản phẩm đã có hay chưa (`cart.get(sku, 0)`) và cộng dồn chỉ mất **$O(1)$ trung bình**.
  - Từ Python 3.7+, `dict` lưu bảng chỉ số băm tách biệt với mảng các mục `(hash, key, value)` xếp theo đúng thứ tự chèn (**compact dict**). Khi cập nhật khóa đã tồn tại (`cart[sku] = new_qty`), giá trị được ghi đè tại chỗ trong mục cũ nên **vị trí thêm lần đầu được giữ nguyên**.
- **So sánh Big-O mỗi lần thêm với `list` các cặp `[(sku, qty), ...]`:**
  - Dùng `list` các cặp: mỗi lần thêm phải duyệt tuyến tự để tìm `sku` trùng $\implies$ **$O(n)$** mỗi lần thêm (nếu gộp $m$ dòng vào giỏ $n$ món tốn $O(m \cdot n)$).
  - Dùng `dict`: **$O(1)$** trung bình mỗi lần thêm (gộp $m$ dòng chỉ tốn $O(m)$).

## 5. Đánh đổi bộ nhớ và tốc độ

- Trên máy đo, `set` tốn bộ nhớ gấp **3,72 đến 6,16 lần** `list`, còn `dict` tốn gấp **2,44 đến 4,80 lần** `list` (do bảng băm cần chừa các ô trống để giữ hệ số tải thấp, tránh va chạm, và mỗi ô `dict` lưu thêm giá trị băm + cặp khóa/giá trị).
- **Đánh đổi bộ nhớ lấy tốc độ ở bài toán giỏ hàng là hoàn toàn đáng:** ngay cả khi giỏ có tới **100.000 SKU** khác nhau, phần vùng chứa `dict` chỉ tốn **~3,84 MB** (nhiều hơn `list` chỉ khoảng **3,04 MB**), đổi lại thao tác gộp `100.000` dòng giảm từ độ phức tạp bậc hai $O(m \cdot n)$ (mất hàng chục giây) xuống tuyến tính $O(m)$ (chạy trong phần nhỏ của 1 giây).
