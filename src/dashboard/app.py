"""
Streamlit Dashboard for OCR Document Extraction
Interactive UI for testing and demonstrating the OCR system
"""

import streamlit as st
from PIL import Image
import io
import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from ocr.predictor import OCRPredictor
from ocr.extractor import FieldExtractor
from ocr.validator import FieldValidator
from data.document_generator import IDCardGenerator


# Page configuration
st.set_page_config(
    page_title="OCR Document Extraction",
    page_icon="📄",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: 600;
        color: #2e8b57;
        margin-top: 1rem;
        margin-bottom: 1rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .error-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
    }
    .warning-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)


# Initialize models (cached for performance)
@st.cache_resource
def load_models():
    """Load OCR models"""
    predictor = OCRPredictor()
    extractor = FieldExtractor()
    validator = FieldValidator()
    return predictor, extractor, validator


@st.cache_resource
def get_generator():
    """Get ID card generator"""
    return IDCardGenerator()


def display_extracted_fields(extracted):
    """Display extracted fields in a nice format"""
    st.markdown('<div class="sub-header">Extracted Fields</div>', unsafe_allow_html=True)
    
    # Create dataframe for display
    data = []
    for field_name, field_data in extracted.items():
        value = field_data.get('value', '')
        confidence = field_data.get('confidence', 0.0)
        
        # Color code confidence
        if confidence >= 0.9:
            emoji = "✅"
        elif confidence >= 0.7:
            emoji = "⚠️"
        else:
            emoji = "❌"
        
        data.append({
            'Field': field_name.upper().replace('_', ' '),
            'Value': value,
            'Confidence': f"{confidence:.2%}",
            'Status': emoji
        })
    
    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)


def display_validation_results(validation):
    """Display validation results"""
    st.markdown('<div class="sub-header">Validation Results</div>', unsafe_allow_html=True)
    
    if validation['is_valid']:
        st.markdown('<div class="success-box">✅ All fields are valid!</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="error-box">❌ Validation errors detected</div>', unsafe_allow_html=True)
    
    # Display errors
    if validation['errors']:
        st.markdown("#### Errors:")
        for error in validation['errors']:
            st.error(f"**{error['field'].upper()}**: {error['error']}")
    
    # Display warnings
    if validation['warnings']:
        st.markdown("#### Warnings:")
        for warning in validation['warnings']:
            st.warning(f"**{warning['field'].upper()}**: {warning['warning']}")
    
    # Display accuracy if available
    if 'accuracy' in validation:
        accuracy = validation['accuracy']
        st.markdown(f"#### Accuracy: {accuracy['overall_accuracy']:.2%}")
        st.info(f"Correct fields: {accuracy['correct_fields']}/{accuracy['total_fields']}")


