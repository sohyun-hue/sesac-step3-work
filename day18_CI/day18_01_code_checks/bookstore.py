"""온라인 서점의 주문 계산입니다. 1~3단계에서 검사할 코드이고, 완성된 코드입니다.

데이터: bookstore.db 의 books 테이블. 책 12권의 제목, 분류, 가격, 재고가 있습니다. 수업용 샘플 데이터입니다.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "bookstore.db"


def open_connection(path: Path = DB_PATH) -> sqlite3.Connection:
    """DB 연결을 열어 돌려줍니다."""
    return sqlite3.connect(path)


def shipping_fee(order_total: int) -> int:
    """배송비를 계산합니다. 주문 금액이 5만 원 이상이면 0원, 아니면 3,000원입니다."""
    if order_total >= 50000:
        return 0
    return 3000


def find_price(connection: sqlite3.Connection, title: str) -> int | None:
    """책의 가격을 찾습니다. 없는 책이면 None 을 돌려줍니다."""
    row = connection.execute("SELECT price FROM books WHERE title = ?", (title,)).fetchone()
    return row[0] if row else None


def cart_total(connection: sqlite3.Connection, cart: list[str]) -> int:
    """장바구니에 담은 책의 가격을 더합니다. 없는 책은 더하지 않습니다."""
    return sum(find_price(connection, title) or 0 for title in cart)


def read_stock(connection: sqlite3.Connection, title: str) -> int:
    """책의 재고를 읽습니다."""
    return connection.execute("SELECT stock FROM books WHERE title = ?", (title,)).fetchone()[0]


def buy(connection: sqlite3.Connection, title: str, quantity: int) -> bool:
    """재고가 충분하면 줄이고 True 를, 모자라면 그대로 두고 False 를 돌려줍니다."""
    with connection:
        updated = connection.execute(
            "UPDATE books SET stock = stock - ? WHERE title = ? AND stock >= ?",
            (quantity, title, quantity),
        )
    return updated.rowcount == 1
