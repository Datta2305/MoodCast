import pyttsx3
import logging
import threading
import time
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VoiceAssistant:
    def __init__(self):
        """Initialize the voice assistant with enhanced features."""
        self.engine = None
        self.is_speaking = False
        self.voice_enabled = True
        self.rate = 150
        self.volume = 0.9
        
        # Emotion-specific voice settings
        self.emotion_voice_settings = {
            'happy': {'rate': 160, 'volume': 1.0},
            'sad': {'rate': 120, 'volume': 0.7},
            'angry': {'rate': 180, 'volume': 1.0},
            'fear': {'rate': 140, 'volume': 0.8},
            'surprise': {'rate': 170, 'volume': 1.0},
            'disgust': {'rate': 130, 'volume': 0.8},
            'neutral': {'rate': 150, 'volume': 0.9}
        }
        
        self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize the text-to-speech engine."""
        try:
            self.engine = pyttsx3.init()
            
            # Set default properties
            self.engine.setProperty('rate', self.rate)
            self.engine.setProperty('volume', self.volume)
            
            # Try to set a good voice
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer a female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                else:
                    # Use the first available voice
                    self.engine.setProperty('voice', voices[0].id)
            
            logger.info("Voice assistant initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing voice assistant: {e}")
            self.engine = None
    
    def speak(self, text: str, emotion: str = 'neutral', priority: bool = False):
        """
        Speak the given text with emotion-aware voice settings.
        
        Args:
            text: Text to speak
            emotion: Emotion to use for voice modulation
            priority: If True, interrupts current speech
        """
        # Use simple speech to avoid threading issues
        self.speak_simple(text)
    
    def _speak_thread(self, text: str):
        """Thread function for speaking."""
        try:
            self.is_speaking = True
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"Error in speech thread: {e}")
        finally:
            self.is_speaking = False
    
    def speak_simple(self, text: str):
        """Simple speech without threading to avoid conflicts."""
        if not self.voice_enabled or not text or not self.engine:
            return
        
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            logger.error(f"Error in simple speech: {e}")
    
    def _queue_speech(self, text: str):
        """Queue speech for later execution."""
        # Simple queue implementation
        # In a more advanced version, you'd use a proper queue
        time.sleep(0.5)  # Small delay
        self._speak_thread(text)
    
    def stop_speaking(self):
        """Stop current speech."""
        if self.engine and self.is_speaking:
            try:
                self.engine.stop()
                self.is_speaking = False
            except Exception as e:
                logger.error(f"Error stopping speech: {e}")
    
    def set_voice_enabled(self, enabled: bool):
        """Enable or disable voice assistant."""
        self.voice_enabled = enabled
        if not enabled and self.is_speaking:
            self.stop_speaking()
    
    def speak_emotion_detected(self, emotion: str):
        """Speak emotion detection results."""
        emotion_messages = {
            'happy': "I can see you're feeling happy! Let me find some upbeat podcasts for you.",
            'sad': "I notice you might be feeling down. Here are some uplifting podcasts to help.",
            'angry': "I sense you're feeling frustrated. Let me suggest some calming content.",
            'fear': "You seem a bit anxious. Here are some reassuring podcasts.",
            'surprise': "Wow! You look surprised. Let me find some interesting content for you.",
            'disgust': "I detect some discomfort. Here are some positive podcasts.",
            'neutral': "I see a neutral expression. Let me recommend some balanced content."
        }
        
        message = emotion_messages.get(emotion.lower(), 
                                     emotion_messages['neutral'])
        self.speak(message, emotion, priority=True)
    
    def speak_recommendations(self, count: int):
        """Speak podcast recommendations."""
        message = f"I found {count} great podcast recommendations for your current mood!"
        self.speak(message, 'happy')
    
    def speak_wellness_tip(self, tip: str):
        """Speak wellness tips."""
        self.speak("Here's a wellness tip for you.", 'neutral')
        time.sleep(0.5)
        self.speak(tip, 'neutral')
    
    def speak_error(self, error_message: str):
        """Speak error messages."""
        self.speak(f"I encountered an issue: {error_message}", 'neutral')
    
    def speak_welcome(self):
        """Speak welcome message."""
        welcome_message = """
        Welcome to the Emotion-Aware Podcast Recommender! 
        I'm here to detect your emotions and suggest perfect podcasts for your mood.
        Please allow camera access and let me analyze your facial expressions.
        """
        self.speak(welcome_message, 'happy')
    
    def speak_camera_status(self, status: str):
        """Speak camera status."""
        if status == 'started':
            self.speak("Camera activated. I'm now analyzing your emotions.", 'neutral')
        elif status == 'stopped':
            self.speak("Camera deactivated.", 'neutral')
        elif status == 'error':
            self.speak("I'm having trouble accessing the camera. Please check your permissions.", 'neutral')
    
    def get_voice_status(self) -> dict:
        """Get current voice assistant status."""
        return {
            'enabled': self.voice_enabled,
            'speaking': self.is_speaking,
            'rate': self.engine.getProperty('rate') if self.engine else self.rate,
            'volume': self.engine.getProperty('volume') if self.engine else self.volume
        }
