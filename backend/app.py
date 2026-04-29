from flask import Flask, request, jsonify, session
from flask_cors import CORS
import json
import hashlib
import secrets
import os
import requests
from datetime import datetime

app = Flask(__name__)

SECRET_KEY_FILE = os.path.join(os.path.dirname(__file__), 'secret_key.txt')

def get_or_create_secret_key():
    if os.path.exists(SECRET_KEY_FILE):
        with open(SECRET_KEY_FILE, 'r') as f:
            return f.read().strip()
    else:
        key = secrets.token_hex(32)
        with open(SECRET_KEY_FILE, 'w') as f:
            f.write(key)
        return key

app.secret_key = get_or_create_secret_key()

CORS(app, supports_credentials=True, origins=["http://localhost:3000"])

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
USERS_FILE = os.path.join(DATA_DIR, 'users.json')

def load_users():
    if not os.path.exists(USERS_FILE):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)
        return {}
    with open(USERS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_users(users):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    password_hash = hashlib.sha256(f"{password}{salt}".encode()).hexdigest()
    return f"{salt}:{password_hash}"

def verify_password(password, stored_hash):
    salt, hash_value = stored_hash.split(':')
    return hash_password(password, salt) == stored_hash

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

    users = load_users()
    
    if username in users:
        return jsonify({'success': False, 'message': '用户名已存在'}), 400

    hashed_password = hash_password(password)
    users[username] = {
        'username': username,
        'hashed_password': hashed_password,
        'api_addresses': [],
        'settings': {
            'progressBarColor': '#f75f7d'
        }
    }
    save_users(users)
    
    return jsonify({'success': True, 'message': '注册成功'})

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

    users = load_users()
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户名不存在'}), 400

    if not verify_password(password, users[username]['hashed_password']):
        return jsonify({'success': False, 'message': '密码错误'}), 400

    session['username'] = username
    
    user_data = users[username].copy()
    del user_data['hashed_password']
    
    return jsonify({'success': True, 'message': '登录成功', 'user': user_data})

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True, 'message': '已登出'})

@app.route('/api/user', methods=['GET'])
def get_user():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    user_data = users[username].copy()
    del user_data['hashed_password']
    
    return jsonify({'success': True, 'user': user_data})

@app.route('/api/api-addresses', methods=['GET'])
def get_api_addresses():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    return jsonify({'success': True, 'api_addresses': users[username].get('api_addresses', [])})

@app.route('/api/api-addresses', methods=['POST'])
def add_api_address():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    data = request.json
    url = data.get('url')
    name = data.get('name', '未命名API')
    
    if not url:
        return jsonify({'success': False, 'message': 'API地址不能为空'}), 400
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    if 'api_addresses' not in users[username]:
        users[username]['api_addresses'] = []
    
    for addr in users[username]['api_addresses']:
        if addr['url'] == url:
            return jsonify({'success': False, 'message': '该API地址已存在'}), 400
    
    new_address = {
        'id': secrets.token_hex(8),
        'url': url,
        'name': name,
        'createdAt': datetime.now().isoformat()
    }
    
    users[username]['api_addresses'].append(new_address)
    save_users(users)
    
    return jsonify({'success': True, 'message': 'API地址添加成功', 'api_address': new_address})

@app.route('/api/api-addresses/<address_id>', methods=['DELETE'])
def delete_api_address(address_id):
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    addresses = users[username].get('api_addresses', [])
    initial_length = len(addresses)
    users[username]['api_addresses'] = [addr for addr in addresses if addr['id'] != address_id]
    
    if len(users[username]['api_addresses']) == initial_length:
        return jsonify({'success': False, 'message': 'API地址不存在'}), 404
    
    save_users(users)
    return jsonify({'success': True, 'message': 'API地址删除成功'})

@app.route('/api/videos', methods=['GET'])
def get_videos():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    addresses = users[username].get('api_addresses', [])
    
    all_videos = []
    
    for address in addresses:
        try:
            response = requests.get(address['url'], timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('success') and 'videos' in data:
                for video in data['videos']:
                    video['sourceName'] = address['name']
                    video['sourceId'] = address['id']
                    all_videos.append(video)
        except Exception as e:
            print(f"Error fetching videos from {address['url']}: {e}")
            continue
    
    return jsonify({'success': True, 'videos': all_videos, 'total': len(all_videos)})

@app.route('/api/settings', methods=['GET'])
def get_settings():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    settings = users[username].get('settings', {'progressBarColor': '#f75f7d'})
    return jsonify({'success': True, 'settings': settings})

@app.route('/api/settings', methods=['PUT'])
def update_settings():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    data = request.json
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    if 'settings' not in users[username]:
        users[username]['settings'] = {'progressBarColor': '#f75f7d'}
    
    if 'progressBarColor' in data:
        users[username]['settings']['progressBarColor'] = data['progressBarColor']
    
    save_users(users)
    return jsonify({'success': True, 'message': '设置更新成功', 'settings': users[username]['settings']})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
