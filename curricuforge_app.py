#!/usr/bin/env python3
"""
CurricuForge - AI-Powered Curriculum Design System
Unified Application - Frontend + Backend in a single file
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import sqlite3
import hashlib
import jwt
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs
import threading
import webbrowser
import os
import sys

# Database setup
def init_db():
    """Initialize the SQLite database"""
    conn = sqlite3.connect('curricuforge.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        hashed_password TEXT NOT NULL,
        is_active BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create curricula table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS curricula (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        subject TEXT,
        grade_level TEXT,
        objectives TEXT,
        duration TEXT,
        tags TEXT,
        owner_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (owner_id) REFERENCES users (id)
    )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database
init_db()

# Utility functions
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"

def hash_password(password: str) -> str:
    """Hash a password"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return hash_password(password) == hashed_password

def create_access_token(data: dict):
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# HTML Template for Frontend
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CurricuForge - AI-Powered Curriculum Design</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background-color: #f5f5f5;
            color: #333;
        }

        .navbar {
            background-color: #1976d2;
            color: white;
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .navbar h1 {
            font-size: 1.5rem;
            cursor: pointer;
        }

        .nav-buttons {
            display: flex;
            gap: 1rem;
        }

        .btn {
            background-color: #dc004e;
            color: white;
            border: none;
            padding: 0.5rem 1rem;
            border-radius: 4px;
            cursor: pointer;
            text-decoration: none;
            font-size: 0.9rem;
        }

        .btn:hover {
            background-color: #b71c1c;
        }

        .btn-secondary {
            background-color: transparent;
            border: 1px solid white;
        }

        .btn-secondary:hover {
            background-color: rgba(255,255,255,0.1);
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }

        .card {
            background: white;
            border-radius: 8px;
            padding: 2rem;
            margin-bottom: 2rem;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        .card h2 {
            margin-bottom: 1rem;
            color: #1976d2;
        }

        .form-group {
            margin-bottom: 1rem;
        }

        .form-group label {
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 500;
        }

        .form-group input,
        .form-group textarea,
        .form-group select {
            width: 100%;
            padding: 0.75rem;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 1rem;
        }

        .form-group textarea {
            resize: vertical;
            min-height: 100px;
        }

        .curriculum-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
            gap: 1.5rem;
        }

        .curriculum-card {
            background: white;
            border-radius: 8px;
            padding: 1.5rem;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border-left: 4px solid #1976d2;
        }

        .curriculum-card h3 {
            margin-bottom: 0.5rem;
            color: #333;
        }

        .curriculum-card p {
            color: #666;
            margin-bottom: 1rem;
        }

        .tags {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
            margin-bottom: 1rem;
        }

        .tag {
            background-color: #e3f2fd;
            color: #1976d2;
            padding: 0.25rem 0.5rem;
            border-radius: 12px;
            font-size: 0.8rem;
        }

        .auth-form {
            max-width: 400px;
            margin: 2rem auto;
        }

        .hidden {
            display: none;
        }

        .message {
            padding: 1rem;
            margin-bottom: 1rem;
            border-radius: 4px;
        }

        .message.error {
            background-color: #ffebee;
            color: #c62828;
            border: 1px solid #ef5350;
        }

        .message.success {
            background-color: #e8f5e8;
            color: #2e7d32;
            border: 1px solid #66bb6a;
        }

        .loading {
            text-align: center;
            padding: 2rem;
            color: #666;
        }

        .objectives-list, .tags-list {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin: 0.5rem 0;
        }

        .objective-item, .tag-item {
            background-color: #e3f2fd;
            color: #1976d2;
            padding: 0.25rem 0.5rem;
            border-radius: 4px;
            font-size: 0.8rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .remove-btn {
            background: none;
            border: none;
            color: #dc004e;
            cursor: pointer;
            font-size: 0.8rem;
        }

        .add-item-form {
            display: flex;
            gap: 0.5rem;
            margin-top: 0.5rem;
        }

        .add-item-form input {
            flex: 1;
        }

        .add-item-form button {
            padding: 0.5rem 1rem;
            background-color: #1976d2;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }

        .status-bar {
            background-color: #f8f9fa;
            border-top: 1px solid #dee2e6;
            padding: 1rem 2rem;
            text-align: center;
            color: #6c757d;
            font-size: 0.9rem;
        }
    </style>
</head>
<body>
    <nav class="navbar">
        <h1 onclick="showDashboard()">📚 CurricuForge</h1>
        <div class="nav-buttons">
            <button class="btn btn-secondary" onclick="showCurricula()">My Curricula</button>
            <button class="btn" onclick="showCreateForm()">Create</button>
            <button class="btn btn-secondary" onclick="showLogin()">Login</button>
            <button class="btn btn-secondary" onclick="showRegister()">Register</button>
        </div>
    </nav>

    <div class="container">
        <div id="message-container"></div>

        <!-- Dashboard View -->
        <div id="dashboard-view">
            <div class="card">
                <h2>Welcome to CurricuForge</h2>
                <p>🚀 Generative AI-Powered Curriculum Design System</p>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; margin-top: 2rem;">
                    <div class="card" style="text-align: center;">
                        <h3>📝 Create New Curriculum</h3>
                        <p>Design comprehensive curricula using AI-powered tools</p>
                        <button class="btn" onclick="showCreateForm()">Get Started</button>
                    </div>
                    <div class="card" style="text-align: center;">
                        <h3>📚 View Curricula</h3>
                        <p>Browse and manage your existing curriculum designs</p>
                        <button class="btn btn-secondary" onclick="showCurricula()">View All</button>
                    </div>
                </div>
            </div>
        </div>

        <!-- Login View -->
        <div id="login-view" class="hidden">
            <div class="card auth-form">
                <h2>🔐 Login</h2>
                <form id="login-form">
                    <div class="form-group">
                        <label for="login-username">Username</label>
                        <input type="text" id="login-username" required>
                    </div>
                    <div class="form-group">
                        <label for="login-password">Password</label>
                        <input type="password" id="login-password" required>
                    </div>
                    <button type="submit" class="btn" style="width: 100%;">Login</button>
                </form>
                <p style="text-align: center; margin-top: 1rem;">
                    Don't have an account? <a href="#" onclick="showRegister()">Register</a>
                </p>
            </div>
        </div>

        <!-- Register View -->
        <div id="register-view" class="hidden">
            <div class="card auth-form">
                <h2>📝 Register</h2>
                <form id="register-form">
                    <div class="form-group">
                        <label for="register-username">Username</label>
                        <input type="text" id="register-username" required>
                    </div>
                    <div class="form-group">
                        <label for="register-email">Email</label>
                        <input type="email" id="register-email" required>
                    </div>
                    <div class="form-group">
                        <label for="register-password">Password</label>
                        <input type="password" id="register-password" required>
                    </div>
                    <div class="form-group">
                        <label for="register-confirm-password">Confirm Password</label>
                        <input type="password" id="register-confirm-password" required>
                    </div>
                    <button type="submit" class="btn" style="width: 100%;">Register</button>
                </form>
                <p style="text-align: center; margin-top: 1rem;">
                    Already have an account? <a href="#" onclick="showLogin()">Login</a>
                </p>
            </div>
        </div>

        <!-- Curricula List View -->
        <div id="curricula-view" class="hidden">
            <div class="card">
                <h2>📚 My Curricula</h2>
                <button class="btn" onclick="showCreateForm()" style="margin-bottom: 1rem;">➕ Create New Curriculum</button>
                <div id="curricula-list" class="loading">Loading curricula...</div>
            </div>
        </div>

        <!-- Create Curriculum View -->
        <div id="create-view" class="hidden">
            <div class="card">
                <h2>📝 Create New Curriculum</h2>
                <form id="create-form">
                    <div class="form-group">
                        <label for="curriculum-title">Title *</label>
                        <input type="text" id="curriculum-title" required>
                    </div>
                    <div class="form-group">
                        <label for="curriculum-description">Description</label>
                        <textarea id="curriculum-description"></textarea>
                    </div>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem;">
                        <div class="form-group">
                            <label for="curriculum-subject">Subject *</label>
                            <input type="text" id="curriculum-subject" required>
                        </div>
                        <div class="form-group">
                            <label for="curriculum-grade">Grade Level *</label>
                            <input type="text" id="curriculum-grade" required>
                        </div>
                        <div class="form-group">
                            <label for="curriculum-duration">Duration *</label>
                            <input type="text" id="curriculum-duration" required placeholder="e.g., 12 weeks, 1 semester">
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label>🎯 Learning Objectives</label>
                        <div id="objectives-list" class="objectives-list"></div>
                        <div class="add-item-form">
                            <input type="text" id="new-objective" placeholder="Add learning objective">
                            <button type="button" onclick="addObjective()">Add</button>
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label>🏷️ Tags</label>
                        <div id="tags-list" class="tags-list"></div>
                        <div class="add-item-form">
                            <input type="text" id="new-tag" placeholder="Add tag">
                            <button type="button" onclick="addTag()">Add</button>
                        </div>
                    </div>
                    
                    <div style="display: flex; gap: 1rem;">
                        <button type="submit" class="btn">✅ Create Curriculum</button>
                        <button type="button" class="btn btn-secondary" onclick="showCurricula()">Cancel</button>
                    </div>
                </form>
            </div>
        </div>
    </div>

    <div class="status-bar">
        🚀 CurricuForge Server Running • Backend & Frontend Connected • Database: SQLite
    </div>

    <script>
        const API_BASE = '';
        let currentObjectives = [];
        let currentTags = [];

        // View management
        function hideAllViews() {
            document.querySelectorAll('.container > div').forEach(view => {
                view.classList.add('hidden');
            });
        }

        function showView(viewId) {
            hideAllViews();
            document.getElementById(viewId).classList.remove('hidden');
        }

        function showDashboard() {
            showView('dashboard-view');
        }

        function showLogin() {
            showView('login-view');
        }

        function showRegister() {
            showView('register-view');
        }

        function showCurricula() {
            showView('curricula-view');
            loadCurricula();
        }

        function showCreateForm() {
            showView('create-view');
            resetCreateForm();
        }

        // Message handling
        function showMessage(message, type = 'info') {
            const container = document.getElementById('message-container');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            messageDiv.textContent = message;
            container.innerHTML = '';
            container.appendChild(messageDiv);
            
            setTimeout(() => {
                messageDiv.remove();
            }, 5000);
        }

        // API calls
        async function apiCall(endpoint, options = {}) {
            try {
                const response = await fetch(`${API_BASE}${endpoint}`, {
                    headers: {
                        'Content-Type': 'application/json',
                        ...options.headers
                    },
                    ...options
                });
                
                const data = await response.json();
                
                if (!response.ok) {
                    throw new Error(data.detail || 'Request failed');
                }
                
                return data;
            } catch (error) {
                showMessage(error.message, 'error');
                throw error;
            }
        }

        // Authentication
        document.getElementById('login-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('login-username').value;
            const password = document.getElementById('login-password').value;
            
            try {
                await apiCall('/api/users/login', {
                    method: 'POST',
                    body: JSON.stringify({ username, password })
                });
                
                showMessage('✅ Login successful!', 'success');
                showDashboard();
            } catch (error) {
                // Error already shown by apiCall
            }
        });

        document.getElementById('register-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('register-username').value;
            const email = document.getElementById('register-email').value;
            const password = document.getElementById('register-password').value;
            const confirmPassword = document.getElementById('register-confirm-password').value;
            
            if (password !== confirmPassword) {
                showMessage('❌ Passwords do not match', 'error');
                return;
            }
            
            try {
                await apiCall('/api/users/register', {
                    method: 'POST',
                    body: JSON.stringify({ username, email, password })
                });
                
                showMessage('✅ Registration successful! Please login.', 'success');
                showLogin();
            } catch (error) {
                // Error already shown by apiCall
            }
        });

        // Curriculum management
        async function loadCurricula() {
            const container = document.getElementById('curricula-list');
            container.innerHTML = '<div class="loading">📚 Loading curricula...</div>';
            
            try {
                const curricula = await apiCall('/api/curricula/');
                
                if (curricula.length === 0) {
                    container.innerHTML = '<p>No curricula found. Create your first curriculum! 📝</p>';
                    return;
                }
                
                container.innerHTML = '<div class="curriculum-list"></div>';
                const listContainer = container.querySelector('.curriculum-list');
                
                curricula.forEach(curriculum => {
                    const card = document.createElement('div');
                    card.className = 'curriculum-card';
                    
                    const tagsHtml = curriculum.tags.map(tag => `<span class="tag">${tag}</span>`).join('');
                    
                    card.innerHTML = `
                        <h3>${curriculum.title}</h3>
                        <p>${curriculum.description || 'No description available'}</p>
                        <div class="tags">
                            <span class="tag">📖 ${curriculum.subject}</span>
                            <span class="tag">🎓 ${curriculum.grade_level}</span>
                            <span class="tag">⏱️ ${curriculum.duration}</span>
                            ${tagsHtml}
                        </div>
                        <button class="btn btn-secondary" onclick="viewCurriculum(${curriculum.id})">👁️ View Details</button>
                    `;
                    
                    listContainer.appendChild(card);
                });
                
            } catch (error) {
                container.innerHTML = '<p>❌ Failed to load curricula.</p>';
            }
        }

        function viewCurriculum(id) {
            showMessage(`🔍 Viewing curriculum ${id} - Feature coming soon!`, 'info');
        }

        // Create curriculum form
        function resetCreateForm() {
            document.getElementById('create-form').reset();
            currentObjectives = [];
            currentTags = [];
            updateObjectivesList();
            updateTagsList();
        }

        function addObjective() {
            const input = document.getElementById('new-objective');
            const value = input.value.trim();
            
            if (value) {
                currentObjectives.push(value);
                input.value = '';
                updateObjectivesList();
            }
        }

        function removeObjective(index) {
            currentObjectives.splice(index, 1);
            updateObjectivesList();
        }

        function updateObjectivesList() {
            const container = document.getElementById('objectives-list');
            container.innerHTML = currentObjectives.map((objective, index) => `
                <div class="objective-item">
                    🎯 ${objective}
                    <button type="button" class="remove-btn" onclick="removeObjective(${index})">×</button>
                </div>
            `).join('');
        }

        function addTag() {
            const input = document.getElementById('new-tag');
            const value = input.value.trim();
            
            if (value) {
                currentTags.push(value);
                input.value = '';
                updateTagsList();
            }
        }

        function removeTag(index) {
            currentTags.splice(index, 1);
            updateTagsList();
        }

        function updateTagsList() {
            const container = document.getElementById('tags-list');
            container.innerHTML = currentTags.map((tag, index) => `
                <div class="tag-item">
                    🏷️ ${tag}
                    <button type="button" class="remove-btn" onclick="removeTag(${index})">×</button>
                </div>
            `).join('');
        }

        document.getElementById('create-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const curriculumData = {
                title: document.getElementById('curriculum-title').value,
                description: document.getElementById('curriculum-description').value,
                subject: document.getElementById('curriculum-subject').value,
                grade_level: document.getElementById('curriculum-grade').value,
                duration: document.getElementById('curriculum-duration').value,
                objectives: currentObjectives,
                tags: currentTags
            };
            
            try {
                await apiCall('/api/curricula/', {
                    method: 'POST',
                    body: JSON.stringify(curriculumData)
                });
                
                showMessage('✅ Curriculum created successfully!', 'success');
                showCurricula();
            } catch (error) {
                // Error already shown by apiCall
            }
        });

        // Allow Enter key to add objectives and tags
        document.getElementById('new-objective').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                addObjective();
            }
        });

        document.getElementById('new-tag').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                addTag();
            }
        });

        // Initialize
        showDashboard();
    </script>
