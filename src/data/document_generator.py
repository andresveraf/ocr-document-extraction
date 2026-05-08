"""
Chilean ID Card (Cédula de Identidad) Image Generator
Generates synthetic ID card images for OCR training
"""

import random
import json
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance


class ChileanIDGenerator:
    """Generate synthetic Chilean ID card images"""
    
    # Common Chilean surnames
    SURNAMES = [
        "GONZALEZ", "ROJAS", "MORALES", "MUNOZ", "RODRIGUEZ",
        "PEREZ", "FERNANDEZ", "DIAZ", "ARAYA", "REYES",
        "SOTO", "TORRES", "CASTILLO", "VALDIVIA", "CONTRERAS",
        "MARTINEZ", "SILVA", "FLORES", "LOPEZ", "AGUILERA"
    ]
    
    # Common Chilean given names
    NAMES_MALE = [
        "JUAN CARLOS", "JOSE LUIS", "CARLOS ALBERTO", "JORGE LUIS",
        "PEDRO PABLO", "MIGUEL ANGEL", "JOSE ANTONIO", "FRANCISCO JAVIER",
        "LUIS ALBERTO", "JOSE MANUEL", "RAUL ANDRES", "PATRICIO IGNACIO",
        "GONZALO ANDRES", "SERGIO FERNANDO", "CRISTIAN ANDRES"
    ]
    
    NAMES_FEMALE = [
        "MARIA JOSE", "MARIA SOLEDAD", "MARIA ELENA", "MARIA ISABEL",
        "CAROLINA ANDREA", "PAULA ANDREA", "CLAUDIA ANDREA", "MACARENA IGNACIA",
        "VALENTINA SOLEDAD", "CATALINA ANDREA", "CAMILA ANDREA", "ISIDORA IGNACIA",
        "JOSEFINA ANDREA", "SOLEDAD ANDREA", "ROMINA ANDREA"
    ]
    
    # Nationalities
    NATIONALITIES = ["CHILENA", "CHILENO", "ARGENTINA", "ARGENTINO", 
                     "PERUANA", "PERUANO", "BOLIVIANA", "BOLIVIANO",
                     "COLOMBIANA", "COLOMBIANO", "ECUATORIANA", "ECUATORIANO"]
    
    def __init__(self, config: Dict = None):
        """
        Initialize generator with configuration
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.image_width = self.config.get('image_width', 800)
        self.image_height = self.config.get('image_height', 500)
        self.bg_color = self.config.get('background_color', '#F5F5DC')
        self.text_color = self.config.get('text_color', '#000000')
        self.fonts = self.config.get('fonts', ['Arial', 'Times New Roman'])
        
    def generate_rut(self) -> str:
        """
        Generate valid Chilean RUT (Rol Único Tributario)
        Format: XX.XXX.XXX-D
        
        Returns:
            Valid RUT string
        """
        # Generate random base number
        base = random.randint(5_000_000, 25_000_000)
        
        # Calculate verification digit
        dv = self._calculate_verification_digit(base)
        
        # Format as XX.XXX.XXX-D
        rut_str = f"{base:,}".replace(",", ".")
        return f"{rut_str}-{dv}"
    
    def _calculate_verification_digit(self, rut: int) -> str:
        """
        Calculate Chilean RUT verification digit using módulo 11 algorithm
        
        Args:
            rut: Base RUT number
            
        Returns:
            Verification digit (0-9 or K)
        """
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
    
    def generate_name(self) -> str:
        """Generate random Chilean full name"""
        gender = random.choice(['M', 'F'])
        
        surname1 = random.choice(self.SURNAMES)
        surname2 = random.choice(self.SURNAMES)
        
        if gender == 'M':
            name = random.choice(self.NAMES_MALE)
        else:
            name = random.choice(self.NAMES_FEMALE)
        
        return f"{surname1} {surname2} {name}"
    
    def generate_date(self, min_age: int = 18, max_age: int = 80) -> Tuple[str, str, datetime]:
        """
        Generate random date of birth
        
        Args:
            min_age: Minimum age
            max_age: Maximum age
            
        Returns:
            Tuple of (date_string, issue_date_string, datetime_object)
        """
        today = datetime.now()
        age = random.randint(min_age, max_age)
        
        # Random date of birth
        day = random.randint(1, 28)
        month = random.randint(1, 12)
        year = today.year - age
        
        dob = datetime(year, month, day)
        
        # Issue date (some time after turning 18)
        issue_year = year + 18 + random.randint(0, 5)
        issue_month = random.randint(1, 12)
        issue_day = random.randint(1, 28)
        issue_date = datetime(issue_year, issue_month, issue_day)
        
        # Expiry date (6 years after issue)
        expiry_date = issue_date + timedelta(days=6*365)
        
        dob_str = dob.strftime("%d/%m/%Y")
        issue_str = issue_date.strftime("%d/%m/%Y")
        expiry_str = expiry_date.strftime("%d/%m/%Y")
        
        return dob_str, issue_str, expiry_str
    
    def generate_gender(self) -> str:
        """Generate random gender"""
        return random.choice(["M", "F"])
    
    def create_id_card_image(self, rut: str = None, name: str = None,
                            nationality: str = None, dob: str = None,
                            gender: str = None, issue_date: str = None,
                            expiry_date: str = None) -> Tuple[Image.Image, Dict]:
        """
        Create a synthetic Chilean ID card image
        
        Args:
            rut: RUT (auto-generated if None)
            name: Full name (auto-generated if None)
            nationality: Nationality (auto-generated if None)
            dob: Date of birth (auto-generated if None)
            gender: Gender (auto-generated if None)
            issue_date: Issue date (auto-generated if None)
            expiry_date: Expiry date (auto-generated if None)
            
        Returns:
            Tuple of (PIL Image, ground_truth_dict)
        """
        # Generate fields if not provided
        if rut is None:
            rut = self.generate_rut()
        if name is None:
            name = self.generate_name()
        if nationality is None:
            nationality = random.choice(self.NATIONALITIES)
        if dob is None or issue_date is None or expiry_date is None:
            dob, issue_date, expiry_date = self.generate_date()
        if gender is None:
            gender = self.generate_gender()
        
        # Create image
        img = Image.new('RGB', (self.image_width, self.image_height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        # Try to load fonts, fall back to default if not available
        try:
            font_large = ImageFont.truetype("Arial", 24)
            font_medium = ImageFont.truetype("Arial", 18)
            font_small = ImageFont.truetype("Arial", 14)
            font_title = ImageFont.truetype("Arial Bold", 28)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
            font_title = ImageFont.load_default()
        
        # Title
        title = "REPUBLICA DE CHILE"
        draw.text((20, 20), title, fill=self.text_color, font=font_title)
        
        subtitle = "SERVICIO DE REGISTRO CIVIL E IDENTIFICACION"
        draw.text((20, 55), subtitle, fill=self.text_color, font=font_medium)
        
        card_type = "CÉDULA DE IDENTIDAD"
        draw.text((20, 85), card_type, fill=self.text_color, font=font_large)
        
        # Fields
        y_pos = 140
        line_height = 40
        
        # RUT
        draw.text((50, y_pos), "RUT:", fill=self.text_color, font=font_medium)
        draw.text((150, y_pos), rut, fill=self.text_color, font=font_large)
        y_pos += line_height
        
        # Name
        draw.text((50, y_pos), "NOMBRE:", fill=self.text_color, font=font_medium)
        draw.text((150, y_pos), name, fill=self.text_color, font=font_medium)
        y_pos += line_height * 1.2
        
        # Nationality
        draw.text((50, y_pos), "NACIONALIDAD:", fill=self.text_color, font=font_medium)
        draw.text((230, y_pos), nationality, fill=self.text_color, font=font_medium)
        y_pos += line_height
        
        # Date of birth
        draw.text((50, y_pos), "FECHA DE NACIMIENTO:", fill=self.text_color, font=font_medium)
        draw.text((320, y_pos), dob, fill=self.text_color, font=font_medium)
        y_pos += line_height
        
        # Gender
        draw.text((50, y_pos), "SEXO:", fill=self.text_color, font=font_medium)
        draw.text((130, y_pos), gender, fill=self.text_color, font=font_medium)
        y_pos += line_height
        
        # Issue date
        draw.text((50, y_pos), "FECHA DE EMISIÓN:", fill=self.text_color, font=font_medium)
        draw.text((250, y_pos), issue_date, fill=self.text_color, font=font_medium)
        y_pos += line_height
        
        # Expiry date
        draw.text((50, y_pos), "FECHA DE VENCIMIENTO:", fill=self.text_color, font=font_medium)
        draw.text((290, y_pos), expiry_date, fill=self.text_color, font=font_medium)
        
        # Add photo placeholder (rectangle on right side)
        photo_x = 550
        photo_y = 140
        photo_width = 200
        photo_height = 250
        draw.rectangle([photo_x, photo_y, photo_x + photo_width, photo_y + photo_height],
                      outline="black", width=2)
        draw.text((photo_x + 20, photo_y + 110), "FOTO", fill="gray", font=font_medium)
        draw.text((photo_x + 10, photo_y + 135), "3x4", fill="gray", font=font_medium)
        
        # Ground truth
        ground_truth = {
            "rut": rut,
            "name": name,
            "nationality": nationality,
            "date_of_birth": dob,
            "gender": gender,
            "issue_date": issue_date,
            "expiry_date": expiry_date
        }
        
        return img, ground_truth
    
    def apply_augmentation(self, img: Image.Image) -> Image.Image:
        """
        Apply random augmentations to simulate real-world conditions
        
        Args:
            img: PIL Image
            
        Returns:
            Augmented PIL Image
        """
        aug_config = self.config.get('augmentation', {})
        
        # Random rotation
        if aug_config.get('rotation_range', 0) > 0:
            angle = random.uniform(-aug_config['rotation_range'], 
                                  aug_config['rotation_range'])
            img = img.rotate(angle, expand=False, fillcolor=self.bg_color)
        
        # Random blur
        if aug_config.get('blur_prob', 0) > 0:
            if random.random() < aug_config['blur_prob']:
                img = img.filter(ImageFilter.GaussianBlur(radius=random.uniform(0, 1)))
        
        # Random brightness adjustment
        if aug_config.get('brightness_range', 1.0) < 1.0:
            enhancer = ImageEnhance.Brightness(img)
            factor = random.uniform(1.0 - aug_config['brightness_range'],
                                   1.0 + aug_config['brightness_range'])
            img = enhancer.enhance(factor)
        
        # Random contrast adjustment
        if aug_config.get('contrast_range', 1.0) < 1.0:
            enhancer = ImageEnhance.Contrast(img)
            factor = random.uniform(1.0 - aug_config['contrast_range'],
                                   1.0 + aug_config['contrast_range'])
            img = enhancer.enhance(factor)
        
        # Random noise
        if aug_config.get('noise_prob', 0) > 0:
            if random.random() < aug_config['noise_prob']:
                img_array = np.array(img)
                noise = np.random.normal(0, 5, img_array.shape)
                img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
                img = Image.fromarray(img_array)
        
        return img
    
    def generate_dataset(self, n_samples: int, output_dir: Path,
                        augment: bool = True) -> List[Dict]:
        """
        Generate a dataset of synthetic ID card images
        
        Args:
            n_samples: Number of samples to generate
            output_dir: Output directory path
            augment: Whether to apply augmentations
            
        Returns:
            List of ground truth dictionaries
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        ground_truths = []
        
        for i in range(n_samples):
            # Create ID card
            img, gt = self.create_id_card_image()
            
            # Apply augmentation if requested
            if augment:
                img = self.apply_augmentation(img)
            
            # Save image
            img_path = output_dir / f"id_card_{i:05d}.png"
            img.save(img_path)
            
            # Add filename to ground truth
            gt['filename'] = img_path.name
            ground_truths.append(gt)
            
            if (i + 1) % 50 == 0:
                print(f"Generated {i + 1}/{n_samples} images...")
        
        # Save ground truth as JSON
        gt_path = output_dir / "ground_truth.json"
        with open(gt_path, 'w', encoding='utf-8') as f:
            json.dump(ground_truths, f, indent=2, ensure_ascii=False)
        
        print(f"\nDataset generation complete!")
        print(f"- Images saved to: {output_dir}")
        print(f"- Ground truth saved to: {gt_path}")
        print(f"- Total samples: {n_samples}")
        
        return ground_truths


def main():
    """Main function to generate synthetic dataset"""
    import yaml
    
    # Load config
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Get configuration
    n_samples = config['data']['n_samples']
    output_dir = Path(__file__).parent.parent.parent / config['data']['raw_data_path']
    doc_config = config.get('document_generation', {})
    
    # Create generator
    generator = ChileanIDGenerator(doc_config)
    
    # Generate dataset
    ground_truths = generator.generate_dataset(
        n_samples=n_samples,
        output_dir=output_dir,
        augment=True
    )
    
    # Split into train/val/test
    train_size = config['data']['train_size']
    val_size = config['data']['validation_size']
    
    train_gt = ground_truths[:train_size]
    val_gt = ground_truths[train_size:train_size + val_size]
    test_gt = ground_truths[train_size + val_size:]
    
    # Save splits
    for split_name, split_gt in [('train', train_gt), ('val', val_gt), ('test', test_gt)]:
        split_path = output_dir / f"{split_name}_ground_truth.json"
        with open(split_path, 'w', encoding='utf-8') as f:
            json.dump(split_gt, f, indent=2, ensure_ascii=False)
        print(f"Saved {split_name} split: {len(split_gt)} samples")


if __name__ == "__main__":
    main()