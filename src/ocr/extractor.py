"""
Field Extractor for Chilean ID Cards
Extracts structured fields from OCR output using regex and heuristics
"""

import re
from typing import Dict, List, Optional
import yaml
from pathlib import Path


class FieldExtractor:
    """
    Extract structured fields from OCR text output
    Handles Chilean ID card field extraction
    """
    
    # Common OCR error corrections
    OCR_CORRECTIONS = {
        'O': '0',
        'o': '0',
        'l': '1',
        'I': '1',
        'S': '5',
        'Z': '2',
        'B': '8',
        'G': '6'
    }
    
    def __init__(self, config_path: str = None):
        """
        Initialize field extractor
        
        Args:
            config_path: Path to configuration file
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.fields = self.config.get('fields', [])
        
    def extract_fields(self, ocr_result: Dict) -> Dict[str, Dict]:
        """
        Extract structured fields from OCR output
        
        Args:
            ocr_result: OCR result dictionary with 'text_blocks' and 'full_text'
            
        Returns:
            Dictionary with extracted fields and confidence scores
        """
        extracted = {}
        
        # Get full text for easier matching
        full_text = ocr_result.get('full_text', '')
        text_blocks = ocr_result.get('text_blocks', [])
        
        # Extract each field
        extracted['rut'] = self._extract_rut(full_text, text_blocks)
        extracted['name'] = self._extract_name(full_text, text_blocks)
        extracted['nationality'] = self._extract_nationality(full_text, text_blocks)
        extracted['date_of_birth'] = self._extract_date_of_birth(full_text, text_blocks)
        extracted['gender'] = self._extract_gender(full_text, text_blocks)
        extracted['issue_date'] = self._extract_issue_date(full_text, text_blocks)
        extracted['expiry_date'] = self._extract_expiry_date(full_text, text_blocks)
        
        return extracted
    
    def _extract_rut(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """
        Extract RUT (Chilean national ID)
        Format: XX.XXX.XXX-D or XXXXXXXX-D
        """
        # Pattern for RUT: 8 digits with dots and verification digit
        rut_pattern = r'\b(\d{1,2}\.?\d{3}\.?\d{3})[-.](\d|k|K)\b'
        
        matches = re.finditer(rut_pattern, full_text, re.IGNORECASE)
        
        best_match = None
        best_confidence = 0.0
        
        for match in matches:
            rut_value = match.group(0)
            
            # Find corresponding text block for confidence
            confidence = self._find_confidence_for_text(rut_value, text_blocks)
            
            # Clean and format RUT
            rut_clean = self._clean_rut(rut_value)
            
            if confidence > best_confidence and self._is_valid_rut_format(rut_clean):
                best_match = rut_clean
                best_confidence = confidence
        
        return {
            'value': best_match if best_match else '',
            'confidence': best_confidence if best_match else 0.0
        }
    
    def _clean_rut(self, rut: str) -> str:
        """Clean and standardize RUT format"""
        # Remove spaces
        rut = rut.replace(' ', '')
        
        # Replace common OCR errors
        for wrong, correct in self.OCR_CORRECTIONS.items():
            rut = rut.replace(wrong, correct)
        
        # Ensure format: XX.XXX.XXX-D
        rut = rut.upper()
        
        return rut
    
    def _is_valid_rut_format(self, rut: str) -> bool:
        """Check if RUT has valid format"""
        # Basic format check
        pattern = r'^\d{1,2}\.?\d{3}\.?\d{3}[-.]?\d|K$'
        return bool(re.match(pattern, rut, re.IGNORECASE))
    
    def _extract_name(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """
        Extract full name
        Format: SURNAME1 SURNAME2 GIVEN NAMES
        """
        # Look for "NOMBRE:" label
        name_pattern = r'NOMBRE[:\s]+([A-ZÁÉÍÓÚÑ\s]+)'
        
        match = re.search(name_pattern, full_text, re.IGNORECASE)
        
        if match:
            name_value = match.group(1).strip()
            confidence = self._find_confidence_for_text(name_value, text_blocks)
            
            return {
                'value': name_value,
                'confidence': confidence
            }
        
        # Fallback: Look for longest uppercase sequence after "NOMBRE"
        lines = full_text.split('\n')
        for i, line in enumerate(lines):
            if 'NOMBRE' in line.upper():
                # Check next few lines
                for j in range(i+1, min(i+4, len(lines))):
                    candidate = lines[j].strip()
                    if candidate and len(candidate) > 10:
                        return {
                            'value': candidate,
                            'confidence': 0.7
                        }
        
        return {'value': '', 'confidence': 0.0}
    
    def _extract_nationality(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """Extract nationality field"""
        # Look for "NACIONALIDAD:" label
        pattern = r'NACIONALIDAD[:\s]+([A-ZÁÉÍÓÚÑ]+)'
        
        match = re.search(pattern, full_text, re.IGNORECASE)
        
        if match:
            value = match.group(1).strip()
            confidence = self._find_confidence_for_text(value, text_blocks)
            
            return {'value': value, 'confidence': confidence}
        
        return {'value': '', 'confidence': 0.0}
    
    def _extract_date_of_birth(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """Extract date of birth"""
        # Look for "FECHA DE NACIMIENTO:" label
        pattern = r'FECHA\s+DE\s+NACIMIENTO[:\s]+(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})'
        
        match = re.search(pattern, full_text, re.IGNORECASE)
        
        if match:
            value = self._normalize_date(match.group(1))
            confidence = self._find_confidence_for_text(value, text_blocks)
            
            return {'value': value, 'confidence': confidence}
        
        return {'value': '', 'confidence': 0.0}
    
    def _extract_gender(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """Extract gender (M/F)"""
        # Look for "SEXO:" label
        pattern = r'SEXO[:\s]+([MF])'
        
        match = re.search(pattern, full_text, re.IGNORECASE)
        
        if match:
            value = match.group(1).upper()
            confidence = self._find_confidence_for_text(value, text_blocks)
            
            return {'value': value, 'confidence': confidence}
        
        return {'value': '', 'confidence': 0.0}
    
    def _extract_issue_date(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """Extract issue date"""
        # Look for "FECHA DE EMISIÓN:" or "FECHA DE EMISION:" label
        pattern = r'FECHA\s+DE\s+EMISI[ÓO]N[:\s]+(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})'
        
        match = re.search(pattern, full_text, re.IGNORECASE)
        
        if match:
            value = self._normalize_date(match.group(1))
            confidence = self._find_confidence_for_text(value, text_blocks)
            
            return {'value': value, 'confidence': confidence}
        
        return {'value': '', 'confidence': 0.0}
    
    def _extract_expiry_date(self, full_text: str, text_blocks: List[Dict]) -> Dict:
        """Extract expiry date"""
        # Look for "FECHA DE VENCIMIENTO:" label
        pattern = r'FECHA\s+DE\s+VENCIMIENTO[:\s]+(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})'
        
        match = re.search(pattern, full_text, re.IGNORECASE)
        
        if match:
            value = self._normalize_date(match.group(1))
            confidence = self._find_confidence_for_text(value, text_blocks)
            
            return {'value': value, 'confidence': confidence}
        
        return {'value': '', 'confidence': 0.0}
    
    def _normalize_date(self, date_str: str) -> str:
        """
        Normalize date format to DD/MM/YYYY
        Handles various separators
        """
        # Replace dots and dashes with slashes
        date_str = date_str.replace('.', '/').replace('-', '/')
        
        parts = date_str.split('/')
        
        if len(parts) == 3:
            day, month, year = parts
            
            # Pad day and month with leading zeros
            day = day.zfill(2)
            month = month.zfill(2)
            
            # Handle 2-digit year
            if len(year) == 2:
                # Assume 20xx for years > 50, else 19xx
                year_int = int(year)
                year = f"19{year}" if year_int > 50 else f"20{year}"
            elif len(year) == 4:
                pass  # Already 4-digit
            else:
                year = year[:4]  # Take first 4 chars
            
            return f"{day}/{month}/{year}"
        
        return date_str
    
    def _find_confidence_for_text(self, text: str, text_blocks: List[Dict]) -> float:
        """
        Find confidence score for given text in text blocks
        """
        text_lower = text.lower().strip()
        
        for block in text_blocks:
            block_text = block.get('text', '').lower().strip()
            
            if text_lower in block_text or block_text in text_lower:
                return block.get('confidence', 0.5)
        
        # If not found in blocks, return default confidence
        return 0.7
    
    def extract_batch(self, ocr_results: List[Dict]) -> List[Dict]:
        """
        Extract fields from multiple OCR results
        
        Args:
            ocr_results: List of OCR result dictionaries
            
        Returns:
            List of extracted field dictionaries
        """
        extracted_list = []
        
        for ocr_result in ocr_results:
            extracted = self.extract_fields(ocr_result)
            extracted_list.append(extracted)
        
        return extracted_list


def main():
    """Test field extractor"""
    # Sample OCR output
    sample_ocr = {
        'full_text': '''
        REPUBLICA DE CHILE
        SERVICIO DE REGISTRO CIVIL E IDENTIFICACION
        CÉDULA DE IDENTIDAD
        
        RUT: 12.345.678-5
        NOMBRE: GONZALEZ ROJAS JUAN CARLOS
        NACIONALIDAD: CHILENO
        FECHA DE NACIMIENTO: 15/03/1980
        SEXO: M
        FECHA DE EMISIÓN: 10/06/2010
        FECHA DE VENCIMIENTO: 10/06/2016
        ''',
        'text_blocks': [
            {'text': 'RUT:', 'confidence': 0.95},
            {'text': '12.345.678-5', 'confidence': 0.92},
            {'text': 'NOMBRE:', 'confidence': 0.93},
            {'text': 'GONZALEZ ROJAS JUAN CARLOS', 'confidence': 0.88},
            {'text': 'NACIONALIDAD:', 'confidence': 0.90},
            {'text': 'CHILENO', 'confidence': 0.94},
            {'text': 'FECHA DE NACIMIENTO:', 'confidence': 0.89},
            {'text': '15/03/1980', 'confidence': 0.91},
            {'text': 'SEXO:', 'confidence': 0.95},
            {'text': 'M', 'confidence': 0.97},
            {'text': 'FECHA DE EMISIÓN:', 'confidence': 0.88},
            {'text': '10/06/2010', 'confidence': 0.90},
            {'text': 'FECHA DE VENCIMIENTO:', 'confidence': 0.87},
            {'text': '10/06/2016', 'confidence': 0.89}
        ]
    }
    
    # Extract fields
    extractor = FieldExtractor()
    extracted = extractor.extract_fields(sample_ocr)
    
    # Print results
    print("=== Extracted Fields ===\n")
    for field_name, field_data in extracted.items():
        print(f"{field_name.upper()}:")
        print(f"  Value: {field_data['value']}")
        print(f"  Confidence: {field_data['confidence']:.2f}")
        print()


if __name__ == "__main__":
    main()