</body>
</html>
"""

def send_json_response(handler, data, status=200):
    """Send JSON response"""
    handler.send_response(status)
    handler.send_header('Content-type', 'application/json')
    handler.send_header('Access-Control-Allow-Origin', '*')
    handler.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
    handler.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
    handler.end_headers()
    handler.wfile.write(json.dumps(data).encode())

def send_html_response(handler, html_content, status=200):
    """Send HTML response"""
    handler.send_response(status)
    handler.send_header('Content-type', 'text/html')
    handler.end_headers()
    handler.wfile.write(html_content.encode())

def send_cors_response(handler):
    """Send CORS response"""
    handler.send_response(200)
    handler.send_header('Access-Control-Allow-Origin', '*')
    handler.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
    handler.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
    handler.end_headers()

def get_post_data(handler):
    """Get POST data from request"""
    content_length = int(handler.headers['Content-Length'])
    post_data = handler.rfile.read(content_length)
    return json.loads(post_data.decode('utf-8'))

class CurricuForgeHandler(BaseHTTPRequestHandler):
    """Main HTTP request handler"""
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS"""
        send_cors_response(self)
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/':
            send_html_response(self, HTML_TEMPLATE)
        elif parsed_path.path == '/health':
            send_json_response(self, {"status": "healthy", "timestamp": datetime.utcnow().isoformat()})
        elif parsed_path.path == '/api/curricula/':
            self.get_curricula()
        elif parsed_path.path.startswith('/api/curricula/'):
            curriculum_id = parsed_path.path.split('/')[-1]
            if curriculum_id.isdigit():
                self.get_curriculum(int(curriculum_id))
            else:
                self.send_error(404)
        else:
            self.send_error(404)
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/users/register':
            self.register_user()
        elif parsed_path.path == '/api/users/login':
            self.login_user()
        elif parsed_path.path == '/api/curricula/':
            self.create_curriculum()
        else:
            self.send_error(404)
    
    def do_DELETE(self):
        """Handle DELETE requests"""
        parsed_path = urlparse(self.path)
        
        if parsed_path.path.startswith('/api/curricula/'):
            curriculum_id = parsed_path.path.split('/')[-1]
            if curriculum_id.isdigit():
                self.delete_curriculum(int(curriculum_id))
            else:
                self.send_error(404)
        else:
            self.send_error(404)
    
    def register_user(self):
        """Handle user registration"""
        try:
            user_data = get_post_data(self)
            username = user_data.get("username")
            email = user_data.get("email")
            password = user_data.get("password")
            
            if not all([username, email, password]):
                send_json_response(self, {"detail": "Missing required fields"}, 400)
                return
            
            conn = sqlite3.connect('curricuforge.db')
            cursor = conn.cursor()
            
            # Check if user already exists
            cursor.execute("SELECT id FROM users WHERE username = ? OR email = ?", 
                           (username, email))
            if cursor.fetchone():
                conn.close()
                send_json_response(self, {"detail": "Username or email already registered"}, 400)
                return
            
            # Create new user
            hashed_password = hash_password(password)
            cursor.execute('''
            INSERT INTO users (username, email, hashed_password) 
            VALUES (?, ?, ?)
            ''', (username, email, hashed_password))
            
            user_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            send_json_response(self, {
                "id": user_id,
                "username": username,
                "email": email,
                "is_active": True,
                "created_at": datetime.utcnow().isoformat()
            })
            
        except Exception as e:
            send_json_response(self, {"detail": str(e)}, 500)
    
    def login_user(self):
        """Handle user login"""
        try:
            form_data = get_post_data(self)
            username = form_data.get("username")
            password = form_data.get("password")
            
            if not all([username, password]):
                send_json_response(self, {"detail": "Missing username or password"}, 400)
                return
            
            conn = sqlite3.connect('curricuforge.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, username, hashed_password FROM users WHERE username = ?", 
                           (username,))
            user_data = cursor.fetchone()
            conn.close()
            
            if not user_data or not verify_password(password, user_data[2]):
                send_json_response(self, {"detail": "Incorrect username or password"}, 401)
                return
            
            access_token = create_access_token(data={"sub": user_data[1]})
            send_json_response(self, {"access_token": access_token, "token_type": "bearer"})
            
        except Exception as e:
            send_json_response(self, {"detail": str(e)}, 500)
    
    def get_curricula(self):
        """Handle getting all curricula"""
        try:
            conn = sqlite3.connect('curricuforge.db')
            cursor = conn.cursor()
            
            cursor.execute('''
            SELECT id, title, description, subject, grade_level, objectives, duration, tags, owner_id, created_at, updated_at
            FROM curricula ORDER BY created_at DESC
            ''')
            
            curricula = []
            for row in cursor.fetchall():
                try:
                    objectives = json.loads(row[5]) if row[5] else []
                    tags = json.loads(row[7]) if row[7] else []
                except:
                    objectives = []
                    tags = []
                    
                curricula.append({
                    "id": row[0],
                    "title": row[1],
                    "description": row[2] or "",
                    "subject": row[3] or "",
                    "grade_level": row[4] or "",
                    "objectives": objectives,
                    "duration": row[6] or "",
                    "tags": tags,
                    "owner_id": row[8],
                    "created_at": row[9],
                    "updated_at": row[10]
                })
            
            conn.close()
            send_json_response(self, curricula)
            
        except Exception as e:
            send_json_response(self, {"detail": str(e)}, 500)
    
    def create_curriculum(self):
        """Handle creating a new curriculum"""
        try:
            curriculum_data = get_post_data(self)
            title = curriculum_data.get("title")
            description = curriculum_data.get("description", "")
            subject = curriculum_data.get("subject", "")
            grade_level = curriculum_data.get("grade_level", "")
            objectives = curriculum_data.get("objectives", [])
            duration = curriculum_data.get("duration", "")
            tags = curriculum_data.get("tags", [])
            
            if not title:
                send_json_response(self, {"detail": "Title is required"}, 400)
                return
            
            conn = sqlite3.connect('curricuforge.db')
            cursor = conn.cursor()
            
            cursor.execute('''
            INSERT INTO curricula (title, description, subject, grade_level, objectives, duration, tags, owner_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1)
            ''', (
                title,
                description,
                subject,
                grade_level,
                json.dumps(objectives),
                duration,
                json.dumps(tags)
            ))
            
            curriculum_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            send_json_response(self, {
                "id": curriculum_id,
                "title": title,
                "description": description,
                "subject": subject,
                "grade_level": grade_level,
                "objectives": objectives,
                "duration": duration,
                "tags": tags,
                "owner_id": 1,
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat()
            }, 201)
            
        except Exception as e:
            send_json_response(self, {"detail": str(e)}, 500)
    
    def get_curriculum(self, curriculum_id):
        """Handle getting a specific curriculum"""
        try:
            conn = sqlite3.connect('curricuforge.db')
            cursor = conn.cursor()
            
            cursor.execute('''
            SELECT id, title, description, subject, grade_level, objectives, duration, tags, owner_id, created_at, updated_at
            FROM curricula WHERE id = ?
            ''', (curriculum_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if not row:
                send_json_response(self, {"detail": "Curriculum not found"}, 404)
                return
            
            try:
                objectives = json.loads(row[5]) if row[5] else []
                tags = json.loads(row[7]) if row[7] else []
            except:
                objectives = []
                tags = []
            
            send_json_response(self, {
                "id": row[0],
                "title": row[1],
                "description": row[2] or "",
                "subject": row[3] or "",
                "grade_level": row[4] or "",
                "objectives": objectives,
                "duration": row[6] or "",
                "tags": tags,
                "owner_id": row[8],
                "created_at": row[9],
                "updated_at": row[10]
            })
            
        except Exception as e:
            send_json_response(self, {"detail": str(e)}, 500)
    
    def delete_curriculum(self, curriculum_id):
        """Handle deleting a curriculum"""
        try:
            conn = sqlite3.connect('curricuforge.db')
            cursor = conn.cursor()
            
            cursor.execute("DELETE FROM curricula WHERE id = ?", (curriculum_id,))
            
            if cursor.rowcount == 0:
                conn.close()
                send_json_response(self, {"detail": "Curriculum not found"}, 404)
                return
            
            conn.commit()
            conn.close()
            
            send_json_response(self, {"message": "Curriculum deleted successfully", "id": curriculum_id})
            
        except Exception as e:
            send_json_response(self, {"detail": str(e)}, 500)

def open_browser():
    """Open browser after a short delay"""
    import time
    time.sleep(2)
    webbrowser.open('http://localhost:8000')

def main():
    """Main function to run the application"""
    print("🚀 Starting CurricuForge - AI-Powered Curriculum Design System")
    print("=" * 60)
    print("📋 Features:")
    print("  • User Registration & Authentication")
    print("  • Curriculum Creation & Management")
    print("  • Learning Objectives & Tags")
    print("  • Modern Web Interface")
    print("  • SQLite Database")
    print("=" * 60)
    print("🌐 Server will be available at: http://localhost:8000")
    print("📊 Database: curricuforge.db")
    print("🔧 Technology: Pure Python + HTML/CSS/JavaScript")
    print("=" * 60)
    
    # Open browser in a separate thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start the server
    server = HTTPServer(('0.0.0.0', 8000), CurricuForgeHandler)
    print("✅ Server started successfully!")
    print("🌍 Access your application at: http://localhost:8000")
    print("⏹️  Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
        server.shutdown()
        print("👋 Goodbye!")

if __name__ == "__main__":
    main()
