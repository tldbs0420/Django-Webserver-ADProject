# Game Feedback Hub

Django 기반 게임 피드백 관리 플랫폼입니다.  
게임 개발자는 게임을 등록하고, 일반 사용자는 게임별 리뷰, 피드백, 버그 제보를 작성할 수 있습니다.

## 실행 환경

- Python 가상환경 사용
- SQLite 기본 사용
- 업로드 파일은 `media/` 폴더에 저장

## 실행 방법

### 1. 가상환경 생성 및 활성화

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

macOS / Linux:

```bash
python -m venv venv
source venv/bin/activate
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 데이터베이스 마이그레이션

```bash
python manage.py migrate
```

### 4. 데모 데이터 생성

```bash
python manage.py seed_demo
```

대량 테스트 데이터가 필요한 경우:

```bash
python manage.py seed_bulk --reset
```

### 5. 서버 실행

```bash
python manage.py runserver
```

접속 주소:

```text
http://127.0.0.1:8000/
```

## 데모 계정

| 역할 | 아이디 | 비밀번호 |
|---|---|---|
| 관리자 | admin1 | 1234 |
| 개발자 | dev1 | 1234 |
| 일반 사용자 | player1 | 1234 |

관리자 페이지:

```text
http://127.0.0.1:8000/admin/
```

## 의존성

`requirements.txt`에 명시된 패키지는 다음과 같습니다.

```text
Django>=4.2,<5.0
djangorestframework>=3.15
Pillow>=10.0
```

## 프로젝트 구조

```text
game_feedback_hub/
├── manage.py                       # Django 프로젝트 실행 진입점
├── requirements.txt                # 프로젝트 의존성 목록
├── README.md                       # 실행 방법 및 프로젝트 설명
├── db.sqlite3                      # SQLite 데이터베이스 파일
│
├── config/                         # 프로젝트 전역 설정 앱
│   ├── settings.py                 # INSTALLED_APPS, DB, static/media, DRF 설정
│   ├── urls.py                     # 전체 URL 라우팅 설정
│   ├── wsgi.py                     # WSGI 배포 진입점
│   └── asgi.py                     # ASGI 배포 진입점
│
├── common/                         # 사용자 계정 관련 앱
│   ├── forms.py                    # 회원가입 폼
│   ├── views.py                    # 회원가입, 로그인 관련 뷰
│   ├── urls.py                     # common 앱 URL
│   └── templates/common/           # 로그인, 회원가입 템플릿
│
├── games/                          # 핵심 서비스 기능 앱
│   ├── models.py                   # Game, Feedback, Review, Comment, PatchNote, Report 모델
│   ├── forms.py                    # 게임/피드백/리뷰/댓글/패치노트/신고 입력 폼
│   ├── views.py                    # 웹 화면용 View 로직
│   ├── urls.py                     # games 앱 URL 라우팅
│   ├── admin.py                    # Django Admin 관리 설정
│   ├── serializers.py              # DRF API 직렬화 클래스
│   ├── api_views.py                # DRF API View
│   ├── api_urls.py                 # DRF API URL 라우팅
│   ├── permissions.py              # DRF 객체 권한 설정
│   │
│   ├── services/                   # 비즈니스 로직 및 예외 처리 분리
│   │   ├── game_service.py         # 게임 등록/수정/삭제 관련 서비스 로직
│   │   ├── feedback_service.py     # 피드백/리뷰/신고 관련 서비스 로직
│   │   └── exceptions.py           # 사용자 정의 예외 클래스
│   │
│   ├── management/commands/        # 테스트 데이터 생성 명령어
│   │   ├── seed_demo.py            # 기본 데모 계정 및 샘플 데이터 생성
│   │   └── seed_bulk.py            # 대량 테스트 데이터 생성
│   │
│   ├── migrations/                 # DB 마이그레이션 파일
│   └── templates/games/            # 게임, 피드백, 리뷰, 패치노트 화면 템플릿
│       ├── game_list.html          # 메인 게임 목록
│       ├── game_detail.html        # 게임 상세 및 피드백/리뷰/패치노트 목록
│       ├── feedback_detail.html    # 피드백 상세, 댓글, 개발자 답변
│       ├── patchnote_detail.html   # 패치노트 상세
│       ├── mypage.html             # 마이페이지
│       └── *_form.html             # 각 기능 입력/수정 폼
│
├── templates/                      # 프로젝트 공통 템플릿
│   └── base.html                   # 전체 공통 레이아웃, 네비게이션
│
├── static/                         # 정적 파일
│   └── css/                        # 사이트 스타일시트
│
└── media/                          # 사용자가 업로드한 파일 저장 위치
    ├── games/                      # 게임 대표 이미지
    ├── feedback/                   # 피드백 사진/영상
    ├── replies/                    # 개발자 답변 사진/영상
    └── patchnotes/                 # 패치노트 사진/영상
```

## 기능 설명

- **사용자 역할 구분**: 개발자, 일반 사용자, 관리자로 역할을 나누어 기능 접근 권한을 분리했습니다.
- **게임 등록 및 관리**: 개발자는 자신의 게임을 등록하고 수정, 삭제할 수 있습니다.
- **피드백 작성**: 사용자는 게임별로 버그 제보, 밸런스, UI/UX, 스토리 등 다양한 피드백을 작성할 수 있습니다.
- **버전 확인**: 피드백 작성 시 입력한 발생 버전이 게임의 현재 버전과 다르면 확인 절차를 거칩니다.
- **리뷰 작성**: 사용자는 게임에 별점과 리뷰를 남길 수 있으며, 본인이 작성한 리뷰는 삭제할 수 있습니다.
- **댓글과 개발자 답변**: 일반 댓글과 개발자 답변을 분리하여 피드백에 대한 후속 조치를 명확하게 확인할 수 있습니다.
- **사진/영상 등록**: 피드백, 개발자 답변, 패치노트에 사진과 영상을 등록할 수 있습니다.
- **패치노트**: 개발자는 게임 업데이트 내역을 패치노트로 작성하고 상세 페이지에서 확인할 수 있습니다.
- **공감 및 신고**: 중요한 피드백에는 공감할 수 있고, 부적절한 피드백/리뷰/댓글은 신고할 수 있습니다.
- **마이페이지**: 사용자는 본인이 작성한 피드백과 리뷰를 확인할 수 있으며, 개발자는 자신이 등록한 게임도 확인할 수 있습니다.
- **개발자 통계**: 개발자는 본인 게임 상세 페이지에서 피드백 수, 버그 수, 평균 평점, 패치노트 수 등을 확인할 수 있습니다.
- **관리자 페이지**: 관리자는 Django Admin을 통해 게임, 피드백, 리뷰, 댓글, 신고 내역 등을 관리할 수 있습니다.
