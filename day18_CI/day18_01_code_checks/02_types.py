"""2단계: 타입 검사로 타입이 맞지 않는 곳을 찾아 고칩니다.

배우는 것: 타입 힌트 읽기, 타입이 맞지 않는 값과 None 을 확인하지 않은 코드를 mypy 로 찾기
직접 하기: 세 함수의 문제 고치기(TODO 3), 타입 힌트 적기(TODO 4)

실행:      uv run python 02_types.py
타입 검사: uv run mypy 02_types.py
"""

import sqlite3
from contextlib import closing

from bookstore import find_price, open_connection, shipping_fee

# ---------- 설명: 타입 힌트와 타입 검사 ----------
# 타입: 값의 종류입니다. int 는 정수, str 은 문자열, list[str] 은 문자열의 리스트, None 은 값이 없다는 뜻입니다
# 타입 힌트: 함수가 받는 값과 돌려주는 값의 타입을 적은 것입니다. 파이썬은 실행할 때 타입 힌트를 확인하지 않습니다
# 타입 검사: 코드를 실행하지 않고 읽어서, 적어 둔 타입과 다르게 쓴 값을 찾는 검사입니다. 이 수업은 mypy 를 씁니다
# 예시 1, 2 는 이미 고친 코드입니다. "고치기 전 잘못된 코드" 주석과 바로 아래 코드를 비교합니다


# ---------- 예시 1: 정수 대신 문자열을 넘긴 코드 ----------
# mypy 결과: Argument 1 to "shipping_fee" has incompatible type "str"; expected "int"
# 화면에 입력한 값은 숫자를 적어도 문자열로 옵니다. int 로 바꿔 넘깁니다
def fee_from_input(typed: str) -> int:
    """화면에 입력한 주문 금액으로 배송비를 계산합니다."""
    # 고치기 전 잘못된 코드: return shipping_fee(typed)
    return shipping_fee(int(typed))


# ---------- 예시 2: None 을 확인하지 않은 코드 ----------
# mypy 결과: Argument 1 to "shipping_fee" has incompatible type "int | None"; expected "int"
# int | None: 정수이거나 None 이라는 뜻입니다. find_price 는 없는 책이면 None 을 돌려줍니다
def fee_for_book(connection: sqlite3.Connection, title: str) -> int | None:
    """책 한 권을 살 때의 배송비를 계산합니다. 없는 책이면 None 을 돌려줍니다."""
    # 고치기 전 잘못된 코드: return shipping_fee(find_price(connection, title))
    price = find_price(connection, title)
    if price is None:
        return None
    return shipping_fee(price)


# ---------- 직접 하기: 타입 검사로 찾아 고치기 ----------
# TODO 3: 타입 검사를 실행해 아래 세 함수의 문제를 고칩니다. 문제가 드러나는 호출이 아직 없어, 파일을 실행하면 오류 없이 끝납니다
# 없는 책이면 fee_for_book 처럼 None 을 돌려줍니다
# 리스트의 문자열을 하나로 잇는 형식: ", ".join(리스트)
def left_for_free_shipping(typed: str) -> int:
    """무료 배송까지 남은 금액을 계산합니다. typed 는 화면에 입력한 주문 금액입니다."""
    return 50000 - typed


def coupon_price(connection: sqlite3.Connection, title: str) -> int | None:
    """책의 가격에서 1,000원을 할인합니다."""
    price = find_price(connection, title)
    return price - 1000


def cart_text(cart: list[str]) -> str:
    """장바구니에 담은 책의 제목을 쉼표로 잇습니다."""
    return cart.join(", ")


# ---------- 직접 하기: 타입 힌트 적기 ----------
# TODO 4: add_point 의 인자와 돌려주는 값에 타입 힌트를 적고 타입 검사를 다시 실행합니다
# 타입 힌트를 적기 전에는 찾지 못하던 문제가 point_message 에서 나옵니다. 나온 문제를 고칩니다
# 형식: def 함수(인자: 타입, 인자: 타입) -> 돌려주는 값의 타입:
def add_point(point, price):
    """가지고 있던 포인트에 책값의 5퍼센트를 더합니다."""
    return point + price * 5 // 100


def point_message() -> str:
    """15,000원짜리 책을 산 뒤의 포인트를 알려 줍니다."""
    return f"포인트는 {add_point(1000, '15000')}점입니다"


if __name__ == "__main__":
    with closing(open_connection()) as connection:
        print("[예시 1] 30,000원 주문의 배송비:", fee_from_input("30000"))
        print("[예시 2] 없는 책의 배송비:", fee_for_book(connection, "없는 책"))
        print("[할인한 가격]", coupon_price(connection, "겨울 여행"))
    # TODO 3, 4 를 마치면 아래 세 줄 맨 앞의 "# " 을 지우고 실행해 결과를 봅니다
    # print("[무료 배송까지 남은 금액]", left_for_free_shipping("30000"))
    # print("[장바구니]", cart_text(["겨울 여행", "처음 만나는 파이썬"]))
    # print("[책을 산 뒤]", point_message())
