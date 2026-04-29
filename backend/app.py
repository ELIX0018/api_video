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
COMMUNITIES_FILE = os.path.join(DATA_DIR, 'communities.json')
TAGS_FILE = os.path.join(DATA_DIR, 'tags.json')
COMMENTS_FILE = os.path.join(DATA_DIR, 'comments.json')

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

def load_communities():
    if not os.path.exists(COMMUNITIES_FILE):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(COMMUNITIES_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)
        return {}
    with open(COMMUNITIES_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_communities(communities):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(COMMUNITIES_FILE, 'w', encoding='utf-8') as f:
        json.dump(communities, f, ensure_ascii=False, indent=2)

def load_tags():
    if not os.path.exists(TAGS_FILE):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(TAGS_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)
        return {}
    with open(TAGS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_tags(tags):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(TAGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(tags, f, ensure_ascii=False, indent=2)

def load_comments():
    if not os.path.exists(COMMENTS_FILE):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(COMMENTS_FILE, 'w', encoding='utf-8') as f:
            json.dump({}, f)
        return {}
    with open(COMMENTS_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_comments(comments):
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(COMMENTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(comments, f, ensure_ascii=False, indent=2)

def get_or_create_community(api_url, name=None):
    communities = load_communities()
    url_hash = hashlib.md5(api_url.encode()).hexdigest()
    
    if url_hash not in communities:
        communities[url_hash] = {
            'id': url_hash,
            'apiUrl': api_url,
            'name': name or '未命名社区',
            'members': [],
            'createdAt': datetime.now().isoformat()
        }
        save_communities(communities)
    
    return communities[url_hash]

def is_user_in_community(username, api_url):
    users = load_users()
    if username not in users:
        return False
    
    user_addresses = users[username].get('api_addresses', [])
    for addr in user_addresses:
        if addr['url'] == api_url:
            return True
    return False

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
    
    community = get_or_create_community(url, name)
    communities = load_communities()
    url_hash = hashlib.md5(url.encode()).hexdigest()
    
    if url_hash in communities:
        if username not in communities[url_hash]['members']:
            communities[url_hash]['members'].append(username)
            save_communities(communities)
    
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
    address_to_delete = None
    
    for addr in addresses:
        if addr['id'] == address_id:
            address_to_delete = addr
            break
    
    if not address_to_delete:
        return jsonify({'success': False, 'message': 'API地址不存在'}), 404
    
    initial_length = len(addresses)
    users[username]['api_addresses'] = [addr for addr in addresses if addr['id'] != address_id]
    
    if len(users[username]['api_addresses']) == initial_length:
        return jsonify({'success': False, 'message': 'API地址不存在'}), 404
    
    save_users(users)
    
    url = address_to_delete['url']
    url_hash = hashlib.md5(url.encode()).hexdigest()
    communities = load_communities()
    
    if url_hash in communities:
        if username in communities[url_hash]['members']:
            communities[url_hash]['members'].remove(username)
            save_communities(communities)
    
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
                    video['sourceUrl'] = address['url']
                    
                    video_tags = get_video_tags(address['id'], video['id'])
                    video['tags'] = [t for t in video_tags if t['upvotes'] > t['downvotes']]
                    
                    all_videos.append(video)
        except Exception as e:
            print(f"Error fetching videos from {address['url']}: {e}")
            continue
    
    return jsonify({'success': True, 'videos': all_videos, 'total': len(all_videos)})

def get_video_tags(source_id, video_id):
    tags = load_tags()
    video_tags = []
    
    for tag_id, tag in tags.items():
        if tag.get('sourceId') == source_id and tag.get('videoId') == video_id:
            video_tags.append(tag)
    
    return video_tags

@app.route('/api/communities', methods=['GET'])
def get_communities():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    users = load_users()
    username = session['username']
    
    if username not in users:
        return jsonify({'success': False, 'message': '用户不存在'}), 404
    
    communities = load_communities()
    user_communities = []
    
    user_addresses = users[username].get('api_addresses', [])
    for addr in user_addresses:
        url_hash = hashlib.md5(addr['url'].encode()).hexdigest()
        if url_hash in communities:
            user_communities.append(communities[url_hash])
    
    return jsonify({'success': True, 'communities': user_communities})

@app.route('/api/communities/<community_id>', methods=['GET'])
def get_community_detail(community_id):
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    communities = load_communities()
    
    if community_id not in communities:
        return jsonify({'success': False, 'message': '社区不存在'}), 404
    
    community = communities[community_id]
    
    return jsonify({'success': True, 'community': community})

@app.route('/api/tags', methods=['GET'])
def get_tags():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    source_id = request.args.get('sourceId')
    video_id = request.args.get('videoId')
    
    if not source_id or not video_id:
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    tags = load_tags()
    video_tags = []
    
    for tag_id, tag in tags.items():
        if tag.get('sourceId') == source_id and tag.get('videoId') == video_id:
            video_tags.append(tag)
    
    return jsonify({'success': True, 'tags': video_tags})

@app.route('/api/tags', methods=['POST'])
def add_tag():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    data = request.json
    source_id = data.get('sourceId')
    video_id = data.get('videoId')
    source_url = data.get('sourceUrl')
    tag_name = data.get('tagName', '').strip()
    
    if not source_id or not video_id or not tag_name:
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    username = session['username']
    
    if source_url and not is_user_in_community(username, source_url):
        return jsonify({'success': False, 'message': '您不是该社区成员，无法添加标签'}), 403
    
    tags = load_tags()
    
    for tag_id, tag in tags.items():
        if (tag.get('sourceId') == source_id and 
            tag.get('videoId') == video_id and 
            tag.get('name', '').lower() == tag_name.lower()):
            return jsonify({'success': False, 'message': '该标签已存在'}), 400
    
    tag_id = secrets.token_hex(8)
    new_tag = {
        'id': tag_id,
        'sourceId': source_id,
        'videoId': video_id,
        'name': tag_name,
        'addedBy': username,
        'upvotes': 1,
        'downvotes': 0,
        'voters': {
            username: 'up'
        },
        'createdAt': datetime.now().isoformat()
    }
    
    tags[tag_id] = new_tag
    save_tags(tags)
    
    return jsonify({'success': True, 'message': '标签添加成功', 'tag': new_tag})

@app.route('/api/tags/<tag_id>/vote', methods=['POST'])
def vote_tag(tag_id):
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    data = request.json
    vote_type = data.get('voteType')
    
    if vote_type not in ['up', 'down']:
        return jsonify({'success': False, 'message': '无效的投票类型'}), 400
    
    username = session['username']
    tags = load_tags()
    
    if tag_id not in tags:
        return jsonify({'success': False, 'message': '标签不存在'}), 404
    
    tag = tags[tag_id]
    
    if 'voters' not in tag:
        tag['voters'] = {}
    
    if username in tag['voters']:
        old_vote = tag['voters'][username]
        if old_vote == vote_type:
            del tag['voters'][username]
            if old_vote == 'up':
                tag['upvotes'] -= 1
            else:
                tag['downvotes'] -= 1
        else:
            if old_vote == 'up':
                tag['upvotes'] -= 1
            else:
                tag['downvotes'] -= 1
            
            tag['voters'][username] = vote_type
            if vote_type == 'up':
                tag['upvotes'] += 1
            else:
                tag['downvotes'] += 1
    else:
        tag['voters'][username] = vote_type
        if vote_type == 'up':
            tag['upvotes'] += 1
        else:
            tag['downvotes'] += 1
    
    save_tags(tags)
    
    return jsonify({'success': True, 'message': '投票成功', 'tag': tag})

@app.route('/api/comments', methods=['GET'])
def get_comments():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    source_id = request.args.get('sourceId')
    video_id = request.args.get('videoId')
    
    if not source_id or not video_id:
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    comments = load_comments()
    video_comments = []
    
    for comment_id, comment in comments.items():
        if comment.get('sourceId') == source_id and comment.get('videoId') == video_id:
            video_comments.append(comment)
    
    video_comments.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
    
    return jsonify({'success': True, 'comments': video_comments})

@app.route('/api/comments', methods=['POST'])
def add_comment():
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    data = request.json
    source_id = data.get('sourceId')
    video_id = data.get('videoId')
    source_url = data.get('sourceUrl')
    content = data.get('content', '').strip()
    
    if not source_id or not video_id or not content:
        return jsonify({'success': False, 'message': '缺少必要参数'}), 400
    
    username = session['username']
    
    if source_url and not is_user_in_community(username, source_url):
        return jsonify({'success': False, 'message': '您不是该社区成员，无法评论'}), 403
    
    comments = load_comments()
    
    comment_id = secrets.token_hex(8)
    new_comment = {
        'id': comment_id,
        'sourceId': source_id,
        'videoId': video_id,
        'username': username,
        'content': content,
        'likes': 0,
        'likedBy': [],
        'createdAt': datetime.now().isoformat()
    }
    
    comments[comment_id] = new_comment
    save_comments(comments)
    
    return jsonify({'success': True, 'message': '评论添加成功', 'comment': new_comment})

@app.route('/api/comments/<comment_id>/like', methods=['POST'])
def like_comment(comment_id):
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    username = session['username']
    comments = load_comments()
    
    if comment_id not in comments:
        return jsonify({'success': False, 'message': '评论不存在'}), 404
    
    comment = comments[comment_id]
    
    if 'likedBy' not in comment:
        comment['likedBy'] = []
    
    if username in comment['likedBy']:
        comment['likedBy'].remove(username)
        comment['likes'] -= 1
    else:
        comment['likedBy'].append(username)
        comment['likes'] += 1
    
    save_comments(comments)
    
    return jsonify({'success': True, 'message': '点赞成功', 'comment': comment})

@app.route('/api/comments/<comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    if 'username' not in session:
        return jsonify({'success': False, 'message': '未登录'}), 401
    
    username = session['username']
    comments = load_comments()
    
    if comment_id not in comments:
        return jsonify({'success': False, 'message': '评论不存在'}), 404
    
    comment = comments[comment_id]
    
    if comment.get('username') != username:
        return jsonify({'success': False, 'message': '无权限删除该评论'}), 403
    
    del comments[comment_id]
    save_comments(comments)
    
    return jsonify({'success': True, 'message': '评论删除成功'})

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
