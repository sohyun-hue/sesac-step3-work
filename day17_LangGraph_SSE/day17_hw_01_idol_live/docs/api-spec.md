# 버추얼 아이돌 API 최종 명세

## 공통 규칙

- 로그인한 회원과 매니저가 쓰는 요청에는 `Authorization: Bearer 토큰` 헤더를 보낸다.
- 요청과 응답 본문은 JSON이며 비밀번호는 응답하지 않는다. 이미지 주소는 서버 기준 상대 경로다. 사진이 없으면 `photo_url`은 `null`이다.
- 일정 시각은 한국 시각(KST)의 실제 존재하는 `YYYY-MM-DDTHH:mm`, 월은 실제 존재하는 `YYYY-MM` 형식이다.
- 비밀번호는 가입과 로그인 모두 앞뒤 공백을 포함해 입력한 그대로 사용한다. 빈 값이나 공백만 있는 값은 422다. 비밀번호가 아닌 문자열은 앞뒤 공백을 제거한 뒤 빈 값인지 확인한다.
- 모든 오류 응답은 문자열인 `detail` 하나를 담은 JSON으로 통일한다. 예: 404 `{"detail":"아이돌을 찾을 수 없습니다"}`, 422 `{"detail":"메시지는 비어 있을 수 없습니다"}`.
- 응답의 데이터는 형식을 보여 주는 예시다.


## 아이돌

라우터 app/api/idols.py · prefix /idols · 2개 기능

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 예시 | 성공 응답 예시 | 상태 코드와 돌려주는 때 |
|---|---|---|---|---|---|---|
| GET | `/idols` | 아이돌 목록 | 누구나 | 없음 | `[{"idol_number": 4, "name": "루온", "image_url": "/profiles/my_idol.png"}]` | 200 조회 성공 |
| GET | `/idols/{idol_number}` | 아이돌 프로필과 사진 주소 | 누구나 | 경로: idol_number는 양의 정수. 예: /idols/4 | `{"idol_number": 4, "name": "루온", "age": 22, "personality": "겁은 많지만 호기심이 더 많은 햇살형", "speaking_style": "밝은 반말", "world": "별빛 마법학교의 견습생", "look": "라벤더색 단발과 진한 갈색 눈, 크림색 니트", "likes": ["별사탕", "따뜻한 코코아"], "catchphrase": "방금 건 연습이야! 반짝, 성공! …아마도?", "image_url": "/profiles/my_idol.png"}` | 200 조회 성공 · 404 없는 아이돌 · 422 번호 형식 오류 |


## 일정

라우터 app/api/schedules.py · prefix /schedules · 1개 기능

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 예시 | 성공 응답 예시 | 상태 코드와 돌려주는 때 |
|---|---|---|---|---|---|---|
| GET | `/schedules` | 일정 목록과 필터 | 누구나 | 선택 쿼리: idol_number(양의 정수), month(YYYY-MM). 둘 다 생략하면 전체. 없는 아이돌 번호로 걸러도 결과는 빈 목록 []. 예: /schedules?idol_number=4&month=2027-01 | `[{"schedule_number": 9, "idol_number": 4, "title": "별 줍는 밤 라이브", "kind": "라이브 방송", "starts_at": "2027-01-21T20:00"}]` | 200 조회 성공 (결과가 없으면 []) · 422 번호 또는 월 형식 오류 |


## 회원과 로그인

라우터 app/api/auth.py · prefix /auth · 3개 기능

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 예시 | 성공 응답 예시 | 상태 코드와 돌려주는 때 |
|---|---|---|---|---|---|---|
| POST | `/auth/signup` | 팬 회원 가입 | 누구나 | `{"username": "starfan", "password": "example-password", "nickname": "별사탕"}` | `{"user_number": 2, "username": "starfan", "nickname": "별사탕", "role": "fan"}` | 201 가입 성공 · 409 중복 아이디 · 422 필수 값 누락 또는 빈 값 |
| POST | `/auth/login` | 로그인하여 토큰 받기 | 누구나 | `{"username": "starfan", "password": "example-password"}` | `{"access_token": "발급된_토큰", "token_type": "bearer"}` | 200 로그인 성공 · 401 아이디 또는 비밀번호 오류 · 422 필수 값 누락 또는 빈 값 |
| GET | `/auth/me` | 내 닉네임과 역할 | 로그인한 회원 | Authorization: Bearer 토큰 | `{"nickname": "별사탕", "role": "fan"}` | 200 조회 성공 · 401 토큰 없음, 오류 또는 만료 |


## 대화

