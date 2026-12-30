"""1단계: 린트로 코드의 문제를 찾아 고칩니다. 온라인 서점이 고객에게 보여 주는 글을 만드는 코드입니다.

배우는 것: 코드를 실행하지 않고 ruff 로 문제 찾기, 결과의 규칙 번호와 줄 번호 읽기
직접 하기: 함수의 문제 넷 고치기(TODO 1), import 정리하기(TODO 2)

실행: uv run python 01_lint.py
린트: uv run ruff check 01_lint.py
"""

from bookstore import shipping_fee

# ---------- 설명: 린트 ----------
# 린트: 코드를 실행하지 않고 읽어서, 정해 둔 규칙에 어긋난 곳을 찾는 검사입니다. 이 수업은 ruff 를 씁니다
# 결과에는 규칙 번호와 문제의 내용이 나오고, 그 아래에 파일 이름과 줄 번호가 나옵니다
# 예시 1~4 는 이미 고친 코드입니다. "고치기 전 잘못된 코드" 주석과 바로 아래 코드를 비교합니다


# ---------- 예시 1: 만든 적 없는 변수 사용 ----------
# ruff 결과: F821 Undefined name `titel`
# 파이썬은 잘못된 줄을 실행할 때에야 오류를 냅니다. 품절된 책이 없는 동안에는 문제가 있는지 알 수 없습니다
def stock_message(title: str, stock: int) -> str:
    """책의 재고를 알려 줍니다."""
    if stock == 0:
        # 고치기 전 잘못된 코드: return f"{titel}: 품절입니다"
        return f"{title}: 품절입니다"
    return f"{title}: {stock}권 남았습니다"


# ---------- 예시 2: 중괄호를 빠뜨린 f-string ----------
# ruff 결과: F541 f-string without any placeholders
# 고치기 전 코드도 오류 없이 실행되지만, 고객은 "배송비는 fee원입니다" 를 봅니다
def fee_message(fee: int) -> str:
    """배송비를 알려 줍니다."""
    # 고치기 전 잘못된 코드: return f"배송비는 fee원입니다"
    return f"배송비는 {fee}원입니다"


# ---------- 예시 3: 값을 넣고 쓰지 않은 변수 ----------
# ruff 결과: F841 Local variable `total` is assigned to but never used
# 계산한 값을 쓰지 않았다면 다른 변수를 잘못 쓴 것일 수 있습니다
def total_message(price: int, quantity: int) -> str:
    """책값의 합계를 알려 줍니다."""
    total = price * quantity
    # 고치기 전 잘못된 코드: return f"합계는 {price}원입니다"
    return f"합계는 {total}원입니다"


# ---------- 예시 4: 이름이 같은 함수 ----------
# ruff 결과: F811 Redefinition of unused `cart_notice`
# 이름이 같으면 나중에 만든 함수가 앞의 함수를 덮어씁니다. 책을 담아도 고객은 "장바구니에서 뺐습니다" 를 봅니다
# 고치기 전 잘못된 코드: def cart_notice(title: str) -> str:
def cart_add_notice(title: str) -> str:
    """책을 담았다고 알립니다."""
    return f"{title}: 장바구니에 담았습니다"


# 고치기 전 잘못된 코드: def cart_notice(title: str) -> str:
def cart_remove_notice(title: str) -> str:
    """책을 뺐다고 알립니다."""
    return f"{title}: 장바구니에서 뺐습니다"


# ---------- 직접 하기: 린트로 찾아 고치기 ----------
# TODO 1: 파일을 실행해 출력에서 잘못된 곳을 찾고, 린트를 실행해 아래 함수들의 문제 넷을 고칩니다
# F821 은 예시 1, F541 은 예시 2, F841 은 예시 3, F811 은 예시 4 와 같은 문제입니다
# 이름이 같은 두 함수 가운데 배송 알림 함수의 이름을 delivery_notice 로 바꿉니다
def order_message(title: str, stock: int, quantity: int) -> str:
    """주문한 결과를 알려 줍니다."""
    if quantity > stock:
        return f"{title}: 재고가 {stok}권이라 주문할 수 없습니다"
    return f"{title}: {quantity}권을 주문했습니다"


def coupon_price(price: int) -> int:
    """1,000원 할인한 가격을 계산합니다."""
    discounted = price - 1000
    return price


def point_message(point: int) -> str:
    """적립한 포인트를 알려 줍니다."""
    return "point점을 적립했습니다"


def order_notice(order_number: int) -> str:
    """주문을 받았다고 알립니다."""
    return f"{order_number}번 주문을 받았습니다"


def order_notice(order_number: int) -> str:
    """배송을 시작했다고 알립니다."""
    return f"{order_number}번 주문의 배송을 시작했습니다"


# TODO 2: uv run ruff check 01_lint.py --fix 를 실행해 파일 맨 위의 import 를 정리합니다
# 규칙 번호: F401 쓰지 않는 import, I001 import 의 순서
# --fix: ruff 가 자동으로 고칠 수 있는 문제를 고치는 옵션입니다. TODO 1 을 마친 뒤에 씁니다


if __name__ == "__main__":
    print("[예시 1]", stock_message("겨울 여행", 7))
    print("[예시 2]", fee_message(shipping_fee(30000)))
    print("[예시 3]", total_message(15000, 2))
    print("[예시 4]", cart_add_notice("겨울 여행"))
    print("[2권 주문]", order_message("겨울 여행", 7, 2))
    print("[1,000원 할인한 가격]", coupon_price(15000))
    print("[포인트 750점 적립]", point_message(750))
    print("[501번 주문을 받은 직후]", order_notice(501))
