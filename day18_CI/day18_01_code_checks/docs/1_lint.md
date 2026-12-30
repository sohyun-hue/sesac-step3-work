# 1단계 린트로 문제 찾기

코드 파일: `01_lint.py`

이 단계를 마치면 실행했을 때 오류가 나지 않던 문제를 린트로 찾아 고칠 수 있습니다.

## 01. 린트, 타입 검사, 테스트

| 검사 | 도구 | 하는 방법 | 찾는 것 |
|---|---|---|---|
| 린트 | ruff | 코드를 읽음 | 만든 적 없는 변수 사용, 쓰지 않는 변수와 import, 이름이 같은 함수 |
| 타입 검사 | mypy | 코드를 읽음 | 타입이 맞지 않는 값, None 을 확인하지 않은 코드 |
| 테스트 | pytest | 코드를 실행함 | 계산이나 저장의 결과가 틀린 곳 |

세 검사는 찾는 것이 서로 다릅니다. 실습 02 에서는 코드를 올릴 때마다 셋을 모두 실행합니다.

## 02. 린트 결과 읽기

```text
F821 Undefined name `stok`
  --> 01_lint.py:73:32
```

첫 줄은 규칙 번호와 문제의 내용이고, 둘째 줄은 파일 이름, 줄 번호, 열 번호(그 줄의 몇 번째 글자인지)입니다. 터미널에서 `Ctrl`(Mac 은 `Cmd`)을 누른 채 둘째 줄을 클릭하면 코드의 그 줄로 이동합니다.

규칙 번호 옆에 `[*]` 이 있으면 ruff 가 `--fix` 로 고쳐 줄 수 있는 문제입니다. 아래는 `os` 를 import 하고 쓰지 않은 예입니다.

```text
F401 [*] `os` imported but unused
  --> 01_lint.py:11:8
help: Remove unused import: `os`
   - import os
```

`help` 는 고치는 방법입니다. `-` 로 시작하는 줄은 지울 코드, `+` 로 시작하는 줄은 더할 코드입니다.

`01_lint.py` 에서 나오는 규칙 번호입니다.

| 규칙 번호 | 뜻 | `[*]` |
|---|---|---|
| `F401` | import 하고 쓰지 않음 | 있음 |
| `F541` | `f` 를 붙인 문자열에 `{}` 가 없음 | 있음 |
| `F811` | 이름이 같은 함수를 다시 만듦 | 없음 |
| `F821` | 만든 적 없는 변수를 사용함 | 없음 |
| `F841` | 변수에 값을 넣고 쓰지 않음 | 없음 |
| `I001` | import 의 순서가 맞지 않음 | 있음 |

결과의 마지막 줄에 나오는 `1 unsafe fix` 는 `F841` 입니다. 자동으로 고치면 실행 결과가 달라질 수 있어 `--fix` 로는 고치지 않습니다.

규칙 번호의 앞 글자는 규칙의 종류입니다. `E` 는 권장하지 않는 작성 방식(예: `is None` 대신 쓴 `== None`), `F` 는 만든 적 없는 변수 사용과 쓰지 않는 변수나 import, `I` 는 import 의 순서입니다. 검사할 규칙은 저장소 맨 위 `pyproject.toml` 의 `[tool.ruff.lint]` 에서 정합니다.

## 03. 예시 실행하기

- [ ] `uv run python 01_lint.py` 를 실행해, 오류 없이 끝나지만 내용이 잘못된 출력 세 줄 찾기
- [ ] 예시 1~4 에서 "고치기 전 잘못된 코드" 주석과 바로 아래 코드를 비교하고, ruff 의 결과와 짝지어 보기

## 04. 직접 하기

- [ ] `uv run ruff check 01_lint.py` 를 실행해 `Found 8 errors.` 보기. 넷은 import 에, 넷은 함수에 있습니다
- [ ] TODO 1: 함수의 문제 넷을 고치기. `F821` 은 재고가 모자랄 때에야 실행되는 줄이라, 파일을 실행했을 때는 드러나지 않았습니다
- [ ] `uv run ruff check 01_lint.py --diff` 를 실행해 `--fix` 로 바뀔 줄을 먼저 보기. 파일은 바뀌지 않습니다
- [ ] TODO 2: `uv run ruff check 01_lint.py --fix` 로 import 정리하기
- [ ] 검사를 다시 실행해 `All checks passed!` 를 보고, 파일을 실행해 잘못됐던 출력 세 줄이 맞게 나오는지 보기

