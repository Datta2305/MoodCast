# 🎙️ Emotion-Aware Podcast Recommender

An intelligent podcast recommendation system that detects your emotions through facial recognition and suggests perfect podcasts to match your mood. Features include voice assistant, real-time emotion detection, and personalized wellness tips.

## ✨ Features

- **🎭 Real-time Emotion Detection**: Uses advanced AI to detect 7 different emotions
- **🎧 Smart Podcast Recommendations**: Personalized suggestions based on your current mood
- **🗣️ Voice Assistant**: Emotion-aware voice feedback with natural speech
- **💡 Wellness Tips**: Personalized wellness suggestions based on emotion trends
- **📊 Emotion Analytics**: Track your emotional patterns over time
- **🎥 Camera Integration**: Real-time facial expression analysis
- **🎵 Spotify Integration**: Direct podcast playback and recommendations

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

```bash
# Run the automated setup script
python setup_app.py

# Start the app
streamlit run app.py
```

### Option 2: Manual Setup

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Setup Spotify API** (Optional but recommended)
   - Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
   - Create a new app
   - Add `http://127.0.0.1:5000/callback` to Redirect URIs
   - Copy Client ID and Client Secret

3. **Create Environment File**
```bash
# Create .env file with your credentials
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here
SPOTIFY_REDIRECT_URI=http://127.0.0.1:5000/callback
```

4. **Run the App**
```bash
streamlit run app.py
```

## 🎯 How It Works

### Emotion Detection
- **Real-time Analysis**: Continuously monitors facial expressions
- **7 Emotion Categories**: Happy, Sad, Angry, Fear, Surprise, Disgust, Neutral
- **Confidence Scoring**: Provides accuracy levels for each detection
- **Trend Analysis**: Tracks emotional patterns over time

### Podcast Recommendations
- **Mood-Based Matching**: Suggests podcasts that complement your current emotion
- **Spotify Integration**: Direct playback and access to millions of podcasts
- **Personalized Results**: Learns from your preferences and emotional patterns
- **Multiple Categories**: Comedy, motivation, mindfulness, education, and more

### Voice Assistant
- **Emotion-Aware Speech**: Voice modulation based on detected emotions
- **Natural Language**: Conversational responses and explanations
- **Interactive Feedback**: Speaks recommendations and wellness tips
- **Accessibility**: Helps users with visual impairments

## 🛠️ Technical Architecture

```
Emotion-Aware Podcast Recommender/
├── app.py                 # Main Streamlit application
├── emotion_detector.py    # AI emotion detection engine
├── spotify_recommender.py # Spotify API integration
├── voice_assistant.py     # Text-to-speech with emotion awareness
├── wellness_suggestions.py # Wellness tip generation
├── logger.py             # Emotion logging and analytics
├── setup_app.py          # Automated setup script
├── download_pretrained_model.py # Model initialization
└── requirements.txt      # Python dependencies
```

## 🎨 User Interface

### Main Dashboard
- **Camera Feed**: Real-time emotion detection display
- **Current Mood**: Live emotion status with confidence
- **Podcast Recommendations**: Personalized suggestions with play buttons
- **Wellness Tips**: Mood-appropriate wellness advice
- **Emotion History**: 7-day emotional trend charts

### Settings Panel
- **Voice Control**: Enable/disable voice assistant
- **Camera Controls**: Start/stop emotion detection
- **Privacy Settings**: Local processing, no data storage

## 🔧 Configuration

### Environment Variables
```bash
# Required for Spotify integration
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:5000/callback

# Optional: OpenAI for enhanced features
OPENAI_API_KEY=your_openai_api_key
```

### Model Configuration
- **Pre-trained Model**: Automatically downloaded on first run
- **Real-time Processing**: Optimized for live video streams
- **Fallback Mode**: Works even without internet connection

## 📱 Usage Guide

### Getting Started
1. **Launch the App**: Run `streamlit run app.py`
2. **Allow Camera Access**: Grant permissions when prompted
3. **Start Detection**: Click "Start Camera" button
4. **View Results**: See real-time emotion detection and recommendations

### Voice Commands
- **Automatic Feedback**: Voice assistant speaks detected emotions
- **Recommendation Announcements**: Hears podcast suggestions
- **Wellness Tips**: Listens to personalized advice
- **Status Updates**: Camera and system status announcements

### Privacy & Security
- **Local Processing**: All emotion detection happens on your device
- **No Data Storage**: Emotions are not saved or transmitted
- **Secure API**: Spotify integration uses OAuth2 authentication
- **Optional Features**: Voice and camera can be disabled

## 🐛 Troubleshooting

### Common Issues

**Camera Not Working**
```bash
# Check camera permissions
# Ensure no other apps are using the camera
# Try restarting the app
```

**Spotify Authentication Error**
```bash
# Verify redirect URI matches exactly
# Check client ID and secret are correct
# Clear browser cache and try again
```

**Voice Assistant Issues**
```bash
# Install system text-to-speech drivers
# Check audio output is working
# Restart the application
```

**Model Loading Errors**
```bash
# Run setup script: python setup_app.py
# Check internet connection for model download
# Verify TensorFlow installation
```

### Performance Optimization
- **Close other applications** using camera
- **Ensure good lighting** for better emotion detection
- **Use wired internet** for faster Spotify API responses
- **Restart app** if performance degrades

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Spotify API** for podcast data and playback
- **OpenCV** for computer vision capabilities
- **TensorFlow** for emotion detection models
- **Streamlit** for the web interface
- **pyttsx3** for text-to-speech functionality

## 📞 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Review the logs in the console
3. Create an issue on GitHub
4. Contact the development team

---

**Made with ❤️ for better emotional well-being through personalized content**
