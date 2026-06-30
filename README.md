# Health Informatics Research Companion

A comprehensive academic software platform for exploring recent advances in Artificial Intelligence and Generative AI for Health Informatics. Built as a final-year Machine Learning capstone project, this system enables students, researchers, and faculty to explore health informatics literature, analyze research trends, perform machine learning experiments on healthcare datasets, and study ethical considerations in healthcare AI.

## Architecture

```
health-informatics-research-companion/
├── app.py                  # Flask application factory
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore
├── data/
│   ├── papers.json         # 22 curated research papers
│   ├── sample_healthcare.csv # 500 synthetic patient records
│   └── capstone_summary.json # Capstone analysis summary
├── utils/
│   ├── __init__.py
│   ├── file_utils.py       # File I/O, CSV parsing, HTML table generation
│   ├── data_utils.py       # Statistics, correlation, outlier detection
│   └── validators.py       # Input validation and sanitization
├── services/
│   ├── __init__.py
│   ├── paper_service.py    # Paper search, filtering, statistics
│   ├── insight_service.py  # Trend, domain, method, challenge analysis
│   ├── dataset_service.py  # Dataset upload, profile, preprocessing
│   └── ml_service.py       # Logistic Regression, Decision Tree, RF, KNN
├── routes/
│   ├── __init__.py
│   ├── main_routes.py      # Page routes and error handlers
│   ├── api_routes.py       # REST API endpoints
│   ├── dataset_routes.py   # Dataset upload and preprocessing API
│   └── ml_routes.py        # ML training and comparison API
├── templates/
│   ├── base.html           # Layout with sidebar navigation
│   ├── index.html          # Landing page
│   ├── dashboard.html      # Analytics dashboard
│   ├── papers.html         # Research paper listing
│   ├── paper_detail.html   # Paper detail view
│   ├── insights.html       # Research insights with charts
│   ├── capstone.html       # Capstone analysis summary
│   ├── datasets.html       # Dataset explorer
│   ├── ml_experiments.html # ML experiment interface
│   ├── explainability.html # Ethics and trust framework
│   └── future_directions.html # Future research directions
├── static/
│   ├── css/
│   │   └── style.css       # Professional healthcare dashboard styling
│   └── js/
│       ├── main.js         # Navigation and UI interactions
│       ├── charts.js       # Chart.js wrapper with reusable components
│       ├── dashboard.js    # Dashboard data loading and rendering
│       ├── papers.js       # Paper listing, search, filter, pagination
│       ├── insights.js     # Tabbed insight panels with charts
│       ├── datasets.js     # Dataset upload, profile, preprocessing UI
│       └── ml.js           # ML experiment runner and comparison UI
├── uploads/                # User-uploaded CSV files
└── logs/                   # Application logs
```

## Features

### 1. Interactive Dashboard
- Summary statistics cards (papers, domains, methods, research gaps)
- Publication distribution charts by domain, method, and year
- Activity feed and system status indicators
- Real-time data via REST API

### 2. Research Papers Module
- Browse 22+ curated health informatics research papers
- Full-text keyword search across titles and abstracts
- Multi-filter support: domain, AI method, year range
- Sortable results and paginated listing
- Individual paper detail pages with abstract, challenges, and future scope

### 3. Research Insights
- Tabbed interface with trend analysis, domain distribution, method analysis
- Interactive pie charts, bar charts, and horizontal bar charts
- Challenge analysis with keyword frequency tracking
- Future direction analysis across emerging research areas
- Statistical summaries for each analysis view

### 4. Capstone Analysis
- Comprehensive problem statement for AI in health informatics
- Literature summary with key findings and methodological trends
- 8 prioritized research gaps (Critical, High, Medium)
- 8 candidate datasets with descriptions and use cases
- 7 candidate algorithms with strengths and applications
- Expected outcomes and future extension roadmap

