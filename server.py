from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import sqlite3
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)  # CORS 허용

# 데이터베이스 초기화
def init_db():
    conn = sqlite3.connect('toeic_speaking.db')
    cursor = conn.cursor()
    
    # 어휘 테이블 생성
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vocabulary_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            eng TEXT NOT NULL,
            kor TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 발음 테스트 결과 테이블 생성
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pronunciation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vocabulary_id INTEGER,
            accuracy REAL NOT NULL,
            transcript TEXT,
            audio_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (vocabulary_id) REFERENCES vocabulary_items (id)
        )
    ''')
    
    # 사용자 설정 테이블 생성
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voice_uri TEXT,
            rate REAL DEFAULT 1.0,
            pitch REAL DEFAULT 1.0,
            auto_trans BOOLEAN DEFAULT FALSE,
            gap_sec REAL DEFAULT 0.6,
            mic_permission_granted BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# 데이터베이스 연결
def get_db():
    conn = sqlite3.connect('toeic_speaking.db')
    conn.row_factory = sqlite3.Row
    return conn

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
    conn = get_db()
    cursor = conn.cursor()
    
    # 어휘 수
    cursor.execute('SELECT COUNT(*) FROM vocabulary_items')
    vocab_count = cursor.fetchone()[0]
    
    # 테스트 수
    cursor.execute('SELECT COUNT(*) FROM pronunciation_results')
    test_count = cursor.fetchone()[0]
    
    # 평균 정확도
    cursor.execute('SELECT AVG(accuracy) FROM pronunciation_results')
    avg_accuracy = cursor.fetchone()[0] or 0
    
    conn.close()
    
    return jsonify({
        'vocab_count': vocab_count,
        'test_count': test_count,
        'avg_accuracy': round(avg_accuracy * 100, 1)
    })

# 어휘 API
@app.route('/api/vocabulary', methods=['GET'])
def get_vocabulary():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM vocabulary_items ORDER BY created_at DESC')
    items = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(item) for item in items])

@app.route('/api/vocabulary', methods=['POST'])
def add_vocabulary():
    data = request.json
    eng = data.get('eng', '').strip()
    kor = data.get('kor', '').strip()
    
    if not eng:
        return jsonify({'error': '영어 문장이 필요합니다'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO vocabulary_items (eng, kor) VALUES (?, ?)',
        (eng, kor)
    )
    item_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'id': item_id, 'eng': eng, 'kor': kor}), 201

@app.route('/api/vocabulary/<int:item_id>', methods=['PUT'])
def update_vocabulary(item_id):
    data = request.json
    eng = data.get('eng', '').strip()
    kor = data.get('kor', '').strip()
    
    if not eng:
        return jsonify({'error': '영어 문장이 필요합니다'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE vocabulary_items SET eng = ?, kor = ? WHERE id = ?',
        (eng, kor, item_id)
    )
    conn.commit()
    conn.close()
    
    return jsonify({'id': item_id, 'eng': eng, 'kor': kor})

@app.route('/api/vocabulary/<int:item_id>', methods=['DELETE'])
def delete_vocabulary(item_id):
    conn = get_db()
    cursor = conn.cursor()
    
    # 관련된 테스트 결과도 삭제
    cursor.execute('DELETE FROM pronunciation_results WHERE vocabulary_id = ?', (item_id,))
    
    # 어휘 삭제
    cursor.execute('DELETE FROM vocabulary_items WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'message': '삭제되었습니다'})

# 테스트 결과 API
@app.route('/api/results', methods=['GET'])
def get_results():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT pr.*, vi.eng, vi.kor 
        FROM pronunciation_results pr
        JOIN vocabulary_items vi ON pr.vocabulary_id = vi.id
        ORDER BY pr.created_at DESC
    ''')
    results = cursor.fetchall()
    conn.close()
    
    return jsonify([dict(result) for result in results])

@app.route('/api/results', methods=['POST'])
def add_result():
    data = request.json
    vocabulary_id = data.get('vocabulary_id')
    accuracy = data.get('accuracy')
    transcript = data.get('transcript', '')
    audio_url = data.get('audio_url', '')
    
    if not vocabulary_id or accuracy is None:
        return jsonify({'error': '필수 데이터가 누락되었습니다'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO pronunciation_results (vocabulary_id, accuracy, transcript, audio_url) VALUES (?, ?, ?, ?)',
        (vocabulary_id, accuracy, transcript, audio_url)
    )
    result_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'id': result_id}), 201

# 사용자 설정 API
@app.route('/api/preferences', methods=['GET'])
def get_preferences():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM user_preferences ORDER BY updated_at DESC LIMIT 1')
    prefs = cursor.fetchone()
    conn.close()
    
    if prefs:
        return jsonify(dict(prefs))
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
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR REPLACE INTO user_preferences 
        (voice_uri, rate, pitch, auto_trans, gap_sec, mic_permission_granted, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    ''', (
        data.get('voice_uri', ''),
        data.get('rate', 1.0),
        data.get('pitch', 1.0),
        data.get('auto_trans', False),
        data.get('gap_sec', 0.6),
        data.get('mic_permission_granted', False)
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': '설정이 저장되었습니다'})

if __name__ == '__main__':
    init_db()
    print("토익스피킹 학습 앱 서버가 시작되었습니다!")
    print("http://localhost:5000 에서 관리 페이지를 확인하세요.")
    app.run(debug=True, host='0.0.0.0', port=5000)
