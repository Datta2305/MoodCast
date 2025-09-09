
import os
import json
import logging
import random
import time
from typing import List, Dict, Optional, Tuple
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class SpotifyRecommender:
    def __init__(self):
        """Initialize the Spotify recommender with OAuth2 credentials from environment variables."""
        # Load credentials from environment variables
        self.client_id = os.getenv('SPOTIFY_CLIENT_ID')
        self.client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        self.redirect_uri = os.getenv('SPOTIFY_REDIRECT_URI', 'http://127.0.0.1:5000/callback')
        
        # Validate required credentials
        if not all([self.client_id, self.client_secret]):
            logger.warning("Spotify API credentials not found in environment variables")
        
        # Map emotions to podcast categories with multiple options for each emotion
        self.emotion_to_categories = {
            'happy': ['comedy', 'entertainment', 'music', 'funny', 'laugh'],
            'sad': ['motivation', 'self-improvement', 'health', 'uplifting', 'inspiration'],
            'angry': ['mindfulness', 'mental-health', 'calm', 'meditation', 'relaxation'],
            'fear': ['self-improvement', 'education', 'mental-health', 'anxiety', 'coping'],
            'surprise': ['education', 'science', 'technology', 'discovery', 'innovation'],
            'neutral': ['news', 'business', 'society', 'current-events', 'politics'],
            'disgust': ['health', 'science', 'medicine', 'wellness', 'nutrition']
        }
        
        # Enhanced fallback podcast shows by emotion
        self.emotion_fallback_shows = {
            'happy': [
                {'name': 'The Daily Show With Trevor Noah: Ears Edition', 'publisher': 'Comedy Central', 'description': 'Hilarious political satire and comedy'},
                {'name': 'Conan O\'Brien Needs A Friend', 'publisher': 'Team Coco', 'description': 'Funny conversations with celebrities'},
                {'name': 'SmartLess', 'publisher': 'Jason Bateman', 'description': 'Comedic interviews with surprise guests'},
                {'name': 'The Joe Rogan Experience', 'publisher': 'Joe Rogan', 'description': 'Entertaining long-form conversations'},
                {'name': 'Armchair Expert with Dax Shepard', 'publisher': 'Dax Shepard', 'description': 'Funny and insightful celebrity interviews'}
            ],
            'sad': [
                {'name': 'The Tony Robbins Podcast', 'publisher': 'Tony Robbins', 'description': 'Motivational content to lift your spirits'},
                {'name': 'The School of Greatness', 'publisher': 'Lewis Howes', 'description': 'Inspiring stories and life lessons'},
                {'name': 'The Tim Ferriss Show', 'publisher': 'Tim Ferriss', 'description': 'Uplifting interviews with world-class performers'},
                {'name': 'On Purpose with Jay Shetty', 'publisher': 'Jay Shetty', 'description': 'Mindful wisdom for better living'},
                {'name': 'The Ed Mylett Show', 'publisher': 'Ed Mylett', 'description': 'Motivational content to inspire change'}
            ],
            'angry': [
                {'name': 'The Daily Meditation Podcast', 'publisher': 'Mary Meckley', 'description': 'Calming meditation sessions'},
                {'name': 'The Mindful Minute', 'publisher': 'Meryl Arnett', 'description': 'Quick mindfulness practices'},
                {'name': '10% Happier with Dan Harris', 'publisher': 'Dan Harris', 'description': 'Meditation and mindfulness guidance'},
                {'name': 'The Happiness Lab', 'publisher': 'Yale University', 'description': 'Science-based happiness strategies'},
                {'name': 'Meditation Minis', 'publisher': 'Chel Hamilton', 'description': 'Short meditation sessions for stress relief'}
            ],
            'fear': [
                {'name': 'The Anxiety Coaches Podcast', 'publisher': 'Gina Ryan', 'description': 'Coping strategies for anxiety'},
                {'name': 'The Calm Collective', 'publisher': 'Cassandra Eldridge', 'description': 'Anxiety relief and mental health support'},
                {'name': 'The Overwhelmed Brain', 'publisher': 'Paul Colaianni', 'description': 'Mental health and relationship advice'},
                {'name': 'The Mental Illness Happy Hour', 'publisher': 'Paul Gilmartin', 'description': 'Honest conversations about mental health'},
                {'name': 'The Self-Helpless Podcast', 'publisher': 'Kelsey Darragh', 'description': 'Mental health with humor and honesty'}
            ],
            'surprise': [
                {'name': 'TED Talks Daily', 'publisher': 'TED', 'description': 'Fascinating ideas worth spreading'},
                {'name': 'Stuff You Should Know', 'publisher': 'iHeartRadio', 'description': 'Fascinating facts and discoveries'},
                {'name': 'Science Vs', 'publisher': 'Gimlet', 'description': 'Scientific discoveries and breakthroughs'},
                {'name': 'Hidden Brain', 'publisher': 'NPR', 'description': 'Surprising insights about human behavior'},
                {'name': 'Radiolab', 'publisher': 'WNYC Studios', 'description': 'Investigative journalism and surprising stories'}
            ],
            'neutral': [
                {'name': 'The Daily', 'publisher': 'The New York Times', 'description': 'Current events and news analysis'},
                {'name': 'Up First', 'publisher': 'NPR', 'description': 'Morning news briefing'},
                {'name': 'The Journal.', 'publisher': 'The Wall Street Journal', 'description': 'Business and financial news'},
                {'name': 'The NPR Politics Podcast', 'publisher': 'NPR', 'description': 'Political news and analysis'},
                {'name': 'Planet Money', 'publisher': 'NPR', 'description': 'Economics and business stories'}
            ],
            'disgust': [
                {'name': 'The Nutrition Diva', 'publisher': 'Monica Reinagel', 'description': 'Health and nutrition advice'},
                {'name': 'The Doctor\'s Farmacy', 'publisher': 'Dr. Mark Hyman', 'description': 'Functional medicine and wellness'},
                {'name': 'The Model Health Show', 'publisher': 'Shawn Stevenson', 'description': 'Health optimization strategies'},
                {'name': 'The Rich Roll Podcast', 'publisher': 'Rich Roll', 'description': 'Plant-based health and wellness'},
                {'name': 'The Ultimate Health Podcast', 'publisher': 'Jesse Chappus', 'description': 'Holistic health and wellness'}
            ]
        }
        
        # Initialize Spotipy client
        self.sp = self._authenticate_spotify()
        
        # Cache for API responses
        self.cache_file = 'spotify_cache.json'
        self.cache = self._load_cache()
    
    def _authenticate_spotify(self):
        """Authenticate with Spotify API using OAuth2."""
        if not all([self.client_id, self.client_secret]):
            logger.warning("Missing Spotify API credentials. Some features may be limited.")
            return None
            
        try:
            # Set up authentication
            auth_manager = SpotifyOAuth(
                client_id=self.client_id,
                client_secret=self.client_secret,
                redirect_uri=self.redirect_uri,
                scope='user-library-read user-read-playback-state user-modify-playback-state',
                cache_path='.spotify_cache',
                show_dialog=True  # Force re-authentication if needed
            )
            
            # Get access token
            sp = spotipy.Spotify(auth_manager=auth_manager, requests_timeout=10, retries=3)
            
            # Test the connection
            try:
                sp.current_user()
                logger.info("Successfully authenticated with Spotify API")
                return sp
            except Exception as e:
                logger.error(f"Failed to authenticate with Spotify: {e}")
                return None
                
        except Exception as e:
            logger.error(f"Error initializing Spotify client: {e}")
            return None
    
    def _load_cache(self) -> dict:
        """Load cached API responses from file."""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Error loading cache: {e}")
        return {}
    
    def _save_cache(self):
        """Save cache to file."""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except Exception as e:
            logger.warning(f"Error saving cache: {e}")
    
    def _get_cached(self, key: str) -> Optional[dict]:
        """Get a value from the cache."""
        return self.cache.get(key)
    
    def _set_cached(self, key: str, value: dict, ttl: int = 86400) -> None:
        """Set a value in the cache with a time-to-live."""
        self.cache[key] = {
            'value': value,
            'expires': time.time() + ttl
        }
        self._save_cache()
    
    def _get_from_spotify(self, query: str, search_type: str = 'show', limit: int = 5) -> List[dict]:
        """
        Search for content on Spotify with caching.
        
        Args:
            query: Search query
            search_type: Type of content to search for (show, episode, etc.)
            limit: Maximum number of results to return
            
        Returns:
            List of search results
        """
        cache_key = f"{search_type}:{query}:{limit}"
        
        # Check cache first
        cached = self._get_cached(cache_key)
        if cached and cached.get('expires', 0) > time.time():
            return cached['value']
        
        if not self.sp:
            logger.warning("Spotify client not available. Using fallback data.")
            return []
        
        try:
            results = self.sp.search(
                q=query,
                type=search_type,
                limit=limit
            )
            
            # Extract relevant show data
            items = results.get(f'{search_type}s', {}).get('items', [])
            
            # Cache the results for 1 day
            self._set_cached(cache_key, items, ttl=86400)
            
            return items
            
        except Exception as e:
            logger.error(f"Error searching Spotify: {e}")
            return []
    
    def get_podcast_recommendations(self, emotion: str, limit: int = 5) -> List[dict]:
        """
        Get podcast recommendations based on detected emotion.
        
        Args:
            emotion: Detected emotion
            limit: Maximum number of recommendations to return
            
        Returns:
            List of recommended podcasts with details
        """
        logger.info(f"Getting recommendations for emotion: {emotion}")
        
        # Get categories for the emotion
        categories = self.emotion_to_categories.get(emotion.lower(), ['news'])
        logger.info(f"Using categories: {categories}")
        shows = []
        
        # Try each category until we get enough shows
        for category in categories:
            # Try multiple search strategies
            search_queries = [
                f'podcast {category}',
                f'{category} podcast',
                f'genre:{category}',
                f'{category} show'
            ]
            
            for query in search_queries:
                items = self._get_from_spotify(query, 'show', limit)
                if items:
                    break
            
            # Process the shows
            for show in items:
                try:
                    show_info = {
                        'name': show.get('name', 'Unknown Show'),
                        'publisher': show.get('publisher', 'Unknown Publisher'),
                        'description': show.get('description', 'No description available'),
                        'external_urls': show.get('external_urls', {}).get('spotify', '#'),
                        'image_url': next(
                            (img['url'] for img in show.get('images', []) 
                             if img.get('height', 0) >= 200 and img.get('width', 0) >= 200),
                            ''
                        ),
                        'id': show.get('id')
                    }
                    shows.append(show_info)
                    
                    if len(shows) >= limit:
                        return shows
                        
                except Exception as e:
                    logger.error(f"Error processing show: {e}")
        
        # If we still don't have enough shows, use fallback
        if len(shows) < limit:
            fallback_shows = self._get_fallback_recommendations(emotion, limit - len(shows))
            shows.extend(fallback_shows)
        
        return shows
    
    def _get_fallback_recommendations(self, emotion: str, limit: int = 3) -> List[dict]:
        """Get fallback recommendations when Spotify API is not available."""
        emotion_lower = emotion.lower()
        fallback_shows = []
        
        # Get emotion-specific fallback shows
        if emotion_lower in self.emotion_fallback_shows:
            shows = self.emotion_fallback_shows[emotion_lower]
            for show in shows[:limit]:
                fallback_shows.append({
                    'name': show['name'],
                    'publisher': show['publisher'],
                    'description': show['description'],
                    'external_urls': 'https://open.spotify.com',
                    'image_url': '',
                    'is_fallback': True
                })
        else:
            # Default fallback for unknown emotions
            fallback_shows = [
                {
                    'name': 'The Daily',
                    'publisher': 'The New York Times',
                    'description': 'Current events and news analysis',
                    'external_urls': 'https://open.spotify.com',
                    'image_url': '',
                    'is_fallback': True
                }
            ]
        
        return fallback_shows
    
    def play_podcast(self, show_uri: str, device_id: str = None) -> Tuple[bool, str]:
        """
        Start playing a podcast on the user's active device.
        
        Args:
            show_uri: Spotify URI of the show to play
            device_id: Optional device ID to play on. If None, will use the first available device.
            
        Returns:
            Tuple of (success, message)
        """
        if not self.sp:
            return False, "Spotify client not authenticated."
        
        try:
            # If no device ID provided, get the first available device
            if not device_id:
                devices = self.sp.devices()
                if not devices.get('devices'):
                    return False, "No active devices found. Please open Spotify on one of your devices."
                device_id = devices['devices'][0]['id']
            
            # Start playing the podcast
            self.sp.start_playback(
                device_id=device_id,
                context_uri=show_uri
            )
            return True, f"Now playing {show_uri} on device {device_id}"
            
        except spotipy.SpotifyException as e:
            error_msg = f"Spotify error: {e}"
            logger.error(error_msg)
            return False, error_msg
            
        except Exception as e:
            error_msg = f"Error playing podcast: {e}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg
    
    def get_available_devices(self) -> List[dict]:
        """Get a list of available playback devices."""
        if not self.sp:
            return []
            
        try:
            devices = self.sp.devices()
            return devices.get('devices', [])
        except Exception as e:
            logger.error(f"Error getting devices: {e}")
            return []
    
    def get_episodes(self, show_id: str, limit: int = 5) -> List[dict]:
        """Get episodes for a specific show."""
        if not self.sp or not show_id:
            return []
            
        try:
            episodes = self.sp.show_episodes(show_id, limit=limit)
            return [{
                'id': ep['id'],
                'name': ep['name'],
                'description': ep.get('description', 'No description available'),
                'release_date': ep.get('release_date', ''),
                'duration_ms': ep.get('duration_ms', 0),
                'external_urls': ep.get('external_urls', {}).get('spotify', ''),
                'image_url': next(
                    (img['url'] for img in ep.get('images', []) 
                     if img.get('height', 0) >= 200 and img.get('width', 0) >= 200),
                    ''
                )
            } for ep in episodes.get('items', [])]
            
        except Exception as e:
            logger.error(f"Error getting episodes: {e}")
            return []

    def get_show_details(self, show_id: str) -> Optional[dict]:
        """Get detailed information about a specific show."""
        if not self.sp or not show_id:
            return None
            
        try:
            show = self.sp.show(show_id)
            return {
                'id': show['id'],
                'name': show['name'],
                'publisher': show['publisher'],
                'description': show.get('description', 'No description available'),
                'external_urls': show.get('external_urls', {}).get('spotify', ''),
                'image_url': next(
                    (img['url'] for img in show.get('images', []) 
                     if img.get('height', 0) >= 200 and img.get('width', 0) >= 200),
                    ''
                ),
                'total_episodes': show.get('total_episodes', 0)
            }
        except Exception as e:
            logger.error(f"Error getting show details: {e}")
            return None

# Example usage
if __name__ == "__main__":
    recommender = SpotifyRecommender()
    
    # Test getting recommendations
    print("Testing podcast recommendations for 'Happy':")
    recommendations = recommender.get_podcast_recommendations('Happy', limit=3)
    for i, show in enumerate(recommendations, 1):
        print(f"{i}. {show['name']} - {show['publisher']}")
    
    # Test getting available devices
    print("\nAvailable devices:")
    devices = recommender.get_available_devices()
    for device in devices:
        print(f"- {device['name']} ({device['type']}): {device['id']}")
    
    # Test playing a podcast (uncomment to test)
    # if devices:
    #     success, message = recommender.play_podcast("spotify:show:4rOoJ6Egrf8K2IrywzwOMk", devices[0]['id'])
    #     print(f"\nPlayback started: {success}")
    #     print(f"Message: {message}")
