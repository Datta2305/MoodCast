import os
import sys
import time
import cv2
import streamlit as st
import matplotlib.pyplot as plt
from emotion_detector import EmotionDetector
from spotify_recommender import SpotifyRecommender
from voice_assistant import VoiceAssistant
from wellness_suggestions import WellnessSuggestions
from logger import EmotionLogger
from audio_emotion_detector import AudioEmotionDetector
from st_audiorec import st_audiorec

# Set page config
st.set_page_config(
    page_title="Emotion-Aware Podcast Recommender",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS with animations and modern design
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    .main .block-container {
        background: transparent;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Header Styling */
    .header-container {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        animation: slideInDown 0.8s ease-out;
    }
    
    @keyframes slideInDown {
        from {
            transform: translateY(-50px);
            opacity: 0;
        }
        to {
            transform: translateY(0);
            opacity: 1;
        }
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
        border: none;
        border-radius: 15px;
        color: white;
        font-weight: 600;
        padding: 12px 24px;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 8px 25px rgba(29, 185, 84, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 35px rgba(29, 185, 84, 0.4);
        background: linear-gradient(135deg, #1ed760 0%, #1DB954 100%);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* Camera Container */
    .camera-container {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        animation: fadeInUp 0.8s ease-out;
    }
    
    @keyframes fadeInUp {
        from {
            transform: translateY(30px);
            opacity: 0;
        }
        to {
            transform: translateY(0);
            opacity: 1;
        }
    }
    
    /* Emotion Display */
    .emotion-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        color: white;
        text-align: center;
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.3);
        animation: pulse 2s infinite;
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.02); }
        100% { transform: scale(1); }
    }
    
    .emotion-icon {
        font-size: 4rem;
        margin-bottom: 1rem;
        animation: bounce 2s infinite;
    }
    
    @keyframes bounce {
        0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
        40% { transform: translateY(-10px); }
        60% { transform: translateY(-5px); }
    }
    
    .emotion-text {
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    .emotion-time {
        font-size: 1rem;
        opacity: 0.9;
        font-weight: 400;
    }
    
    /* Podcast Cards */
    .podcast-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 1.5rem;
        margin: 1rem 0;
    }
    
    .podcast-card {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
        animation: slideInUp 0.8s ease-out;
        position: relative;
        overflow: hidden;
    }
    
    .podcast-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 25px 50px rgba(0, 0, 0, 0.15);
    }
    
    .podcast-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
    }
    
    .podcast-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #2c3e50;
        margin-bottom: 0.5rem;
        line-height: 1.4;
    }
    
    .podcast-publisher {
        font-size: 0.9rem;
        color: #7f8c8d;
        margin-bottom: 0.5rem;
        font-weight: 500;
    }
    
    .podcast-description {
        font-size: 0.9rem;
        color: #34495e;
        line-height: 1.5;
        margin-bottom: 1rem;
    }
    
    .podcast-link {
        display: inline-block;
        background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
        color: white;
        text-decoration: none;
        padding: 8px 16px;
        border-radius: 10px;
        font-size: 0.8rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(29, 185, 84, 0.3);
    }
    
    .podcast-link:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(29, 185, 84, 0.4);
        color: white;
        text-decoration: none;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    /* Status Indicators */
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse 2s infinite;
    }
    
    .status-active {
        background: #2ecc71;
    }
    
    .status-inactive {
        background: #e74c3c;
    }
    
    /* Loading Animation */
    .loading-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        border-top-color: #fff;
        animation: spin 1s ease-in-out infinite;
    }
    
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .podcast-grid {
            grid-template-columns: 1fr;
        }
        
        .emotion-text {
            font-size: 1.5rem;
        }
        
        .emotion-icon {
            font-size: 3rem;
        }
    }
    
    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #1ed760 0%, #1DB954 100%);
    }
    </style>
