from ultralytics import YOLO
import cv2
import numpy as np
from typing import List, Dict, Any, Tuple
import logging
from pathlib import Path
import json

from config.settings import settings

logger = logging.getLogger(__name__)

class ObjectDetector:
    """YOLO-based object detection for memory analysis."""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or settings.YOLO_MODEL
        self.model = None
        self.confidence_threshold = settings.CONFIDENCE_THRESHOLD
        self.initialize_model()
    
    def initialize_model(self):
        """Initialize the YOLO model."""
        try:
            # Download and load the model
            self.model = YOLO(self.model_path)
            logger.info(f"YOLO model loaded successfully: {self.model_path}")
        except Exception as e:
            logger.error(f"Error loading YOLO model: {e}")
            raise
    
    def detect_objects(self, image_path: Path) -> Dict[str, Any]:
        """Detect objects in an image and return structured results."""
        try:
            # Load image
            image = cv2.imread(str(image_path))
            if image is None:
                logger.error(f"Failed to load image: {image_path}")
                return {}
            
            # Run YOLO detection
            results = self.model(image, conf=self.confidence_threshold)
            
            # Process results
            detections = []
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        
                        # Get confidence and class
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())
                        class_name = self.model.names[class_id]
                        
                        detection = {
                            'class_name': class_name,
                            'class_id': class_id,
                            'confidence': confidence,
                            'bbox': [int(x1), int(y1), int(x2), int(y2)],
                            'center': [int((x1 + x2) / 2), int((y1 + y2) / 2)]
                        }
                        detections.append(detection)
            
            # Create scene description
            scene_description = self._generate_scene_description(detections)
            
            # Get unique objects
            unique_objects = list(set([d['class_name'] for d in detections]))
            
            return {
                'image_path': str(image_path),
                'detections': detections,
                'unique_objects': unique_objects,
                'scene_description': scene_description,
                'total_objects': len(detections)
            }
            
        except Exception as e:
            logger.error(f"Error detecting objects in {image_path}: {e}")
            return {}
    
    def _generate_scene_description(self, detections: List[Dict]) -> str:
        """Generate a natural language description of the scene."""
        if not detections:
            return "No objects detected in the scene."
        
        # Group objects by class
        object_counts = {}
        for detection in detections:
            class_name = detection['class_name']
            object_counts[class_name] = object_counts.get(class_name, 0) + 1
        
        # Create description
        descriptions = []
        for obj, count in object_counts.items():
            if count == 1:
                descriptions.append(f"a {obj}")
            else:
                descriptions.append(f"{count} {obj}s")
        
        if len(descriptions) == 1:
            scene_desc = f"The scene contains {descriptions[0]}."
        else:
            scene_desc = f"The scene contains {', '.join(descriptions[:-1])} and {descriptions[-1]}."
        
        return scene_desc
    
    def save_detection_results(self, results: Dict[str, Any], output_path: Path):
        """Save detection results to JSON file."""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w') as f:
                json.dump(results, f, indent=2)
            logger.info(f"Detection results saved to: {output_path}")
        except Exception as e:
            logger.error(f"Error saving detection results: {e}")
    
    def get_dominant_objects(self, detections: List[Dict], top_k: int = 5) -> List[str]:
        """Get the most prominent objects in the scene."""
        if not detections:
            return []
        
        # Count object occurrences
        object_counts = {}
        for detection in detections:
            class_name = detection['class_name']
            object_counts[class_name] = object_counts.get(class_name, 0) + 1
        
        # Sort by count and return top k
        sorted_objects = sorted(object_counts.items(), key=lambda x: x[1], reverse=True)
        return [obj for obj, count in sorted_objects[:top_k]]
    
    def detect_text_in_image(self, image_path: Path) -> List[str]:
        """Detect and extract text from image using OCR (placeholder for future implementation)."""
        # TODO: Implement OCR using EasyOCR or Tesseract
        # For now, return empty list
        return []
    
    def analyze_scene_context(self, detections: List[Dict]) -> Dict[str, Any]:
        """Analyze the context of the scene based on detected objects."""
        context = {
            'location_type': 'unknown',
            'activity_type': 'unknown',
            'time_of_day': 'unknown',
            'environment': 'unknown'
        }
        
        if not detections:
            return context
        
        objects = [d['class_name'] for d in detections]
        
        # Determine location type
        indoor_objects = ['chair', 'table', 'laptop', 'computer', 'tv', 'couch', 'bed']
        outdoor_objects = ['car', 'tree', 'building', 'road', 'sky', 'grass']
        
        indoor_count = sum(1 for obj in objects if obj in indoor_objects)
        outdoor_count = sum(1 for obj in objects if obj in outdoor_objects)
        
        if indoor_count > outdoor_count:
            context['location_type'] = 'indoor'
        elif outdoor_count > indoor_count:
            context['location_type'] = 'outdoor'
        
        # Determine activity type
        work_objects = ['laptop', 'computer', 'desk', 'chair', 'keyboard', 'mouse']
        kitchen_objects = ['cup', 'plate', 'bowl', 'spoon', 'fork', 'knife']
        living_objects = ['tv', 'couch', 'remote', 'book', 'phone']
        
        if any(obj in work_objects for obj in objects):
            context['activity_type'] = 'working'
        elif any(obj in kitchen_objects for obj in objects):
            context['activity_type'] = 'cooking/eating'
        elif any(obj in living_objects for obj in objects):
            context['activity_type'] = 'living/relaxing'
        
        return context 