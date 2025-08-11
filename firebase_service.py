from firebase_admin import firestore
from datetime import datetime
from firebase_config import COLLECTIONS

class FirebaseService:
    def __init__(self, db):
        self.db = db
    
    # 어휘 관련 메서드들
    def get_all_vocabulary(self):
        """모든 어휘를 가져옵니다."""
        try:
            docs = self.db.collection(COLLECTIONS['vocabulary']).stream()
            vocabulary_list = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                vocabulary_list.append(data)
            return vocabulary_list
        except Exception as e:
            print(f"어휘 조회 오류: {e}")
            return []
    
    def add_vocabulary(self, eng, kor, category='general'):
        """새 어휘를 추가합니다."""
        try:
            doc_ref = self.db.collection(COLLECTIONS['vocabulary']).add({
                'eng': eng,
                'kor': kor,
                'category': category,
                'created_at': datetime.now()
            })
            return {'id': doc_ref[1].id, 'eng': eng, 'kor': kor, 'category': category}
        except Exception as e:
            print(f"어휘 추가 오류: {e}")
            return None
    
    def update_vocabulary(self, item_id, eng, kor, category='general'):
        """어휘를 수정합니다."""
        try:
            doc_ref = self.db.collection(COLLECTIONS['vocabulary']).document(item_id)
            doc_ref.update({
                'eng': eng,
                'kor': kor,
                'category': category,
                'updated_at': datetime.now()
            })
            return True
        except Exception as e:
            print(f"어휘 수정 오류: {e}")
            return False
    
    def delete_vocabulary(self, item_id):
        """어휘를 삭제합니다."""
        try:
            self.db.collection(COLLECTIONS['vocabulary']).document(item_id).delete()
            return True
        except Exception as e:
            print(f"어휘 삭제 오류: {e}")
            return False
    
    # 발음 테스트 결과 관련 메서드들
    def get_all_results(self):
        """모든 발음 테스트 결과를 가져옵니다."""
        try:
            docs = self.db.collection(COLLECTIONS['pronunciation_results']).stream()
            results_list = []
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                results_list.append(data)
            return results_list
        except Exception as e:
            print(f"결과 조회 오류: {e}")
            return []
    
    def add_result(self, vocabulary_id, accuracy, transcript, audio_url):
        """새 발음 테스트 결과를 추가합니다."""
        try:
            doc_ref = self.db.collection(COLLECTIONS['pronunciation_results']).add({
                'vocabulary_id': vocabulary_id,
                'accuracy': accuracy,
                'transcript': transcript,
                'audio_url': audio_url,
                'created_at': datetime.now()
            })
            return {'id': doc_ref[1].id}
        except Exception as e:
            print(f"결과 추가 오류: {e}")
            return None
    
    # 사용자 설정 관련 메서드들
    def get_preferences(self):
        """사용자 설정을 가져옵니다."""
        try:
            docs = self.db.collection(COLLECTIONS['user_preferences']).limit(1).stream()
            for doc in docs:
                data = doc.to_dict()
                data['id'] = doc.id
                return data
            return None
        except Exception as e:
            print(f"설정 조회 오류: {e}")
            return None
    
    def save_preferences(self, preferences):
        """사용자 설정을 저장합니다."""
        try:
            preferences['updated_at'] = datetime.now()
            
            # 기존 설정이 있는지 확인
            existing = self.get_preferences()
            if existing:
                # 기존 설정 업데이트
                doc_ref = self.db.collection(COLLECTIONS['user_preferences']).document(existing['id'])
                doc_ref.update(preferences)
                return existing['id']
            else:
                # 새 설정 생성
                preferences['created_at'] = datetime.now()
                doc_ref = self.db.collection(COLLECTIONS['user_preferences']).add(preferences)
                return doc_ref[1].id
        except Exception as e:
            print(f"설정 저장 오류: {e}")
            return None
    
    # 통계 관련 메서드들
    def get_stats(self):
        """통계 정보를 가져옵니다."""
        try:
            # 어휘 수
            vocab_count = len(list(self.db.collection(COLLECTIONS['vocabulary']).stream()))
            
            # 테스트 결과 수
            results_count = len(list(self.db.collection(COLLECTIONS['pronunciation_results']).stream()))
            
            # 평균 정확도
            results = self.db.collection(COLLECTIONS['pronunciation_results']).stream()
            accuracies = [doc.to_dict()['accuracy'] for doc in results if 'accuracy' in doc.to_dict()]
            avg_accuracy = sum(accuracies) / len(accuracies) if accuracies else 0
            
            return {
                'vocab_count': vocab_count,
                'results_count': results_count,
                'avg_accuracy': round(avg_accuracy, 2)
            }
        except Exception as e:
            print(f"통계 조회 오류: {e}")
            return {'vocab_count': 0, 'results_count': 0, 'avg_accuracy': 0}

