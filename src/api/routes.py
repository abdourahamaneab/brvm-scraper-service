"""
Flask API routes for BRVM Scraper
"""
import logging
from datetime import datetime
from flask import Blueprint, jsonify, request
from src.scraper.brvm_scraper import BRVMScraper
from src.cache.data_cache import DataCache

logger = logging.getLogger(__name__)

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api/market')

# Initialize cache (will be set by app.py)
cache = None
scraper = None


def init_routes(app_cache: DataCache, app_scraper: BRVMScraper):
    """Initialize routes with cache and scraper instances"""
    global cache, scraper
    cache = app_cache
    scraper = app_scraper


@api_bp.route('/indices', methods=['GET'])
def get_indices():
    """
    Get BRVM market indices

    Returns:
        JSON response with indices data
    """
    try:
        logger.info("GET /api/market/indices")

        # Try cache first
        cached_data = cache.get('indices')
        if cached_data:
            logger.info("Returning cached indices")
            return jsonify({
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'source': 'cache',
                'data': cached_data
            }), 200

        # Scrape fresh data
        indices = scraper.scrape_indices()

        # Cache the result
        cache.set('indices', indices)

        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'source': 'scraper',
            'data': indices
        }), 200

    except Exception as e:
        logger.error(f"Error in get_indices: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500


@api_bp.route('/stocks', methods=['GET'])
def get_stocks():
    """
    Get all stocks

    Returns:
        JSON response with stocks data
    """
    try:
        logger.info("GET /api/market/stocks")

        # Try cache first
        cached_data = cache.get('stocks')
        if cached_data:
            logger.info("Returning cached stocks")
            return jsonify({
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'source': 'cache',
                'count': len(cached_data),
                'data': cached_data
            }), 200

        # Scrape fresh data
        stocks = scraper.scrape_stocks()

        # Cache the result
        cache.set('stocks', stocks)

        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'source': 'scraper',
            'count': len(stocks),
            'data': stocks
        }), 200

    except Exception as e:
        logger.error(f"Error in get_stocks: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500


@api_bp.route('/stocks/<string:symbol>', methods=['GET'])
def get_stock_by_symbol(symbol: str):
    """
    Get specific stock by symbol

    Args:
        symbol: Stock symbol

    Returns:
        JSON response with stock data
    """
    try:
        logger.info(f"GET /api/market/stocks/{symbol}")

        # Check cache first
        cache_key = f'stock_{symbol.upper()}'
        cached_data = cache.get(cache_key)

        if cached_data:
            logger.info(f"Returning cached stock: {symbol}")
            return jsonify({
                'success': True,
                'timestamp': datetime.now().isoformat(),
                'source': 'cache',
                'data': cached_data
            }), 200

        # Scrape fresh data
        stock = scraper.get_stock_by_symbol(symbol)

        if not stock:
            return jsonify({
                'success': False,
                'timestamp': datetime.now().isoformat(),
                'error': f'Stock not found: {symbol}'
            }), 404

        # Cache the result
        cache.set(cache_key, stock)

        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'source': 'scraper',
            'data': stock
        }), 200

    except Exception as e:
        logger.error(f"Error in get_stock_by_symbol: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500


@api_bp.route('/refresh', methods=['POST'])
def refresh_cache():
    """
    Force refresh cache by clearing it

    Returns:
        JSON response
    """
    try:
        logger.info("POST /api/market/refresh")
        cache.clear()

        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'message': 'Cache refreshed successfully'
        }), 200

    except Exception as e:
        logger.error(f"Error in refresh_cache: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500


@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """
    Get API statistics

    Returns:
        JSON response with stats
    """
    try:
        cache_stats = cache.get_stats()

        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'cache': cache_stats,
                'uptime': 'N/A'  # Can add uptime tracking
            }
        }), 200

    except Exception as e:
        logger.error(f"Error in get_stats: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500
