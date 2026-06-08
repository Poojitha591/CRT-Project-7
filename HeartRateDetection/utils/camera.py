"""
Camera Module for Real-time Video Capture
Handles webcam access with thread-safe operations and frame processing.
"""

import cv2
import numpy as np
import threading
from collections import deque
from typing import Optional, Tuple


class CameraManager:
    """Manages webcam access and frame capture in a thread-safe manner."""
    
    def __init__(self, camera_id=0, fps=30, frame_buffer_size=300):
        """
        Initialize the camera manager.
        
        Args:
            camera_id (int): ID of the camera to use (0 for default webcam)
            fps (int): Target frames per second
            frame_buffer_size (int): Maximum frames to store in buffer
        """
        self.camera_id = camera_id
        self.fps = fps
        self.frame_buffer_size = frame_buffer_size
        
        # Thread-safe components
        self.lock = threading.Lock()
        self.frame_buffer = deque(maxlen=frame_buffer_size)
        self.current_frame = None
        self.is_running = False
        self.capture_thread = None
        
        # Camera object
        self.cap = None
        
        # Face cascade classifier for detection
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Eye cascade classifier for detection
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
    
    def start(self) -> bool:
        """
        Start the camera capture thread.
        
        Returns:
            bool: True if successfully started, False otherwise
        """
        if self.is_running:
            return False
        
        try:
            # Initialize the camera
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if not self.cap.isOpened():
                print("Error: Cannot access the camera")
                return False
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Start the capture thread
            self.is_running = True
            self.capture_thread = threading.Thread(target=self._capture_frames, daemon=True)
            self.capture_thread.start()
            
            return True
        except Exception as e:
            print(f"Error starting camera: {e}")
            return False
    
    def stop(self):
        """Stop the camera capture thread and release resources."""
        self.is_running = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        
        if self.cap:
            self.cap.release()
        
        with self.lock:
            self.frame_buffer.clear()
            self.current_frame = None
    
    def _capture_frames(self):
        """Capture frames from the camera continuously (runs in separate thread)."""
        while self.is_running:
            try:
                ret, frame = self.cap.read()
                
                if not ret:
                    continue
                
                # Flip the frame horizontally for a mirror effect
                frame = cv2.flip(frame, 1)
                
                with self.lock:
                    self.current_frame = frame.copy()
                    self.frame_buffer.append(frame.copy())
            
            except Exception as e:
                print(f"Error capturing frame: {e}")
                continue
    
    def get_frame(self) -> Optional[np.ndarray]:
        """
        Get the current frame from the camera.
        
        Returns:
            np.ndarray or None: Current frame or None if not available
        """
        with self.lock:
            return self.current_frame.copy() if self.current_frame is not None else None
    
    def get_frames_buffer(self) -> list:
        """
        Get all frames currently in the buffer.
        
        Returns:
            list: List of frames
        """
        with self.lock:
            return list(self.frame_buffer)
    
    def detect_faces(self, frame: np.ndarray) -> list:
        """
        Detect faces in a frame using Haar Cascade.
        
        Args:
            frame (np.ndarray): Input frame
            
        Returns:
            list: List of detected face rectangles (x, y, w, h)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5, minSize=(30, 30))
        return list(faces)
    
    def detect_eyes(self, frame: np.ndarray, face_roi: Tuple[int, int, int, int]) -> list:
        """
        Detect eyes within a face region.
        
        Args:
            frame (np.ndarray): Input frame
            face_roi (tuple): Face region (x, y, w, h)
            
        Returns:
            list: List of detected eye rectangles (x, y, w, h)
        """
        x, y, w, h = face_roi
        face_region = frame[y:y+h, x:x+w]
        gray_face = cv2.cvtColor(face_region, cv2.COLOR_BGR2GRAY)
        
        eyes = self.eye_cascade.detectMultiScale(gray_face, 1.1, 4, minSize=(15, 15))
        return list(eyes)
    
    def extract_roi_color(self, frame: np.ndarray, roi: Tuple[int, int, int, int]) -> dict:
        """
        Extract average color intensity from a region of interest.
        
        Args:
            frame (np.ndarray): Input frame (BGR format)
            roi (tuple): Region of interest (x, y, w, h)
            
        Returns:
            dict: Dictionary with 'R', 'G', 'B' average values
        """
        x, y, w, h = roi
        
        # Ensure coordinates are within bounds
        x = max(0, x)
        y = max(0, y)
        w = min(w, frame.shape[1] - x)
        h = min(h, frame.shape[0] - y)
        
        roi_region = frame[y:y+h, x:x+w]
        
        if roi_region.size == 0:
            return {'B': 0, 'G': 0, 'R': 0}
        
        # Split channels (OpenCV uses BGR)
        b_avg = np.mean(roi_region[:, :, 0])
        g_avg = np.mean(roi_region[:, :, 1])
        r_avg = np.mean(roi_region[:, :, 2])
        
        return {
            'B': b_avg,
            'G': g_avg,
            'R': r_avg
        }
    
    def draw_rectangle(self, frame: np.ndarray, roi: Tuple[int, int, int, int], 
                      color: Tuple[int, int, int] = (0, 255, 0), thickness: int = 2) -> np.ndarray:
        """
        Draw a rectangle on the frame.
        
        Args:
            frame (np.ndarray): Input frame
            roi (tuple): Region of interest (x, y, w, h)
            color (tuple): RGB color
            thickness (int): Line thickness
            
        Returns:
            np.ndarray: Frame with rectangle drawn
        """
        x, y, w, h = roi
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, thickness)
        return frame
    
    def put_text(self, frame: np.ndarray, text: str, position: Tuple[int, int],
                font_size: float = 0.7, color: Tuple[int, int, int] = (255, 255, 255),
                thickness: int = 2) -> np.ndarray:
        """
        Put text on the frame.
        
        Args:
            frame (np.ndarray): Input frame
            text (str): Text to display
            position (tuple): Position (x, y)
            font_size (float): Font size
            color (tuple): BGR color
            thickness (int): Text thickness
            
        Returns:
            np.ndarray: Frame with text
        """
        cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX, 
                   font_size, color, thickness)
        return frame
    
    def encode_frame_to_jpeg(self, frame: np.ndarray) -> bytes:
        """
        Encode a frame to JPEG bytes for streaming.
        
        Args:
            frame (np.ndarray): Input frame
            
        Returns:
            bytes: JPEG encoded frame
        """
        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()
    
    def save_frame(self, frame: np.ndarray, filepath: str) -> bool:
        """
        Save a frame to a file.
        
        Args:
            frame (np.ndarray): Input frame
            filepath (str): Path to save the image
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cv2.imwrite(filepath, frame)
            return True
        except Exception as e:
            print(f"Error saving frame: {e}")
            return False
