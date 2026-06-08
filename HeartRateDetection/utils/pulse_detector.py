"""
Pulse Detector Module using Remote Photoplethysmography (rPPG)
Detects heart rate and pulse frequency from video frames using color intensity analysis.
"""

import numpy as np
from collections import deque
from typing import Tuple, Dict, List
from utils.signal_processing import SignalProcessor


class PulseDetector:
    """Detects pulse and heart rate using rPPG technique."""
    
    def __init__(self, fps=30, history_size=300):
        """
        Initialize the pulse detector.
        
        Args:
            fps (int): Frames per second
            history_size (int): Number of frames to keep in history for analysis
        """
        self.fps = fps
        self.history_size = history_size
        self.signal_processor = SignalProcessor(fps=fps, window_size=10)
        
        # Color signal storage
        self.color_history = {
            'R': deque(maxlen=history_size),
            'G': deque(maxlen=history_size),
            'B': deque(maxlen=history_size)
        }
        
        # Processed signal storage
        self.rppg_signal = deque(maxlen=history_size)
        
        # Results storage
        self.bpm_history = deque(maxlen=50)
        self.frequency_history = deque(maxlen=50)
        self.bpm = 0.0
        self.frequency = 0.0
        
        # Face detection tracking
        self.face_detected = False
        self.eyes_detected = False
        self.frames_processed = 0
    
    def process_frame(self, frame_color: Dict[str, float]) -> Tuple[float, float]:
        """
        Process a frame and extract heart rate and frequency.
        
        Args:
            frame_color (dict): Dictionary with 'R', 'G', 'B' color values
            
        Returns:
            tuple: (BPM, Frequency in Hz)
        """
        # Add color data to history
        self.color_history['R'].append(frame_color.get('R', 0))
        self.color_history['G'].append(frame_color.get('G', 0))
        self.color_history['B'].append(frame_color.get('B', 0))
        
        self.frames_processed += 1
        
        # Need minimum frames for reliable detection
        if self.frames_processed < self.fps:
            return 0.0, 0.0
        
        # Extract rPPG signal from color history
        rppg_signal = self.signal_processor.extract_rppg_signal(self.color_history)
        
        if len(rppg_signal) == 0:
            return 0.0, 0.0
        
        # Update stored signal
        for value in rppg_signal[-10:]:  # Add last few values
            self.rppg_signal.append(value)
        
        # Calculate BPM and Frequency
        if len(self.rppg_signal) >= self.fps * 5:  # At least 5 seconds of data
            bpm = self.signal_processor.get_bpm_from_signal(np.array(self.rppg_signal))
            frequency = self.signal_processor.get_frequency_from_signal(np.array(self.rppg_signal))
            
            # Validate results (physiologically reasonable values)
            if 40 <= bpm <= 200:
                self.bpm = bpm
                self.bpm_history.append(bpm)
            else:
                self.bpm = 0.0
            
            if 0.6 <= frequency <= 3.5:
                self.frequency = frequency
                self.frequency_history.append(frequency)
            else:
                self.frequency = 0.0
        
        return self.bpm, self.frequency
    
    def get_average_bpm(self) -> float:
        """
        Get the average BPM from history.
        
        Returns:
            float: Average BPM
        """
        if len(self.bpm_history) == 0:
            return 0.0
        
        return float(np.mean(list(self.bpm_history)))
    
    def get_average_frequency(self) -> float:
        """
        Get the average frequency from history.
        
        Returns:
            float: Average frequency in Hz
        """
        if len(self.frequency_history) == 0:
            return 0.0
        
        return float(np.mean(list(self.frequency_history)))
    
    def get_bpm(self) -> float:
        """
        Get the current BPM.
        
        Returns:
            float: Current BPM
        """
        return self.bpm
    
    def get_frequency(self) -> float:
        """
        Get the current frequency.
        
        Returns:
            float: Current frequency in Hz
        """
        return self.frequency
    
    def set_face_detected(self, detected: bool):
        """
        Set face detection status.
        
        Args:
            detected (bool): Whether a face is detected
        """
        self.face_detected = detected
    
    def set_eyes_detected(self, detected: bool):
        """
        Set eyes detection status.
        
        Args:
            detected (bool): Whether eyes are detected
        """
        self.eyes_detected = detected
    
    def get_face_detected(self) -> bool:
        """
        Get face detection status.
        
        Returns:
            bool: Whether a face is detected
        """
        return self.face_detected
    
    def get_eyes_detected(self) -> bool:
        """
        Get eyes detection status.
        
        Returns:
            bool: Whether eyes are detected
        """
        return self.eyes_detected
    
    def get_bpm_history(self) -> List[float]:
        """
        Get the BPM history.
        
        Returns:
            list: List of BPM values
        """
        return list(self.bpm_history)
    
    def get_frequency_history(self) -> List[float]:
        """
        Get the frequency history.
        
        Returns:
            list: List of frequency values
        """
        return list(self.frequency_history)
    
    def get_time_axis(self) -> List[float]:
        """
        Get time axis for the current data (in seconds).
        
        Returns:
            list: List of time values
        """
        num_samples = len(self.bpm_history)
        if num_samples == 0:
            return []
        
        time_step = 1.0 / self.fps
        return [i * time_step for i in range(num_samples)]
    
    def reset(self):
        """Reset all detectors and histories."""
        self.color_history['R'].clear()
        self.color_history['G'].clear()
        self.color_history['B'].clear()
        self.rppg_signal.clear()
        self.bpm_history.clear()
        self.frequency_history.clear()
        self.bpm = 0.0
        self.frequency = 0.0
        self.face_detected = False
        self.eyes_detected = False
        self.frames_processed = 0