`--fix` 는 TODO 1 을 마친 뒤에 씁니다. 먼저 실행하면 ruff 가 `point_message` 를 고칠 때 `f` 만 지웁니다. `F541` 은 결과에서 사라지지만 고객은 여전히 "point점을 적립했습니다" 를 봅니다.

## 05. 코드 포맷

**코드 포맷**은 코드의 띄어쓰기와 줄바꿈, 따옴표를 정해진 규칙대로 맞추는 일입니다. 오늘 쓰는 린트 규칙은 아래의 고치기 전 코드처럼 띄어쓰기가 빠진 것을 알려 주지 않습니다. 이런 코드는 `ruff format` 이 고칩니다.

```python
total=price*quantity      # 고치기 전
total = price * quantity  # 고친 뒤
```

| 명령 | 하는 일 |
|---|---|
| `uv run ruff check 01_lint.py` | 규칙에 어긋난 곳 찾기 |
| `uv run ruff check 01_lint.py --fix` | 찾은 문제 가운데 `[*]` 이 붙은 것 고치기. import 의 순서도 맞춥니다 |
| `uv run ruff format 01_lint.py` | 띄어쓰기와 줄바꿈 맞추기 |

- [ ] 예시 3 의 `total = price * quantity` 를 `total=price*quantity` 로 바꿔 저장하고 `uv run ruff check 01_lint.py` 를 실행하기. 린트는 그대로 `All checks passed!` 입니다
- [ ] `uv run ruff format 01_lint.py` 를 실행해 `1 file reformatted` 를 보고, 띄어쓰기가 돌아왔는지 보기

포맷의 규칙은 저장소 맨 위 `pyproject.toml` 에서 정합니다. 아래처럼 일부 항목만 정할 수 있고, 적지 않은 항목은 기본값을 씁니다.

| 항목 | 적는 곳 | 정하는 것 | 이 저장소 |
|---|---|---|---|
| `line-length` | `[tool.ruff]` | 한 줄의 최대 너비 | 120 (기본값 88) |
| `quote-style` | `[tool.ruff.format]` | 따옴표의 종류 | 큰따옴표 (기본값) |
| `indent-style` | `[tool.ruff.format]` | 들여쓰기에 쓸 문자 | 스페이스 (기본값) |

- [ ] `uv run ruff format 01_lint.py --line-length 60 --diff` 를 실행해, 한 줄의 너비를 60 으로 정하면 어느 줄이 나뉘는지 보기. 여기서도 `--diff` 는 파일을 바꾸지 않습니다

팀원이 모두 같은 포맷 규칙을 쓰면 띄어쓰기나 줄바꿈만 바뀐 줄이 줄어 PR 을 읽기 쉽습니다. 실습 02 의 CI 는 포맷이 규칙에 맞는지도 확인합니다.

## 06. 주석으로 검사에서 제외하기

ruff 가 문제로 알려 준 코드를 일부러 그렇게 썼다면, 줄 끝에 주석을 붙여 그 줄을 그 규칙의 검사에서 제외합니다.

```python
from bookstore import find_price, shipping_fee  # noqa: F401  다른 파일이 이 파일에서 find_price 를 import 합니다
```

`F401` 은 import 하고 쓰지 않은 것을 찾는 규칙의 번호입니다. `find_price` 를 이 파일에서 쓰지 않으므로, 주석이 없으면 `F401` 이 나옵니다.

| 주석 | 하는 일 |
|---|---|
| `# noqa: F401` | 이 줄에서는 `F401` 을 알려 주지 않습니다 |
| `# fmt: skip` | 이 줄은 `ruff format` 이 고치지 않습니다 |

고칠 수 있는 문제는 고칩니다. 검사에서 제외할 때는 규칙 번호와 이유를 함께 적습니다. 번호 없이 `# noqa` 만 적으면 그 줄의 다른 문제도 모두 가려집니다.

- [ ] 파일 위쪽의 import 를 `from bookstore import find_price, shipping_fee` 로 바꾸고 린트를 실행해 `F401` 보기
- [ ] 줄 끝에 위 예시의 주석을 적고 다시 실행해 `All checks passed!` 보기. `--fix` 를 붙여 실행해도 `find_price` 가 지워지지 않습니다
- [ ] import 를 원래대로 되돌리기
