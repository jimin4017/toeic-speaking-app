# 토익스피킹 학습 앱

TOEIC Speaking 시험을 위한 어휘 및 발음 연습 앱입니다.

## 🚀 배포

### Vercel 배포
이 앱은 Vercel을 통해 배포할 수 있습니다.

1. GitHub에 코드 업로드
2. [Vercel](https://vercel.com)에서 새 프로젝트 생성
3. GitHub 저장소 연결
4. 자동 배포 완료

## 🛠️ 로컬 개발

### 설치
```bash
pip install -r requirements.txt
```

### 실행
```bash
python server.py
```

### 접속
- http://localhost:5000

## 📱 모바일 접속

### 같은 Wi-Fi 네트워크
```
http://[컴퓨터IP]:5000
```

### Vercel 배포 후
```
https://[your-app].vercel.app
```

## 🔥 Firebase 설정

1. Firebase 프로젝트 생성
2. Firestore Database 설정
3. 서비스 계정 키 다운로드
4. `firebase-service-account.json` 파일을 프로젝트 루트에 저장

## 📚 기능

- **어휘 연습**: 카테고리별 어휘 학습
- **발음 테스트**: 음성 인식 기반 발음 평가
- **통계**: 학습 진행 상황 추적
- **모바일 지원**: 반응형 디자인
