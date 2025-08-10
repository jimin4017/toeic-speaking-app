# 토익스프킹 앱 (TOEIC Speaking App)

토익 스피킹 시험을 위한 학습 및 연습 애플리케이션입니다.

## 기능

- **발음 연습**: 영어 단어와 문장의 발음을 연습할 수 있습니다.
- **어휘 학습**: 토익 스피킹에 필요한 어휘를 학습할 수 있습니다.
- **PWA 지원**: Progressive Web App으로 모바일에서도 사용 가능합니다.

## 파일 구조

```
토익스프킹app개발/
├── index.html          # 메인 페이지
├── pronunciation.html  # 발음 연습 페이지
├── vocabulary.html     # 어휘 학습 페이지
├── server.py          # Flask 서버
├── requirements.txt   # Python 의존성
├── manifest.webmanifest # PWA 매니페스트
├── sw.js             # 서비스 워커
├── favicon.svg       # 파비콘
└── icons/            # 앱 아이콘들
    ├── icon-192.png
    ├── icon-512.png
    ├── gen.ps1       # 아이콘 생성 스크립트
    └── README.txt
```

## 설치 및 실행

1. Python 의존성 설치:
```bash
pip install -r requirements.txt
```

2. 서버 실행:
```bash
python server.py
```

3. 브라우저에서 `http://localhost:5000` 접속

## 기술 스택

- **Backend**: Python Flask
- **Frontend**: HTML, CSS, JavaScript
- **PWA**: Service Worker, Web App Manifest

## 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.
