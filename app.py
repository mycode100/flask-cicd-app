from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

users = [
    {"id": 1, "name": "John Doe", "email": "john@example.com"},
    {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
]

@app.route('/')
def home():
    return jsonify({"message": "Flask CI/CD App is running!", "version": "1.0.0"})

@app.route('/health')
def health():
    return jsonify({"status": "healthy", "service": "flask-cicd-app"})

@app.route('/api/users', methods=['GET'])
def get_users():
    return jsonify({"users": users, "count": len(users)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
