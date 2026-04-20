# TokenFlow — Real-Time Token Request Management System

A professional, full-stack token queue management system for hospitals, EB offices, ration shops, and service centers.

---

## Features

- **User Module**: Registration, Login, Token Requests, Real-Time Status Tracking
- **Admin Module**: Secure Login, Approve/Reject Requests, Call Next Token, Live Queue View
- **Queue System**: Auto-numbered tokens (T001, T002…), Queue Positions, Estimated Wait Time
- **Real-Time Updates**: AJAX polling every 5s — no page refresh needed
- **Professional UI**: Dark industrial theme, sidebar navigation, mobile responsive

---

## Tech Stack

| Layer     | Technology         |
|-----------|--------------------|
| Backend   | Python 3 + Flask   |
| Database  | SQLite (built-in)  |
| Frontend  | HTML, CSS, JS      |
| Updates   | AJAX / Fetch API   |
| Fonts     | Sora + JetBrains Mono |

---

## Project Structure

```
token_system/
├── app.py                  # Flask app — all routes & logic
├── token_system.db         # SQLite database (auto-created)
├── static/
│   ├── css/
│   │   └── style.css       # Full stylesheet (~600 lines)
│   └── js/
│       └── main.js         # Shared JS utilities
├── templates/
│   ├── base.html           # Shared layout + nav
│   ├── index.html          # Public live board
│   ├── login.html          # User login
│   ├── register.html       # User registration
│   ├── user_dashboard.html # User token management
│   ├── admin_login.html    # Admin login
│   └── admin_dashboard.html# Full admin panel
└── README.md
```

---

## Setup Instructions

### 1. Prerequisites

Make sure you have Python 3.8+ installed:
```bash
python3 --version
```

### 2. Install Flask

```bash
pip install flask
```

Or with pip3:
```bash
pip3 install flask
```

### 3. Navigate to Project Directory

```bash
cd token_system
```

### 4. Run the Application

```bash
python app.py
```

You will see:
```
=======================================================
  Token Request Management System
  Running at http://127.0.0.1:5000
  Admin Login: admin / admin123
=======================================================
```

### 5. Open in Browser

Visit: **http://127.0.0.1:5000**

---

## Default Credentials

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |

---

## How to Use

### As a User:
1. Go to `http://localhost:5000`
2. Click **Register** and create an account
3. Log in with your credentials
4. Click **➕ New Request** to submit a token request
5. Select a service type and submit
6. Wait for admin approval — page auto-updates every 5 seconds
7. Once approved, you'll see your token number and queue position

### As Admin:
1. Go to `http://localhost:5000/admin`
2. Log in with `admin` / `admin123`
3. Navigate to **🕐 Pending** to see all pending requests
4. Click **✓ Approve** to approve (assigns a token number + queue slot)
5. Click **✗ Reject** to decline a request
6. Click **🔔 Call Next Token** to call the next person in queue
7. View **📡 Live Queue** to see the full queue list
8. **Overview** section shows live statistics and the "Now Serving" display

---

## Database Schema

```sql
-- Users
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    password TEXT NOT NULL,          -- SHA-256 hashed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Admin
CREATE TABLE admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL           -- SHA-256 hashed
);

-- Token Requests
CREATE TABLE token_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    service_type TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'Pending',   -- Pending | Approved | Rejected
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Queue
CREATE TABLE queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    token_number TEXT UNIQUE NOT NULL, -- T001, T002...
    request_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    status TEXT DEFAULT 'Waiting',     -- Waiting | Called | Completed
    position INTEGER,
    called_at TIMESTAMP,
    completed_at TIMESTAMP,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES token_requests(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

---

## API Endpoints

| Method | Endpoint                      | Description                    |
|--------|-------------------------------|--------------------------------|
| GET    | `/api/queue/public`           | Public live queue data         |
| GET    | `/api/user/status`            | User's token statuses (auth)   |
| GET    | `/api/admin/queue`            | Full queue data for admin      |
| POST   | `/admin/approve/<id>`         | Approve a token request        |
| POST   | `/admin/reject/<id>`          | Reject a token request         |
| POST   | `/admin/call_next`            | Call next token in queue       |

---

## Customization

- **AVG_SERVICE_TIME**: Change in `app.py` line 15 (default: 5 minutes)
- **Admin credentials**: Change `ADMIN_USERNAME` and `ADMIN_PASSWORD` in `app.py`
- **Services list**: Edit the `<select>` options in `user_dashboard.html`
- **Refresh interval**: Change `setInterval(refreshUserStatus, 5000)` value (in ms)

---

## Troubleshooting

**Port already in use:**
```bash
python app.py  # tries port 5000
# or change port at bottom of app.py: app.run(port=8080)
```

**Database reset:**
```bash
rm token_system.db
python app.py  # recreates clean database
```

**Module not found:**
```bash
pip install flask --upgrade
```
