"""3단계: 테스트로 계산과 저장이 맞는지 확인합니다. 테스트할 코드는 bookstore.py 입니다.

배우는 것: 테스트 하나를 여러 값으로 실행하기(parametrize), 테스트마다 필요한 데이터를 새로 준비하기(fixture)
직접 하기: 재고의 경계값 테스트하기(TODO 5), 장바구니 fixture 만들기(TODO 6)

실행: uv run pytest 03_shop_test.py -v
"""

import shutil
import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest
from bookstore import (
    DB_PATH,
    buy,
    cart_total,
    open_connection,
    read_stock,
    shipping_fee,
)

# ---------- 설명: 테스트 ----------
# 어제 Mock 모델을 확인할 때 쓴 test_ 함수와 assert 를 그대로 씁니다. 아래 예시에서는 왼쪽이 실제값, 오른쪽이 기대값입니다


# ---------- 예시 1: 테스트 하나 ----------
def test_free_shipping() -> None:
    """5만 원을 주문하면 배송비가 0원입니다."""
    assert shipping_fee(50000) == 0


# ---------- 설명: parametrize ----------
# parametrize: 테스트 하나를 입력과 기대값만 바꿔 가며 여러 번 실행하는 pytest 의 기능입니다
# 경계값: 규칙이 바뀌는 값과 그 앞뒤의 값입니다. "이상" 과 "초과" 를 헷갈린 실수가 여기서 드러납니다


# ---------- 예시 2: 배송비의 경계값 ----------
@pytest.mark.parametrize(("order_total", "fee"), [(49999, 3000), (50000, 0), (50001, 0)])
def test_shipping_fee(order_total: int, fee: int) -> None:
    """입력과 기대값을 묶은 괄호 하나마다 테스트를 한 번 실행합니다. 값은 차례로 order_total 과 fee 에 들어갑니다."""
    assert shipping_fee(order_total) == fee


# ---------- 설명: fixture ----------
# fixture: 테스트에 필요한 데이터나 DB 연결을 만들어 넘겨주는 pytest 의 기능입니다. 기본으로 테스트마다 새로 만듭니다
# 테스트 함수의 인자에 fixture 의 이름을 적으면 pytest 가 준비한 값을 넣어 줍니다
# yield 앞은 테스트 전의 준비, yield 뒤는 테스트 후의 정리입니다. FastAPI 의존성의 yield 와 같습니다
# 정리할 것이 없으면 return 으로 돌려줍니다
# tmp_path: pytest 가 미리 만들어 둔 fixture 입니다. 테스트마다 새 임시 폴더를 줍니다


# ---------- 예시 3: 임시 DB ----------
@pytest.fixture
def connection(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    """bookstore.db 를 임시 폴더에 복사해 엽니다. 테스트에서 책을 사도 원본은 바뀌지 않습니다."""
    copied = tmp_path / "bookstore.db"
    shutil.copy(DB_PATH, copied)
    opened = open_connection(copied)
    yield opened
    opened.close()


def test_buy_decreases_stock(connection: sqlite3.Connection) -> None:
    """재고가 7권인 책을 2권 사면 5권이 남습니다."""
    assert buy(connection, "겨울 여행", 2)
    assert read_stock(connection, "겨울 여행") == 5


def test_each_test_gets_new_db(connection: sqlite3.Connection) -> None:
    """앞 테스트에서 2권을 샀지만, 새로 복사한 DB 를 받으므로 재고는 다시 7권입니다."""
    assert read_stock(connection, "겨울 여행") == 7


# ---------- 직접 하기: 재고의 경계값 ----------
# TODO 5: 함수 위에 parametrize 를 적어, 재고가 4권인 책을 3권, 4권, 5권 살 때를 테스트합니다
# 인자 이름은 quantity(사는 수량), bought(샀으면 True), left(남은 재고) 입니다. 5권은 살 수 없고 재고가 그대로입니다
# 형식: @pytest.mark.parametrize(("이름", "이름", "이름"), [(값, 값, 값), (값, 값, 값)])
def test_buy_stock(connection: sqlite3.Connection, quantity: int, bought: bool, left: int) -> None:
    """책을 산 결과와 남은 재고를 확인합니다."""
    assert buy(connection, "그림으로 보는 통계", quantity) == bought
    assert read_stock(connection, "그림으로 보는 통계") == left


# ---------- 직접 하기: 장바구니 fixture ----------
# TODO 6: cart 를 fixture 로 만들고, "쉽게 배우는 AI" 와 "처음 만나는 파이썬" 이 든 리스트를 돌려줍니다
# 형식: 함수 위에 @pytest.fixture 를 적습니다
def cart() -> list[str]:
    """책 두 권이 든 장바구니입니다."""
    pass


def test_remove_from_cart(connection: sqlite3.Connection, cart: list[str]) -> None:
    """한 권을 빼면 남은 책의 가격 24,000원이 합계입니다."""
    cart.remove("처음 만나는 파이썬")
    assert cart_total(connection, cart) == 24000


def test_each_test_gets_new_cart(connection: sqlite3.Connection, cart: list[str]) -> None:
    """앞 테스트에서 한 권을 뺐지만, 새 장바구니에는 두 권이 있어 합계는 42,000원입니다."""
    assert cart_total(connection, cart) == 42000
