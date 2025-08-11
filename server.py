from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import json
import os
from datetime import datetime
from firebase_config import initialize_firebase
from firebase_service import FirebaseService

app = Flask(__name__)
CORS(app)  # CORS 허용

# Firebase 초기화
db = initialize_firebase()
firebase_service = FirebaseService(db) if db else None

# Firebase 연결 확인
def check_firebase():
    if not firebase_service:
        return False, "Firebase 연결에 실패했습니다."
    return True, "Firebase 연결 성공"

@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html>
    <head>
        <title>토익스피킹 학습 앱 - 서버</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .container { max-width: 800px; margin: 0 auto; }
            .stats { display: flex; gap: 20px; margin: 20px 0; }
            .stat { background: #f0f0f0; padding: 15px; border-radius: 8px; }
            .api-list { background: #f9f9f9; padding: 20px; border-radius: 8px; margin: 20px 0; }
            .api-item { margin: 10px 0; padding: 10px; background: white; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>토익스피킹 학습 앱 - 서버 관리</h1>
            
            <div class="stats">
                <div class="stat">
                    <h3>총 어휘 수</h3>
                    <p id="vocabCount">로딩 중...</p>
                </div>
                <div class="stat">
                    <h3>총 테스트 수</h3>
                    <p id="testCount">로딩 중...</p>
                </div>
                <div class="stat">
                    <h3>평균 정확도</h3>
                    <p id="avgAccuracy">로딩 중...</p>
                </div>
            </div>
            
            <div class="api-list">
                <h2>API 엔드포인트</h2>
                <div class="api-item">
                    <strong>GET /api/vocabulary</strong> - 모든 어휘 조회
                </div>
                <div class="api-item">
                    <strong>POST /api/vocabulary</strong> - 새 어휘 추가
                </div>
                <div class="api-item">
                    <strong>PUT /api/vocabulary/&lt;id&gt;</strong> - 어휘 수정
                </div>
                <div class="api-item">
                    <strong>DELETE /api/vocabulary/&lt;id&gt;</strong> - 어휘 삭제
                </div>
                <div class="api-item">
                    <strong>GET /api/results</strong> - 모든 테스트 결과 조회
                </div>
                <div class="api-item">
                    <strong>POST /api/results</strong> - 테스트 결과 저장
                </div>
            </div>
        </div>
        
        <script>
            // 통계 로드
            fetch('/api/stats')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('vocabCount').textContent = data.vocab_count;
                    document.getElementById('testCount').textContent = data.test_count;
                    document.getElementById('avgAccuracy').textContent = data.avg_accuracy + '%';
                });
        </script>
    </body>
    </html>
    ''')

# 통계 API
@app.route('/api/stats')
def get_stats():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    stats = firebase_service.get_stats()
    return jsonify(stats)

# 어휘 API
@app.route('/api/vocabulary', methods=['GET'])
def get_vocabulary():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    vocabulary_list = firebase_service.get_all_vocabulary()
    return jsonify(vocabulary_list)

@app.route('/api/vocabulary', methods=['POST'])
def add_vocabulary():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    data = request.json
    eng = data.get('eng', '').strip()
    kor = data.get('kor', '').strip()
    category = data.get('category', 'general')
    
    if not eng:
        return jsonify({'error': '영어 문장이 필요합니다'}), 400
    
    result = firebase_service.add_vocabulary(eng, kor, category)
    if result:
        return jsonify(result), 201
    else:
        return jsonify({'error': '어휘 추가에 실패했습니다'}), 500

@app.route('/api/vocabulary/<int:item_id>', methods=['PUT'])
def update_vocabulary(item_id):
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    data = request.json
    eng = data.get('eng', '').strip()
    kor = data.get('kor', '').strip()
    category = data.get('category', 'general')
    
    if not eng:
        return jsonify({'error': '영어 문장이 필요합니다'}), 400
    
    success = firebase_service.update_vocabulary(str(item_id), eng, kor, category)
    if success:
        return jsonify({'id': item_id, 'eng': eng, 'kor': kor})
    else:
        return jsonify({'error': '어휘 수정에 실패했습니다'}), 500

@app.route('/api/vocabulary/<int:item_id>', methods=['DELETE'])
def delete_vocabulary(item_id):
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    success = firebase_service.delete_vocabulary(str(item_id))
    if success:
        return jsonify({'message': '삭제되었습니다'})
    else:
        return jsonify({'error': '어휘 삭제에 실패했습니다'}), 500

# 테스트 결과 API
@app.route('/api/results', methods=['GET'])
def get_results():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    results_list = firebase_service.get_all_results()
    return jsonify(results_list)

@app.route('/api/results', methods=['POST'])
def add_result():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    data = request.json
    vocabulary_id = data.get('vocabulary_id')
    accuracy = data.get('accuracy')
    transcript = data.get('transcript', '')
    audio_url = data.get('audio_url', '')
    
    if not vocabulary_id or accuracy is None:
        return jsonify({'error': '필수 데이터가 누락되었습니다'}), 400
    
    result = firebase_service.add_result(vocabulary_id, accuracy, transcript, audio_url)
    if result:
        return jsonify(result), 201
    else:
        return jsonify({'error': '결과 추가에 실패했습니다'}), 500

# 사용자 설정 API
@app.route('/api/preferences', methods=['GET'])
def get_preferences():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    prefs = firebase_service.get_preferences()
    if prefs:
        return jsonify(prefs)
    else:
        # 기본 설정 반환
        return jsonify({
            'voice_uri': '',
            'rate': 1.0,
            'pitch': 1.0,
            'auto_trans': False,
            'gap_sec': 0.6,
            'mic_permission_granted': False
        })

@app.route('/api/preferences', methods=['POST'])
def save_preferences():
    success, message = check_firebase()
    if not success:
        return jsonify({'error': message}), 500
    
    data = request.json
    preferences = {
        'voice_uri': data.get('voice_uri', ''),
        'rate': data.get('rate', 1.0),
        'pitch': data.get('pitch', 1.0),
        'auto_trans': data.get('auto_trans', False),
        'gap_sec': data.get('gap_sec', 0.6),
        'mic_permission_granted': data.get('mic_permission_granted', False)
    }
    
    result = firebase_service.save_preferences(preferences)
    if result:
        return jsonify({'message': '설정이 저장되었습니다'})
    else:
        return jsonify({'error': '설정 저장에 실패했습니다'}), 500

if __name__ == '__main__':
    success, message = check_firebase()
    if success:
        print("토익스피킹 학습 앱 서버가 시작되었습니다!")
        print("Firebase 연결 상태:", message)
        print("http://localhost:5000 에서 관리 페이지를 확인하세요.")
    else:
        print("경고:", message)
        print("Firebase 연결 없이 서버가 시작됩니다.")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

# Vercel 배포용
app.debug = True
