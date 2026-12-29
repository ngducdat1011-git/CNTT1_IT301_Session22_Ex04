"""Tính cước taxi Vinasun theo bậc quãng đường: tra bậc bằng bisect, cước lũy tiến theo từng bậc."""
from bisect import bisect_left
import re

LIMITS = [10, 100, 300]  # ngưỡng bậc theo đơn vị 0,1 km: đến 1 km, đến 10 km, đến 30 km, trên 30 km
RATES = {"4": [12000, 15800, 13600, 11000], "7": [13000, 17600, 15000, 12400]}  # đồng/km mỗi bậc
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}

_KM_PATTERN = re.compile(r"^\d+(?:\.\d)?$")
_ERR_CAR = "Loại xe phải là 4 hoặc 7"
_ERR_KM = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
_ERR_EMPTY = "Chưa nhập chuyến nào"


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Loại xe "4" hoặc "7"; trả chuỗi đã bỏ khoảng trắng."""
    car = text.strip()
    if car not in RATES:
        raise ValueError(_ERR_CAR)
    return car


def parse_km(text):
    """Đọc quãng đường "12.5" (tối đa một chữ số thập phân, 0.1 đến 999.9); trả số nguyên theo đơn vị 0,1 km."""
    cleaned = text.strip()
    if not _KM_PATTERN.match(cleaned):
        raise ValueError(_ERR_KM)

    if "." in cleaned:
        whole_str, frac_str = cleaned.split(".", 1)
        tenths = int(whole_str) * 10 + int(frac_str)
    else:
        tenths = int(cleaned) * 10

    if tenths < 1 or tenths > 9999:
        raise ValueError(_ERR_KM)
    return tenths


def tier_of(tenths):
    """Bậc (0 đến 3) của quãng đường; ngưỡng thuộc bậc dưới ("đến 10 km" gồm 10 km). Dùng bisect, không if."""
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Cước lũy tiến (đồng): mỗi bậc tính phần quãng đường nằm trong bậc đó nhân đơn giá của bậc."""
    rates = RATES[car]
    bounds = [0] + LIMITS + [10**9]
    total = 0
    for idx, rate in enumerate(rates):
        low = bounds[idx]
        high = bounds[idx + 1]
        if tenths <= low:
            break
        segment = (tenths if tenths < high else high) - low
        total += segment * rate // 10
    return total


def many_trips(car, text):
    """Đọc "12.5; 0.8; 31" (bỏ phần rỗng); trả list (quãng đường, bậc, cước). Sai một chuyến thì báo "Chuyến thứ <k>: <lỗi>"."""
    parts = [part.strip() for part in text.split(";") if part.strip()]
    if not parts:
        raise ValueError(_ERR_EMPTY)

    results = []
    for idx, part in enumerate(parts, start=1):
        try:
            tenths = parse_km(part)
        except ValueError as error:
            raise ValueError(f"Chuyến thứ {idx}: {error}") from error
        tier = tier_of(tenths)
        results.append((tenths, tier, fare(car, tenths)))
    return results