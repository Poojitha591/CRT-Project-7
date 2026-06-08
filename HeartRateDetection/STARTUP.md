# =====================================================
# Heart Rate Detection Application - Quick Start Guide
# =====================================================

## 🚀 QUICK START (3 STEPS)

### STEP 1: Install Dependencies
Open terminal/command prompt in the HeartRateDetection folder and run:

    pip install -r requirements.txt

Wait for all packages to install (this may take a few minutes).


### STEP 2: Start the Application
Run the Flask server:

    python app.py

You should see output like:
    =====================================================
    Heart Rate Detection Application Started
    =====================================================
    Open your browser and go to: http://127.0.0.1:5000
    =====================================================


### STEP 3: Open in Browser
Copy and paste this URL in your web browser:

    http://127.0.0.1:5000

The application should load with a professional medical dashboard.


## 🎯 USING THE APPLICATION

1. CLICK "Start Detection" button
   - Allow camera access when prompted
   - Position your face in front of the camera

2. MONITOR THE READINGS
   - Face Status: Should show "DETECTED" (green)
   - Retina Status: Should show "DETECTED" (green)
   - BPM: Current heart rate in beats per minute
   - Frequency: Pulse frequency in Hz
   - Live charts update continuously

3. CLICK "Stop Detection" to end the session
   - System saves your image and graphs
   - View final results dashboard
   - Download results if needed

4. CLICK "Start New Detection" to run again


## 💡 TIPS FOR BEST RESULTS

✓ Good lighting - preferably natural light
✓ Face centered in camera view
✓ Keep head steady - minimal movement
✓ Stay 30-60cm from camera
✓ Run for 30+ seconds for accurate reading
✓ Keep face visible throughout detection
✓ Clear skin visibility for better detection


## 🔧 TROUBLESHOOTING

### Camera Not Working?
- Check if another app is using the camera
- Give browser permission to access camera
- Restart browser and try again
- Try a different browser (Chrome/Firefox recommended)

### Low Accuracy?
- Improve lighting conditions
- Ensure face is clearly visible
- Keep head still
- Run detection for longer duration

### Port 5000 Already in Use?
Edit app.py, find the last line and change:
    app.run(debug=True, host='127.0.0.1', port=5000)
to:
    app.run(debug=True, host='127.0.0.1', port=5001)

Then visit http://127.0.0.1:5001


## 📁 FILE STRUCTURE

HeartRateDetection/
├── app.py                    ← Main application
├── requirements.txt          ← All dependencies
├── README.md                 ← Full documentation
├── STARTUP.md               ← This file
│
├── utils/
│   ├── camera.py            ← Webcam handling
│   ├── pulse_detector.py    ← Heart rate detection
│   ├── signal_processing.py ← Signal analysis
│   └── graph.py             ← Graph generation
│
├── templates/
│   └── index.html           ← Main web page
│
└── static/
    ├── css/style.css        ← Styling
    ├── js/app.js            ← Frontend logic
    ├── captured/            ← Saved images (auto-created)
    └── graphs/              ← Saved graphs (auto-created)


## 📊 WHAT THE APP DOES

✅ Captures video from your webcam
✅ Detects your face using AI
✅ Detects your eyes (retina)
✅ Analyzes color changes in your eyes
✅ Calculates heart rate (BPM)
✅ Measures pulse frequency (Hz)
✅ Shows live graphs
✅ Saves your image and results


## 🔬 TECHNOLOGY

This app uses:
- Python & Flask (web server)
- OpenCV (face/eye detection)
- NumPy & SciPy (signal processing)
- Matplotlib (graph generation)
- Chart.js (live charts)
- Bootstrap 5 (responsive design)


## ⚠️ IMPORTANT NOTES

1. This app is for educational/research purposes
2. Not a medical device
3. Runs entirely on your computer (no cloud)
4. Requires working webcam
5. Works best in good lighting
6. Experimental accuracy - use for fun!


## 🆘 NEED HELP?

1. Check the README.md file for detailed documentation
2. Look at console output (terminal) for error messages
3. Try a different browser
4. Ensure all dependencies installed: pip list
5. Restart the application


## 📞 SUPPORT

For detailed information about the application, signal processing,
or technical details, please refer to the comprehensive README.md file.

---

Ready to detect heart rate? Start with Step 1 above!
Good luck! 💓
