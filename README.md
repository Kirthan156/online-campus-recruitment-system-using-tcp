# online-campus-recruitment-system-using-tcp

Here is the entire README.md in one single code block, exactly as you requested:

# Online Campus Recruitment — Python Version

This project reproduces the workflow from the uploaded PDF: a web registration form (Flask) sends student records to a TCP server which stores them, applies a CGPA eligibility filter, and optionally emails shortlisted students via SMTP.

---

## 📁 Project Files

- **tcp_server.py** — TCP server that:
  - Listens for JSON student data from clients  
  - Appends data to `students.csv`
  - Applies CGPA eligibility filter  
  - Sends email to shortlisted students (if SMTP enabled)

- **tcp_client_flask.py** — Flask web client that:
  - Displays the registration form  
  - Sends submitted data to the TCP server  

- **templates/register.html** — HTML form used by the Flask client  

- **students.csv** — auto-created by the server on first run  

- **requirements.txt** — Python dependencies  

- **.env (optional)** — Environment variables file (not included, but example given)

---

## 🧰 Requirements

- Python **3.8+**
- pip  
- Optional: Gmail / SMTP credentials for email alerts  
- Internet (only if email sending is enabled)

---

## 📦 Installation

### 1. Create and activate a virtual environment
```bash
python -m venv venv
# macOS/Linux
source venv/bin/activate
# Windows
venv\Scripts\activate

2. Install dependencies
pip install -r requirements.txt

🔧 Environment Variables (Recommended)

Create a file named .env (optional but useful):

# TCP Server
TCP_SERVER_HOST=127.0.0.1
TCP_SERVER_PORT=5001

# Flask App
FLASK_SECRET=mysecretkey

# SMTP (optional)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASS=your_app_password

# Eligibility Criteria
CGPA_THRESHOLD=8.0


⚠️ Never upload .env to GitHub
⚠️ Use a Gmail App Password, not your real password.

🚀 Running the Project
1. Start the TCP Server
python tcp_server.py

2. Start the Flask Web App
python tcp_client_flask.py

3. Open the registration form
http://localhost:8000/register


Submit the form → Flask sends it → TCP server stores it → (optional) sends email if shortlisted.

📄 students.csv Format

Created automatically with headers:

regno,name,email,cgpa


Each new submission is appended as a row.
