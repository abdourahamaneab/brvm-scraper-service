# 📈 BRVM Scraper Service

Microservice Python pour scraper automatiquement les données boursières de la BRVM (Bourse Régionale des Valeurs Mobilières).

## 🎯 Fonctionnalités

- 📊 Scraping des indices BRVM (BRVM 10, BRVM Composite)
- 📈 Scraping des cours des actions
- 🔄 Mise à jour automatique via scheduler
- 🌐 API REST pour exposer les données
- 💾 Cache en mémoire pour performance
- 🐳 Containerisé avec Docker

## 📋 Prérequis

- Python 3.9+
- pip

## 🚀 Installation

```bash
# Installer les dépendances
pip install -r requirements.txt

# Installer Playwright browsers (pour scraping dynamique)
playwright install chromium
```

## ⚙️ Configuration

Créer un fichier `.env` :

```env
FLASK_ENV=development
FLASK_PORT=5000
BRVM_URL=https://www.brvm.org
SCRAPING_INTERVAL=3600  # 1 heure
CACHE_TTL=1800  # 30 minutes
```

## 🏃 Lancement

```bash
# Mode développement
python app.py

# Avec variables d'environnement
FLASK_ENV=development python app.py
```

L'API démarre sur : **http://localhost:5000**

## 🌐 Endpoints API

### GET /api/market/indices
Récupère les indices BRVM

**Réponse :**
```json
{
  "success": true,
  "timestamp": "2025-01-15T10:30:00",
  "data": {
    "BRVM10": {
      "value": 160.23,
      "variation": "+0.8%",
      "lastUpdate": "2025-01-15T09:00:00"
    },
    "BRVM_COMPOSITE": {
      "value": 210.45,
      "variation": "+1.2%",
      "lastUpdate": "2025-01-15T09:00:00"
    }
  }
}
```

### GET /api/market/stocks
Liste les cours des actions

**Réponse :**
```json
{
  "success": true,
  "timestamp": "2025-01-15T10:30:00",
  "data": [
    {
      "symbol": "BOAC",
      "name": "BOA CI",
      "price": 6500,
      "variation": "+2.1%",
      "volume": 1250,
      "lastUpdate": "2025-01-15T09:00:00"
    },
    {
      "symbol": "SNTS",
      "name": "SONATEL",
      "price": 18500,
      "variation": "-0.5%",
      "volume": 890,
      "lastUpdate": "2025-01-15T09:00:00"
    }
  ]
}
```

### GET /api/market/stocks/{symbol}
Récupère une action spécifique

### GET /health
Health check de l'API

## 🧪 Tests

```bash
# Lancer les tests
pytest

# Avec coverage
pytest --cov=src tests/

# Rapport HTML
pytest --cov=src --cov-report=html tests/
```

## 🐳 Docker

```bash
# Build
docker build -t brvm-scraper:latest .

# Run
docker run -p 5000:5000 brvm-scraper:latest

# Docker Compose
docker-compose up -d
```

## 📊 Intégration avec Billing Service

Les données scrapées peuvent être intégrées dans le service de facturation via WSO2 Micro Integrator pour enrichir les rapports financiers.

## 🛠️ Technologies

- **Flask** - Framework web
- **BeautifulSoup4** - Parsing HTML
- **Playwright** - Scraping dynamique
- **APScheduler** - Scheduling automatique
- **Pandas** - Traitement données

## 📝 Notes

- Le scraping respecte le fichier robots.txt
- Rate limiting pour éviter de surcharger le serveur BRVM
- Cache pour minimiser les requêtes
- Logs détaillés pour debugging

---

**Version:** 1.0.0
**Auteur:** Tech Solutions
"# brvm-scraper-service" 
