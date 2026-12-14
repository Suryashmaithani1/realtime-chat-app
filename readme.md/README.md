# Real-Time Multi-Room Chat Application

A full-stack, real-time web chat application built with **Python, Flask, Flask-SocketIO, MySQL, and JavaScript**. It enables instant, zero-latency bi-directional messaging across isolated topic channels without requiring page refreshes.

## Key Features

- **Instant Bi-Directional Messaging:** Powered by WebSockets (`Flask-SocketIO`) for real-time message delivery.
- **Multiple Isolated Topic Rooms:** Dynamic room switching across `#general`, `#gym`, and `#coding` channels using `join_room` and `leave_room`.
- **Live User Presence & Typing Status:** Real-time sidebar list of online users in each room and live `"User is typing..."` notifications.
- **Persistent Chat History:** Messages are stored in a **MySQL** database with timestamps and automatically loaded upon joining or switching rooms.
- **Cross-Browser Reliability:** Locally hosted Socket.IO client (`v4.7.2`) and `threading` async mode for seamless performance across Safari and Chrome, including auto-reconnect support.

## Tech Stack

- **Backend:** Python, Flask, Flask-SocketIO
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Socket.IO Client
- **Database:** MySQL (`PyMySQL`)
- **Version Control:** Git & GitHub

## Project Structure

```text
realtime_chat_app/
├── app.py                  # Flask server, Socket.IO events & MySQL logic
├── requirements.txt        # Python dependencies
├── static/
│   └── socket.io.min.js    # Locally hosted Socket.IO client library
└── templates/
    └── index.html          # Frontend UI & WebSocket client script