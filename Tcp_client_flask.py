# tcp_client_flask.py
# Flask app that shows a registration form and sends the student record to the TCP server.

from flask import Flask, render_template, request, redirect, url_for, flash
import socket
import json
import os

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET', 'dev-secret')  # change for production

TCP_SERVER_HOST = os.getenv('TCP_SERVER_HOST', '127.0.0.1')
TCP_SERVER_PORT = int(os.getenv('TCP_SERVER_PORT', 5001))


@app.route('/')
def index():
    return redirect(url_for('register'))


@app.route('/register', methods=['GET'])
def register():
    return render_template('register.html')


@app.route('/submit', methods=['POST'])
def submit():
    regno = request.form.get('regno', '').strip()
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    cgpa = request.form.get('cgpa', '').strip()

    # Basic validation
    if not (regno and name and email and cgpa):
        flash("All fields are required", 'error')
        return redirect(url_for('register'))

    try:
        float(cgpa)
    except ValueError:
        flash("Invalid CGPA", 'error')
        return redirect(url_for('register'))

    record = {
        'regno': regno,
        'name': name,
        'email': email,
        'cgpa': cgpa
    }

    # Send to TCP server
    try:
        with socket.create_connection((TCP_SERVER_HOST, TCP_SERVER_PORT), timeout=5) as sock:
            payload = json.dumps(record)
            sock.sendall(payload.encode('utf-8'))
            # optional: shutdown write to signal server
            sock.shutdown(socket.SHUT_WR)
        flash("Details uploaded successfully!", 'success')
    except Exception as e:
        flash(f"Failed to upload data to server: {e}", 'error')

    return redirect(url_for('register'))


if __name__ == '__main__':
    # For development only. Use a WSGI server in production.
    app.run(host='0.0.0.0', port=8000, debug=True)
