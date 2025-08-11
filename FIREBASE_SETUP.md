# Firebase 설정 가이드

## 1. Firebase 프로젝트 생성

1. [Firebase Console](https://console.firebase.google.com/)에 접속
2. "프로젝트 추가" 클릭
3. 프로젝트 이름 입력 (예: `toeic-speaking-app`)
4. Google Analytics 설정 (선택사항)
5. "프로젝트 만들기" 클릭

## 2. Firestore 데이터베이스 설정

1. Firebase Console에서 "Firestore Database" 선택
2. "데이터베이스 만들기" 클릭
3. 보안 규칙 선택:
   - **테스트 모드**: 개발 중에는 "테스트 모드에서 시작" 선택
   - **프로덕션**: 실제 배포 시에는 보안 규칙 설정 필요
4. 데이터베이스 위치 선택 (가까운 지역 선택)

## 3. 서비스 계정 키 생성

1. Firebase Console에서 "프로젝트 설정" 클릭
2. "서비스 계정" 탭 선택
3. "새 비공개 키 생성" 클릭
4. JSON 파일 다운로드
5. 다운로드한 파일을 프로젝트 루트에 `firebase-service-account.json`으로 저장

## 4. 보안 규칙 설정 (선택사항)

Firestore 보안 규칙을 설정하려면:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // 모든 사용자가 읽기/쓰기 가능 (테스트용)
    match /{document=**} {
      allow read, write: if true;
    }
    
    // 또는 인증된 사용자만 접근 가능
    // match /{document=**} {
    //   allow read, write: if request.auth != null;
    // }
  }
}
```

## 5. 환경 변수 설정 (대안)

서비스 계정 키 파일 대신 환경 변수를 사용할 수 있습니다:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/service-account-key.json"
```

또는 Windows에서:
```cmd
set GOOGLE_APPLICATION_CREDENTIALS=path\to\your\service-account-key.json
```

## 6. 의존성 설치

```bash
pip install -r requirements.txt
```

## 7. 서버 실행

```bash
python server.py
```

## 8. 데이터베이스 구조

Firestore에는 다음 컬렉션들이 자동으로 생성됩니다:

- `vocabulary_items`: 어휘 데이터
- `pronunciation_results`: 발음 테스트 결과
- `user_preferences`: 사용자 설정

## 9. 문제 해결

### Firebase 연결 오류
- 서비스 계정 키 파일이 올바른 위치에 있는지 확인
- 파일 권한이 올바른지 확인
- Firebase 프로젝트 ID가 올바른지 확인

### 권한 오류
- Firestore 보안 규칙 확인
- 서비스 계정에 적절한 권한이 있는지 확인

## 10. 프로덕션 배포 시 주의사항

1. 보안 규칙 설정
2. 서비스 계정 키 파일 보안
3. 환경 변수 사용 권장
4. Firebase 프로젝트 설정에서 도메인 허용 목록 설정

