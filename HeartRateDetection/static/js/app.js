/**
 * Heart Rate Detection Application
 * Frontend JavaScript for real-time updates and chart management
 */

// Global variables
let detectionActive = false;
let bpmChart = null;
let frequencyChart = null;
let statusUpdateInterval = null;
let graphUpdateInterval = null;
let videoFeedSource = null;

// Chart update frequency (milliseconds)
const STATUS_UPDATE_INTERVAL = 500;
const GRAPH_UPDATE_INTERVAL = 2000;

/**
 * Initialize charts on page load
 */
document.addEventListener('DOMContentLoaded', function() {
    initializeBPMChart();
    initializeFrequencyChart();
    setupEventListeners();
});

/**
 * Initialize the BPM Chart using Chart.js
 */
function initializeBPMChart() {
    const ctx = document.getElementById('bpmChart');
    if (!ctx) return;

    bpmChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Heart Rate (BPM)',
                data: [],
                borderColor: '#FF6B6B',
                backgroundColor: 'rgba(255, 107, 107, 0.1)',
                borderWidth: 3,
                pointBackgroundColor: '#FF6B6B',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: true,
                cubicInterpolationMode: 'monotone'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        font: { size: 12, weight: 'bold' },
                        padding: 15,
                        color: '#333'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleFont: { size: 13, weight: 'bold' },
                    bodyFont: { size: 12 },
                    padding: 12,
                    displayColors: true,
                    borderColor: '#FF6B6B',
                    borderWidth: 2
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    min: 40,
                    max: 200,
                    ticks: {
                        color: '#6c757d',
                        font: { size: 11 },
                        stepSize: 20
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)',
                        drawBorder: false
                    }
                },
                x: {
                    ticks: {
                        color: '#6c757d',
                        font: { size: 11 }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)',
                        drawBorder: false
                    }
                }
            }
        }
    });
}

/**
 * Initialize the Frequency Chart using Chart.js
 */
function initializeFrequencyChart() {
    const ctx = document.getElementById('frequencyChart');
    if (!ctx) return;

    frequencyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Frequency (Hz)',
                data: [],
                borderColor: '#4ECDC4',
                backgroundColor: 'rgba(78, 205, 196, 0.1)',
                borderWidth: 3,
                pointBackgroundColor: '#4ECDC4',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
                tension: 0.4,
                fill: true,
                cubicInterpolationMode: 'monotone'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        font: { size: 12, weight: 'bold' },
                        padding: 15,
                        color: '#333'
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(0, 0, 0, 0.8)',
                    titleFont: { size: 13, weight: 'bold' },
                    bodyFont: { size: 12 },
                    padding: 12,
                    displayColors: true,
                    borderColor: '#4ECDC4',
                    borderWidth: 2
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    min: 0.5,
                    max: 3.5,
                    ticks: {
                        color: '#6c757d',
                        font: { size: 11 },
                        stepSize: 0.5
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)',
                        drawBorder: false
                    }
                },
                x: {
                    ticks: {
                        color: '#6c757d',
                        font: { size: 11 }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)',
                        drawBorder: false
                    }
                }
            }
        }
    });
}

/**
 * Setup event listeners for page elements
 */
function setupEventListeners() {
    // These will be called by onclick handlers on buttons
    // No additional setup needed here
}

/**
 * Start heart rate detection
 */
