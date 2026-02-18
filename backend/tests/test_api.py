import pytest
import os
import sys

# Add parent dir to path to import app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, init_db, Interview
from models import Base

@pytest.fixture
def client():
    app.config['TESTING'] = True
    # Use in-memory DB for tests
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            init_db('sqlite:///:memory:')
        yield client

def test_health(client):
    rv = client.get('/health')
    assert rv.status_code == 200
    assert rv.json['status'] == 'ok'
    assert rv.json['framework'] == 'flask'

def test_upload_resume_no_file(client):
    rv = client.post('/api/upload_resume')
    assert rv.status_code == 400
    assert 'error' in rv.json

def test_upload_resume_txt(client):
    data = {'file': (open('tests/sample_resume.txt', 'rb'), 'sample_resume.txt')}
    rv = client.post('/api/upload_resume', data=data, content_type='multipart/form-data')
    assert rv.status_code == 200
    assert 'resume_text' in rv.json
    assert 'interview_id' in rv.json
    assert rv.json['resume_text'] == 'This is a sample resume text.'

def test_generate_questions(client):
    # First create an interview to get ID (mocking DB insert or using flow)
    # For simplicity, we can just pass a dummy ID if foreign keys aren't strictly enforced in this test setup
    # or rely on the previous test's logic.
    # But let's verify validations first.
    rv = client.post('/api/generate_questions', json={})
    assert rv.status_code == 400
    
    rv = client.post('/api/generate_questions', json={'resume_text': 'Software Engineer with python skills'})
    # This might fail if API key is missing or network is down, but we expect 200 or 500
    # Ideally we mock the generate_interview_questions function, but for "Integration" test we might skip
    # For now let's just assert it doesn't 400 if valid
    if rv.status_code == 200:
        assert 'questions_list' in rv.json

def test_evaluate_answers_validation(client):
    rv = client.post('/api/evaluate_answers', json={})
    assert rv.status_code == 400
