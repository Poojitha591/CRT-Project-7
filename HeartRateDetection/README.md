# Heart Rate Detection Using Retina Analysis

A production-ready Flask web application for real-time heart rate detection using webcam-based retina and facial analysis with remote photoplethysmography (rPPG).

## 📋 Project Overview

This application detects heart rate (BPM) and pulse frequency (Hz) in real-time by analyzing color intensity changes in the eye region of live webcam video. It uses advanced signal processing techniques to extract cardiovascular signals from video frames.

### Key Features

✅ **Real-time Detection**
- Live webcam feed with detection overlay
- Face detection using Haar Cascade
- Eye detection within face region
- Continuous heart rate calculation

✅ **Live Visualization**
- Real-time BPM chart (Heart Rate vs Time)
- Real-time Frequency chart (Hz vs Time)
- Live status indicators for face/eye detection
- Professional medical dashboard design

✅ **Results Dashboard**
- Captured user image
- Final average heart rate (BPM)
- Final average frequency (Hz)
- Saved graphs and metrics
- Download results option

✅ **Professional UI**
- Responsive Bootstrap 5 design
- Modern medical dashboard aesthetic
- Real-time metric cards
- Smooth animations and transitions

## 🏗️ Project Structure

```
HeartRateDetection/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
│
├── utils/
│   ├── __init__.py                # Utils package init
│   ├── camera.py                  # Webcam management & OpenCV operations
│   ├── signal_processing.py       # Signal processing using NumPy/SciPy
│   ├── pulse_detector.py          # Heart rate detection logic (rPPG)
│   └── graph.py                   # Graph generation using Matplotlib
│
├── templates/
│   └── index.html                 # Main HTML template
│
└── static/
    ├── css/
    │   └── style.css              # Professional medical dashboard styling
    ├── js/
    │   └── app.js                 # Frontend JavaScript logic
    ├── captured/                  # Directory for saved user images
    └── graphs/                    # Directory for saved graphs
```

## 📦 Dependencies

All dependencies are listed in `requirements.txt`:

- **Flask 2.3.3** - Web framework
- **opencv-python 4.8.1.78** - Computer vision and face detection
- **numpy 1.24.3** - Numerical computing
- **scipy 1.11.2** - Signal processing (FFT, filtering)
- **matplotlib 3.7.2** - Graph generation
- **Pillow 10.0.0** - Image processing
- **Werkzeug 2.3.7** - WSGI utilities

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- Webcam device
- Windows, macOS, or Linux

### Step 1: Navigate to Project Directory