function startDetection() {
    // Disable start button and enable stop button
    document.getElementById('startBtn').disabled = true;
    document.getElementById('stopBtn').disabled = false;

    // Show video feed and hide placeholder
    showVideoFeed();

    // Reset charts
    resetCharts();

    // Make API call to start detection
    fetch('/start_detection', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => {
        if (response.ok) {
            detectionActive = true;
            console.log('Detection started successfully');

            // Start video stream
            startVideoStream();

            // Start status updates
            startStatusUpdates();

            // Start graph updates
            startGraphUpdates();
        } else {
            console.error('Failed to start detection');
            alert('Failed to start detection. Please try again.');
            document.getElementById('startBtn').disabled = false;
            document.getElementById('stopBtn').disabled = true;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error starting detection: ' + error.message);
        document.getElementById('startBtn').disabled = false;
        document.getElementById('stopBtn').disabled = true;
    });
}

/**
 * Stop heart rate detection
 */
function stopDetection() {
    // Disable stop button
    document.getElementById('stopBtn').disabled = true;

    // Stop intervals
    if (statusUpdateInterval) clearInterval(statusUpdateInterval);
    if (graphUpdateInterval) clearInterval(graphUpdateInterval);

    // Stop video stream
    stopVideoStream();

    // Make API call to stop detection
    fetch('/stop_detection', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            detectionActive = false;
            console.log('Detection stopped successfully');

            // Display final results
            displayFinalResults(data);

            // Show results section
            document.getElementById('resultsSection').style.display = 'block';

            // Hide video feed
            hideVideoFeed();
        } else {
            alert('Error: ' + data.message);
            document.getElementById('startBtn').disabled = false;
            document.getElementById('stopBtn').disabled = false;
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error stopping detection: ' + error.message);
        document.getElementById('startBtn').disabled = false;
        document.getElementById('stopBtn').disabled = false;
    });
}

/**
 * Start streaming video from the server
 */
function startVideoStream() {
    const videoFeed = document.getElementById('videoFeed');
    videoFeed.src = '/video_feed';
    videoFeed.onload = function() {
        console.log('Video stream started');
    };
}

/**
 * Stop video stream
 */
function stopVideoStream() {
    const videoFeed = document.getElementById('videoFeed');
    videoFeed.src = '';
}

/**
 * Show video feed and hide placeholder
 */
function showVideoFeed() {
    document.getElementById('videoFeed').style.display = 'block';
    document.getElementById('videoPlaceholder').style.display = 'none';
}

/**
 * Hide video feed and show placeholder
 */
function hideVideoFeed() {
    document.getElementById('videoFeed').style.display = 'none';
    document.getElementById('videoPlaceholder').style.display = 'flex';
}

/**
 * Start periodic status updates
 */
function startStatusUpdates() {
    statusUpdateInterval = setInterval(updateStatus, STATUS_UPDATE_INTERVAL);
    // Call immediately
    updateStatus();
}

/**
 * Update detection status and metrics
 */
function updateStatus() {
    if (!detectionActive) return;

    fetch('/get_status')
        .then(response => response.json())
        .then(data => {
            // Update eyes detection status
            const eyesStatus = document.getElementById('eyesStatus');
            if (data.eyes_detected) {
                eyesStatus.className = 'status-badge badge bg-success';
                eyesStatus.innerHTML = '<i class="fas fa-check"></i> Detected';
            } else {
                eyesStatus.className = 'status-badge badge bg-danger';
                eyesStatus.innerHTML = '<i class="fas fa-times"></i> Not Detected';
            }

            // Update BPM
            document.getElementById('bpmValue').textContent = data.bpm.toFixed(1);
            const bpmStatus = document.getElementById('bpmStatus');
            if (data.bpm > 0) {
                bpmStatus.textContent = data.bpm >= 60 && data.bpm <= 100
                    ? 'Normal range'
                    : data.bpm < 60 ? 'Below normal' : 'Above normal';
            } else {
                bpmStatus.textContent = 'Measuring...';
            }

            // Update Frequency
            document.getElementById('frequencyValue').textContent = data.frequency.toFixed(2);
            const freqStatus = document.getElementById('freqStatus');
            if (data.frequency > 0) {
                freqStatus.textContent = 'Valid signal detected';
            } else {
                freqStatus.textContent = 'Acquiring signal...';
            }
        })
        .catch(error => console.error('Error updating status:', error));
}

/**
 * Start periodic graph updates
 */
