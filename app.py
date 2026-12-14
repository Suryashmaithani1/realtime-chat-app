from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room
import pymysql
import pymysql.cursors

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecretkey'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

users = {}

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root1234",
        database="chat_app_db",
        cursorclass=pymysql.cursors.DictCursor
    )

def save_message(room, username, text):
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO messages (room, username, message) VALUES (%s, %s, %s)",
            (room, username, text)
        )
    conn.commit()
    conn.close()

def get_chat_history(room):
    conn = get_db_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT username, message AS text, DATE_FORMAT(created_at, '%%h:%%i %%p') AS time "
            "FROM messages WHERE room = %s ORDER BY id ASC LIMIT 50",
            (room,)
        )
        history = cursor.fetchall()
    conn.close()
    return history

def get_room_users(room):
    return [u['username'] for u in users.values() if u['room'] == room]

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('join')
def handle_join(data):
    username = data['username']
    room = data['room']
    
    if request.sid in users:
        old_room = users[request.sid]['room']
        leave_room(old_room)
        emit('system_message', {'text': f"{username} left #{old_room}"}, to=old_room)
        emit('update_users', get_room_users(old_room), to=old_room)

    users[request.sid] = {'username': username, 'room': room}
    join_room(room)
    
    try:
        history = get_chat_history(room)
        emit('load_history', history, to=request.sid)
    except Exception as e:
        print("History DB Error:", e)
    
    emit('system_message', {'text': f"{username} joined #{room}"}, to=room)
    emit('update_users', get_room_users(room), to=room)

@socketio.on('send_message')
def handle_message(data):
    user = users.get(request.sid)
    username = user['username'] if user else data.get('username', 'Anonymous')
    room = user['room'] if user else data.get('room', 'general')
    
    # Agar reconnect ke baad user room mein nahi tha toh wapas join kara do
    if not user:
        users[request.sid] = {'username': username, 'room': room}
        join_room(room)
    
    try:
        save_message(room, username, data['text'])
    except Exception as e:
        print("Save DB Error:", e)
        
    emit('receive_message', {
        'username': username,
        'text': data['text']
    }, to=room)

@socketio.on('typing')
def handle_typing(data):
    user = users.get(request.sid)
    if user:
        emit('user_typing', {
            'username': user['username'],
            'is_typing': data if isinstance(data, bool) else data.get('is_typing', False)
        }, to=user['room'], include_self=False)

@socketio.on('disconnect')
def handle_disconnect():
    user = users.pop(request.sid, None)
    if user:
        room = user['room']
        emit('system_message', {'text': f"{user['username']} disconnected"}, to=room)
        emit('update_users', get_room_users(room), to=room)

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5001)