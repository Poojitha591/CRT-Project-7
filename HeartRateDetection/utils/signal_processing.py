"""
Signal Processing Module for Heart Rate Detection
Performs signal processing on the rPPG (remote Photoplethysmography) signal
to extract heart rate and frequency information.
"""

import numpy as np
from scipy import signal
from scipy.fft import fft, fftfreq
from scipy.signal import butter, filtfilt


class SignalProcessor:
    """Process rPPG signals to extract heart rate and frequency information."""
    
    def __init__(self, fps=30, window_size=30):
        """
        Initialize the signal processor.
        
        Args:
            fps (int): Frames per second of the video
            window_size (int): Window size in seconds for processing
        """
        self.fps = fps
        self.window_size = window_size
        self.window_samples = fps * window_size
        
    def get_bpm_from_signal(self, signal_data):
        """
        Extract BPM (beats per minute) from rPPG signal.
        
        Args:
            signal_data (np.array): Raw rPPG signal data
            
        Returns:
            float: BPM value
        """
        if len(signal_data) < self.window_samples:
            return 0.0
        
        # Use the last window of data
        windowed_signal = signal_data[-self.window_samples:]
        
        # Apply bandpass filter (0.7 Hz to 3.5 Hz corresponds to 42-210 BPM)
        filtered_signal = self.bandpass_filter(windowed_signal, low_freq=0.7, high_freq=3.5)
        
        # Get frequency with highest power
        frequency = self.get_dominant_frequency(filtered_signal)
        
        # Convert frequency (Hz) to BPM
        bpm = frequency * 60.0
        
        return bpm
    
    def get_frequency_from_signal(self, signal_data):
        """
        Extract frequency (Hz) from rPPG signal.
        
        Args:
            signal_data (np.array): Raw rPPG signal data
            
        Returns:
            float: Frequency in Hz
        """
        if len(signal_data) < self.window_samples:
            return 0.0
        
        # Use the last window of data
        windowed_signal = signal_data[-self.window_samples:]
        
        # Apply bandpass filter
        filtered_signal = self.bandpass_filter(windowed_signal, low_freq=0.7, high_freq=3.5)
        
        # Get frequency with highest power
        frequency = self.get_dominant_frequency(filtered_signal)
        
        return frequency
    
    def bandpass_filter(self, signal_data, low_freq=0.7, high_freq=3.5, order=4):
        """
        Apply a bandpass Butterworth filter to the signal.
        
        Args:
            signal_data (np.array): Input signal
            low_freq (float): Low frequency cutoff in Hz
            high_freq (float): High frequency cutoff in Hz
            order (int): Filter order
            
        Returns:
            np.array: Filtered signal
        """
        # Nyquist frequency
        nyquist_freq = self.fps / 2.0
        
        # Normalize frequencies
        low = low_freq / nyquist_freq
        high = high_freq / nyquist_freq
        
        # Ensure frequencies are valid
        low = max(0.001, min(low, 0.999))
        high = max(0.001, min(high, 0.999))
        
        if low >= high:
            high = low + 0.01
        
        try:
            # Design the filter
            b, a = butter(order, [low, high], btype='band')
            
            # Apply forward-backward filter to preserve phase
            filtered = filtfilt(b, a, signal_data)
            
            return filtered
        except Exception as e:
            print(f"Error in bandpass filter: {e}")
            return signal_data
    
    def get_dominant_frequency(self, signal_data, low_freq=0.7, high_freq=3.5):
        """
        Extract the dominant frequency from a signal using FFT.
        
        Args:
            signal_data (np.array): Input signal
            low_freq (float): Low frequency limit for search in Hz
            high_freq (float): High frequency limit for search in Hz
            
        Returns:
            float: Dominant frequency in Hz
        """
        if len(signal_data) < 2:
            return 0.0
        
        # Apply Hanning window to reduce spectral leakage
        windowed_signal = signal_data * np.hanning(len(signal_data))
        
        # Compute FFT
        fft_values = np.abs(fft(windowed_signal))
        frequencies = fftfreq(len(windowed_signal), 1.0 / self.fps)
        
        # Get only positive frequencies
        positive_freq_idx = frequencies > 0
        frequencies = frequencies[positive_freq_idx]
        fft_values = fft_values[positive_freq_idx]
        
        # Filter to the valid range
        valid_range = (frequencies >= low_freq) & (frequencies <= high_freq)
        
        if not np.any(valid_range):
            return 0.0
        
        valid_frequencies = frequencies[valid_range]
        valid_fft_values = fft_values[valid_range]
        
        # Find the frequency with maximum power
        max_idx = np.argmax(valid_fft_values)
        dominant_frequency = valid_frequencies[max_idx]
        
        return dominant_frequency
    
    def normalize_signal(self, signal_data):
        """
        Normalize the signal to zero mean and unit variance.
        
        Args:
            signal_data (np.array): Input signal
            
        Returns:
            np.array: Normalized signal
        """
        if len(signal_data) == 0:
            return signal_data
        
        mean = np.mean(signal_data)
        std = np.std(signal_data)
        
        if std == 0:
            return signal_data - mean
        
        return (signal_data - mean) / std
    
    def extract_rppg_signal(self, color_signal):
        """
        Extract rPPG signal from color intensity changes.
        
        Args:
            color_signal (dict): Dictionary with 'R', 'G', 'B' keys containing color channel data
            
        Returns:
            np.array: rPPG signal
        """
        # Use green channel primarily (most sensitive to blood flow)
        if 'G' in color_signal and len(color_signal['G']) > 0:
            # Use the difference from mean for better signal
            green_signal = np.array(color_signal['G'])
            green_normalized = self.normalize_signal(green_signal)
            return green_normalized
        elif 'R' in color_signal and len(color_signal['R']) > 0:
            red_signal = np.array(color_signal['R'])
            red_normalized = self.normalize_signal(red_signal)
            return red_normalized
        else:
            return np.array([])