```bash
cd HeartRateDetection
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

If you encounter any issues with opencv-python, try:

```bash
pip install --upgrade pip
pip install opencv-python
```

### Step 3: Run the Application

```bash
python app.py
```

### Step 4: Open in Browser

Navigate to:
```
http://127.0.0.1:5000
```

## 🎯 How to Use

### Start Detection

1. Click the **"Start Detection"** button
2. Allow browser access to your webcam when prompted
3. Position your face in front of the camera
4. Keep your face steady and well-lit

### Monitoring Detection

- **Face Status**: Shows "DETECTED" (green) when a face is recognized
- **Retina Status**: Shows "DETECTED" (green) when eyes are found
- **BPM Card**: Displays current heart rate in beats per minute
- **Frequency Card**: Displays pulse frequency in Hz
- **Live Charts**: Update continuously with new readings

### Stop Detection & View Results

1. Click the **"Stop Detection"** button
2. The system automatically:
   - Saves your captured image
   - Generates heart rate and frequency graphs
   - Calculates final averages
   - Displays the results dashboard

3. View:
   - Your captured image
   - Final BPM and Frequency values
   - Saved graphs with trend lines
   - Total frames processed

4. Optionally **download** the results or **start a new detection**

## 🔧 Technical Details

### Remote Photoplethysmography (rPPG)

The application uses rPPG principles to detect heart rate:

1. **Color Extraction**: Analyzes changes in color intensity in the eye and forehead regions
2. **Signal Processing**: Applies bandpass filtering (0.7-3.5 Hz) to isolate heart-rate-related signals
3. **Frequency Analysis**: Uses FFT to find the dominant frequency
4. **BPM Calculation**: Converts frequency (Hz) to BPM (frequency × 60)

### Signal Processing Pipeline

```
Raw Frame → Extract Color → Apply Bandpass Filter → FFT Analysis → BPM/Frequency
```

**Bandpass Filter**: Designed to accept only frequencies corresponding to physiological heart rates (40-210 BPM)

**FFT Analysis**: Identifies the dominant frequency component in the processed signal

### Face Detection

Uses OpenCV's Haar Cascade classifiers:
- `haarcascade_frontalface_default.xml` - Face detection
- `haarcascade_eye.xml` - Eye detection within face region

## 📊 API Endpoints

### POST `/start_detection`
Starts the heart rate detection process

**Response:**
```json
{
  "success": true,
  "message": "Detection started"
}
```

### POST `/stop_detection`
Stops detection and returns final results

**Response:**
```json
{
  "success": true,
  "final_bpm": 72.5,
  "final_frequency": 1.21,
  "user_image": "/static/captured/user.jpg",
  "bpm_graph": "/static/graphs/heart_rate.png",
  "frequency_graph": "/static/graphs/frequency.png",
  "total_frames_processed": 450
}
```

### GET `/get_status`
Gets current detection status and readings

**Response:**
```json
{
  "detection_active": true,
  "face_detected": true,
  "eyes_detected": true,
  "bpm": 72.5,
  "frequency": 1.21,
  "frames_processed": 450
}
```

### GET `/get_graph_data`
Gets data for live chart updates

**Response:**
```json
{
  "time_axis": [0.0, 0.033, 0.067, ...],
  "bpm_values": [0.0, 0.0, 65.2, 70.1, ...],
  "frequency_values": [0.0, 0.0, 1.09, 1.17, ...]
}
```

### GET `/video_feed`
Streams MJPEG video from the camera

### GET `/health`
Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "message": "Heart Rate Detection App is running"
}
```

## 🧵 Threading & Performance

### Thread-Safe Operations

- **CameraManager**: Thread-safe frame buffering using locks
- **PulseDetector**: Maintains separate histories for color, rPPG signal, and results
- **Flask**: Multi-threaded mode enabled for handling concurrent requests

### Update Frequencies

- **Status Updates**: 500ms (get_status endpoint)
- **Graph Updates**: 2000ms (get_graph_data endpoint)
- **Video Stream**: Continuous (video_feed endpoint)
- **Detection Loop**: Real-time (separate thread)

## ⚙️ File Descriptions

### app.py
Main Flask application with routes and detection logic:
- Route handlers for starting/stopping detection
- Video streaming endpoint
- Status and graph data endpoints
- Thread management for detection process

### utils/camera.py
Manages webcam access and frame processing:
- Thread-safe frame capture using buffering
- Face and eye detection using Haar Cascades
- ROI (Region of Interest) color extraction
- Frame encoding for web streaming
- Image saving functionality

### utils/signal_processing.py
Signal processing for rPPG analysis:
- Bandpass Butterworth filtering
- FFT-based frequency analysis
- Signal normalization
- rPPG signal extraction from color changes

### utils/pulse_detector.py
Heart rate detection algorithm:
- Color signal history tracking
- BPM and frequency calculation
- Detection status management
- Historical data storage for graphs

### utils/graph.py
Graph generation and visualization:
- BPM vs Time graphs
- Frequency vs Time graphs
- Combined graphs with averages
- Professional Matplotlib styling

### templates/index.html
Professional medical dashboard UI:
- Bootstrap 5 responsive layout
- Live video preview section
- Control buttons (Start/Stop)
- Status indicator cards
- Real-time metric displays
- Chart.js live graphs
- Results dashboard

