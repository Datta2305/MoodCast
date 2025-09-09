import cv2
import time
import threading
import os
from emotion_detector import EmotionDetector
from spotify_recommender import SpotifyRecommender, get_emotion_playlist
from voice_assistant import VoiceAssistant
from wellness_suggestions import WellnessSuggestions
from logger import EmotionLogger

class EmotionAwarePodcastApp:
    def __init__(self):
        self.emotion_detector = EmotionDetector()
        self.spotify = SpotifyRecommender()
        self.voice = VoiceAssistant()
        self.wellness = WellnessSuggestions()
        self.logger = EmotionLogger()
        self.running = False
        self.last_emotion = None
        self.last_emotion_time = 0
        self.emotion_cooldown = 60  # seconds between emotion announcements
    
    def start(self):
        """Start the emotion detection and podcast recommendation system."""
        self.running = True
        self.voice.speak("Welcome to Emotion-Aware Podcast Recommender. Starting webcam...")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open webcam")
            return
        
        print("Press 'q' to quit")
        
        try:
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Detect emotions in the frame
                emotions = self.emotion_detector.detect_emotion(frame)
                
                # Process detected emotions
                if emotions:
                    emotion = emotions[0]  # Get the first detected face
                    self._handle_emotion(emotion, frame)
                
                # Display the frame with emotion info
                self._display_emotion_info(frame, emotions)
                
                # Check for quit key
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                # Small delay to reduce CPU usage
                time.sleep(0.1)
                
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self.cleanup()
    
    def _handle_emotion(self, emotion_data, frame):
        """Handle a detected emotion."""
        emotion = emotion_data['emotion']
        confidence = emotion_data['confidence']
        
        # Log the emotion
        self.logger.log_emotion(emotion, confidence)
        
        current_time = time.time()
        
        # Only process new emotions after cooldown
        if emotion != self.last_emotion or (current_time - self.last_emotion_time) > self.emotion_cooldown:
            self.last_emotion = emotion
            self.last_emotion_time = current_time
            
            # Start a new thread to handle recommendations and voice feedback
            thread = threading.Thread(
                target=self._process_emotion,
                args=(emotion, confidence)
            )
            thread.daemon = True
            thread.start()
    
    def _process_emotion(self, emotion, confidence):
        """Process the detected emotion and provide recommendations."""
        print(f"\nDetected emotion: {emotion} (Confidence: {confidence:.2f})")
        
        # Get podcast recommendations
        podcasts = self.spotify.get_podcast_recommendations(emotion)
        
        # Fallback to local recommendations if API fails
        if not podcasts:
            print("Using fallback podcast recommendations")
            podcasts = get_emotion_playlist(emotion)
        
        # Speak the emotion and recommendations
        self.voice.speak(f"I notice you seem {emotion.lower()}. Here are some podcasts you might enjoy.")
        
        print("\nRecommended Podcasts:")
        print("-" * 50)
        for i, podcast in enumerate(podcasts[:3], 1):  # Limit to top 3
            print(f"{i}. {podcast['name']} - {podcast['publisher']}")
            print(f"   {podcast['external_urls']}")
            
            # Speak the podcast name
            self.voice.speak(f"{podcast['name']} by {podcast['publisher']}")
        
        # Check for wellness suggestions
        emotion_trend = self.emotion_detector.get_emotion_trend()
        if emotion_trend:
            suggestion = self.wellness.get_wellness_suggestion(emotion_trend)
            if suggestion:
                print("\nWellness Suggestion:")
                print("-" * 50)
                print(suggestion)
                self.voice.speak(suggestion)
        
        print("\n" + "=" * 50 + "\n")
    
    def _display_emotion_info(self, frame, emotions):
        """Display emotion information on the frame."""
        for emotion in emotions:
            x, y, w, h = emotion['bbox']
            label = f"{emotion['emotion']} {emotion['confidence']:.2f}"
            
            # Draw rectangle and label
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, label, (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        # Display the frame
        cv2.imshow('Emotion-Aware Podcast Recommender', frame)
    
    def cleanup(self):
        """Clean up resources."""
        self.running = False
        # Generate emotion trends plot
        plot_file = self.logger.plot_emotion_trends()
        if plot_file and os.path.exists(plot_file):
            print(f"\nEmotion trends plot saved to: {os.path.abspath(plot_file)}")
        
        print("\nThank you for using Emotion-Aware Podcast Recommender!")
        self.voice.speak("Thank you for using Emotion-Aware Podcast Recommender!")

if __name__ == "__main__":
    app = EmotionAwarePodcastApp()
    app.start()