### 5. Dataset Explorer
- CSV file upload with validation and type checking
- Sample healthcare dataset with 500 synthetic patient records
- Automatic dataset profiling (shape, dtypes, missing values)
- Descriptive statistics for numeric columns (count, mean, std, min, max, quartiles)
- Correlation matrix with color-coded heatmap display
- Class distribution analysis for target variables
- Preprocessing pipeline:
  - Drop missing values
  - Fill missing values (mean, median, zero)
  - Min-max normalization
  - Z-score standardization
  - Label encoding for categorical variables
  - Column dropping
- Transformation preview and operation logging

### 6. Machine Learning Module
- Four implemented algorithms:
  - **Logistic Regression**: Gradient descent-based classifier with sigmoid activation
  - **Decision Tree**: Recursive binary splitting with Gini impurity
  - **Random Forest**: Bootstrap-aggregated ensemble of 15 decision trees
  - **K-Nearest Neighbors**: Distance-based classification with k=7
- Train/test split with configurable ratio
- Real model training and prediction (not simulated)
- Comprehensive evaluation metrics:
  - Accuracy, Precision, Recall, F1 Score
  - Confusion Matrix (TP, TN, FP, FN)
  - Classification Report per class
- Model comparison with grouped bar chart visualization
- All models runnable with a single click

### 7. Explainability and Trust Module
- Six ethics framework sections:
  - Explainability (XAI): SHAP, LIME, counterfactual explanations
  - Privacy & Data Protection: Federated learning, differential privacy, synthetic data
  - Fairness & Bias Mitigation: Fairness metrics, intersectional analysis
  - Accountability & Governance: Model documentation, audit trails, regulatory compliance
  - Cybersecurity: Adversarial attacks, data poisoning, model security
  - Standardization & Regulation: FDA, ISO, WHO frameworks
- Five-step trust framework diagram

### 8. Future Directions Module
- Nine emerging technology areas with detailed analysis
- Generative AI in healthcare (LLMs, diffusion models, synthetic data)
- Clinical chatbots and conversational AI
- Transfer and continual learning
- Federated and privacy-preserving learning
- Multimodal AI for integrated healthcare
- Social determinants analytics
- AI for developing nations
- Technology maturity timeline (2024-2029+)

## Technology Stack

- **Backend**: Python 3.9+ with Flask
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Visualization**: Chart.js 4.4.1
- **Machine Learning**: Custom implementations (scikit-learn optional)
- **Data Processing**: Custom statistics engine (NumPy optional)

## Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- virtualenv (recommended)

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/health-informatics-research-companion.git
cd health-informatics-research-companion

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

The application will be available at `http://localhost:5000`.

## API Documentation

### GET /api/papers
List papers with filtering and pagination.

**Parameters:**
- `query` (string): Search in title and abstract
- `domain` (string): Filter by domain
- `ai_method` (string): Filter by AI method
- `year_range` (string): Year range (e.g., "2023-2024")
- `sort_by` (string): Sort field (year, title, id)
- `sort_order` (string): asc or desc
- `page` (int): Page number
- `per_page` (int): Items per page

**Response:** `{ success, data: { papers, total, page, total_pages, domains, methods, years } }`

### GET /api/papers/<id>
Get single paper details.

### GET /api/papers/statistics
Get aggregate paper statistics.

### GET /api/insights?type=<type>
Research insights. Types: `summary`, `trends`, `domains`, `methods`, `challenges`, `future`

### GET /api/capstone
Get complete capstone analysis data.

### POST /api/ml-results
Run single ML experiment. Body: `{ "model": "Logistic Regression", "test_size": 0.2 }`

### POST /api/ml-compare
Run all ML models. Body: `{ "test_size": 0.2 }`

### POST /dataset/load-sample
Load the built-in sample healthcare dataset.

### POST /dataset/upload
Upload a CSV file. Multipart form with `file` field.

### GET /dataset/profile
Get dataset profiling information.

### GET /dataset/preview?rows=10
Preview dataset rows.

### POST /dataset/preprocess
Apply preprocessing operations. Body: `{ "operations": [{"type": "normalize", "column": "age"}] }`

