# API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication.

## Endpoints

### 1. Root Endpoint

**GET** `/`

Returns basic API information.

**Response:**
```json
{
  "message": "OCR Document Extraction API",
  "version": "1.0.0",
  "endpoints": {
    "health": "/health",
    "extract": "/extract (POST)",
    "batch": "/batch (POST)",
    "docs": "/docs"
  }
}
```

### 2. Health Check

**GET** `/health`

Check if the API is running and models are loaded.

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "version": "1.0.0"
}
```

### 3. Supported Fields

**GET** `/fields`

Get list of supported fields and their formats.

**Response:**
```json
{
  "fields": [
    {
      "name": "rut",
      "description": "Chilean National ID (RUT)",
      "format": "XX.XXX.XXX-D",
      "required": true
    },
    {
      "name": "name",
      "description": "Full name",
      "format": "SURNAME1 SURNAME2 GIVEN NAMES",
      "required": true
    }
  ]
}
```

### 4. API Statistics

**GET** `/stats`

Get API statistics and configuration.

**Response:**
```json
{
  "api_version": "1.0.0",
  "model_loaded": true,
  "model_config": {
    "model_type": "db_resnet50",
    "pretrained": true
  },
  "supported_formats": ["jpg", "jpeg", "png"],
  "max_file_size": "10MB"
}
```

### 5. Extract from Image

**POST** `/extract`

Extract fields from a single ID card image.

**Parameters:**
- `file` (file, required): Image file to process
- `validate` (boolean, optional): Whether to validate extracted fields (default: true)
- `return_ocr_text` (boolean, optional): Whether to return full OCR text (default: false)

**Request (multipart/form-data):**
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
    },
    "nationality": {
      "value": "CHILENO",
      "confidence": 0.88,
      "bbox": [100, 300, 200, 320]
    },
    "date_of_birth": {
      "value": "15/03/1985",
      "confidence": 0.90,
      "bbox": [100, 330, 250, 350]
    },
    "gender": {
      "value": "M",
      "confidence": 0.95,
      "bbox": [300, 330, 320, 350]
    },
    "issue_date": {
      "value": "01/01/2020",
      "confidence": 0.87,
      "bbox": [100, 360, 250, 380]
    },
    "expiry_date": {
      "value": "01/01/2030",
      "confidence": 0.89,
      "bbox": [100, 390, 250, 410]
    }
  },
  "validation_results": {
    "is_valid": true,
    "errors": [],
    "warnings": [],
    "accuracy": {
      "overall_accuracy": 1.0,
      "correct_fields": 7,
      "total_fields": 7
    }
  },
  "ocr_text": null
}
```

**Error Response:**
```json
{
  "success": false,
  "extracted_fields": {},
  "error_message": "Failed to process image"
}
```

### 6. Batch Extraction

**POST** `/batch`

Extract fields from multiple ID card images.

**Parameters:**
- `files` (file[], required): Multiple image files to process
- `validate` (boolean, optional): Whether to validate extracted fields (default: true)
- `return_ocr_text` (boolean, optional): Whether to return full OCR text (default: false)

**Request (multipart/form-data):**
```bash
curl -X POST "http://localhost:8000/batch" \
  -F "files=@card1.jpg" \
  -F "files=@card2.jpg" \
  -F "validate=true" \
  -F "return_ocr_text=false"
```

**Response:**
```json
[
  {
    "success": true,
    "extracted_fields": { ... },
    "validation_results": { ... }
  },
  {
    "success": true,
    "extracted_fields": { ... },
    "validation_results": { ... }
  }
]
```

### 7. Validate Fields

**POST** `/validate`

Validate previously extracted fields.

**Request Body:**
```json
{
  "rut": {
    "value": "12.345.678-5",
    "confidence": 0.95
  },
  "name": {
    "value": "GONZALEZ ROJAS JUAN CARLOS",
    "confidence": 0.92
  }
}
```

**Response:**
```json
{
  "is_valid": true,
  "errors": [],
  "warnings": [],
  "accuracy": {
    "overall_accuracy": 1.0,
    "correct_fields": 2,
    "total_fields": 2
  }
}
```

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 400 | Bad Request |
| 500 | Internal Server Error |

## Rate Limiting

Currently, there are no rate limits enforced.

## Interactive Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`