라우터 app/api/chats.py · prefix /idols · 2개 기능

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 예시 | 성공 응답 예시 | 상태 코드와 돌려주는 때 |
|---|---|---|---|---|---|---|
| POST | `/idols/{idol_number}/messages` | 아이돌에게 말 보내기 | 로그인한 회원 | 헤더: Authorization: Bearer 토큰<br>`{"message": "새벽에 별 줍는 모습 사진으로 보내 줘"}` | `{"reply": "별사탕, 같이 주우러 가자!", "photo_url": "/photos/예시.png"}` | 200 응답 성공 · 401 인증 실패 · 404 없는 아이돌 · 422 번호 오류 또는 비어 있거나 공백만 있는 말 |
| GET | `/idols/{idol_number}/messages` | 선택한 아이돌과 내 대화 보기<br>메시지는 저장된 순서대로 오래된 것부터 반환합니다. 시간이 같아도 저장된 순서를 유지합니다. | 로그인한 회원 | 경로: idol_number는 양의 정수. Authorization: Bearer 토큰 | `[{"role": "user", "content": "사진 보내 줘", "photo_url": null}, {"role": "assistant", "content": "같이 별 주우러 가자!", "photo_url": "/photos/예시.png"}]` | 200 조회 성공 (대화가 없으면 []) · 401 인증 실패 · 404 없는 아이돌 · 422 번호 형식 오류 |


### 실시간 대화 API

- 메서드와 주소: `POST /idols/{idol_number}/messages/stream` (`idol_number`는 양의 정수)
- 사용자: 로그인한 회원
- 요청 헤더: `Authorization: Bearer 토큰`, `Content-Type: application/json`
- 요청 본문 예시: `{"message": "안녕!"}`
- 성공: 200, `Content-Type: text/event-stream`. 기존 대화 API와 같은 답을 SSE 이벤트로 전송한다. 아래 이벤트의 `data`는 JSON이다.
- 이벤트 전송 전 오류: 401 토큰 없음·오류·만료, 404 없는 아이돌, 422 비어 있거나 공백만 있는 말.

| 이벤트 이름 | 내용 예시 (`data`) | 보내는 때 |
|---|---|---|
| `status` | `{"message":"사진을 그리고 있습니다"}` | 도구를 실행하기 직전에 매번. 사진 생성도 실행하기 전에 알린다. |
| `text` | `{"content":"안녕, 만나서 반가워!"}` | 기존 서비스가 최종 답을 확정하고 저장한 뒤 |
| `done` | `{"photo_url":null}` | 답을 모두 보낸 뒤 마지막에 한 번. 사진이 있으면 주소를, 없으면 `null`을 담는다. |

도구를 쓰지 않으면 `status`는 보내지 않는다. `status`와 `text`의 순서는 실제 진행에 따르며, `text`의 `content`를 받은 순서대로 이어 붙인다. 각 SSE 이벤트는 빈 줄로 구분한다.


## 메모

라우터 app/api/memories.py · prefix /memories · 2개 기능

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 예시 | 성공 응답 예시 | 상태 코드와 돌려주는 때 |
|---|---|---|---|---|---|---|
| GET | `/memories` | 내 메모 목록 | 로그인한 회원 | Authorization: Bearer 토큰 | `[{"memory_number": 1, "idol_number": 4, "content": "팬이 다음 주 면접을 본다"}]` | 200 조회 성공 (메모가 없으면 []) · 401 인증 실패 |
| DELETE | `/memories/{memory_number}` | 내 메모 삭제 | 로그인한 회원 | 경로: memory_number는 양의 정수. Authorization: Bearer 토큰 | 본문 없음 | 204 삭제 성공 (본문 없음) · 401 인증 실패 · 404 없거나 다른 팬의 메모 · 422 번호 형식 오류 |


## 매니저 일정 관리

라우터 app/api/manager.py · prefix /manager · 1개 기능

| 메서드 | 주소 | 하는 일 | 쓰는 사람 | 요청 예시 | 성공 응답 예시 | 상태 코드와 돌려주는 때 |
|---|---|---|---|---|---|---|
| POST | `/manager/schedules` | 일정 등록 | 매니저 | 헤더: Authorization: Bearer 토큰<br>`{"idol_number": 4, "title": "별 줍는 밤 라이브", "kind": "라이브 방송", "starts_at": "2027-01-21T20:00"}` | `{"schedule_number": 9, "idol_number": 4, "title": "별 줍는 밤 라이브", "kind": "라이브 방송", "starts_at": "2027-01-21T20:00"}` | 201 등록 성공 · 401 인증 실패 · 403 매니저 아님 · 404 없는 아이돌 · 409 같은 아이돌의 같은 시각 일정 · 422 값이 비었거나 시각 형식 오류 |