### POST /ml/train
Train a single model. Body: `{ "model": "Random Forest", "test_size": 0.2 }`

### POST /ml/compare
Compare all models. Body: `{ "test_size": 0.2 }`

## Module Explanations

### Utility Layer (`utils/`)
- **file_utils.py**: Safe file reading with validation, CSV parsing, HTML table generation, file size estimation
- **data_utils.py**: Statistical computation engine - descriptive stats, Pearson correlation, missing value detection, IQR outlier detection, datatype analysis, class distribution
- **validators.py**: Column validation, positive integer validation, float range checking, input sanitization

### Service Layer (`services/`)
- **paper_service.py**: Paper management with full-text search, multi-filter support, sorting, pagination, domain/method/year extraction
- **insight_service.py**: Multi-dimensional research analysis - temporal trends, domain distribution, method analysis, challenge keyword extraction, future direction identification
- **dataset_service.py**: Dataset lifecycle management - upload validation, profiling, descriptive statistics, correlation analysis, preprocessing pipeline with 8 operations
- **ml_service.py**: Custom ML implementations - Logistic Regression (gradient descent), Decision Tree (CART with Gini), Random Forest (bootstrap ensemble), KNN (distance-based)

### Route Layer (`routes/`)
- **main_routes.py**: Page rendering routes and error handlers (404, 500)
- **api_routes.py**: REST API endpoints for papers, insights, capstone, and ML results
- **dataset_routes.py**: Dataset upload, profile, preview, preprocessing, and validation endpoints
- **ml_routes.py**: ML model listing, training, and comparison endpoints

## Testing

The application includes built-in validation through its interface:

1. **Data Validation**: CSV upload validates file type, content, and required columns
2. **Error Handling**: All API endpoints return structured error responses
3. **ML Testing**: Run each algorithm individually and verify metrics
4. **Preprocessing Testing**: Apply each operation and verify transformed output
5. **Route Testing**: All routes return proper HTTP status codes

### Manual Verification Checklist

- [ ] Load sample dataset - verify profile shows 500 rows, 10 columns
- [ ] Upload custom CSV - verify upload acceptance and profiling
- [ ] Run Logistic Regression - verify metrics are computed
- [ ] Run Decision Tree - verify metrics differ from LR
- [ ] Run Random Forest - verify ensemble performance
- [ ] Run KNN - verify distance-based classification
- [ ] Compare all models - verify comparison chart renders
- [ ] Search papers by keyword - verify filtering works
- [ ] Filter by domain - verify domain filter works
- [ ] View paper detail - verify all sections render
- [ ] Explore insights tabs - verify charts render for each tab
- [ ] Apply preprocessing - verify transformation preview
- [ ] View capstone analysis - verify all sections load
- [ ] Test responsive layout - verify mobile menu works

## Troubleshooting

**Application won't start:**
- Verify Python 3.9+ is installed: `python --version`
- Verify all dependencies are installed: `pip list`
- Check that port 5000 is not in use

**Dataset upload fails:**
- Ensure file is CSV format (.csv extension)
- Check file size is under 16MB
- Verify file contains column headers

**Charts not rendering:**
- Check browser console for JavaScript errors
- Verify Chart.js is loading (check network tab)
- Ensure data is returned from API endpoints

**ML experiments fail:**
- Verify a dataset is loaded first
- Check that dataset contains required columns (age, bmi, blood_pressure, glucose, outcome)
- Ensure sufficient data rows (minimum 20 valid samples)

## Future Work

- Integration with live PubMed API for real-time paper discovery
- Deep learning module with CNN/LSTM support
- Federated learning simulation module
- Synthetic data generation using GANs
- Natural language query interface using LLMs
- Health equity audit toolkit
- Collaborative research workspace
- Automated literature review generation
- Clinical decision support simulation

## License

MIT License

## Author

Third Year 5th Capstone Project - ML/AI in Health Informatics
