"""
FastAPI Application for OCR Document Extraction
REST API for processing Chilean ID cards
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
import io
import numpy as np
from PIL import Image
from pathlib import Path
import sys
import json

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from ocr.predictor import OCRPredictor
from ocr.extractor import FieldExtractor
from ocr.validator import FieldValidator


# Pydantic models
class ExtractionResponse(BaseModel):
    """Response model for field extraction"""
    success: bool
    extracted_fields: Dict[str, Dict]
    validation_results: Optional[Dict] = None
    ocr_text: Optional[str] = None
    error_message: Optional[str] = None


class BatchExtractionRequest(BaseModel):
    """Request model for batch extraction"""
    validate: bool = True
    return_ocr_text: bool = False


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    model_loaded: bool
    version: str


# Initialize FastAPI app
app = FastAPI(
    title="OCR Document Extraction API",
    description="Extract information from Chilean ID cards using OCR",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models (lazy loading)
ocr_predictor = None
field_extractor = None
field_validator = None


def get_models():
    """Lazy load models"""
    global ocr_predictor, field_extractor, field_validator
    
    if ocr_predictor is None:
        print("Loading OCR model...")
        ocr_predictor = OCRPredictor()
        field_extractor = FieldExtractor()
        field_validator = FieldValidator()
        print("Models loaded successfully")
    
    return ocr_predictor, field_extractor, field_validator


@app.get("/", response_model=Dict)
async def root():
    """Root endpoint"""
    return {
        "message": "OCR Document Extraction API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "extract": "/extract (POST)",
            "batch": "/batch (POST)",
            "docs": "/docs"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        predictor, extractor, validator = get_models()
        return HealthResponse(
            status="healthy",
            model_loaded=predictor.model is not None,
            version="1.0.0"
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            model_loaded=False,
            version="1.0.0"
        )


@app.post("/extract", response_model=ExtractionResponse)
async def extract_from_image(
    file: UploadFile = File(..., description="Image file to process"),
    validate: bool = Form(True, description="Whether to validate extracted fields"),
    return_ocr_text: bool = Form(False, description="Whether to return full OCR text")
):
    """
    Extract fields from a single ID card image
    
    Args:
        file: Uploaded image file
        validate: Whether to perform validation
        return_ocr_text: Whether to include raw OCR text
        
    Returns:
        ExtractionResponse with extracted fields and validation results
    """
    try:
        # Get models
        predictor, extractor, validator = get_models()
        
        # Read image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Perform OCR
        ocr_result = predictor.predict(image)
        
        # Extract fields
        extracted = extractor.extract_fields(ocr_result)
        
        # Validate if requested
        validation_results = None
        if validate:
            validation_results = validator.validate_fields(extracted)
        
        # Prepare response
        response = ExtractionResponse(
            success=True,
            extracted_fields=extracted,
            validation_results=validation_results,
            ocr_text=ocr_result['full_text'] if return_ocr_text else None
        )
        
        return response
        
    except Exception as e:
        return ExtractionResponse(
            success=False,
            extracted_fields={},
            error_message=str(e)
        )


@app.post("/batch", response_model=List[ExtractionResponse])
async def batch_extract(
    files: List[UploadFile] = File(..., description="Multiple image files to process"),
    validate: bool = Form(True, description="Whether to validate extracted fields"),
    return_ocr_text: bool = Form(False, description="Whether to return full OCR text")
):
    """
    Extract fields from multiple ID card images
    
    Args:
        files: List of uploaded image files
        validate: Whether to perform validation
        return_ocr_text: Whether to include raw OCR text
        
    Returns:
        List of ExtractionResponse objects
    """
    try:
        # Get models
        predictor, extractor, validator = get_models()
        
        results = []
        
        for file in files:
            try:
                # Read image
                contents = await file.read()
                image = Image.open(io.BytesIO(contents))
                
                # Convert to RGB if necessary
                if image.mode != 'RGB':
                    image = image.convert('RGB')
                
                # Perform OCR
                ocr_result = predictor.predict(image)
                
                # Extract fields
                extracted = extractor.extract_fields(ocr_result)
                
                # Validate if requested
                validation_results = None
                if validate:
                    validation_results = validator.validate_fields(extracted)
                
                # Prepare response
                response = ExtractionResponse(
                    success=True,
                    extracted_fields=extracted,
                    validation_results=validation_results,
                    ocr_text=ocr_result['full_text'] if return_ocr_text else None
                )
                
                results.append(response)
                
            except Exception as e:
                results.append(ExtractionResponse(
                    success=False,
                    extracted_fields={},
                    error_message=f"Error processing {file.filename}: {str(e)}"
                ))
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/validate")
async def validate_fields(
    extracted_fields: Dict[str, Dict]
):
    """
    Validate previously extracted fields
    
    Args:
        extracted_fields: Dictionary of extracted fields
        
    Returns:
        Validation results
    """
    try:
        # Get models
        _, _, validator = get_models()
        
        # Validate fields
        validation_results = validator.validate_fields(extracted_fields)
        
        return validation_results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fields")
async def get_supported_fields():
    """
    Get list of supported fields
    
    Returns:
        Dictionary with field information
    """
    return {
        "fields": [
            {
                "name": "rut",
                "description": "Chilean National ID (RUT)",
                "format": "XX.XXX.XXX-D",
                "required": True
            },
            {
                "name": "name",
                "description": "Full name",
                "format": "SURNAME1 SURNAME2 GIVEN NAMES",
                "required": True
            },
            {
                "name": "nationality",
                "description": "Nationality",
                "format": "Text (e.g., CHILENO)",
                "required": True
            },
            {
                "name": "date_of_birth",
                "description": "Date of birth",
                "format": "DD/MM/YYYY",
                "required": True
            },
            {
                "name": "gender",
                "description": "Gender",
                "format": "M or F",
                "required": True
            },
            {
                "name": "issue_date",
                "description": "Document issue date",
                "format": "DD/MM/YYYY",
                "required": True
            },
            {
                "name": "expiry_date",
                "description": "Document expiry date",
                "format": "DD/MM/YYYY",
                "required": True
            }
        ]
    }


@app.get("/stats")
async def get_stats():
    """
    Get API statistics and information
    
    Returns:
        Dictionary with API stats
    """
    predictor, _, _ = get_models()
    
    return {
        "api_version": "1.0.0",
        "model_loaded": predictor.model is not None,
        "model_config": predictor.model_config,
        "supported_formats": ["jpg", "jpeg", "png"],
        "max_file_size": "10MB"
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run the API
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )