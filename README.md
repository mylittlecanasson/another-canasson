# Canasson - Horse Racing Prediction System

A machine learning-based horse racing prediction system combining data collection, analysis, and a web interface for displaying race predictions.

## 📋 Project Overview

**Canasson** is an AI-powered system designed to analyze and predict outcomes in horse racing (turf racing - "courses hippiques"). The project consists of two main components:

- **Engine**: Data collection, preprocessing, and ML model training/inference
- **Web**: Flask-based web application displaying predictions and historical race data

### Tech Stack

| Component | Language | Framework | Purpose |
|-----------|----------|-----------|---------|
| Engine | Python, Jupyter | TensorFlow, scikit-learn, pandas | Data processing, ML predictions |
| Web | Python | Flask | Web application & static generation |
| Infrastructure | Docker | Docker Compose | Containerized deployment |

## 📁 Repository Structure

```
another-canasson/
├── engine/                          # Prediction engine
│   ├── app/
│   │   ├── Dockerfile              # Engine container definition
│   │   ├── collect_mylittlecanasson.{py,ipynb}  # Data collection scripts
│   │   ├── process_final_v0.1.{py,ipynb}        # Data processing & feature engineering
│   │   ├── winrate_mylittlecanasson.{py,ipynb}  # Prediction & win rate analysis
│   │   ├── shortcut_canalturf.{py,ipynb}        # Quick shortcuts for CanalTurf
│   │   ├── bethistory-template.html             # Bet history report template
│   │   ├── requirements.txt         # Dependencies (EMPTY - SEE ISSUES BELOW)
│   │   ├── start.sh                 # Container entry point
│   │   └── README.md                # Engine-specific documentation
│   └── compose.yaml                 # Engine docker-compose config
│
├── web/                             # Web interface
│   ├── app/
│   │   ├── Dockerfile              # Web container definition
│   │   ├── app.py                  # Flask application (generates static pages)
│   │   ├── {about,contact,race,index_template}.html  # HTML templates
│   │   ├── requirements.txt         # Dependencies
│   │   ├── start.sh                 # Container entry point
│   │   ├── reminder.txt             # Configuration notes
│   │   ├── flask_monitoringdashboard.db  # ⚠️ Database (excluded from git now)
│   │   └── README.md                # Web-specific documentation
│   ├── compose.yaml                 # Web docker-compose config
│   └── static/                      # Generated prediction outputs
│
├── .gitignore                       # Git ignore patterns (UPDATED)
├── .env.example                     # Environment template (NEW)
├── README.md                        # This file
├── SECURITY.md                      # Security policy & fixes (NEW)
└── [data directories - not versioned]
    ├── data_train/                  # Historical training data
    ├── data_test/                   # Test/prediction data
    ├── data_gain/                   # Performance metrics
    └── data_cturf/                  # Race metadata
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose installed
- Git with SSH configured (for GitHub integration)
- SSH key added to GitHub (for deployment)

### Run with Docker Compose

**Start the Engine:**
```bash
cd engine
docker-compose up -d
```

**Start the Web Interface:**
```bash
cd web
docker-compose --env-file .env up -d
# Access at https://localhost:443 or http://localhost:5000
```

### Local Development

**Engine Setup:**
```bash
cd engine/app
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies from Dockerfile
pip install numpy grpcio tensorflow==1.13.1 matplotlib scipy seaborn statsmodels pandas scikit-learn gitpython requests beautifulsoup4 kiwisolver

