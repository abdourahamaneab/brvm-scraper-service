"""
BRVM Scraper Service - Flask Application
"""
import logging
import colorlog
from flask import Flask, jsonify
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler

from config import config
from src.scraper.brvm_scraper import BRVMScraper
from src.cache.data_cache import DataCache
from src.api.routes import api_bp, init_routes


def setup_logging(level: str = 'INFO'):
    """Configure colored logging"""
    handler = colorlog.StreamHandler()
    handler.setFormatter(colorlog.ColoredFormatter(
        '%(log_color)s%(levelname)-8s%(reset)s %(blue)s%(message)s',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    ))

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(handler)


def create_app(config_name='default'):
    """
    Create and configure Flask application

    Args:
        config_name: Configuration name (development, production, default)

    Returns:
        Flask app instance
    """
    # Initialize Flask app
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Setup logging
    setup_logging(app.config['LOG_LEVEL'])
    logger = logging.getLogger(__name__)

    # Enable CORS
    CORS(app)

    # Initialize components
    cache = DataCache(ttl=app.config['CACHE_TTL'])
    scraper = BRVMScraper(
        base_url=app.config['BRVM_URL'],
        headers=app.config['HEADERS'],
        request_delay=app.config['REQUEST_DELAY']
    )

    # Initialize routes with dependencies
    init_routes(cache, scraper)

    # Register blueprints
    app.register_blueprint(api_bp)

    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'brvm-scraper',
            'version': '1.0.0'
        }), 200

    # Root endpoint
    @app.route('/', methods=['GET'])
    def index():
        """Root endpoint with API info"""
        return jsonify({
            'service': 'BRVM Scraper Service',
            'version': '1.0.0',
            'endpoints': {
                'health': '/health',
                'indices': '/api/market/indices',
                'stocks': '/api/market/stocks',
                'stock_by_symbol': '/api/market/stocks/{symbol}',
                'refresh': '/api/market/refresh (POST)',
                'stats': '/api/market/stats'
            }
        }), 200

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        """404 error handler"""
        return jsonify({
            'success': False,
            'error': 'Endpoint not found',
            'message': str(error)
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        """500 error handler"""
        logger.error(f"Internal server error: {error}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An unexpected error occurred'
        }), 500

    # Setup background scheduler for automatic scraping
    if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
        scheduler = BackgroundScheduler()

        def scheduled_scraping():
            """Scheduled task to refresh cache"""
            logger.info("Running scheduled scraping...")
            with app.app_context():
                try:
                    # Scrape and cache indices
                    indices = scraper.scrape_indices()
                    cache.set('indices', indices)

                    # Scrape and cache stocks
                    stocks = scraper.scrape_stocks()
                    cache.set('stocks', stocks)

                    logger.info("Scheduled scraping completed successfully")
                except Exception as e:
                    logger.error(f"Error in scheduled scraping: {e}")

        # Schedule scraping every hour
        scheduler.add_job(
            func=scheduled_scraping,
            trigger='interval',
            seconds=app.config['SCRAPING_INTERVAL'],
            id='brvm_scraper',
            name='Scrape BRVM data',
            replace_existing=True
        )

        scheduler.start()
        logger.info(f"Scheduler started with interval: {app.config['SCRAPING_INTERVAL']}s")

    logger.info("BRVM Scraper Service initialized successfully")
    return app


if __name__ == '__main__':
    import os

    # Create app
    env = os.getenv('FLASK_ENV', 'development')
    app = create_app(env)

    # Run app
    port = app.config['FLASK_PORT']
    debug = app.config['DEBUG']

    print(f"""
    ╔═══════════════════════════════════════════╗
    ║   BRVM Scraper Service                    ║
    ║   Version: 1.0.0                          ║
    ║   Environment: {env.ljust(29)}║
    ║   URL: http://localhost:{port}           ║
    ╚═══════════════════════════════════════════╝
    """)

    app.run(host='0.0.0.0', port=port, debug=debug)
