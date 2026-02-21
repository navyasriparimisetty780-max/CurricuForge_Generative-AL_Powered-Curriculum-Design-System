# 📚 CurricuForge - AI-Powered Curriculum Design System

A unified web application for creating and managing educational curricula with AI-powered tools.

## 🚀 Features

- **User Authentication**: Registration and login system
- **Curriculum Management**: Create, view, and delete curricula
- **Learning Objectives**: Add and manage learning objectives
- **Tagging System**: Organize curricula with custom tags
- **Modern UI**: Clean, responsive web interface
- **SQLite Database**: Lightweight, file-based database
- **Single File Application**: Everything in one Python file!

## 🛠️ Technology Stack

- **Backend**: Pure Python HTTP Server
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Database**: SQLite
- **Authentication**: JWT tokens
- **No Dependencies**: Runs on Python 3.7+ with only standard library + PyJWT

## 📦 Installation

1. **Install Python 3.7+** (if not already installed)

2. **Install PyJWT** (the only required dependency):
```bash
pip install PyJWT
```

3. **Run the application**:
```bash
python curricuforge_app.py
```

4. **Open your browser** and go to: http://localhost:8000

## 🎯 Quick Start

1. **Launch the app**: Run `python curricuforge_app.py`
2. **Register a new account**: Click "Register" and create your account
3. **Login**: Use your credentials to login
4. **Create Curriculum**: Click "Create" and design your first curriculum
5. **Manage Curricula**: View all your curricula in the dashboard

## 📁 Project Structure

```
curricuforge/
├── curricuforge_app.py    # Main application file (backend + frontend)
├── curricuforge.db       # SQLite database (created automatically)
└── README.md            # This file
```

## 🔧 API Endpoints

- `GET /` - Main application interface
- `GET /health` - Health check
- `POST /api/users/register` - User registration
- `POST /api/users/login` - User login
- `GET /api/curricula/` - Get all curricula
- `POST /api/curricula/` - Create new curriculum
- `GET /api/curricula/{id}` - Get specific curriculum
- `DELETE /api/curricula/{id}` - Delete curriculum

## 🎨 Features in Detail

### User Management
- Secure password hashing
- JWT token authentication
- User registration with email validation

### Curriculum Creation
- Title and description
- Subject and grade level
- Duration specification
- Learning objectives management
- Custom tagging system

### User Interface
- Modern, responsive design
- Intuitive navigation
- Real-time form validation
- Success/error message system
- Mobile-friendly layout

## 🔒 Security

- Password hashing with SHA-256
- JWT token authentication
- CORS protection
- Input validation
- SQL injection prevention

## 🚀 Running in Production

For production use, consider:

1. **Environment variables** for sensitive data
2. **HTTPS** configuration
3. **Database backups**
4. **Logging system**
5. **Rate limiting**

## 📝 Development

The application is designed to be:
- **Simple**: Everything in one file
- **Portable**: No complex dependencies
- **Maintainable**: Clean, commented code
- **Extensible**: Easy to add new features

## 🤝 Contributing

Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues:
1. Check the console for error messages
2. Ensure Python 3.7+ is installed
3. Verify PyJWT is installed
4. Check that port 8000 is not in use

---

**🎉 Happy Curriculum Designing!**