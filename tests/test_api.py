"""
Tests for Flask API
"""
import pytest
import json
from app import create_app


@pytest.fixture
def client():
    """Create test client"""
    app = create_app('default')
    app.config['TESTING'] = True

    with app.test_client() as client:
        yield client


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/health')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert data['status'] == 'healthy'
    assert data['service'] == 'brvm-scraper'


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get('/')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert 'service' in data
    assert 'endpoints' in data


def test_get_indices(client):
    """Test get indices endpoint"""
    response = client.get('/api/market/indices')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert data['success'] is True
    assert 'data' in data
    assert 'BRVM10' in data['data']


def test_get_stocks(client):
    """Test get stocks endpoint"""
    response = client.get('/api/market/stocks')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert data['success'] is True
    assert 'data' in data
    assert isinstance(data['data'], list)
    assert len(data['data']) > 0


def test_get_stock_by_symbol_success(client):
    """Test get stock by symbol - success case"""
    response = client.get('/api/market/stocks/BOAC')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert data['success'] is True
    assert data['data']['symbol'] == 'BOAC'


def test_get_stock_by_symbol_not_found(client):
    """Test get stock by symbol - not found case"""
    response = client.get('/api/market/stocks/INVALID')
    data = json.loads(response.data)

    assert response.status_code == 404
    assert data['success'] is False


def test_refresh_cache(client):
    """Test refresh cache endpoint"""
    response = client.post('/api/market/refresh')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert data['success'] is True
    assert 'message' in data


def test_get_stats(client):
    """Test get stats endpoint"""
    response = client.get('/api/market/stats')
    data = json.loads(response.data)

    assert response.status_code == 200
    assert data['success'] is True
    assert 'data' in data
    assert 'cache' in data['data']


def test_cache_behavior(client):
    """Test that cache works correctly"""
    # First request - should scrape
    response1 = client.get('/api/market/indices')
    data1 = json.loads(response1.data)

    # Second request - should use cache
    response2 = client.get('/api/market/indices')
    data2 = json.loads(response2.data)

    assert response1.status_code == 200
    assert response2.status_code == 200
    # Both should return same data
    assert data1['data'] == data2['data']
