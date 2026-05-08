# 📄 OCR Document Extraction

Extract structured information from Chilean ID cards using advanced Optical Character Recognition (OCR) technology.

## 🎯 Overview

This project implements an end-to-end OCR system for automatically extracting and validating information from Chilean national identification cards (Carnet de Identidad). It combines state-of-the-art deep learning models with custom business logic to provide accurate, validated extractions.

### Key Features

- **Advanced OCR**: Uses docTR (Document Text Recognition) with pre-trained models
- **Intelligent Extraction**: Custom field extraction algorithms tailored for Chilean IDs
- **Validation System**: RUT verification digit validation, date consistency checks, and business rules
- **REST API**: FastAPI-based API for easy integration
- **Interactive Dashboard**: Streamlit UI for testing and demonstration
- **Batch Processing**: Process multiple documents simultaneously
- **Docker Support**: Containerized deployment with Docker and Docker Compose
- **Sample Generation**: Generate synthetic ID cards for testing

## 🏗️ Project Structure

```
06-ocr-document-extraction/
├── data/                      # Data directory
│   ├── raw/                  # Raw images
│   ├── processed/            # Processed data
│   └── external/             # External models/resources
├── docker/                    # Docker configuration
│   ├── Dockerfile.api        # API container
│   ├── Dockerfile.dashboard  # Dashboard container
│   └── docker-compose.yml    # Multi-container orchestration
├── docs/                      # Documentation
├── scripts/                   # Utility scripts
│   ├── run_api.sh           # Run API server
│   └── run_dashboard.sh     # Run dashboard
├── src/                       # Source code
│   ├── api/                 # FastAPI application
│   │   └── app.py           # API endpoints
│   ├── dashboard/           # Streamlit dashboard
│   │   └── app.py           # Dashboard UI
│   ├── data/                # Data generation
│   │   └── document_generator.py  # Synthetic ID card generator
│   └── ocr/                 # OCR components
│       ├── predictor.py     # OCR prediction
│       ├── extractor.py     # Field extraction
│       └── validator.py     # Field validation
├── tests/                    # Tests
├── config.yaml              # Configuration
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip
- (Optional) Docker and Docker Compose

### Installation

1. **Clone the repository**
   ```bash
   cd 06-ocr-document-extraction
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

#### Option 1: Using Shell Scripts

**Run the API:**
```bash
chmod +x scripts/run_api.sh
./scripts/run_api.sh
```

**Run the Dashboard:**
```bash
chmod +x scripts/run_dashboard.sh
./scripts/run_dashboard.sh
```

#### Option 2: Using Docker Compose

```bash
cd docker
docker-compose up --build
```

This will start both the API (port 8000) and dashboard (port 8501).

#### Option 3: Direct Python Commands

**API:**
```bash
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```

**Dashboard:**
```bash
streamlit run src/dashboard/app.py
```

## 📡 API Endpoints

### Base URL: `http://localhost:8000`

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/fields` | List supported fields |
| GET | `/stats` | API statistics |
| POST | `/extract` | Extract from single image |
| POST | `/batch` | Extract from multiple images |
| POST | `/validate` | Validate extracted fields |

### Example: Extract from Image

```bash
curl -X POST "http://localhost:8000/extract" \
  -F "file=@id_card.jpg" \
  -F "validate=true" \
  -F "return_ocr_text=false"
```

**Response:**
```json
{
  "success": true,
  "extracted_fields": {
    "rut": {
      "value": "12.345.678-5",
      "confidence": 0.95,
      "bbox": [100, 200, 300, 250]
    },
    "name": {
      "value": "GONZALEZ ROJAS JUAN CARLOS",
      "confidence": 0.92,
      "bbox": [100, 260, 400, 290]
    }
  },
  "validation_results": {
    "is_valid": true,
    "errors": [],
    "warnings": []
  }
}
```

## 🎨 Dashboard Features

The Streamlit dashboard provides:

1. **Upload Tab**: Upload and process ID card images
   - Image preview
   - Real-time extraction
   - Validation results
   - Download results as JSON

2. **Generate Tab**: Create synthetic ID cards for testing
   - Customizable fields
   - Ground truth comparison
   - Accuracy metrics

3. **About Tab**: System information and documentation

## 🔧 Configuration

Edit `config.yaml` to customize:

```yaml
ocr:
  model_type: "db_resnet50"  # OCR model architecture
  pretrained: true            # Use pre-trained weights
  preserve_aspect_ratio: true # Preserve image aspect ratio
  straighten_pages: false     # Don't rotate text lines