def main():
    """Main dashboard function"""
    # Header
    st.markdown('<div class="main-header">📄 OCR Document Extraction</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style='text-align: center; margin-bottom: 2rem;'>
    Extract information from Chilean ID cards using advanced OCR technology
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("⚙️ Settings")
    
    # Options
    validate = st.sidebar.checkbox("Validate extracted fields", value=True)
    show_ocr_text = st.sidebar.checkbox("Show raw OCR text", value=False)
    
    # Load models
    with st.spinner("Loading models..."):
        predictor, extractor, validator = load_models()
        generator = get_generator()
    st.success("✅ Models loaded successfully!")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📤 Upload Image", "🎲 Generate Sample", "ℹ️ About"])
    
    with tab1:
        st.markdown('<div class="sub-header">Upload ID Card Image</div>', unsafe_allow_html=True)
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=['jpg', 'jpeg', 'png'],
            help="Upload a Chilean ID card image"
        )
        
        if uploaded_file is not None:
            # Display uploaded image
            image = Image.open(uploaded_file)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            col1, col2 = st.columns(2)
            with col1:
                st.image(image, caption="Uploaded Image", use_container_width=True)
            
            # Process button
            if st.button("🔍 Extract Information", type="primary"):
                with st.spinner("Processing image..."):
                    try:
                        # Perform OCR
                        ocr_result = predictor.predict(image)
                        
                        # Extract fields
                        extracted = extractor.extract_fields(ocr_result)
                        
                        # Validate if requested
                        validation = None
                        if validate:
                            validation = validator.validate_fields(extracted)
                        
                        # Display results
                        col2.metric("Text Blocks Detected", len(ocr_result['text_blocks']))
                        
                        st.markdown("---")
                        display_extracted_fields(extracted)
                        
                        if show_ocr_text:
                            st.markdown('<div class="sub-header">Raw OCR Text</div>', unsafe_allow_html=True)
                            st.text_area("OCR Output", ocr_result['full_text'], height=200)
                        
                        if validate:
                            st.markdown("---")
                            display_validation_results(validation)
                        
                        # Download results
                        st.markdown('<div class="sub-header">Download Results</div>', unsafe_allow_html=True)
                        
                        # Create JSON for download
                        import json
                        results = {
                            'extracted_fields': extracted,
                            'validation_results': validation
                        }
                        json_str = json.dumps(results, indent=2)
                        st.download_button(
                            "📥 Download JSON",
                            json_str,
                            file_name="extraction_results.json",
                            mime="application/json"
                        )
                        
                    except Exception as e:
                        st.error(f"Error processing image: {str(e)}")
    
    with tab2:
        st.markdown('<div class="sub-header">Generate Sample ID Card</div>', unsafe_allow_html=True)
        
        # Generation options
        col1, col2 = st.columns(2)
        with col1:
            rut = st.text_input("RUT", value="12.345.678-5")
            name = st.text_input("Full Name", value="GONZALEZ ROJAS JUAN CARLOS")
        
        with col2:
            nationality = st.text_input("Nationality", value="CHILENO")
            gender = st.selectbox("Gender", ["M", "F"], index=0)
        
        date_of_birth = st.date_input("Date of Birth")
        issue_date = st.date_input("Issue Date")
        expiry_date = st.date_input("Expiry Date")
        
        # Generate button
        if st.button("🎨 Generate Sample", type="secondary"):
            with st.spinner("Generating sample ID card..."):
                try:
                    # Generate image
                    image, ground_truth = generator.generate_id_card(
                        rut=rut,
                        name=name,
                        nationality=nationality,
                        date_of_birth=date_of_birth.strftime("%d/%m/%Y"),
                        gender=gender,
                        issue_date=issue_date.strftime("%d/%m/%Y"),
                        expiry_date=expiry_date.strftime("%d/%m/%Y")
                    )
                    
                    # Display
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(image, caption="Generated Sample", use_container_width=True)
                    
                    with col2:
                        st.success("✅ Sample generated successfully!")
                        st.markdown("#### Ground Truth:")
                        for field, value in ground_truth.items():
                            st.write(f"**{field.upper()}**: {value}")
                        
                        # Process generated image
                        if st.button("🔍 Extract from Generated", key="process_generated"):
                            with st.spinner("Processing generated image..."):
                                try:
                                    ocr_result = predictor.predict(image)
                                    extracted = extractor.extract_fields(ocr_result)
                                    
                                    if validate:
                                        validation = validator.validate_fields(extracted, ground_truth)
                                    else:
                                        validation = None
                                    
                                    st.markdown("---")
                                    display_extracted_fields(extracted)
                                    
                                    if validate:
                                        st.markdown("---")
                                        display_validation_results(validation)
                                    
                                except Exception as e:
                                    st.error(f"Error processing: {str(e)}")
                
                except Exception as e:
                    st.error(f"Error generating sample: {str(e)}")
    
    with tab3:
        st.markdown('<div class="sub-header">About This Application</div>', unsafe_allow_html=True)
        
        st.markdown("""
        ### 📄 OCR Document Extraction System
        
        This application uses advanced Optical Character Recognition (OCR) technology to extract structured information from Chilean ID cards.
        
        #### 🔧 Technology Stack
        
        - **OCR Engine**: docTR (Document Text Recognition)
        - **Backend**: Python with FastAPI
        - **Frontend**: Streamlit
        - **Validation**: Custom business rules
        
        #### 📋 Extracted Fields
        
        The system extracts the following fields:
        - **RUT**: Chilean National ID number
        - **Name**: Full name
        - **Nationality**: Nationality
        - **Date of Birth**: DOB
        - **Gender**: M or F
        - **Issue Date**: Document issue date
        - **Expiry Date**: Document expiry date
        
        #### ✅ Validation Features
        
        - RUT verification digit validation
        - Date consistency checks
        - Business rule validation
        - Confidence scoring
        
        #### 🚀 Usage
        
        1. **Upload Tab**: Upload an ID card image and extract information
        2. **Generate Tab**: Create sample ID cards for testing
        3. **API**: Use the REST API for batch processing
        
        #### 📞 Support
        
        For issues or questions, please contact the development team.
        """)


if __name__ == "__main__":
    main()