""", unsafe_allow_html=True)

class EmotionPodcastApp:
    def __init__(self):
        """Initialize the Streamlit app."""
        self.emotion_detector = None
        self.audio_emotion_detector = None
        self.spotify = None
        self.voice = None
        self.wellness = None
        self.logger = None
        self.camera = None
        self.last_emotion = None
        self.last_emotion_time = 0
        self.emotion_cooldown = 30  # seconds between emotion announcements
        self.frame_window = st.image([])
        self.stop_camera = False
        
        # Emotion smoothing variables
        self.emotion_buffer = []  # Store recent emotions for smoothing
        self.buffer_size = 5  # Number of emotions to average
        self.min_confidence = 0.6  # Minimum confidence to consider emotion
        self.emotion_stability_threshold = 3  # How many times emotion must be detected before updating
        
        # Initialize components
        self._initialize_components()
    
    def _smooth_emotion_detection(self, current_emotion, confidence):
        """Smooth emotion detection to prevent rapid changes."""
        # Add current emotion to buffer
        self.emotion_buffer.append({
            'emotion': current_emotion,
            'confidence': confidence,
            'timestamp': time.time()
        })
        
        # Keep only recent emotions in buffer
        if len(self.emotion_buffer) > self.buffer_size:
            self.emotion_buffer = self.emotion_buffer[-self.buffer_size:]
        
        # If buffer is not full yet, return current emotion
        if len(self.emotion_buffer) < self.emotion_stability_threshold:
            return current_emotion, confidence
        
        # Count emotion occurrences in buffer
        emotion_counts = {}
        for item in self.emotion_buffer:
            emotion = item['emotion']
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        # Find the most common emotion
        most_common_emotion = max(emotion_counts.items(), key=lambda x: x[1])
        
        # Only update if the emotion is stable (appears multiple times)
        if most_common_emotion[1] >= self.emotion_stability_threshold:
            # Calculate average confidence for the stable emotion
            stable_emotions = [item for item in self.emotion_buffer if item['emotion'] == most_common_emotion[0]]
            avg_confidence = sum(item['confidence'] for item in stable_emotions) / len(stable_emotions)
            
            return most_common_emotion[0], avg_confidence
        
        # If not stable, return the previous emotion if it exists
        if self.last_emotion:
            return self.last_emotion, confidence
        
        return current_emotion, confidence
    
    def _initialize_components(self):
        """Initialize all the required components."""
        try:
            # Initialize emotion detector
            model_path = os.path.join('models', 'emotion_model.h5')
            self.emotion_detector = EmotionDetector(model_path=model_path)
            
            # Check if emotion detection is working
            if not self.emotion_detector.model_loaded and not self.emotion_detector.face_cascade:
                st.warning("Emotion detection components not available. Using demo mode.")
                self.emotion_detector = None
            
            # Initialize other components
            self.spotify = SpotifyRecommender()
            self.voice = VoiceAssistant()
            self.wellness = WellnessSuggestions()
            self.logger = EmotionLogger()
            self.audio_emotion_detector = AudioEmotionDetector()
            
        except Exception as e:
            st.error(f"Error initializing components: {e}")
    
    def _display_emotion_info(self, frame, emotions):
        """Display emotion information on the frame."""
        if not emotions:
            return frame
            
        # Handle different emotion data formats
        if isinstance(emotions, list) and len(emotions) > 0:
            if isinstance(emotions[0], str):
                # Simple string format - just display the emotion
                emotion = emotions[0]
                # Add emotion text to the frame
                cv2.putText(frame, f"Emotion: {emotion}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            elif isinstance(emotions[0], dict):
                # Dictionary format with bbox and emotion data
                for emotion_data in emotions:
                    if 'bbox' in emotion_data:
                        x, y, w, h = emotion_data['bbox']
                        emotion = emotion_data['emotion']
                        confidence = emotion_data.get('confidence', 0.8)
                        
                        # Draw rectangle around face
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        
                        # Draw emotion label
                        label = f"{emotion} ({confidence:.2f})"
                        cv2.putText(frame, label, (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        return frame
    
    def _process_emotion(self, emotion_data):
        """Process the detected emotion and provide recommendations."""
        if not emotion_data:
            return
            
        emotion = emotion_data['emotion']
        confidence = emotion_data['confidence']
        
        # Apply emotion smoothing
        smoothed_emotion, smoothed_confidence = self._smooth_emotion_detection(emotion, confidence)
        
        # Only process if emotion changed or confidence is high enough
        if (smoothed_emotion != self.last_emotion or 
            smoothed_confidence >= self.min_confidence or 
            time.time() - self.last_emotion_time > 5):  # Update every 5 seconds minimum
            
            # Log the smoothed emotion
            self.logger.log_emotion(smoothed_emotion, smoothed_confidence)
            
            # Update session state
            st.session_state.last_emotion = smoothed_emotion
            st.session_state.last_emotion_time = time.time()
            
            # Add to emotion history
            if 'emotion_history' not in st.session_state:
                st.session_state.emotion_history = []
            st.session_state.emotion_history.append({
                'emotion': smoothed_emotion,
                'timestamp': time.time(),
                'confidence': smoothed_confidence
            })
            
            # Keep only last 10 emotions in history
            if len(st.session_state.emotion_history) > 10:
                st.session_state.emotion_history = st.session_state.emotion_history[-10:]
            
            # Get podcast recommendations
            with st.spinner("Finding great podcasts for you..."):
                podcasts = self.spotify.get_podcast_recommendations(smoothed_emotion, limit=3)
                st.session_state.recommendations = podcasts
            
            # Update last emotion
            self.last_emotion = smoothed_emotion
            self.last_emotion_time = time.time()
        
        # Enhanced voice feedback with emotion-aware responses
        if st.session_state.get('voice_enabled', True):
            try:
                # Speak emotion detection
                self.voice.speak_simple(f"I detect you're feeling {smoothed_emotion.lower()}")
                
                # Speak recommendations count
                if st.session_state.recommendations:
                    self.voice.speak_simple(f"I found {len(st.session_state.recommendations)} great podcast recommendations for you")
            except Exception as e:
                st.warning(f"Voice assistant error: {e}")
                # Disable voice if there are persistent issues
                st.session_state.voice_enabled = False
        
        # Check for wellness suggestions
        emotion_trend = self.logger.get_emotion_trend()
        if emotion_trend:
            suggestion = self.wellness.get_wellness_suggestion(emotion_trend)
            if suggestion:
                st.session_state.wellness_suggestion = suggestion
    
    def _display_recommendations(self):
        """Display podcast recommendations."""
        if 'recommendations' not in st.session_state or not st.session_state.recommendations:
            st.markdown("""
            <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; text-align: center; border: 1px solid rgba(255, 255, 255, 0.2); margin: 1rem 0;">
                <h3 style="color: #2c3e50; margin-bottom: 1rem; font-weight: 600;">🎙️ Recommended Podcasts</h3>
                <p style="color: #7f8c8d; margin-bottom: 0;">No recommendations yet. Start the camera to detect your emotions!</p>
            </div>
            """, unsafe_allow_html=True)
            return
        
        st.markdown("""
        <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; border: 1px solid rgba(255, 255, 255, 0.2); margin: 1rem 0;">
            <h3 style="color: #2c3e50; margin-bottom: 1.5rem; font-weight: 600;">🎙️ Recommended Podcasts</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Display podcasts using Streamlit columns for better compatibility
        for i, podcast in enumerate(st.session_state.recommendations, 1):
            with st.container():
                st.markdown(f"""
                <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 1.5rem; margin: 1rem 0; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1); border: 1px solid rgba(255, 255, 255, 0.2); position: relative; overflow: hidden;">
                    <div style="position: absolute; top: 0; left: 0; right: 0; height: 4px; background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%);"></div>
                    <h4 style="font-size: 1.2rem; font-weight: 600; color: #2c3e50; margin-bottom: 0.5rem; line-height: 1.4;">{podcast['name']}</h4>
                    <p style="font-size: 0.9rem; color: #7f8c8d; margin-bottom: 0.5rem; font-weight: 500;">{podcast['publisher']}</p>
                    <p style="font-size: 0.9rem; color: #34495e; line-height: 1.5; margin-bottom: 1rem;">{podcast.get('description', 'No description available.')}</p>
                    <a href="{podcast.get('external_urls', '#')}" target="_blank" style="display: inline-block; background: linear-gradient(135deg, #1DB954 0%, #1ed760 100%); color: white; text-decoration: none; padding: 8px 16px; border-radius: 10px; font-size: 0.8rem; font-weight: 600; transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(29, 185, 84, 0.3);">🎧 Open in Spotify</a>
                </div>
                """, unsafe_allow_html=True)
    
    def _display_wellness_tip(self):
        """Display wellness tip if available."""
        if 'wellness_suggestion' not in st.session_state or not st.session_state.wellness_suggestion:
            return
            
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 20px; padding: 2rem; color: white; margin: 1rem 0; box-shadow: 0 20px 40px rgba(102, 126, 234, 0.3); border: 1px solid rgba(255, 255, 255, 0.2);">
            <h3 style="color: white; margin-bottom: 1rem; font-weight: 600;">💡 Wellness Tip</h3>
            <p style="color: white; margin-bottom: 0; line-height: 1.6;">{st.session_state.wellness_suggestion}</p>
        </div>
        """, unsafe_allow_html=True)
    
    def _display_emotion_history(self):
        """Display emotion history chart."""
        st.markdown("""
        <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; border: 1px solid rgba(255, 255, 255, 0.2); margin: 1rem 0;">
            <h3 style="color: #2c3e50; margin-bottom: 1.5rem; font-weight: 600;">📊 Emotion History</h3>
        </div>
        """, unsafe_allow_html=True)
        
        try:
            # Get emotion history from logger
            df = self.logger.get_emotion_history(days=7)
            
            if df.empty:
                st.markdown("""
                <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; text-align: center; border: 1px solid rgba(255, 255, 255, 0.2); margin: 1rem 0;">
                    <p style="color: #7f8c8d; margin-bottom: 0;">No emotion history data available yet.</p>
                </div>
                """, unsafe_allow_html=True)
                return
            
            # Create a time series plot with professional styling
            fig, ax = plt.subplots(figsize=(12, 6))
            
            # Set professional styling
            plt.style.use('default')
            ax.set_facecolor('#f8f9fa')
            fig.patch.set_facecolor('#f8f9fa')
            
            # Group by date and emotion, then unstack for plotting
            df['date'] = df['timestamp'].dt.date
            emotion_counts = df.groupby(['date', 'emotion']).size().unstack(fill_value=0)
            
            # Define colors for emotions
            colors = ['#1DB954', '#667eea', '#e74c3c', '#f39c12', '#9b59b6', '#34495e', '#e67e22']
            
            # Plot each emotion as a line
            for i, emotion in enumerate(emotion_counts.columns):
                color = colors[i % len(colors)]
                ax.plot(emotion_counts.index, emotion_counts[emotion], marker='o', label=emotion, linewidth=3, color=color, markersize=8)
            
            ax.set_xlabel('Date', fontsize=12, fontweight=600, color='#2c3e50')
            ax.set_ylabel('Number of Detections', fontsize=12, fontweight=600, color='#2c3e50')
            ax.set_title('Your Emotion Trends (Last 7 Days)', fontsize=14, fontweight=700, color='#2c3e50', pad=20)
            ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=10)
            ax.grid(True, alpha=0.2, color='#bdc3c7')
            
            # Style the spines
            for spine in ax.spines.values():
                spine.set_color('#bdc3c7')
                spine.set_linewidth(0.5)
            
            # Rotate x-axis labels for better readability
            plt.xticks(rotation=45, fontsize=10, color='#2c3e50')
            plt.yticks(fontsize=10, color='#2c3e50')
            plt.tight_layout()
            
            st.pyplot(fig)
            
        except Exception as e:
            st.markdown(f"""
            <div style="background: rgba(231, 76, 60, 0.1); border: 1px solid rgba(231, 76, 60, 0.3); border-radius: 15px; padding: 1rem; margin: 1rem 0;">
                <p style="color: #e74c3c; margin-bottom: 0;">Error displaying emotion history: {e}</p>
            </div>
            """, unsafe_allow_html=True)
    
    def run(self):
        """Run the Streamlit app."""
        # Professional Header
        st.markdown("""
        <div class="header-container">
            <h1 style="text-align: center; color: #2c3e50; margin-bottom: 0.5rem; font-size: 3rem; font-weight: 700;">
                🎙️ Emotion-Aware Podcast Recommender
            </h1>
            <p style="text-align: center; color: #7f8c8d; font-size: 1.2rem; margin-bottom: 0;">
                AI-powered emotion detection meets personalized podcast recommendations
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Welcome message with voice (disabled to avoid threading issues)
        if st.session_state.get('voice_enabled', True) and not hasattr(st.session_state, 'welcome_spoken'):
            # Temporarily disable voice to avoid threading issues
            # self.voice.speak_simple("Welcome to the Emotion-Aware Podcast Recommender! I'm here to detect your emotions and suggest perfect podcasts for your mood.")
            st.session_state.welcome_spoken = True
        
        # Initialize session state
        if 'camera_active' not in st.session_state:
            st.session_state.camera_active = False
        if 'voice_enabled' not in st.session_state:
            st.session_state.voice_enabled = True
        if 'last_emotion' not in st.session_state:
            st.session_state.last_emotion = None
        if 'last_emotion_time' not in st.session_state:
            st.session_state.last_emotion_time = 0
        if 'recommendations' not in st.session_state:
            st.session_state.recommendations = []
        if 'wellness_suggestion' not in st.session_state:
            st.session_state.wellness_suggestion = None
        if 'emotion_history' not in st.session_state:
            st.session_state.emotion_history = []
        
        # Professional Sidebar
        with st.sidebar:
            st.markdown("""
            <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 15px; padding: 1.5rem; margin-bottom: 1rem; border: 1px solid rgba(255, 255, 255, 0.2);">
                <h3 style="color: #2c3e50; margin-bottom: 1rem; font-weight: 600;">⚙️ Settings</h3>
            </div>
            """, unsafe_allow_html=True)

            # Input mode: Face vs Voice
            input_mode = st.radio(
                "Input Mode",
                options=["Face (Camera)", "Voice (Recording)"],
                index=0 if st.session_state.get("input_mode", "Face (Camera)") == "Face (Camera)" else 1,
            )
            st.session_state.input_mode = input_mode

            # Toggle voice feedback
            voice_enabled = st.toggle("🎤 Enable Voice Feedback", value=st.session_state.voice_enabled)
            if voice_enabled != st.session_state.voice_enabled:
                st.session_state.voice_enabled = voice_enabled
                st.experimental_rerun()
            
            st.markdown("""
            <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 15px; padding: 1.5rem; margin: 1rem 0; border: 1px solid rgba(255, 255, 255, 0.2);">
                <h3 style="color: #2c3e50; margin-bottom: 1rem; font-weight: 600;">ℹ️ About</h3>
                <p style="color: #34495e; line-height: 1.6; margin-bottom: 1rem;">
                    This app detects your emotions using your webcam and recommends 
                    podcasts that match your current mood.
                </p>
                <ul style="color: #34495e; line-height: 1.6; padding-left: 1rem;">
                    <li><strong>How it works:</strong> Allow camera access and let the app detect your face.</li>
                    <li><strong>Privacy:</strong> All processing happens locally in your browser.</li>
                    <li><strong>Security:</strong> No data is stored on our servers.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("""
            <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 15px; padding: 1.5rem; margin: 1rem 0; border: 1px solid rgba(255, 255, 255, 0.2);">
                <h3 style="color: #2c3e50; margin-bottom: 1rem; font-weight: 600;">💡 Tips</h3>
                <ul style="color: #34495e; line-height: 1.6; padding-left: 1rem;">
                    <li>Make sure you're in a well-lit area</li>
                    <li>Position your face clearly in the camera</li>
                    <li>Try to maintain a neutral expression for a few seconds</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
            # Debug section
            if st.checkbox("🔧 Show Debug Info"):
                st.markdown("""
                <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 15px; padding: 1.5rem; margin: 1rem 0; border: 1px solid rgba(255, 255, 255, 0.2);">
                    <h3 style="color: #2c3e50; margin-bottom: 1rem; font-weight: 600;">🐛 Debug Information</h3>
                    <p style="color: #34495e; margin-bottom: 0.5rem;"><strong>Last Emotion:</strong> {}</p>
                    <p style="color: #34495e; margin-bottom: 0.5rem;"><strong>Last Emotion Time:</strong> {}</p>
                    <p style="color: #34495e; margin-bottom: 0.5rem;"><strong>Camera Active:</strong> {}</p>
                    <p style="color: #34495e; margin-bottom: 0.5rem;"><strong>Voice Enabled:</strong> {}</p>
                </div>
                """.format(
                    st.session_state.get('last_emotion', 'None'),
                    st.session_state.get('last_emotion_time', 'None'),
                    st.session_state.get('camera_active', False),
                    st.session_state.get('voice_enabled', False)
                ), unsafe_allow_html=True)
        
        # Main content with professional layout
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="camera-container">
                <h3 style="color: #2c3e50; margin-bottom: 1.5rem; font-weight: 600; text-align: center;">
                    🎥 / 🎙 Emotion Detection
                </h3>
            </div>
            """, unsafe_allow_html=True)

            # Decide behaviour based on selected input mode
            input_mode = st.session_state.get("input_mode", "Face (Camera)")

            if input_mode == "Face (Camera)":
                # Camera feed
                if st.button("🎬 Start Camera" if not st.session_state.camera_active else "🛑 Stop Camera"):
                    st.session_state.camera_active = not st.session_state.camera_active

                    # Voice feedback for camera status
                    if st.session_state.get('voice_enabled', True):
                        try:
                            if st.session_state.camera_active:
                                self.voice.speak_simple("Camera activated. I'm now analyzing your emotions.")
                            else:
                                self.voice.speak_simple("Camera deactivated.")
                        except Exception as e:
                            st.warning(f"Voice assistant error: {e}")
                            st.session_state.voice_enabled = False

                    st.experimental_rerun()

                if st.session_state.camera_active:
                    # Initialize camera if not already done
                    if self.camera is None or not self.camera.isOpened():
                        self.camera = cv2.VideoCapture(0)

                    # Process frames
                    frame_placeholder = st.empty()

                    while st.session_state.camera_active:
                        ret, frame = self.camera.read()

                        if not ret:
                            st.error("Failed to capture frame from camera.")
                            break

                        # Detect emotions (works with both model and lightweight approach)
                        emotions = self.emotion_detector.detect_emotion(frame)

                        # Debug: Show detected emotions
                        if emotions:
                            st.sidebar.info(f"Detected Emotion: {emotions[0]}")
                            # Also update session state immediately for debugging
                            st.session_state.last_emotion = emotions[0]
                            st.session_state.last_emotion_time = time.time()

                        # Process new emotions
                        current_time = time.time()
                        if emotions and (not hasattr(st.session_state, 'last_emotion_time') or
                                         (current_time - st.session_state.get('last_emotion_time', 0)) > self.emotion_cooldown):
                            # Create emotion data structure
                            emotion_data = {
                                'emotion': emotions[0],
                                'confidence': 0.8  # Default confidence
                            }
                            self._process_emotion(emotion_data)

                        # Display the frame with emotion info
                        frame = self._display_emotion_info(frame, emotions)

                        # Convert from BGR to RGB for display
                        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        frame_placeholder.image(frame, channels="RGB")

                        # Small delay to reduce CPU usage
                        time.sleep(0.1)

                        # Check if we should stop
                        if not st.session_state.get('camera_active', False):
                            break

                    # Release camera when done
                    if self.camera is not None:
                        self.camera.release()
                        self.camera = None

                else:
                    # Show professional placeholder when camera is off
                    st.markdown("""
                    <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 3rem; text-align: center; border: 2px dashed rgba(102, 126, 234, 0.3); margin: 1rem 0;">
                        <div style="font-size: 4rem; margin-bottom: 1rem;">📷</div>
                        <h3 style="color: #2c3e50; margin-bottom: 1rem;">Camera Ready</h3>
                        <p style="color: #7f8c8d; margin-bottom: 0;">Click "Start Camera" to begin emotion detection</p>
                    </div>
                    """, unsafe_allow_html=True)

            else:
                # Voice recording input mode (live + upload)
                st.markdown("""
                <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; text-align: left; border: 1px solid rgba(255, 255, 255, 0.2); margin: 1rem 0;">
                    <h4 style="color: #2c3e50; margin-bottom: 0.5rem;">🎙 Voice-Based Emotion Detection</h4>
                    <p style="color: #7f8c8d; margin-bottom: 0.5rem;">
                        You can either record your voice live or upload an existing audio file (3–10 seconds).
                        We analyze your voice tone to estimate your emotion and then recommend podcasts and wellness tips.
                    </p>
                </div>
                """, unsafe_allow_html=True)

                tab_live, tab_upload = st.tabs(["🎤 Live recording", "📂 Upload audio file"])

                with tab_live:
                    st.write("Click below to record a short voice clip directly from your microphone.")
                    audio_bytes = st_audiorec()

                    if audio_bytes is not None:
                        st.audio(audio_bytes, format="audio/wav")
                        if st.button("🔍 Analyze Live Recording"):
                            try:
                                emotion, confidence = self.audio_emotion_detector.detect_emotion_from_bytes(audio_bytes)
                                emotion_data = {
                                    "emotion": emotion,
                                    "confidence": confidence,
                                }
                                self._process_emotion(emotion_data)
                                st.success(f"Detected emotion from live voice: {emotion.capitalize()} (confidence {confidence:.2f})")
                            except Exception as e:
                                st.error(f"Error analyzing live audio: {e}")

                with tab_upload:
                    audio_file = st.file_uploader(
                        "Upload a voice recording (WAV/MP3/OGG/M4A)",
                        type=["wav", "mp3", "ogg", "m4a"],
                        accept_multiple_files=False,
                    )

                    if audio_file is not None:
                        st.audio(audio_file, format="audio/wav")

                        if st.button("🔍 Analyze Uploaded Audio"):
                            try:
                                file_bytes = audio_file.read()
                                emotion, confidence = self.audio_emotion_detector.detect_emotion_from_bytes(file_bytes)

                                emotion_data = {
                                    "emotion": emotion,
                                    "confidence": confidence,
                                }
                                self._process_emotion(emotion_data)
                                st.success(f"Detected emotion from file: {emotion.capitalize()} (confidence {confidence:.2f})")

                            except Exception as e:
                                st.error(f"Error analyzing uploaded audio: {e}")
            
            # Display current emotion with professional styling
            if 'last_emotion' in st.session_state and st.session_state.last_emotion:
                # Get emotion icon and color
                emotion = st.session_state.last_emotion.lower()
                emotion_icons = {
                    'happy': '😊',
                    'sad': '😢',
                    'angry': '😠',
                    'fear': '😨',
                    'surprise': '😲',
                    'neutral': '😐',
                    'disgust': '🤢'
                }
                emotion_icon = emotion_icons.get(emotion, '😊')
                
                # Show when it was detected
                time_diff = 0
                if 'last_emotion_time' in st.session_state:
                    time_diff = time.time() - st.session_state.last_emotion_time
                
                time_text = ""
                if time_diff < 60:
                    time_text = f"Detected {int(time_diff)} seconds ago"
                else:
                    time_text = f"Detected {int(time_diff/60)} minutes ago"
                
                st.markdown(f"""
                <div class="emotion-card">
                    <div class="emotion-icon">{emotion_icon}</div>
                    <div class="emotion-text">{st.session_state.last_emotion.capitalize()}</div>
                    <div class="emotion-time">{time_text}</div>
                </div>
                """, unsafe_allow_html=True)
                
                # Add button to get recommendations for current emotion
                if st.button("🎧 Get Podcast Recommendations", key="get_recommendations"):
                    with st.spinner("Finding great podcasts for your mood..."):
                        emotion_data = {
                            'emotion': st.session_state.last_emotion,
                            'confidence': 0.8
                        }
                        self._process_emotion(emotion_data)
                        st.success("Recommendations generated!")
                        st.experimental_rerun()
            else:
                st.markdown("""
                <div style="background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(10px); border-radius: 20px; padding: 2rem; text-align: center; border: 1px solid rgba(255, 255, 255, 0.2); margin: 1rem 0;">
                    <div style="font-size: 3rem; margin-bottom: 1rem;">😊</div>
                    <h3 style="color: #2c3e50; margin-bottom: 0.5rem;">Waiting for Emotion Detection</h3>
                    <p style="color: #7f8c8d; margin-bottom: 0;">Start the camera to detect your current mood</p>
                </div>
                """, unsafe_allow_html=True)
        
        with col2:
            # Display recommendations
            self._display_recommendations()
            
            # Display wellness tip
            self._display_wellness_tip()
            
            # Display emotion history
            self._display_emotion_history()
        
        # Add some space at the bottom
        st.markdown("<br><br>", unsafe_allow_html=True)

def main():
    """Main function to run the app."""
    # Create app instance
    app = EmotionPodcastApp()
    
    # Run the app
    app.run()

if __name__ == "__main__":
    main()
