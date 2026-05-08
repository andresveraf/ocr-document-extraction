"""
OCR Predictor using docTR
Text detection and recognition for document images
"""

from pathlib import Path
from typing import List, Dict, Tuple, Union
import numpy as np
from PIL import Image
import yaml


class OCRPredictor:
    """
    OCR predictor wrapper for docTR model
    Handles text detection and recognition
    """
    
    def __init__(self, config_path: str = None):
        """
        Initialize OCR predictor
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.model_config = self.config.get('model', {})
        self.ocr_config = self.config.get('ocr', {})
        
        # Initialize model (lazy loading)
        self.model = None
        
    def _load_model(self):
        """Load docTR model (lazy loading)"""
        if self.model is None:
            try:
                from doctr.models import ocr_predictor
                from doctr.io import DocumentFile
                
                self.DocumentFile = DocumentFile
                
                # Load pre-trained model
                det_arch = self.model_config.get('detection_arch', 'db_resnet50')
                reco_arch = self.model_config.get('recognition_arch', 'crnn_vgg16_bn')
                pretrained = self.model_config.get('pretrained', True)
                
                self.model = ocr_predictor(
                    det_arch=det_arch,
                    reco_arch=reco_arch,
                    pretrained=pretrained
                )
                
                print(f"Model loaded: {det_arch} + {reco_arch}")
                
            except ImportError:
                raise ImportError(
                    "python-doctr not installed. "
                    "Install with: pip install python-doctr[torch]"
                )
    
    def predict(self, image: Union[str, Path, np.ndarray, Image.Image]) -> Dict:
        """
        Perform OCR on a single image
        
        Args:
            image: Image path (str/Path) or image array (numpy/PIL)
            
        Returns:
            Dictionary with OCR results including:
            - text_blocks: List of detected text blocks
            - full_text: Concatenated text
            - bounding_boxes: Bounding box coordinates
        """
        # Load model if not already loaded
        self._load_model()
        
        # Load image
        if isinstance(image, (str, Path)):
            img = self.DocumentFile.from_images(str(image))
        elif isinstance(image, Image.Image):
            # Convert PIL to numpy
            img_array = np.array(image)
            img = self.DocumentFile.from_images(img_array)
        elif isinstance(image, np.ndarray):
            img = self.DocumentFile.from_images(image)
        else:
            raise TypeError(f"Unsupported image type: {type(image)}")
        
        # Run OCR
        result = self.model(img)
        
        # Extract results
        text_blocks = []
        full_text = ""
        bounding_boxes = []
        
        # Process pages
        for page in result.pages:
            for block in page.blocks:
                for line in block.lines:
                    line_text = " ".join([word.value for word in line.words])
                    
                    if line_text.strip():
                        # Get bounding box (geometry of first word)
                        if line.words:
                            bbox = line.words[0].geometry
                            text_blocks.append({
                                'text': line_text,
                                'confidence': min([word.confidence for word in line.words]),
                                'bbox': [[bbox[0][0], bbox[0][1]], 
                                        [bbox[1][0], bbox[1][1]]]
                            })
                            bounding_boxes.append(bbox)
                            full_text += line_text + "\n"
        
        return {
            'text_blocks': text_blocks,
            'full_text': full_text.strip(),
            'bounding_boxes': bounding_boxes
        }
    
    def predict_batch(self, images: List[Union[str, Path]]) -> List[Dict]:
        """
        Perform OCR on multiple images
        
        Args:
            images: List of image paths
            
        Returns:
            List of OCR result dictionaries
        """
        results = []
        
        for i, image_path in enumerate(images):
            print(f"Processing image {i+1}/{len(images)}: {Path(image_path).name}")
            result = self.predict(image_path)
            results.append(result)
        
        return results
    
    def visualize_predictions(self, image: Union[str, Path, np.ndarray], 
                              output_path: str = None):
        """
        Visualize OCR predictions on image
        
        Args:
            image: Input image
            output_path: Path to save visualization (optional)
        """
        import cv2
        import matplotlib.pyplot as plt
        
        # Get predictions
        predictions = self.predict(image)
        
        # Load image
        if isinstance(image, (str, Path)):
            img = cv2.imread(str(image))
        elif isinstance(image, Image.Image):
            img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        else:
            img = image
        
        # Draw bounding boxes
        for block in predictions['text_blocks']:
            bbox = block['bbox']
            text = block['text']
            confidence = block['confidence']
            
            # Get coordinates
            x1, y1 = bbox[0]
            x2, y2 = bbox[1]
            
            # Convert relative to absolute coordinates
            h, w = img.shape[:2]
            x1, x2 = int(x1 * w), int(x2 * w)
            y1, y2 = int(y1 * h), int(y2 * h)
            
            # Draw rectangle
            color = (0, 255, 0) if confidence > 0.8 else (0, 165, 255)
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            
            # Add text label
            label = f"{confidence:.2f}"
            cv2.putText(img, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Save or display
        if output_path:
            cv2.imwrite(output_path, img)
            print(f"Visualization saved to: {output_path}")
        else:
            # Convert BGR to RGB for matplotlib
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            plt.figure(figsize=(12, 8))
            plt.imshow(img_rgb)
            plt.axis('off')
            plt.title('OCR Predictions')
            plt.tight_layout()
            plt.show()


def main():
    """Test OCR predictor"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test OCR predictor')
    parser.add_argument('image', type=str, help='Path to image file')
    parser.add_argument('--visualize', action='store_true',
                       help='Visualize predictions')
    parser.add_argument('--output', type=str, help='Output path for visualization')
    
    args = parser.parse_args()
    
    # Initialize predictor
    predictor = OCRPredictor()
    
    # Run prediction
    result = predictor.predict(args.image)
    
    # Print results
    print("\n=== OCR Results ===")
    print(f"Detected {len(result['text_blocks'])} text blocks\n")
    
    for i, block in enumerate(result['text_blocks'], 1):
        print(f"Block {i}:")
        print(f"  Text: {block['text']}")
        print(f"  Confidence: {block['confidence']:.3f}")
        print()
    
    print(f"\nFull Text:\n{result['full_text']}")
    
    # Visualize if requested
    if args.visualize:
        predictor.visualize_predictions(args.image, args.output)


if __name__ == "__main__":
    main()