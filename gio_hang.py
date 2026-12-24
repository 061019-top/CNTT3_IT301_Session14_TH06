"""Giỏ hàng Hasaki: gộp sản phẩm trùng, giữ thứ tự thêm, đo bộ nhớ list, set, dict."""
import sys


def parse_line(text):
    """(SKU in hoa, số lượng) từ chuỗi "SKU xSỐ"; SKU 4 đến 10 chữ cái hoặc chữ số, số lượng 1 đến 50."""
    clean = text.strip()
    parts = clean.split()
    if len(parts) != 2:
        raise ValueError(f"Dòng sản phẩm sai dạng: {clean}")

    sku = parts[0].upper()
    qty_part = parts[1]
    if not (4 <= len(sku) <= 10 and sku.isascii() and sku.isalnum()):
        raise ValueError(f"Dòng sản phẩm sai dạng: {clean}")
    if not qty_part.lower().startswith("x"):
        raise ValueError(f"Dòng sản phẩm sai dạng: {clean}")

    qty_str = qty_part[1:]
    if not qty_str.isascii() or not qty_str.isdigit():
        raise ValueError(f"Dòng sản phẩm sai dạng: {clean}")
    qty = int(qty_str)
    if not (1 <= qty <= 50):
        raise ValueError(f"Dòng sản phẩm sai dạng: {clean}")
    return sku, qty


def add_item(cart, text):
    """Thêm vào giỏ (dict SKU -> số lượng, giữ thứ tự thêm lần đầu); trả (SKU, số lượng mới)."""
    sku, qty = parse_line(text)
    new_qty = cart.get(sku, 0) + qty
    if new_qty > 50:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
    cart[sku] = new_qty
    return sku, new_qty


def remove_item(cart, sku_text):
    """Bỏ sản phẩm khỏi giỏ; trả số lượng đã bỏ."""
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError(f"Giỏ không có {sku}")
    return cart.pop(sku)


def merge_lines(cart, pasted):
    """Gộp nhiều dòng cách nhau dấu chấm phẩy vào giỏ; kiểm tra hết trước khi thêm (lỗi thì giỏ không đổi). Trả số dòng."""
    parsed_items = [parse_line(part) for part in pasted.split(";")]

    # Kiểm tra trước tổng số lượng sau khi gộp để bảo đảm giỏ không đổi nếu có dòng vượt 50
    pending_totals = {}
    for sku, qty in parsed_items:
        total_qty = pending_totals.get(sku, cart.get(sku, 0)) + qty
        if total_qty > 50:
            raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
        pending_totals[sku] = total_qty

    for sku, qty in parsed_items:
        cart[sku] = cart.get(sku, 0) + qty
    return len(parsed_items)


def memory_report(sizes):
    """Mỗi n: (n, byte list, byte set, byte dict) của riêng vùng chứa với n SKU khác nhau (sys.getsizeof)."""
    rows = []
    for n in sizes:
        skus = [f"HS{i:06d}" for i in range(n)]
        sku_set = set(skus)
        sku_dict = {sku: 1 for sku in skus}
        rows.append((n, sys.getsizeof(skus), sys.getsizeof(sku_set), sys.getsizeof(sku_dict)))
    return rows
