# Smart Road Reporter

A comprehensive road issue reporting and management system built with Flask. Citizens can report road problems with AI-powered image analysis, while officials and administrators can track and manage these issues through role-based dashboards.

## 🚀 Features

### 📱 **For Citizens**
- ✅ Report road issues with photos, descriptions, and GPS location
- 🤖 **AI-Powered Analysis**: Automatic issue type detection (potholes, cracks, drainage, etc.)
- 📍 Interactive map for precise location marking
- 📊 Track personal report history and status
- 👤 Editable profile settings
- 📱 Mobile-responsive design

### 👔 **For Officials**
- 📋 View and manage all reported issues
- 🔄 Update report status (pending → in_review → in_progress → resolved)
- 💬 Add comments and updates to reports
- 📊 Dashboard with statistics and analytics
- 📍 Geographic-based report filtering

### 👑 **For Administrators**
- 🔐 Complete user management system
- 📊 System-wide analytics and monitoring
- 🏛️ Panchayat/local government management
- 📋 Administrative oversight of all activities
- ⚙️ System configuration capabilities

### 🛠️ **Technical Features**
- 🗄️ **SQLite Database** with PostgreSQL support
- 🔐 **Role-Based Access Control** (Citizen, Official, Admin)
- 🤖 **AI Image Analysis** using edge detection and pattern recognition
- 📍 **Leaflet Maps** for interactive location selection
- 📧 **Notification System** (email, SMS, WhatsApp ready)
- 📁 **File Upload** system for images
- 🔍 **Advanced Search** and filtering capabilities

## 📋 System Requirements

- **Python 3.8+**
- **Modern Web Browser** (Chrome, Firefox, Safari, Edge)
- **Windows/Linux/macOS**
- **Internet Connection** (for maps and notifications)

## 🚀 Quick Start

### Method 1: Direct Run (Recommended)

1. **Navigate to project directory:**
   ```bash
   cd "smart-road-reporter"
   ```

2. **Install required dependencies:**
   ```bash
   pip install Flask Flask-SQLAlchemy Flask-Login Flask-WTF Flask-Cors Pillow python-dotenv babel humanize
   ```

3. **Initialize the database:**
   ```bash
   python init_db.py
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```

5. **Open your browser and go to:**
   ```
   http://127.0.0.1:5000
   ```

### Method 2: Virtual Environment (Production)

1. **Create virtual environment:**
   ```bash
   python -m venv .venv
   ```

2. **Activate virtual environment:**
   - **Windows:** `.venv\Scripts\activate`
   - **Linux/macOS:** `source .venv/bin/activate`

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database:**
   ```bash
   python init_db.py
   ```

5. **Run the application:**
   ```bash
   python app.py
   ```

## 🔧 Configuration

### Environment Variables (Optional)
Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///smartroad.db
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216

# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Twilio Configuration (for WhatsApp/SMS)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# Mapbox Token (for enhanced maps)
MAPBOX_TOKEN=your-mapbox-access-token
```

## 👥 Default Accounts

| Role | Username | Password | Email |
|------|----------|----------|-------|
| Admin | admin | admin123 | admin@example.com |
| Citizen | (Register new) | (Your choice) | (Your email) |

## 📊 Database Schema

### Core Tables
- **users** - User accounts and authentication
- **reports** - Road issue reports with location and AI analysis
- **panchayats** - Local administrative units
- **report_updates** - Status changes and comments
- **notification_log** - Notification tracking

### Key Features
- 🔐 Password hashing with Werkzeug
- 📍 GPS coordinates storage
- 🤖 AI confidence scores
- 📸 Image filename tracking
- ⏰ Automatic timestamps

## 🎯 User Roles & Permissions

### **Citizen**
- ✅ Register/Login
- ✅ Submit reports
- ✅ View own reports
- ✅ Edit profile
- ❌ Cannot view others' reports

### **Official**
- ✅ All citizen permissions
- ✅ View all reports
- ✅ Update report status
- ✅ Add comments
- ❌ Cannot manage users

### **Admin**
- ✅ All official permissions
- ✅ User management
- ✅ System configuration
- ✅ Full database access

## 🤖 AI Analysis System

The system uses advanced image analysis to detect:

### **Issue Types**
- 🕳️ **Potholes** - Circular/irregular patterns with moderate edge density
- 🔲 **Cracks** - Linear patterns with high edge density
- 💡 **Streetlight Issues** - Lower edge density with luminous objects
- 🌊 **Drainage Issues** - Smooth surfaces with very low edge density
- 🗑️ **Garbage Piles** - Irregular shapes with medium texture

### **Analysis Process**
1. **Edge Detection** - Sobel-like algorithm for boundary detection
2. **Texture Analysis** - Variance calculation for surface roughness
3. **Pattern Recognition** - Rule-based classification
4. **Confidence Scoring** - 0.6 to 0.95 confidence levels

## 🧪 Testing & Verification

### Database Verification
```bash
# Check database structure and content
python verify_db.py

# View all database entries
python show_db.py
```

## 🔍 Troubleshooting

### Common Issues

**ModuleNotFoundError: No module named 'flask'**
```bash
pip install Flask Flask-SQLAlchemy Flask-Login Flask-WTF Flask-Cors
```

**Permission denied on Windows**
```powershell
# Run as administrator or adjust execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Maps not loading**
- Check internet connection
- Verify Leaflet CSS/JS is included
- Check browser console for errors

## 📝 License

This project is licensed under the MIT License.

---

**Made with ❤️ for better roads and communities**
