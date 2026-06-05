"""
Tests for BRVM Scraper
"""
import pytest
from src.scraper.brvm_scraper import BRVMScraper


@pytest.fixture
def scraper():
    """Create scraper instance for testing"""
    headers = {
        'User-Agent': 'Mozilla/5.0 Test'
    }
    return BRVMScraper(
        base_url='https://www.brvm.org',
        headers=headers,
        request_delay=0  # No delay for tests
    )


def test_scrape_indices(scraper):
    """Test scraping indices"""
    indices = scraper.scrape_indices()

    assert isinstance(indices, dict)
    assert 'BRVM10' in indices
    assert 'BRVM_COMPOSITE' in indices

    # Check BRVM10 structure
    assert 'value' in indices['BRVM10']
    assert 'variation' in indices['BRVM10']
    assert 'lastUpdate' in indices['BRVM10']


def test_scrape_stocks(scraper):
    """Test scraping stocks"""
    stocks = scraper.scrape_stocks()

    assert isinstance(stocks, list)
    assert len(stocks) > 0

    # Check first stock structure
    stock = stocks[0]
    assert 'symbol' in stock
    assert 'name' in stock
    assert 'price' in stock
    assert 'variation' in stock
    assert 'volume' in stock
    assert 'lastUpdate' in stock


def test_get_stock_by_symbol(scraper):
    """Test getting stock by symbol"""
    # Test existing stock
    stock = scraper.get_stock_by_symbol('BOAC')
    assert stock is not None
    assert stock['symbol'] == 'BOAC'

    # Test non-existing stock
    stock = scraper.get_stock_by_symbol('INVALID')
    assert stock is None


def test_get_stock_by_symbol_case_insensitive(scraper):
    """Test that symbol search is case-insensitive"""
    stock_upper = scraper.get_stock_by_symbol('BOAC')
    stock_lower = scraper.get_stock_by_symbol('boac')

    assert stock_upper is not None
    assert stock_lower is not None
    assert stock_upper['symbol'] == stock_lower['symbol']
