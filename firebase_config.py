import firebase_admin
from firebase_admin import credentials, firestore
import os

# Firebase 초기화
def initialize_firebase():
    """Firebase 앱을 초기화합니다."""
    try:
        # 서비스 계정 키 파일이 있는 경우
        if os.path.exists('firebase-service-account.json'):
            cred = credentials.Certificate('firebase-service-account.json')
            firebase_admin.initialize_app(cred)
        else:
            # 환경 변수에서 설정을 가져오는 경우
            firebase_admin.initialize_app()
        
        # Firestore 클라이언트 반환
        return firestore.client()
    except Exception as e:
        print(f"Firebase 초기화 오류: {e}")
        return None

# Firestore 컬렉션 이름들
COLLECTIONS = {
    'vocabulary': 'vocabulary_items',
    'pronunciation_results': 'pronunciation_results',
    'user_preferences': 'user_preferences'
}

