import requests
import random

class WellnessSuggestions:
    def __init__(self):
        self.quotes_api = "https://zenquotes.io/api/random"
        self.breathing_exercises = [
            "4-7-8 breathing: Inhale for 4 seconds, hold for 7, exhale for 8.",
            "Box breathing: Inhale 4s, hold 4s, exhale 4s, hold 4s. Repeat 4 times.",
            "Equal breathing: Inhale for 4 seconds, exhale for 4 seconds."
        ]
        
        self.mindfulness_tips = [
            "Take a 5-minute break to focus on your breathing.",
            "Try the 5-4-3-2-1 grounding technique: Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste.",
            "Practice gratitude by listing three things you're thankful for today.",
            "Go for a short walk and focus on your surroundings.",
            "Do a quick body scan meditation, releasing tension from head to toe."
        ]
    
    def get_motivational_quote(self):
        """Fetch a random motivational quote from ZenQuotes API."""
        try:
            response = requests.get(self.quotes_api)
            if response.status_code == 200:
                quote_data = response.json()
                if quote_data and len(quote_data) > 0:
                    return f"{quote_data[0]['q']} - {quote_data[0]['a']}"
        except Exception as e:
            print(f"Error fetching quote: {e}")
        
        # Fallback quotes in case API fails
        fallback_quotes = [
            "The only way to do great work is to love what you do. - Steve Jobs",
            "Success is not final, failure is not fatal: It is the courage to continue that counts. - Winston Churchill",
            "You are never too old to set another goal or to dream a new dream. - C.S. Lewis"
        ]
        return random.choice(fallback_quotes)
    
    def get_breathing_exercise(self):
        """Return a random breathing exercise."""
        return random.choice(self.breathing_exercises)
    
    def get_mindfulness_tip(self):
        """Return a random mindfulness tip."""
        return random.choice(self.mindfulness_tips)
    
    def get_wellness_suggestion(self, emotion_trend):
        """
        Get appropriate wellness suggestion based on emotion trend.
        
        Args:
            emotion_trend (str): Emotion from emotion detector
            
        Returns:
            str: Wellness suggestion
        """
        if not emotion_trend:
            return None
            
        emotion = emotion_trend.lower()
        
        if emotion in ['angry', 'sad']:
            return (
                f"I see you're feeling {emotion}. "
                f"Let's try a breathing exercise: {self.get_breathing_exercise()} "
                f"Also, here's a motivational quote: {self.get_motivational_quote()}"
            )
        elif emotion in ['fear', 'disgust']:
            return (
                f"I see you're feeling {emotion}. "
                f"Here's a mindfulness tip: {self.get_mindfulness_tip()}"
            )
        elif emotion == 'happy':
            return (
                "Great to see you're feeling happy! "
                f"Here's a motivational quote to keep the good vibes going: {self.get_motivational_quote()}"
            )
        elif emotion == 'surprise':
            return (
                "I sense some surprise in your expression. "
                f"Here's a mindfulness tip to help process: {self.get_mindfulness_tip()}"
            )
        
        return None
