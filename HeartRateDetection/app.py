"""
Heart Rate Detection Flask Application
A production-ready web application for real-time heart rate detection 
using webcam-based retina and facial analysis with remote photoplethysmography (rPPG).
"""

from flask import Flask, render_template, jsonify, request
import cv2
import numpy as np
import os
import threading
import json
from datetime import datetime
from utils.camera import CameraManager
from utils.pulse_detector import PulseDetector
from utils.graph import GraphGenerator


# Initialize Flask app
app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

# Global variables for detection session
camera_manager = None
pulse_detector = None
detection_active = False
detection_thread = None
detection_lock = threading.Lock()
# Current eye ROI (x, y, w, h) in full-frame coordinates — updated by detection thread
current_eye_roi = None

# Configuration
STATIC_CAPTURED_DIR = 'static/captured'
STATIC_GRAPHS_DIR = 'static/graphs'
FPS = 30  # Frames per second


def initialize_directories():
    """Ensure all required directories exist."""
    os.makedirs(STATIC_CAPTURED_DIR, exist_ok=True)
    os.makedirs(STATIC_GRAPHS_DIR, exist_ok=True)


def process_detection_frames():
    """
    Main detection loop that processes frames from the camera.
    Runs in a separate thread when detection is active.
    """
    global detection_active, camera_manager, pulse_detector
    
    global current_eye_roi
    while detection_active:
        try:
            # Get current frame from camera
            frame = camera_manager.get_frame()
            
            if frame is None:
                continue
            
            # First try: detect faces and then eyes inside face ROI
            faces = camera_manager.detect_faces(frame)
            eyes = []
            face_used = None

            if len(faces) > 0:
                pulse_detector.set_face_detected(True)
                # Use the first detected face for speed
                x, y, w, h = faces[0]
                face_used = (x, y, w, h)
                eyes = camera_manager.detect_eyes(frame, face_used)

            else:
                # No face detected — try detecting eyes on the whole frame
                pulse_detector.set_face_detected(False)
                full_roi = (0, 0, frame.shape[1], frame.shape[0])
                eyes = camera_manager.detect_eyes(frame, full_roi)

            # Compute a single bounding box that covers both eyes (or estimate one)
            if len(eyes) > 0:
                pulse_detector.set_eyes_detected(True)

                # eyes are returned relative to the face ROI used; compute offset
                if face_used is not None:
                    fx, fy, fw, fh = face_used
                    eyes_global = [(ex + fx, ey + fy, ew, eh) for (ex, ey, ew, eh) in eyes]
                else:
                    eyes_global = [(ex, ey, ew, eh) for (ex, ey, ew, eh) in eyes]

                # Combine eye rectangles into one ROI
                exs = [e[0] for e in eyes_global]
                eys = [e[1] for e in eyes_global]
                exws = [e[0] + e[2] for e in eyes_global]
                eyhs = [e[1] + e[3] for e in eyes_global]

                x1 = min(exs)
                y1 = min(eys)
                x2 = max(exws)
                y2 = max(eyhs)

                # If only a single eye detected, expand the box to approximate both-eyes area
                if len(eyes_global) == 1:
                    ox, oy, ow, oh = eyes_global[0]
                    cx = ox + ow // 2
                    cy = oy + oh // 2
                    # Use modest expansion for single-eye case so the box stays small
                    est_w = int(max(ow * 2.0, 40))
                    est_h = int(max(oh * 1.8, 30))
                    x1 = max(0, cx - est_w // 2)
                    y1 = max(0, cy - est_h // 2)
                    x2 = min(frame.shape[1], cx + est_w // 2)
                    y2 = min(frame.shape[0], cy + est_h // 2)

                # Add small padding around eyes for stability (kept intentionally small)
                pad_w = int((x2 - x1) * 0.1)
                pad_h = int((y2 - y1) * 0.15)
                x1 = max(0, x1 - pad_w)
                y1 = max(0, y1 - pad_h)
                x2 = min(frame.shape[1], x2 + pad_w)
                y2 = min(frame.shape[0], y2 + pad_h)
                roi_w = max(40, x2 - x1)
                roi_h = max(30, y2 - y1)
                eye_roi = (int(x1), int(y1), int(roi_w), int(roi_h))

                # Update shared current_eye_roi in a thread-safe way
                with detection_lock:
                    current_eye_roi = eye_roi

                # Extract color from eyes-only ROI (user requested eyes-only box)
                eye_color = camera_manager.extract_roi_color(frame, eye_roi)

                # Process color signal
                pulse_detector.process_frame(eye_color)
            else:
                pulse_detector.set_eyes_detected(False)
                with detection_lock:
                    current_eye_roi = None
        
        except Exception as e:
            print(f"Error in detection loop: {e}")
            continue


@app.route('/')
def index():
    """Render the main HTML template."""
    return render_template('index.html')


@app.route('/start_detection', methods=['POST'])
def start_detection():
    """
    Start the heart rate detection process.
    
    Returns:
        JSON response with status
    """
    global detection_active, camera_manager, pulse_detector, detection_thread
    
    with detection_lock:
        if detection_active:
            return jsonify({'success': False, 'message': 'Detection already running'}), 400
        
        try:
            # Initialize managers if not already done
            if camera_manager is None:
                camera_manager = CameraManager(camera_id=0, fps=FPS)
            
            if pulse_detector is None:
                pulse_detector = PulseDetector(fps=FPS)
            
            # Reset pulse detector for new session
            pulse_detector.reset()
            
            # Start camera
            if not camera_manager.start():
                return jsonify({'success': False, 'message': 'Failed to start camera'}), 500
            
            # Start detection thread
            detection_active = True
            detection_thread = threading.Thread(target=process_detection_frames, daemon=True)
            detection_thread.start()
            
            return jsonify({'success': True, 'message': 'Detection started'}), 200
        
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/stop_detection', methods=['POST'])
def stop_detection():
    """
    Stop the heart rate detection process and save results.
    
    Returns:
        JSON response with final results
    """
    global detection_active, camera_manager, pulse_detector, detection_thread
    
    with detection_lock:
        if not detection_active:
            return jsonify({'success': False, 'message': 'Detection not running'}), 400
        
        try:
            # Stop detection
            detection_active = False
            
            # Wait for detection thread to finish
            if detection_thread:
                detection_thread.join(timeout=2)
            
            # Save final user image
            final_frame = camera_manager.get_frame()
            user_image_path = os.path.join(STATIC_CAPTURED_DIR, 'user.jpg')
            
            if final_frame is not None:
                camera_manager.save_frame(final_frame, user_image_path)
            
            # Stop camera
            camera_manager.stop()
            
            # Generate and save graphs
            graph_generator = GraphGenerator()
            time_axis = pulse_detector.get_time_axis()
            bpm_values = pulse_detector.get_bpm_history()
            frequency_values = pulse_detector.get_frequency_history()
            
            bpm_graph_path = os.path.join(STATIC_GRAPHS_DIR, 'heart_rate.png')
            frequency_graph_path = os.path.join(STATIC_GRAPHS_DIR, 'frequency.png')
            
            # Generate graphs only if there's data
            if len(bpm_values) > 0 and len(time_axis) > 0:
                graph_generator.generate_bpm_graph(time_axis, bpm_values, bpm_graph_path)
            
            if len(frequency_values) > 0 and len(time_axis) > 0:
                graph_generator.generate_frequency_graph(time_axis, frequency_values, frequency_graph_path)
            
            # Calculate final averages
            final_avg_bpm = pulse_detector.get_average_bpm()
            final_avg_frequency = pulse_detector.get_average_frequency()
            
            # Prepare response
            response_data = {
                'success': True,
                'message': 'Detection stopped and results saved',
                'final_bpm': round(final_avg_bpm, 2),
                'final_frequency': round(final_avg_frequency, 2),
                'user_image': f'/{user_image_path}?t={datetime.now().timestamp()}',
                'bpm_graph': f'/{bpm_graph_path}?t={datetime.now().timestamp()}',
                'frequency_graph': f'/{frequency_graph_path}?t={datetime.now().timestamp()}',
                'total_frames_processed': pulse_detector.frames_processed
            }
            
            return jsonify(response_data), 200
        
        except Exception as e:
            detection_active = False
            return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/video_feed')
def video_feed():
    """
    Stream video frames from the camera.
    
    Returns:
        Byte stream of JPEG encoded frames
    """
    def generate():
        while detection_active:
            try:
                frame = camera_manager.get_frame()
                
                if frame is None:
                    continue
                
                # Add detection information to frame
                # (Removed face overlay text — only eyes are shown)
                
                if pulse_detector.get_eyes_detected():
                    frame = camera_manager.put_text(
                        frame,
                        "Eyes: DETECTED",
                        (20, 80),
                        font_size=0.8,
                        color=(0, 255, 0)
                    )
                else:
                    frame = camera_manager.put_text(
                        frame,
                        "Eyes: NOT DETECTED",
                        (20, 80),
                        font_size=0.8,
                        color=(0, 0, 255)
                    )

                # Draw the single eyes-only rectangle if available
                try:
                    with detection_lock:
                        roi = current_eye_roi

                    if roi is not None:
                        frame = camera_manager.draw_rectangle(frame, roi, color=(0, 255, 0), thickness=2)
                except Exception:
                    # Non-fatal drawing errors should not break the stream
                    pass
                
                # Add BPM
                frame = camera_manager.put_text(
                    frame,
                    f"BPM: {pulse_detector.get_bpm():.1f}",
                    (20, 120),
                    font_size=0.8,
                    color=(255, 0, 0)
                )
                
                # Add Frequency
                frame = camera_manager.put_text(
                    frame,
                    f"Frequency: {pulse_detector.get_frequency():.2f} Hz",
                    (20, 160),
                    font_size=0.8,
                    color=(255, 0, 0)
                )
                
                # Encode frame to JPEG
                jpeg = camera_manager.encode_frame_to_jpeg(frame)
                
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n'
                       b'Content-Length: ' + str(len(jpeg)).encode() + b'\r\n\r\n' + jpeg + b'\r\n')
            
            except Exception as e:
                print(f"Error in video feed: {e}")
                continue
    
    return app.response_class(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/get_status', methods=['GET'])
def get_status():
    """
    Get current detection status and readings.
    
    Returns:
        JSON response with current status
    """
    if pulse_detector is None:
        return jsonify({
            'detection_active': False,
            'face_detected': False,
            'eyes_detected': False,
            'bpm': 0.0,
            'frequency': 0.0
        }), 200
    
    return jsonify({
        'detection_active': detection_active,
        'face_detected': pulse_detector.get_face_detected(),
        'eyes_detected': pulse_detector.get_eyes_detected(),
        'bpm': round(pulse_detector.get_bpm(), 2),
        'frequency': round(pulse_detector.get_frequency(), 2),
        'frames_processed': pulse_detector.frames_processed
    }), 200


@app.route('/get_graph_data', methods=['GET'])
def get_graph_data():
    """
    Get graph data for live chart updates.
    
    Returns:
        JSON response with graph data
    """
    if pulse_detector is None:
        return jsonify({
            'time_axis': [],
            'bpm_values': [],
            'frequency_values': []
        }), 200
    
    time_axis = pulse_detector.get_time_axis()
    bpm_values = pulse_detector.get_bpm_history()
    frequency_values = pulse_detector.get_frequency_history()
    
    # Limit to last 100 data points for performance
    if len(time_axis) > 100:
        time_axis = time_axis[-100:]
        bpm_values = bpm_values[-100:]
        frequency_values = frequency_values[-100:]
    
    return jsonify({
        'time_axis': time_axis,
        'bpm_values': [round(v, 2) for v in bpm_values],
        'frequency_values': [round(v, 2) for v in frequency_values]
    }), 200


@app.route('/health', methods=['GET'])
def health():
    """
    Health check endpoint.
    
    Returns:
        JSON response indicating app is running
    """
    return jsonify({'status': 'healthy', 'message': 'Heart Rate Detection App is running'}), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Initialize directories
    initialize_directories()
    
    # Run Flask app
    print("=" * 60)
    print("Heart Rate Detection Application Started")
    print("=" * 60)
    print("Open your browser and go to: http://127.0.0.1:5000")
    print("=" * 60)
    
    app.run(debug=True, host='127.0.0.1', port=5000, threaded=True)
