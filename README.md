# API Integration Example

Python 표준 라이브러리만 사용해 외부 REST API를 호출하는 예제입니다. 공통 API 호출 로직은 `src/api_client.py`에 모아두고, 실행 예제는 `src/example_app.py`에서 환경변수로 API 정보를 받아 호출합니다.

## 구성

- `src/api_client.py`: GET/POST/PUT/PATCH/DELETE, Bearer 토큰, JSON 요청/응답, 오류 처리를 지원하는 재사용 API 클라이언트
- `src/example_app.py`: 환경변수 기반 API 호출 예제
- `tests/test_api_client.py`: 로컬 테스트 서버를 이용한 API 클라이언트 테스트

## 실행 방법

```bash
export API_BASE_URL="https://api.example.com"
export API_KEY="your-api-key"
export API_RESOURCE_PATH="/status"

python3 src/example_app.py
```

`API_KEY`는 선택 사항이며, 값이 있으면 `Authorization: Bearer <API_KEY>` 헤더로 전송됩니다.

## 코드에서 사용하기

```python
from src.api_client import ApiClient

client = ApiClient(base_url="https://api.example.com", api_key="your-api-key")
response = client.get("/items", params={"page": 1})

print(response.status_code)
print(response.data)
```

## 테스트

```bash
python3 -m unittest discover
```
