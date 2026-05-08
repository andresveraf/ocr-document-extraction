"""
Field Validator for Chilean ID Cards
Validates extracted fields using business rules and data consistency checks
"""

from typing import Dict, List, Tuple
from datetime import datetime
import re
from pathlib import Path
import yaml


class FieldValidator:
    """
    Validate extracted fields from Chilean ID cards
    Implements business rules and consistency checks
    """
    
    # Valid nationalities
    VALID_NATIONALITIES = [
        "CHILENA", "CHILENO", "ARGENTINA", "ARGENTINO",
        "PERUANA", "PERUANO", "BOLIVIANA", "BOLIVIANO",
        "COLOMBIANA", "COLOMBIANO", "ECUATORIANA", "ECUATORIANO",
        "VENEZOLANA", "VENEZOLANO", "BRASILEÑA", "BRASILEÑO",
        "PARAGUAYA", "PARAGUAYO", "URUGUAYA", "URUGUAYO"
    ]
    
    def __init__(self, config_path: str = None):
        """
        Initialize field validator
        
        Args:
            config_path: Path to configuration file
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.validation_config = self.config.get('validation', {})
        
    def validate_fields(self, extracted: Dict, ground_truth: Dict = None) -> Dict:
        """
        Validate all extracted fields
        
        Args:
            extracted: Dictionary of extracted fields
            ground_truth: Optional ground truth for comparison
            
        Returns:
            Dictionary with validation results and errors
        """
        validation_results = {
            'is_valid': True,
            'errors': [],
            'warnings': [],
            'field_validations': {}
        }
        
        # Validate each field
        validation_results['field_validations']['rut'] = self._validate_rut(extracted.get('rut', {}))
        validation_results['field_validations']['name'] = self._validate_name(extracted.get('name', {}))
        validation_results['field_validations']['nationality'] = self._validate_nationality(extracted.get('nationality', {}))
        validation_results['field_validations']['date_of_birth'] = self._validate_date_of_birth(extracted.get('date_of_birth', {}))
        validation_results['field_validations']['gender'] = self._validate_gender(extracted.get('gender', {}))
        validation_results['field_validations']['issue_date'] = self._validate_issue_date(extracted.get('issue_date', {}))
        validation_results['field_validations']['expiry_date'] = self._validate_expiry_date(extracted.get('expiry_date', {}))
        
        # Cross-field validations
        validation_results['field_validations']['date_consistency'] = self._validate_date_consistency(extracted)
        
        # Check for errors
        for field_name, validation in validation_results['field_validations'].items():
            if not validation['is_valid']:
                validation_results['is_valid'] = False
                validation_results['errors'].append({
                    'field': field_name,
                    'error': validation['error']
                })
            
            if validation.get('warning'):
                validation_results['warnings'].append({
                    'field': field_name,
                    'warning': validation['warning']
                })
        
        # Compare with ground truth if provided
        if ground_truth:
            validation_results['accuracy'] = self._calculate_accuracy(extracted, ground_truth)
        
        return validation_results
    
    def _validate_rut(self, rut_field: Dict) -> Dict:
        """
        Validate RUT (Chilean national ID)
        Checks format and verification digit
        """
        result = {'is_valid': True, 'error': None}
        
        rut_value = rut_field.get('value', '').strip()
        
        if not rut_value:
            result['is_valid'] = False
            result['error'] = 'RUT is empty'
            return result
        
        # Check format
        if not self._is_valid_rut_format(rut_value):
            result['is_valid'] = False
            result['error'] = f'Invalid RUT format: {rut_value}'
            return result
        
        # Extract base number and verification digit
        rut_clean = rut_value.replace('.', '').replace('-', '')
        if len(rut_clean) < 2:
            result['is_valid'] = False
            result['error'] = 'RUT too short'
            return result
        
        base = rut_clean[:-1]
        dv = rut_clean[-1].upper()
        
        # Calculate expected verification digit
        try:
            base_int = int(base)
            expected_dv = self._calculate_verification_digit(base_int)
            
            if dv != expected_dv:
                result['is_valid'] = False
                result['error'] = f'Invalid verification digit: expected {expected_dv}, got {dv}'
                return result
        except ValueError:
            result['is_valid'] = False
            result['error'] = 'RUT contains non-numeric characters'
            return result
        
        return result
    
    def _is_valid_rut_format(self, rut: str) -> bool:
        """Check if RUT has valid format"""
        pattern = r'^\d{1,2}\.?\d{3}\.?\d{3}[-.]?\d|K$'
        return bool(re.match(pattern, rut, re.IGNORECASE))
    
    def _calculate_verification_digit(self, rut: int) -> str:
        """Calculate Chilean RUT verification digit"""
        multiplier = 2
        sum_val = 0
        
        while rut > 0:
            sum_val += (rut % 10) * multiplier
            rut = rut // 10
            multiplier = multiplier + 1 if multiplier < 7 else 2
        
        dv = 11 - (sum_val % 11)
        
        if dv == 11:
            return "0"
        elif dv == 10:
            return "K"
        else:
            return str(dv)
    
    def _validate_name(self, name_field: Dict) -> Dict:
        """Validate name field"""
        result = {'is_valid': True, 'error': None, 'warning': None}
        
        name_value = name_field.get('value', '').strip()
        
        if not name_value:
            result['is_valid'] = False
            result['error'] = 'Name is empty'
            return result
        
        # Check minimum length (at least surname1 + surname2 + given name)
        if len(name_value) < 10:
            result['warning'] = 'Name seems too short'
        
        # Check if it looks like a name (contains letters and spaces)
        if not re.match(r'^[A-ZÁÉÍÓÚÑ\s\-\.]+$', name_value, re.IGNORECASE):
            result['warning'] = 'Name contains unexpected characters'
        
        return result
    
    def _validate_nationality(self, nationality_field: Dict) -> Dict:
        """Validate nationality field"""
        result = {'is_valid': True, 'error': None}
        
        nationality_value = nationality_field.get('value', '').strip().upper()
        
        if not nationality_value:
            result['is_valid'] = False
            result['error'] = 'Nationality is empty'
            return result
        
        # Check if nationality is valid
        if nationality_value not in self.VALID_NATIONALITIES:
            result['warning'] = f'Unusual nationality: {nationality_value}'
        
        return result
    
    def _validate_date_of_birth(self, dob_field: Dict) -> Dict:
        """Validate date of birth"""
        result = {'is_valid': True, 'error': None, 'warning': None}
        
        dob_value = dob_field.get('value', '').strip()
        
        if not dob_value:
            result['is_valid'] = False
            result['error'] = 'Date of birth is empty'
            return result
        
        # Parse date
        try:
            dob = self._parse_date(dob_value)
            if dob is None:
                result['is_valid'] = False
                result['error'] = f'Invalid date format: {dob_value}'
                return result
            
            # Check reasonable age range (0-120 years)
            today = datetime.now()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            
            if age < 0:
                result['is_valid'] = False
                result['error'] = 'Date of birth is in the future'
                return result
            
            if age > 120:
                result['warning'] = f'Unusually high age: {age} years'
            
            if age < 18:
                result['warning'] = f'Under 18 years old: {age} years'
            
        except Exception as e:
            result['is_valid'] = False
            result['error'] = f'Error parsing date: {str(e)}'
            return result
        
        return result
    
    def _validate_gender(self, gender_field: Dict) -> Dict:
        """Validate gender field"""
        result = {'is_valid': True, 'error': None}
        
        gender_value = gender_field.get('value', '').strip().upper()
        
        if not gender_value:
            result['is_valid'] = False
            result['error'] = 'Gender is empty'
            return result
        
        # Check valid values
        if gender_value not in ['M', 'F']:
            result['is_valid'] = False
            result['error'] = f'Invalid gender value: {gender_value}'
            return result
        
        return result
    
    def _validate_issue_date(self, issue_date_field: Dict) -> Dict:
        """Validate issue date"""
        result = {'is_valid': True, 'error': None}
        
        issue_date_value = issue_date_field.get('value', '').strip()
        
        if not issue_date_value:
            result['is_valid'] = False
            result['error'] = 'Issue date is empty'
            return result
        
        # Parse date
        try:
            issue_date = self._parse_date(issue_date_value)
            if issue_date is None:
                result['is_valid'] = False
                result['error'] = f'Invalid date format: {issue_date_value}'
                return result
            
            # Check not in future
            today = datetime.now()
            if issue_date > today:
                result['is_valid'] = False
                result['error'] = 'Issue date is in the future'
                return result
            
        except Exception as e:
            result['is_valid'] = False
            result['error'] = f'Error parsing date: {str(e)}'
            return result
        
        return result
    
    def _validate_expiry_date(self, expiry_date_field: Dict) -> Dict:
        """Validate expiry date"""
        result = {'is_valid': True, 'error': None, 'warning': None}
        
        expiry_date_value = expiry_date_field.get('value', '').strip()
        
        if not expiry_date_value:
            result['is_valid'] = False
            result['error'] = 'Expiry date is empty'
            return result
        
        # Parse date
        try:
            expiry_date = self._parse_date(expiry_date_value)
            if expiry_date is None:
                result['is_valid'] = False
                result['error'] = f'Invalid date format: {expiry_date_value}'
                return result
            
            # Check if expired
            today = datetime.now()
            if expiry_date < today:
                result['warning'] = 'ID card is expired'
            
        except Exception as e:
            result['is_valid'] = False
            result['error'] = f'Error parsing date: {str(e)}'
            return result
        
        return result
    
    def _validate_date_consistency(self, extracted: Dict) -> Dict:
        """
        Validate cross-field date consistency
        """
        result = {'is_valid': True, 'error': None}
        
        # Get dates
        dob = extracted.get('date_of_birth', {}).get('value', '')
        issue_date = extracted.get('issue_date', {}).get('value', '')
        expiry_date = extracted.get('expiry_date', {}).get('value', '')
        
        if not all([dob, issue_date, expiry_date]):
            result['warning'] = 'Missing date fields for consistency check'
            return result
        
        # Parse dates
        dob_parsed = self._parse_date(dob)
        issue_parsed = self._parse_date(issue_date)
        expiry_parsed = self._parse_date(expiry_date)
        
        if not all([dob_parsed, issue_parsed, expiry_parsed]):
            result['error'] = 'Error parsing dates for consistency check'
            result['is_valid'] = False
            return result
        
        # Check: Issue date should be after date of birth
        age_at_issue = issue_parsed.year - dob_parsed.year
        if age_at_issue < 18:
            result['warning'] = f'Issue date when person was only {age_at_issue} years old'
        
        # Check: Expiry date should be after issue date
        if expiry_parsed < issue_parsed:
            result['is_valid'] = False
            result['error'] = 'Expiry date is before issue date'
            return result
        
        # Check: Expiry should be approximately 6 years after issue
        years_diff = (expiry_parsed - issue_parsed).days / 365.25
        if years_diff < 5 or years_diff > 7:
            result['warning'] = f'Unusual validity period: {years_diff:.1f} years'
        
        return result
    
    def _parse_date(self, date_str: str) -> datetime:
        """
        Parse date string in DD/MM/YYYY format
        """
        try:
            parts = date_str.split('/')
            if len(parts) != 3:
                return None
            
            day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
            return datetime(year, month, day)
        except:
            return None
    
    def _calculate_accuracy(self, extracted: Dict, ground_truth: Dict) -> Dict:
        """
        Calculate accuracy metrics comparing extracted to ground truth
        """
        accuracy = {
            'field_accuracy': {},
            'overall_accuracy': 0.0,
            'correct_fields': 0,
            'total_fields': 0
        }
        
        # Compare each field
        fields_to_compare = ['rut', 'name', 'nationality', 'date_of_birth', 
                           'gender', 'issue_date', 'expiry_date']
        
        for field in fields_to_compare:
            extracted_value = extracted.get(field, {}).get('value', '').strip().upper()
            ground_truth_value = ground_truth.get(field, '').strip().upper()
            
            is_correct = extracted_value == ground_truth_value
            accuracy['field_accuracy'][field] = {
                'is_correct': is_correct,
                'extracted': extracted_value,
                'ground_truth': ground_truth_value
            }
            
            if is_correct:
                accuracy['correct_fields'] += 1
            accuracy['total_fields'] += 1
        
        # Calculate overall accuracy
        if accuracy['total_fields'] > 0:
            accuracy['overall_accuracy'] = accuracy['correct_fields'] / accuracy['total_fields']
        
        return accuracy
    
    def validate_batch(self, extracted_list: List[Dict], 
                      ground_truth_list: List[Dict] = None) -> List[Dict]:
        """
        Validate multiple extracted field sets
        
        Args:
            extracted_list: List of extracted field dictionaries
            ground_truth_list: Optional list of ground truth dictionaries
            
        Returns:
            List of validation result dictionaries
        """
        validation_results = []
        
        for i, extracted in enumerate(extracted_list):
            gt = ground_truth_list[i] if ground_truth_list else None
            validation = self.validate_fields(extracted, gt)
            validation_results.append(validation)
        
        return validation_results


def main():
    """Test field validator"""
    # Sample extracted fields
    sample_extracted = {
        'rut': {'value': '12.345.678-5', 'confidence': 0.92},
        'name': {'value': 'GONZALEZ ROJAS JUAN CARLOS', 'confidence': 0.88},
        'nationality': {'value': 'CHILENO', 'confidence': 0.94},
        'date_of_birth': {'value': '15/03/1980', 'confidence': 0.91},
        'gender': {'value': 'M', 'confidence': 0.97},
        'issue_date': {'value': '10/06/2010', 'confidence': 0.90},
        'expiry_date': {'value': '10/06/2016', 'confidence': 0.89}
    }
    
    # Ground truth
    sample_ground_truth = {
        'rut': '12.345.678-5',
        'name': 'GONZALEZ ROJAS JUAN CARLOS',
        'nationality': 'CHILENO',
        'date_of_birth': '15/03/1980',
        'gender': 'M',
        'issue_date': '10/06/2010',
        'expiry_date': '10/06/2016'
    }
    
    # Validate
    validator = FieldValidator()
    validation = validator.validate_fields(sample_extracted, sample_ground_truth)
    
    # Print results
    print("=== Validation Results ===\n")
    print(f"Overall Valid: {validation['is_valid']}")
    
    if validation['errors']:
        print("\nErrors:")
        for error in validation['errors']:
            print(f"  - {error['field']}: {error['error']}")
    
    if validation['warnings']:
        print("\nWarnings:")
        for warning in validation['warnings']:
            print(f"  - {warning['field']}: {warning['warning']}")
    
    print("\nField Validations:")
    for field_name, field_val in validation['field_validations'].items():
        status = "✓" if field_val['is_valid'] else "✗"
        print(f"  {status} {field_name}")
        if field_val.get('error'):
            print(f"      Error: {field_val['error']}")
        if field_val.get('warning'):
            print(f"      Warning: {field_val['warning']}")
    
    if 'accuracy' in validation:
        print(f"\nAccuracy: {validation['accuracy']['overall_accuracy']:.2%}")
        print(f"Correct fields: {validation['accuracy']['correct_fields']}/{validation['accuracy']['total_fields']}")


if __name__ == "__main__":
    main()