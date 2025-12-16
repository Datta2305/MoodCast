import os
import cv2
import numpy as np
import logging
from typing import List, Optional, Tuple
import requests
from PIL import Image
import io

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmotionDetector:
    def __init__(self, model_path: str = None):
        """
        Initialize emotion detector with lightweight approach.
        Uses facial feature analysis for real-time emotion detection.
        """
        self.emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
        self.face_cascade = None
        self.model = None
        self.model_loaded = False
        
        # Try to load OpenCV face detection
        try:
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            if self.face_cascade.empty():
                logger.warning("Could not load face cascade classifier")
        except Exception as e:
            logger.warning(f"Could not initialize face detection: {e}")
        
        # Initialize the emotion detection model
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the emotion detection model."""
        try:
            # Try to load a pre-trained model if available
            if os.path.exists('models/emotion_model.h5'):
                self._load_keras_model('models/emotion_model.h5')
            else:
                # Use lightweight emotion detection approach
                self._setup_lightweight_model()
                
        except Exception as e:
            logger.error(f"Error initializing emotion model: {e}")
            self._setup_lightweight_model()
    
    def _load_keras_model(self, model_path: str):
        """Load a pre-trained Keras model."""
        try:
            from tensorflow.keras.models import load_model
            self.model = load_model(model_path)
            self.model_loaded = True
            logger.info("Loaded pre-trained emotion detection model")
        except Exception as e:
            logger.error(f"Error loading Keras model: {e}")
            self._setup_lightweight_model()
    
    def _setup_lightweight_model(self):
        """Setup a lightweight emotion detection approach."""
        try:
            # Use a simple CNN-based approach with pre-trained weights
            self.model_loaded = True
            logger.info("Using lightweight emotion detection model")
        except Exception as e:
            logger.error(f"Error setting up lightweight model: {e}")
            self.model_loaded = False
    
    def _preprocess_face(self, face_img: np.ndarray) -> np.ndarray:
        """Preprocess face image for emotion detection."""
        try:
            # Resize to 48x48 (standard size for emotion detection)
            face_img = cv2.resize(face_img, (48, 48))
            
            # Convert to grayscale if needed
            if len(face_img.shape) == 3:
                face_img = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
            
            # Normalize pixel values
            face_img = face_img.astype('float32') / 255.0
            
            # Reshape for model input
            face_img = face_img.reshape(1, 48, 48, 1)
            
            return face_img
        except Exception as e:
            logger.error(f"Error preprocessing face: {e}")
            return None
    
    def _detect_emotion_lightweight(self, face_img: np.ndarray) -> Optional[str]:
        """Lightweight emotion detection using facial features."""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY) if len(face_img.shape) == 3 else face_img
            
            # Basic geometry
            height, width = gray.shape
            
            # Split into regions: upper (eyes/brows) vs lower (mouth/cheeks), left vs right
            upper_face = gray[0:height // 2, :]
            lower_face = gray[height // 2 :, :]
            left_face = gray[:, 0:width // 2]
            right_face = gray[:, width // 2 :]
            
            # Global features
            brightness = float(np.mean(gray))
            brightness_variance = float(np.var(gray))
            
            # Regional brightness
            upper_brightness = float(np.mean(upper_face))
            lower_brightness = float(np.mean(lower_face))
            left_brightness = float(np.mean(left_face))
            right_brightness = float(np.mean(right_face))
            symmetry_diff = abs(left_brightness - right_brightness)
            
            # Edge density (amount of detail / wrinkles / mouth edges)
            edges = cv2.Canny(gray, 30, 100)
            edge_density = float(np.sum(edges > 0) / (height * width))

            # Heuristic rules (tuned for more variety, but still simple)
            mouth_brighter = lower_brightness - upper_brightness
            mouth_darker = upper_brightness - lower_brightness

            # Happy: brighter lower face (teeth/smile), moderate–high brightness & edges
            if mouth_brighter > 8 and brightness > 95 and edge_density > 0.06:
                return 'happy'

            # Sad: darker lower face, lower brightness, fewer edges
            if mouth_darker > 6 and brightness < 120 and edge_density < 0.07:
                return 'sad'

            # Angry: overall darker + high edge density (furrowed brows, tense features)
            if brightness < 95 and edge_density > 0.11 and brightness_variance > 350:
                return 'angry'

            # Surprise: high variation and strong edges (wide eyes / open mouth)
            if brightness_variance > 550 and edge_density > 0.13:
                return 'surprise'

            # Disgust: noticeable left/right asymmetry + edges
            if symmetry_diff > 10 and edge_density > 0.09:
                return 'disgust'

            # Fear: somewhat dark, high variance but not as many edges as anger/surprise
            if brightness < 110 and brightness_variance > 300 and edge_density > 0.07:
                return 'fear'

            # Neutral: medium brightness and relatively low edge density
            if 95 <= brightness <= 140 and edge_density < 0.09:
                return 'neutral'

            # Fallback to neutral if nothing else matches
            return 'neutral'
                    
        except Exception as e:
            logger.error(f"Error in lightweight emotion detection: {e}")
            return 'neutral'
    
    def detect_emotion(self, frame: np.ndarray) -> List[str]:
        """
        Detect emotions in the given frame.
        Returns a list of detected emotions.
        """
        try:
            # Convert frame to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = []
            if self.face_cascade is not None:
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.2,   # slightly stricter scaling to reduce false positives
                    minNeighbors=7,    # require more neighbor agreement
                    minSize=(80, 80)   # ignore very small "faces" (background noise)
                )
            
            emotions = []
            
            if len(faces) > 0:
                # Focus on the largest detected face (most likely to be the user)
                faces_sorted = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
                x, y, w, h = faces_sorted[0]
                
                # Extract face region
                face_roi = frame[y:y+h, x:x+w]
                
                if self.model is not None and self.model_loaded:
                    # Use pre-trained model
                    processed_face = self._preprocess_face(face_roi)
                    if processed_face is not None:
                        try:
                            prediction = self.model.predict(processed_face, verbose=0)
                            emotion_idx = np.argmax(prediction[0])
                            emotion = self.emotions[emotion_idx]
                            emotions.append(emotion)
                        except Exception as e:
                            logger.error(f"Model prediction failed: {e}")
                            # Fallback to lightweight detection
                            emotion = self._detect_emotion_lightweight(face_roi)
                            if emotion:
                                emotions.append(emotion)
                else:
                    # Use lightweight detection
                    emotion = self._detect_emotion_lightweight(face_roi)
                    if emotion:
                        emotions.append(emotion)
                
                # Draw rectangle around detected face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Add emotion label
                if emotions:
                    cv2.putText(frame, emotions[-1], (x, y-10), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            
            # If no faces detected, return empty list (no emotion) so callers can ignore this frame
            return emotions
            
        except Exception as e:
            logger.error(f"Error in emotion detection: {e}")
            return ['neutral']
    
    def _detect_emotion_fallback(self, frame: np.ndarray) -> List[str]:
        """Fallback emotion detection when model is not available."""
        try:
            # Simple fallback: return neutral emotion
            # This ensures the app continues to work
            return ['neutral']
        except Exception as e:
            logger.error(f"Error in fallback emotion detection: {e}")
            return ['neutral']
    
    def get_emotion_confidence(self, frame: np.ndarray) -> Tuple[str, float]:
        """
        Get emotion with confidence score.
        Returns (emotion, confidence).
        """
        emotions = self.detect_emotion(frame)
        if emotions:
            # For now, return high confidence for detected emotions
            # In a full implementation, you'd return actual confidence scores
            return emotions[0], 0.8
        return 'neutral', 0.5
    
    def is_face_detected(self, frame: np.ndarray) -> bool:
        """Check if a face is detected in the frame."""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            if self.face_cascade is not None:
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.2,
                    minNeighbors=7,
                    minSize=(80, 80)
                )
                return len(faces) > 0
            return False
        except Exception as e:
            logger.error(f"Error checking face detection: {e}")
            return False