python collect_mylittlecanasson.py
python process_final_v0.1.py <date>
```

**Web Setup:**
```bash
cd web/app
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export GIT_REPO_URL="git@github.com:user/repo.git"
python app.py
```

## 📊 Components

### Engine (`engine/`)

The prediction engine processes historical race data and generates ML-based predictions.

**Key Workflows:**

1. **Data Collection** (`collect_mylittlecanasson.py`)
   - Scrapes race data from PMU API and CanalTurf
   - Stores in `data_train/` and `data_test/` directories
   - Data referenced in `.gitignore` (not versioned)

2. **Data Processing** (`process_final_v0.1.py`)
   - Feature engineering and preprocessing
   - ML model inference using TensorFlow 1.13.1
   - Generates predictions and confidence scores
   - Output: JSON prediction files in `static/` directories

3. **Analysis** (`winrate_mylittlecanasson.py`)
   - Calculates win rates and ROI metrics
   - Performance analysis across date ranges
   - Generates analytical reports

4. **Quick Tools** (`shortcut_canalturf.py`)
   - Convenience shortcuts for rapid analysis

**Technologies:**
- TensorFlow 1.13.1 (⚠️ Outdated - security & performance concerns)
- pandas, numpy, scikit-learn, scipy, seaborn, statsmodels
- BeautifulSoup4 for web scraping
- GitPython for git repository operations

### Web (`web/`)

The web interface displays race predictions and generates static HTML for GitHub Pages.

**Features:**
- Displays top 7 most recent race prediction days
- Shows probability distributions for each horse in races
- Links to PMU race details and CanalTurf archives
- Generates static HTML pages
- Auto-pushes updates to GitHub Pages repository

**Key Functionality:**
- Reads prediction JSON from engine outputs
- Identifies highest-probability horses
- Ranks circuits by prediction confidence
- Generates visual charts using Chart.js
- Uses Git to push updates to GitHub Pages

**Security Features (NEW):**
- ✅ Environment variable for Git repository URL (no hardcoding)
- ✅ Comprehensive error handling and logging
- ✅ Non-root user execution in Docker
- ✅ SSH key mounting via Docker volumes

## ⚠️ Known Issues & Recommendations

### 🔴 Critical Issues (Require Immediate Action)

#### 1. **Hardcoded Dependencies in Engine Dockerfile**
   - `engine/app/requirements.txt` is empty
   - Dependencies hardcoded in Dockerfile RUN commands
   - **Status**: ⚠️ Operational but unmaintainable
   - **Recommendation**: Populate `requirements.txt` with all dependencies
   ```bash
   pip freeze > engine/app/requirements.txt
   ```

#### 2. **Outdated Python & Dependencies**
   - Using Python 3.7 (EOL June 2023)
   - TensorFlow 1.13.1 (from 2018, security vulnerabilities)
   - **Status**: 🔴 Security risk, end of support
   - **Recommendation**: 
     - Upgrade to Python 3.10+
     - Migrate to TensorFlow 2.x
     - Requires significant refactoring of model code

#### 3. **Database File in Git History** ✅ PARTIALLY FIXED
   - `web/app/flask_monitoringdashboard.db` (237KB) was in repo
   - **Status**: ✅ Added to `.gitignore` (future commits excluded)
   - **Remaining**: Still in git history - needs BFG cleanup
   - **Action Required**: Run history rewrite (see SECURITY.md)

### 🟡 Code Quality Issues

#### 1. **Poor Error Handling**
   - Bare except clauses that silently fail
   - Minimal logging for debugging
   - **Status**: ✅ FIXED in `web/app/app.py`
   - **Recommendation**: Apply same pattern to engine scripts

#### 2. **Mixed Concerns in Code**
   - `web/app/app.py` combines data loading, ML, templating, git ops
   - **Recommendation**: Refactor into separate modules
   ```
   data_loader.py
   prediction_engine.py
   template_renderer.py
   git_manager.py
   ```

#### 3. **Hard-coded Paths**
   - Paths tied to `/home/pi/` in docker-compose
   - **Status**: ✅ FIXED - use environment variables
   - **Usage**: See `.env.example` template

#### 4. **No Tests**
   - No unit or integration tests
   - **Recommendation**: Add pytest suite

### 🟠 Deployment Issues

#### 1. **Port Mapping Inconsistency**
   - Web app configured for SSL/HTTPS (port 443)
   - Docker compose maps to 5000
   - **Status**: ⚠️ Configuration issue
   - **Recommendation**: Use consistent port configuration

#### 2. **Data Availability**
   - Web app requires `data_test/` structure from engine
   - No validation of data availability
   - **Recommendation**: Add data validation and fallback

#### 3. **No Centralized Logging**
   - Logs scattered across containers
   - **Status**: ✅ IMPROVED in `web/app/app.py`
   - **Recommendation**: Use centralized logging (ELK stack, Datadog, etc.)

## 🔐 Security Status

### ✅ Fixes Applied

| Issue | Status | File |
|-------|--------|------|
| Hardcoded Git SSH URL | ✅ Fixed | `web/app/app.py` |
| Database in version control | ✅ Partial | `.gitignore` updated |
| Poor error handling | ✅ Fixed | `web/app/app.py` |
| No environment config | ✅ Fixed | `.env.example` |
| Root user in container | ✅ Fixed | `web/app/Dockerfile` |

### ⚠️ Manual Steps Required

1. **Remove database from git history:**
   ```bash
   bfg --delete-files flask_monitoringdashboard.db
   git reflog expire --expire=now --all
   git gc --prune=now --aggressive
   git push --force-with-lease origin main
   ```

2. **Setup environment configuration:**
   ```bash
   cp .env.example .env
   # Edit .env with your values
   ```

3. **Configure SSH key for deployment:**
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   # Add public key to GitHub Settings
   ```

