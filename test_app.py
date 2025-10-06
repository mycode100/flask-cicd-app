import pytest
import json
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_home_endpoint(client):
    """Test the home endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'message' in data
    assert 'version' in data

def test_health_endpoint(client):
    """Test the health check endpoint"""
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'

def test_get_users(client):
    """Test getting all users"""
    response = client.get('/api/users')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'users' in data
    assert 'count' in data
    assert len(data['users']) >= 2

def test_get_single_user(client):
    """Test getting a single user"""
    response = client.get('/api/users/1')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['id'] == 1
    assert 'name' in data
    assert 'email' in data

def test_get_nonexistent_user(client):
    """Test getting a user that doesn't exist"""
    response = client.get('/api/users/999')
    assert response.status_code == 404

def test_create_user(client):
    """Test creating a new user"""
    new_user = {"name": "Test User", "email": "test@example.com"}
    response = client.post('/api/users', 
                          data=json.dumps(new_user),
                          content_type='application/json')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['name'] == new_user['name']
    assert data['email'] == new_user['email']
    assert 'id' in data

def test_create_user_invalid_data(client):
    """Test creating user with invalid data"""
    response = client.post('/api/users',
                          data=json.dumps({"name": "Only Name"}),
                          content_type='application/json')
    assert response.status_code == 400
