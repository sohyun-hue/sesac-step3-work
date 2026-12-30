# 18일차 실습 01 린트, 타입 검사, 테스트

온라인 서점의 짧은 코드로 린트, 타입 검사, 테스트를 하나씩 익힙니다. 코드 파일마다 개념 설명과 예시가 먼저 나오고, 그 개념을 따라 해 보는 TODO 가 이어집니다. API 키는 쓰지 않습니다.

## 01. 파일 안내

| 단계 | 코드 | 배우는 것 | 교재 | TODO |
|---|---|---|---|---|
| 1 | `01_lint.py` | ruff 의 결과를 읽고, 실행해도 오류가 나지 않던 문제 고치기. 코드의 띄어쓰기와 줄바꿈 맞추기 | [1단계](docs/1_lint.md) | 1~2 |
| 2 | `02_types.py` | mypy 의 결과를 읽고, 타입이 맞지 않는 값과 None 을 확인하지 않은 코드 고치기 | [2단계](docs/2_types.md) | 3~4 |
| 3 | `03_shop_test.py` | pytest 로 경계값 테스트하기, fixture 로 임시 DB 준비하기 | [3단계](docs/3_test.md) | 5~6 |

- `bookstore.py`: 배송비, 장바구니 합계, 재고를 계산하는 코드입니다. 세 단계의 코드가 모두 import 합니다. 완성된 코드입니다
- `bookstore.db`: 책 12권이 든 SQLite DB 입니다. 수업용 샘플 데이터입니다

## 02. 실행

VS Code 에서 저장소 폴더 `sesac-step3-practice` 를 열고, 새 터미널에서 이 폴더로 옮깁니다.

```bash
cd 내작업/day18_CI/day18_01_code_checks
```

| 단계 | 코드 실행 | 검사 |
|---|---|---|
| 1 | `uv run python 01_lint.py` | `uv run ruff check 01_lint.py` |
| 2 | `uv run python 02_types.py` | `uv run mypy 02_types.py` |
| 3 | - | `uv run pytest 03_shop_test.py -v` |

## 03. 실습 순서

1. 단계의 교재를 열어 핵심 개념을 봅니다
2. 예시 코드를 읽고 검사를 실행합니다
3. 코드 파일의 TODO 를 채우고 검사를 다시 실행해 확인합니다

세 단계를 마치면 `day18_02_shop_ci` 폴더의 README 로 갑니다. 같은 세 검사를 쇼핑몰 서비스에 씁니다.
