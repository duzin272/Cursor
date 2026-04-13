# Risk Management Platform

간단한 리스크 관리 플랫폼 API입니다.  
Python 표준 라이브러리만 사용하여 구성되어 별도 패키지 설치 없이 실행할 수 있습니다.

## 주요 기능

- 리스크 등록/조회/수정/삭제 (CRUD)
- 확률(1~5) x 영향도(1~5) 기반 점수 계산
- 자동 리스크 등급 분류 (`low`, `medium`, `high`, `critical`)
- 상태 기반 추적 (`open`, `monitoring`, `mitigated`, `closed`)
- 대시보드 요약 (`/dashboard`) 제공

## 프로젝트 구조

```
.
├── main.py
├── risk_platform
│   ├── __init__.py
│   ├── api.py
│   ├── models.py
│   ├── repository.py
│   └── service.py
└── tests
    ├── test_api.py
    └── test_service.py
```

## 실행 방법

```bash
python3 main.py --host 0.0.0.0 --port 8080 --db-path risk_platform.db
```

기본 서버 주소: `http://localhost:8080`

## API 엔드포인트

- `GET /health` : 서버 상태 확인
- `POST /risks` : 리스크 생성
- `GET /risks` : 리스크 목록 조회 (필터: `status`, `category`, `owner`, `search`)
- `GET /risks/{id}` : 단건 조회
- `PUT /risks/{id}` : 리스크 수정
- `DELETE /risks/{id}` : 리스크 삭제
- `GET /dashboard` : 리스크 요약 통계

### 생성 요청 예시

```bash
curl -X POST http://localhost:8080/risks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Cloud outage",
    "description": "Single region dependency",
    "category": "infrastructure",
    "owner": "platform-team",
    "probability": 3,
    "impact": 5,
    "tags": ["cloud", "availability"]
  }'
```

## 테스트 실행

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```
