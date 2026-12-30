# 3단계 테스트로 결과 확인하기

코드 파일: `03_shop_test.py`, 테스트할 코드: `bookstore.py`

이 단계를 마치면 규칙이 바뀌는 값을 골라 테스트하고, 테스트마다 새 DB 를 준비할 수 있습니다.

## 01. 어제 쓴 테스트

```python
def test_free_shipping() -> None:
    assert shipping_fee(50000) == 0  # 실제값 == 기대값
```

어제 Mock 모델을 확인할 때 쓴 `test_` 함수와 `assert` 입니다. 린트와 타입 검사는 배송비가 맞는지 모르지만, 테스트는 코드를 실행해 확인합니다. 오늘은 여기에 parametrize 와 fixture 를 더합니다.

## 02. 경계값과 parametrize

배송비는 5만 원에서 바뀝니다. 규칙이 바뀌는 값과 그 앞뒤의 값을 **경계값** 이라고 합니다. **parametrize** 는 테스트 하나를 값만 바꿔 여러 번 실행합니다.

```python
@pytest.mark.parametrize(("order_total", "fee"), [(49999, 3000), (50000, 0), (50001, 0)])
def test_shipping_fee(order_total: int, fee: int) -> None:
    assert shipping_fee(order_total) == fee
```

`(49999, 3000)` 처럼 입력과 기대값을 묶은 괄호 하나마다 테스트를 한 번 실행합니다. 첫 번째 실행에서는 `order_total` 이 49999, `fee` 가 3000 입니다.

## 03. fixture 로 데이터와 DB 준비하기

**fixture** 는 테스트에 필요한 데이터나 DB 연결을 만들어 넘겨주는 함수입니다. 테스트 함수의 인자에 fixture 의 이름을 적으면, pytest 가 그 함수를 실행해 돌려준 값을 넣어 줍니다.

```python
@pytest.fixture
def stock() -> dict[str, int]:
    return {"겨울 여행": 7}


def test_sell(stock: dict[str, int]) -> None:  # stock 에 위 함수가 돌려준 딕셔너리가 들어옵니다
    stock["겨울 여행"] -= 2
    assert stock["겨울 여행"] == 5
```

fixture 는 기본으로 테스트마다 새로 실행합니다. 책을 사는 테스트가 DB 의 재고를 바꿔도, 다음 테스트는 새로 복사한 DB 를 받습니다.

<img src="images/fixture.webp" width="720" alt="원본 DB 를 테스트마다 임시 폴더에 복사해, 테스트 1 은 재고가 7에서 5로 바뀌고 테스트 2 는 다시 7에서 시작하는 그림">

DB 연결처럼 테스트 뒤에 정리할 것이 있으면 `return` 대신 `yield` 를 씁니다. FastAPI 의존성처럼 `yield` 앞이 준비, 뒤가 정리입니다.

## 04. 테스트 결과 읽기

맨 아래 요약에서 통과하지 못한 테스트의 이름을 찾고, 위로 올라가 그 테스트의 `E` 로 시작하는 줄을 봅니다.

| 요약에 나온 결과 | 뜻 | `E` 줄의 예 |
|---|---|---|
| `FAILED` | 테스트 함수를 실행했지만 통과하지 못함 | `assert 3000 == 0`: 실제값은 3000, 기대값은 0 |
| `ERROR` | 테스트 함수 밖에서 오류가 남. 주로 fixture 를 실행하다 남 | `fixture 'cart' not found`: `cart` 라는 fixture 가 없음 |

`FAILED` 이면 코드와 기대값 가운데 어느 쪽이 틀렸는지 봅니다. `fixture '...' not found` 이면 fixture 의 이름과 함수 위의 `@pytest.fixture`, parametrize 에 적은 인자 이름을 봅니다.

## 05. 예시 실행하기

- [ ] `uv run pytest 03_shop_test.py -v` 를 실행해 `6 passed, 3 errors` 보기. 오류 셋은 TODO 5, 6 을 아직 채우지 않아서 납니다
- [ ] `test_shipping_fee` 하나가 세 줄로 나오는지 보기. 대괄호 안은 그 테스트에 넣은 입력과 기대값입니다

## 06. 직접 하기

- [ ] TODO 5: 재고가 4권인 책을 3권, 4권, 5권 살 때를 parametrize 로 테스트하기
- [ ] TODO 6: 책 두 권이 든 장바구니를 fixture 로 만들기
- [ ] 다시 실행해 `11 passed` 보기

코드가 틀렸을 때 테스트가 실패하는지도 확인합니다.

- [ ] `bookstore.py` 의 `shipping_fee` 에서 `>=` 를 `>` 로 바꾸고 테스트를 실행해, 5만 원을 넣은 테스트 둘만 `FAILED` 인지 보기. `E` 줄에서 실제값과 기대값을 찾습니다
- [ ] 바꾼 곳을 되돌리고 다시 `11 passed` 보기

49,999원과 50,001원만 테스트했다면 이 실수를 찾지 못합니다.
