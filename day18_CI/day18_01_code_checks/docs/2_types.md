# 2단계 타입 검사로 문제 찾기

코드 파일: `02_types.py`

이 단계를 마치면 함수에 타입이 맞지 않는 값을 넘기는 코드와 None 을 확인하지 않은 코드를 실행하기 전에 찾을 수 있습니다.

## 01. 타입 힌트

```python
def find_price(connection: sqlite3.Connection, title: str) -> int | None:
```

`title` 은 문자열로 받고, 정수나 None 을 돌려준다는 뜻입니다. 파이썬은 실행할 때 타입 힌트를 확인하지 않습니다. mypy 가 코드를 읽어 적어 둔 타입과 다르게 쓴 곳을 찾습니다.

## 02. 타입 검사 결과 읽기

```text
02_types.py:55: error: Unsupported operand types for - ("None" and "int")  [operator]
02_types.py:55: note: Left operand is of type "int | None"
```

파일 이름, 줄 번호, 문제의 내용 순서입니다. 맨 뒤 대괄호 안의 `operator` 는 문제의 종류를 나타내는 **오류 코드**입니다. `note` 는 바로 위 문제에 덧붙인 설명입니다. 55번째 줄의 뺄셈은 왼쪽 값이 None 이면 오류가 납니다. `find_price` 는 없는 책이면 None 을 돌려주는데, 그 경우를 확인하지 않았습니다. 책이 있으면 이 줄에서 오류가 나지 않습니다.

| 오류 코드 | 오류 메시지의 예 | 뜻 |
|---|---|---|
| `arg-type` | `has incompatible type "str"; expected "int"` | 정수를 받는 인자에 문자열을 넘김 |
| `operator` | `Unsupported operand types for - ("int" and "str")` | 정수에서 문자열을 뺄 수 없음 |
| `attr-defined` | `"list[str]" has no attribute "join"` | 리스트에는 `join` 이 없음. `join` 은 문자열의 기능임 |

## 03. 예시 실행하기

- [ ] `uv run python 02_types.py` 를 실행해 오류 없이 끝나는지 보기
- [ ] 예시 1, 2 에서 "고치기 전 잘못된 코드" 주석과 바로 아래 코드를 비교하고, mypy 의 결과와 짝지어 보기

## 04. 직접 하기

- [ ] `uv run mypy 02_types.py` 를 실행해 `Found 3 errors` 보기
- [ ] TODO 3: 세 함수의 문제를 고치고 다시 실행해 `Success` 보기
- [ ] TODO 4: `add_point` 에 타입 힌트를 적고 다시 실행해, 새로 나온 오류를 읽고 고치기
- [ ] 파일 맨 아래 세 줄의 `# ` 을 지우고 `uv run python 02_types.py` 를 실행해, 고친 함수의 결과 보기

TODO 4 의 문제는 처음부터 있었습니다. 인자에 타입 힌트가 없으면 어떤 값을 넘겨도 mypy 가 맞는지 틀린지 알 수 없습니다. 그래서 함수의 인자와 돌려주는 값에는 타입 힌트를 적습니다.

## 05. 주석으로 검사에서 제외하기

한 줄의 타입 오류를 검사에서 제외할 때는 줄 끝에 `# type: ignore[오류 코드]` 를 붙입니다. 잘못된 값을 일부러 넘겨 보는 테스트처럼, 고치면 안 되는 줄에 씁니다.

- [ ] 파일 맨 아래에 다음 줄을 더하고 `uv run mypy 02_types.py` 를 실행해 `[arg-type]` 보기. 들여쓰기는 4칸입니다

  ```python
      print("[숫자를 넘기면]", fee_from_input(30000))
  ```

- [ ] 줄 끝에 `  # type: ignore[arg-type]` 을 적고 다시 실행해 `Success` 보기
- [ ] `30000` 을 `"30000"` 으로 바꾸고 다시 실행해 `Unused "type: ignore" comment` 보기. 코드에 문제가 없는데 주석이 남아 있으면 mypy 가 알려 줍니다
- [ ] 더한 줄을 지우기
