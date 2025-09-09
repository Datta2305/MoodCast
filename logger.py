import csv
import os
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt

class EmotionLogger:
    def __init__(self, log_file='emotion_log.csv'):
        self.log_file = log_file
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['timestamp', 'emotion', 'confidence'])
    
    def log_emotion(self, emotion, confidence):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(self.log_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, emotion, confidence])
    
    def get_emotion_history(self, days=7):
        try:
            df = pd.read_csv(self.log_file, parse_dates=['timestamp'])
            cutoff_date = pd.Timestamp.now() - pd.Timedelta(days=days)
            return df[df['timestamp'] >= cutoff_date]
        except Exception as e:
            print(f"Error reading emotion history: {e}")
            return pd.DataFrame(columns=['timestamp', 'emotion', 'confidence'])
    
    def get_emotion_trend(self, days=7):
        """Get the most common emotion trend from recent history."""
        try:
            df = self.get_emotion_history(days)
            if df.empty:
                return None
            
            # Get the most common emotion
            most_common = df['emotion'].mode()
            if not most_common.empty:
                return most_common.iloc[0]
            return None
            
        except Exception as e:
            print(f"Error getting emotion trend: {e}")
            return None
    
    def plot_emotion_trends(self, output_file='emotion_trends.png', days=7):
        try:
            df = self.get_emotion_history(days)
            if df.empty:
                return None
            
            df['date'] = df['timestamp'].dt.date
            emotion_counts = df.groupby(['date', 'emotion']).size().unstack(fill_value=0)
            
            plt.figure(figsize=(10, 5))
            emotion_counts.plot(kind='bar', stacked=True, ax=plt.gca())
            plt.title('Emotion Trends')
            plt.xlabel('Date')
            plt.ylabel('Count')
            plt.legend(title='Emotion', bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.tight_layout()
            plt.savefig(output_file)
            plt.close()
            return output_file
            
        except Exception as e:
            print(f"Error generating emotion trends: {e}")
            return None
