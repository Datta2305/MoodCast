import io
import logging
from typing import Tuple

import librosa
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioEmotionDetector:
    """
    Lightweight, heuristic-based audio emotion detector.

    This is NOT a production-grade SER model – it uses simple acoustic features
    (energy, spectral centroid, zero‑crossing rate) to map a short voice
    recording to one of the existing emotion labels used in the app.
    """

    def __init__(self):
        # Keep emotion labels consistent with visual model / app
        self.emotions = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']

    def _extract_features(self, y: np.ndarray, sr: int) -> dict:
        """Extract simple acoustic features from the audio signal."""
        # Ensure we have some non‑zero audio
        if y is None or len(y) == 0:
            return {}

        # Root-mean-square (energy)
        rms = librosa.feature.rms(y=y).mean()

        # Spectral centroid (brightness)
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr).mean()

        # Zero-crossing rate (roughly related to noisiness / fricatives)
        zcr = librosa.feature.zero_crossing_rate(y).mean()

        # Tempo estimate (very rough proxy for speech speed)
        try:
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        except Exception:
            tempo = 0.0

        return {
            "rms": float(rms),
            "centroid": float(centroid),
            "zcr": float(zcr),
            "tempo": float(tempo),
        }

    def _heuristic_mapping(self, feats: dict) -> Tuple[str, float]:
        """
        Map simple acoustic features to an emotion + confidence.

        This is intentionally simple and "fun" – just to drive the rest of
        the app (recommendations, wellness tips) without requiring a heavy
        pretrained SER model.
        """
        if not feats:
            return "neutral", 0.5

        rms = feats["rms"]
        centroid = feats["centroid"]
        zcr = feats["zcr"]
        tempo = feats["tempo"]

        # Normalise rough scales to make thresholds easier to think about
        # These constants are loosely tuned for typical 16k‑44.1k Hz voice clips.
        loud = rms > 0.08
        quiet = rms < 0.035

        bright = centroid > 2000
        dark = centroid < 1500

        noisy = zcr > 0.1
        calm = zcr < 0.06

        fast = tempo > 120
        slow = tempo < 80 and tempo > 0

        # Very rough rules – order matters.
        if loud and bright and (noisy or fast):
            # High energy, bright, noisy/fast speech – excited / possibly angry
            emotion = "angry" if noisy else "surprise"
            confidence = 0.75
        elif loud and bright and not noisy:
            # Bright and energetic but not harsh – happy
            emotion = "happy"
            confidence = 0.8
        elif quiet and dark and (calm or slow):
            # Low energy, darker spectrum – sad
            emotion = "sad"
            confidence = 0.8
        elif quiet and not calm and dark:
            # Quiet but with some instability – fear / anxiety
            emotion = "fear"
            confidence = 0.7
        elif dark and noisy:
            # Rough / tense tone
            emotion = "disgust"
            confidence = 0.65
        elif bright and calm and not loud:
            # Soft, clear, relatively bright – neutral to slightly positive
            emotion = "neutral"
            confidence = 0.7
        else:
            # Fallback neutral
            emotion = "neutral"
            confidence = 0.6

        return emotion, confidence

    def detect_emotion_from_bytes(self, audio_bytes: bytes) -> Tuple[str, float]:
        """
        Detect emotion from a short voice recording given as raw bytes.

        Strategy:
        - Load audio and trim leading/trailing silence.
        - Split into 0.75–1.5s windows.
        - Classify each window with heuristic mapping.
        - Return the majority emotion and confidence based on agreement between windows.

        Returns:
            (emotion_label, confidence_score)
        """
        try:
            if not audio_bytes:
                return "neutral", 0.5

            # Let librosa + soundfile handle format detection from an in‑memory buffer
            audio_buffer = io.BytesIO(audio_bytes)
            y, sr = librosa.load(audio_buffer, sr=None, mono=True)

            # Trim leading / trailing silence once at clip level
            y, _ = librosa.effects.trim(y, top_db=30)
            if len(y) == 0:
                return "neutral", 0.5

            # Split into overlapping windows for more stable predictions
            win_duration = 1.0  # seconds
            hop_duration = 0.5  # seconds
            win_length = int(win_duration * sr)
            hop_length = int(hop_duration * sr)

            emotions = []
            feats_list = []

            for start in range(0, max(len(y) - win_length, 0) + 1, hop_length):
                end = start + win_length
                segment = y[start:end]
                if len(segment) < int(0.75 * win_length):
                    # Skip very short tail segments
                    continue

                feats = self._extract_features(segment, sr)
                if not feats:
                    continue
                feats_list.append(feats)
                emo, conf = self._heuristic_mapping(feats)
                emotions.append((emo, conf))

            if not emotions:
                # Fallback: classify whole clip once
                feats = self._extract_features(y, sr)
                emo, conf = self._heuristic_mapping(feats)
                logger.info(
                    "Audio emotion detection (single-window): emotion=%s, confidence=%.2f, feats=%s",
                    emo,
                    conf,
                    feats,
                )
                return emo, conf

            # Majority vote with confidence averaged over windows for the winner
            votes = {}
            for emo, conf in emotions:
                if emo not in votes:
                    votes[emo] = {"count": 0, "conf_sum": 0.0}
                votes[emo]["count"] += 1
                votes[emo]["conf_sum"] += conf

            # Pick emotion with max count; break ties by higher mean confidence
            best_emo = None
            best_count = -1
            best_mean_conf = -1.0
            total_windows = sum(v["count"] for v in votes.values())

            for emo, stats in votes.items():
                count = stats["count"]
                mean_conf = stats["conf_sum"] / max(count, 1)
                if (
                    count > best_count
                    or (count == best_count and mean_conf > best_mean_conf)
                ):
                    best_emo = emo
                    best_count = count
                    best_mean_conf = mean_conf

            # Boost confidence if windows agree strongly
            agreement = best_count / max(total_windows, 1)
            final_conf = min(1.0, best_mean_conf * (0.7 + 0.3 * agreement))

            logger.info(
                "Audio emotion detection (multi-window): emotion=%s, confidence=%.2f, agreement=%.2f, windows=%d",
                best_emo,
                final_conf,
                agreement,
                total_windows,
            )
            return best_emo, final_conf

        except Exception as e:
            logger.error(f"Error in audio emotion detection: {e}", exc_info=True)
            return "neutral", 0.5