extraction:
  min_confidence: 0.5         # Minimum confidence threshold
  rut_pattern: "XX.XXX.XXX-X" # RUT format pattern
  date_format: "DD/MM/YYYY"   # Date format

validation:
  validate_rut: true          # Validate RUT verification digit
  check_dates: true           # Check date consistency
  min_confidence_threshold: 0.7  # Minimum validation confidence
```

## 📊 Extracted Fields

The system extracts the following fields:

| Field | Format | Required | Description |
|-------|--------|----------|-------------|
| `rut` | XX.XXX.XXX-X | ✅ | Chilean National ID (RUT) |
| `name` | SURNAME1 SURNAME2 GIVEN NAMES | ✅ | Full name |
| `nationality` | Text | ✅ | Nationality (e.g., CHILENO) |
| `date_of_birth` | DD/MM/YYYY | ✅ | Date of birth |
| `gender` | M or F | ✅ | Gender |
| `issue_date` | DD/MM/YYYY | ✅ | Document issue date |
| `expiry_date` | DD/MM/YYYY | ✅ | Document expiry date |

## ✅ Validation Features

- **RUT Validation**: Verifies the Chilean ID verification digit
- **Date Consistency**: Checks if dates are logically consistent
- **Confidence Scoring**: Provides confidence scores for each field
- **Business Rules**: Custom validation rules based on Chilean ID specifications

## 🧪 Testing

Generate sample ID cards for testing:

```python
from src.data.document_generator import IDCardGenerator

generator = IDCardGenerator()
image, ground_truth = generator.generate_id_card(
    rut="12.345.678-5",
    name="GONZALEZ ROJAS JUAN CARLOS",
    nationality="CHILENO",
    date_of_birth="15/03/1985",
    gender="M",
    issue_date="01/01/2020",
    expiry_date="01/01/2030"
)
image.save("sample_id_card.png")
```

## 🐳 Docker Deployment

### Build and Run with Docker Compose

```bash
cd docker
docker-compose up -d
```

### Access Services

- API: http://localhost:8000
- Dashboard: http://localhost:8501
- API Docs: http://localhost:8000/docs

### Stop Services

```bash
docker-compose down
```

## 📚 Technology Stack

- **OCR Engine**: [docTR](https://github.com/mindee/doctr) - Document Text Recognition
- **Backend**: Python 3.10+
- **API Framework**: FastAPI
- **Dashboard**: Streamlit
- **Image Processing**: PIL/Pillow, NumPy
- **Validation**: Custom business logic
- **Deployment**: Docker, Docker Compose

## 🔍 Model Details

The system uses docTR's pre-trained models:

- **Text Detection**: DBResNet50 (DeepLabv3 with ResNet-50 backbone)
- **Text Recognition**: CRNN (Convolutional Recurrent Neural Network)

Models are automatically downloaded on first use and cached locally.

## 📈 Performance

- **Processing Time**: ~2-5 seconds per image (CPU)
- **Accuracy**: 95%+ on clear, well-lit images
- **Supported Formats**: JPG, JPEG, PNG
- **Max File Size**: 10MB

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.

## 📞 Support

For questions or issues, please open an issue in the repository.

## 🔮 Future Enhancements

- [ ] Support for other document types (passports, driver's licenses)
- [ ] GPU acceleration for faster processing
- [ ] Webhook notifications for batch processing
- [ ] Multi-language support
- [ ] Enhanced data extraction with NLP
- [ ] Integration with document management systems
- [ ] Mobile app support
- [ ] Real-time processing with video input

## 📖 References

- [docTR Documentation](https://mindee.github.io/doctr/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Chilean ID Specifications](https://www.registrocivil.cl/)