function startGraphUpdates() {
    graphUpdateInterval = setInterval(updateGraphs, GRAPH_UPDATE_INTERVAL);
    // Call immediately
    updateGraphs();
}

/**
 * Update graphs with latest data
 */
function updateGraphs() {
    if (!detectionActive) return;

    fetch('/get_graph_data')
        .then(response => response.json())
        .then(data => {
            // Update BPM chart
            if (data.bpm_values && data.bpm_values.length > 0) {
                bpmChart.data.labels = data.time_axis;
                bpmChart.data.datasets[0].data = data.bpm_values;
                bpmChart.update('none');  // Update without animation for performance
            }

            // Update Frequency chart
            if (data.frequency_values && data.frequency_values.length > 0) {
                frequencyChart.data.labels = data.time_axis;
                frequencyChart.data.datasets[0].data = data.frequency_values;
                frequencyChart.update('none');  // Update without animation for performance
            }
        })
        .catch(error => console.error('Error updating graphs:', error));
}

/**
 * Reset charts to empty state
 */
function resetCharts() {
    if (bpmChart) {
        bpmChart.data.labels = [];
        bpmChart.data.datasets[0].data = [];
        bpmChart.update();
    }

    if (frequencyChart) {
        frequencyChart.data.labels = [];
        frequencyChart.data.datasets[0].data = [];
        frequencyChart.update();
    }

    // Reset metric displays
    document.getElementById('bpmValue').textContent = '0.0';
    document.getElementById('frequencyValue').textContent = '0.00';
    document.getElementById('bpmStatus').textContent = 'Waiting...';
    document.getElementById('freqStatus').textContent = 'Waiting...';
}

/**
 * Display final results after detection completes
 */
function displayFinalResults(data) {
    // Update final BPM
    document.getElementById('finalBPM').textContent = data.final_bpm.toFixed(1);

    // Update final frequency
    document.getElementById('finalFrequency').textContent = data.final_frequency.toFixed(2);

    // Update total frames processed
    document.getElementById('totalFrames').textContent = data.total_frames_processed;

    // Display user image
    const userImage = document.getElementById('userImage');
    userImage.src = data.user_image;

    // Display BPM graph
    const bpmGraphImg = document.getElementById('bpmGraphImg');
    bpmGraphImg.src = data.bpm_graph;

    // Display frequency graph
    const frequencyGraphImg = document.getElementById('frequencyGraphImg');
    frequencyGraphImg.src = data.frequency_graph;

    console.log('Final results displayed:', data);
}

/**
 * Download results as a text file
 */
function downloadResults() {
    const finalBPM = document.getElementById('finalBPM').textContent;
    const finalFrequency = document.getElementById('finalFrequency').textContent;
    const totalFrames = document.getElementById('totalFrames').textContent;

    let resultText = 'HEART RATE DETECTION RESULTS\n';
    resultText += '============================\n\n';
    resultText += `Final Heart Rate (BPM): ${finalBPM}\n`;
    resultText += `Final Frequency (Hz): ${finalFrequency}\n`;
    resultText += `Total Frames Processed: ${totalFrames}\n`;
    resultText += `\nDetection Date: ${new Date().toLocaleString()}\n`;

    // Create and download file
    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(resultText));
    element.setAttribute('download', 'heart_rate_results.txt');
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

/**
 * Handle page unload - clean up resources
 */
window.addEventListener('beforeunload', function() {
    if (detectionActive) {
        // Stop detection
        if (statusUpdateInterval) clearInterval(statusUpdateInterval);
        if (graphUpdateInterval) clearInterval(graphUpdateInterval);
        stopVideoStream();
    }
});

// Prevent accidental page reload while detection is active
window.addEventListener('beforeunload', function(e) {
    if (detectionActive) {
        e.preventDefault();
        e.returnValue = '';
        return '';
    }
});

console.log('Heart Rate Detection Application loaded successfully');
