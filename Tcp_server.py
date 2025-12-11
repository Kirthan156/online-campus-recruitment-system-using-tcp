# tcp_server.py
# TCP server: receives JSON records from clients, appends to CSV, selects shortlisted students by CGPA,
# and sends email notifications to shortlisted students via SMTP.

import socket
import threading
import json
import csv
import os
import smtplib
from email.message import EmailMessage

HOST = '0.0.0.0'   # listen on all interfaces
PORT = 5001        # TCP port to listen on
CSV_FILE = 'students.csv'
CGPA_THRESHOLD = 8.0   # change as needed

# SMTP configuration - recommend using environment variables
SMTP_HOST = os.getenv('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USER = os.getenv('SMTP_USER')   # set this in env
SMTP_PASS = os.getenv('SMTP_PASS')   # app password or real password (use app password for gmail)

lock = threading.Lock()  # to protect file access


def ensure_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['regno', 'name', 'email', 'cgpa'])  # header


def append_student(record):
    with lock:
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([record.get('regno'), record.get('name'), record.get('email'), record.get('cgpa')])


def read_students():
    with lock:
        students = []
        if not os.path.exists(CSV_FILE):
            return students
        with open(CSV_FILE, mode='r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                students.append(row)
        return students


def send_email(to_email, student_name, cgpa):
    if not SMTP_USER or not SMTP_PASS:
        print("SMTP credentials not configured; skipping email.")
        return False

    msg = EmailMessage()
    msg['Subject'] = 'Campus Recruitment Shortlist Notification'
    msg['From'] = SMTP_USER
    msg['To'] = to_email
    body = f"""Hello {student_name},

Congratulations! You have been shortlisted for the campus recruitment drive.
Your CGPA: {cgpa}

Please wait for further offline interview instructions.

Best regards,
Recruitment Team
"""
    msg.set_content(body)

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login(SMTP_USER, SMTP_PASS)
            smtp.send_message(msg)
        print(f"Email sent to {to_email}")
        return True
    except Exception as e:
        print("Failed to send email to", to_email, ":", e)
        return False


def process_record(record):
    """
    record: dict with keys 'regno', 'name', 'email', 'cgpa'
    """
    # Basic validation
    try:
        cgpa = float(record.get('cgpa', 0))
    except Exception:
        cgpa = 0.0
    record['cgpa'] = cgpa

    append_student(record)
    print("Saved record for", record.get('name'))

    # If eligible, send email
    if cgpa >= CGPA_THRESHOLD:
        send_email(record.get('email'), record.get('name'), cgpa)


def handle_client(conn, addr):
    print("Connected by", addr)
    try:
        # We assume the client sends a JSON string and then closes.
        data_chunks = []
        while True:
            chunk = conn.recv(4096)
            if not chunk:
                break
            data_chunks.append(chunk)
        raw = b''.join(data_chunks).decode('utf-8').strip()
        if not raw:
            print("No data received from", addr)
            conn.close()
            return

        # Support multiple JSON objects newline-separated or a single JSON object
        # We'll attempt to parse as one JSON object.
        try:
            payload = json.loads(raw)
            if isinstance(payload, dict):
                process_record(payload)
        except json.JSONDecodeError:
            # maybe newline separated JSON lines
            for line in raw.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    payload = json.loads(line)
                    if isinstance(payload, dict):
                        process_record(payload)
                except json.JSONDecodeError:
                    print("Could not parse JSON from line:", line)

    except Exception as e:
        print("Error handling client", addr, ":", e)
    finally:
        conn.close()
        print("Connection closed", addr)


def start_server():
    ensure_csv()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"TCP server listening on {HOST}:{PORT}")
        while True:
            conn, addr = s.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()


if __name__ == '__main__':
    start_server()