### static/css/style.css
Professional medical dashboard styling:
- Responsive grid layout
- Modern card designs
- Smooth animations
- Color-coded status indicators
- Mobile-friendly media queries

### static/js/app.js
Frontend application logic:
- Chart.js initialization and updates
- API communication
- Video stream management
- Status polling and updates
- Results display
- Download functionality

## 📈 Normal Heart Rate Ranges

- **Resting Heart Rate**: 60-100 BPM
- **Athletes**: 40-60 BPM
- **Exercise**: 120-160+ BPM
- **Abnormal**: <40 BPM (Bradycardia) or >100 BPM resting (Tachycardia)

**Note**: This application is for educational/research purposes. For medical diagnosis, consult a healthcare professional.

## 🐛 Troubleshooting

### Camera Not Accessible

```
Error: Cannot access the camera
```

**Solution:**
1. Check webcam permissions in OS settings
2. Ensure no other application is using the camera
3. Try restarting the browser
4. Check if the camera works with other applications

### Low Detection Accuracy

**Causes:**
- Poor lighting conditions
- Face not clearly visible
- Too much movement
- Camera resolution too low

**Solutions:**
1. Improve lighting (preferably natural light)
2. Keep face steady and centered
3. Ensure minimum 2-3 seconds for stable reading
4. Move closer to camera for better face detection

### Performance Issues

**Solution:**
1. Close other applications
2. Reduce browser zoom level
3. Check CPU/memory usage
4. Use Chrome/Firefox for better performance

### Port Already in Use

```
Error: Port 5000 is already in use
```

**Solution:**
Edit `app.py` and change the port:
```python
app.run(debug=True, host='127.0.0.1', port=5001)
```

## 🔐 Security Notes

- Application runs locally on `http://127.0.0.1:5000`
- Camera data is processed locally, not sent to external servers
- Captured images stored in `static/captured/` directory
- No personal data is logged or transmitted

## 📝 Comments & Documentation

All source code includes comprehensive comments:
- Function docstrings with parameter descriptions
- Inline comments for complex logic
- Error messages for debugging
- Print statements for progress tracking

## 🎓 Educational Value

This project demonstrates:
- Flask web application development
- Real-time video processing with OpenCV
- Signal processing with NumPy/SciPy
- Web-based data visualization with Chart.js
- Multi-threading and thread-safe operations
- REST API design
- Responsive web design with Bootstrap
- Frontend-backend communication with AJAX

## 📄 License & Credits

This application was developed as a complete production-ready solution for heart rate detection using webcam analysis.

### Technologies Used

- **Python** - Backend language
- **Flask** - Web framework
- **OpenCV** - Computer vision
- **NumPy/SciPy** - Scientific computing
- **Matplotlib** - Data visualization
- **Chart.js** - Interactive charts
- **Bootstrap 5** - Responsive design
- **HTML5/CSS3/JavaScript** - Frontend

## ✨ Features Highlights

✅ Real-time detection with live preview
✅ Dual graph visualization (BPM & Frequency)
✅ Professional medical dashboard design
✅ Responsive and mobile-friendly UI
✅ Accurate face and eye detection
✅ Advanced signal processing with FFT
✅ Saved results with graphs
✅ Download functionality
✅ Error handling and validation
✅ Thread-safe operations
✅ RESTful API endpoints
✅ Comprehensive documentation

## 🔍 Next Steps

To extend this application:

1. Add database support for storing historical data
2. Implement user accounts and authentication
3. Add export to CSV/PDF functionality
4. Integrate with health monitoring APIs
5. Add machine learning for improved accuracy
6. Implement cloud storage for results
7. Create mobile app version
8. Add statistical analysis features

---

**Enjoy using Heart Rate Detection! For questions or issues, refer to the documentation above or check the console logs for debugging information.**