See [SECURITY.md](./SECURITY.md) for complete security documentation.

## 📝 Data Formats

### Prediction Output (JSON)

Engine generates JSON files per date (e.g., `20221022/response.json`):

```json
{
  "REUNION_ID": {
    "CIRCUIT_ID": {
      "url": "https://www.pmu.fr/turf/...",
      "commentaire": "Strong signal",
      "horses": [
        {
          "numPmu_query": "3",
          "nom_query": "Horse Name",
          "rel_prob": [0.2, 0.8],
          "cribles": "Filter explanation"
        }
      ]
    }
  }
}
```

### Race Info Data (JSON)

`data_cturf/DDMMYYYY/infos.json`:
```json
{
  "REUNION_ID": {
    "CIRCUIT_ID": {
      "pronos": "https://www.canalturf.com/...",
      "resultats": "https://www.canalturf.com/..."
    }
  }
}
```

## 🐳 Docker Deployment

### Build Images

```bash
cd engine/app && docker build -t canasson/engine-canasson:1.0.0 .
cd web/app && docker build -t canasson/web-canasson:1.0.0 .
```

### Run with Environment Variables

```bash
# Copy and configure .env
cp .env.example .env
# Edit .env with your values

# Start services
docker-compose --env-file .env up -d
```

### Mount SSH Key for Git Operations

```bash
docker run -e GIT_REPO_URL="git@github.com:user/repo.git" \
           -v ~/.ssh:/root/.ssh:ro \
           canasson/web-canasson:1.0.0
```

## 📚 References & Resources

### Data Sources
- [PMU.fr API](https://www.pmu.fr) - French horse racing data
- [CanalTurf.com](https://www.canalturf.com) - Racing analysis portal

### Technology Documentation
- [TensorFlow 1.x](https://www.tensorflow.org/guide/migrate) - Consider upgrading to 2.x
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Docker Documentation](https://docs.docker.com/)
- [Python Best Practices](https://pep8.org/)

### Security & DevOps
- [OWASP Security Guidelines](https://owasp.org/)
- [GitHub Security](https://docs.github.com/en/code-security)
- [Docker Security](https://docs.docker.com/engine/security/)

## 📄 License

No license specified. Consider adding MIT, Apache 2.0, or GPL v3.

## 👤 Author

Created by [@mylittlecanasson](https://github.com/mylittlecanasson)

**Repository Stats:**
- Created: June 22, 2022
- Last Push: June 6, 2026
- Primary Language: Jupyter Notebook (48.3%)
- Status: Active maintenance in progress

---

## 🚧 Maintenance & Roadmap

### Current Status
- ✅ Security fixes applied
- ✅ Documentation updated
- ✅ Environment configuration templates created
- ⚠️ Git history cleanup pending
- ⚠️ Python 3.10+ migration planned

### Recommended Next Steps

**High Priority:**
- [ ] Remove database from git history using BFG
- [ ] Test Docker deployment with .env file
- [ ] Plan Python 3.10+ & TensorFlow 2.x upgrade
- [ ] Add comprehensive logging across all scripts

**Medium Priority:**
- [ ] Populate `engine/app/requirements.txt`
- [ ] Refactor `web/app/app.py` into modules
- [ ] Add unit tests (pytest)
- [ ] Setup CI/CD pipeline (GitHub Actions)

**Low Priority:**
- [ ] Add API documentation
- [ ] Create Swagger/OpenAPI specs
- [ ] Setup monitoring & alerting
- [ ] Performance optimization

### Contributing

To contribute to this project:

1. Clone the repository
2. Create a feature branch
3. Follow security guidelines in `SECURITY.md`
4. Test changes locally
5. Submit a pull request

See `SECURITY.md` for security best practices and incident response procedures.

---

**Questions?** Open an issue or contact [@mylittlecanasson](https://github.com/mylittlecanasson)
