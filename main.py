import numpy as np
from scipy.signal import butter
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore, QtWidgets
from pyfirmata2 import Arduino
import os, time
from pyqtgraph.exporters import SVGExporter, ImageExporter

from realTimeWidget import RealTimeWidget
from FFTWidget import SpectrumWidget
from IIRfilter import IIR_Filter
from sampleMonitor import SampleRateMonitor
from motorController import MotorController
from unitTests import runUnitTests

# Configuration
PORT = Arduino.AUTODETECT
FSR_PIN = 0
MOTOR_RSPEED = 10 #Enable A pin
MOTOR_LSPEED = 3 #Enable B pin
FS = 50
ORDER = 2
LOWPASS_CUTOFF = 5 
WINDOW_SECONDS = 5

# Right Motor Pins to control direction 
IN_1 = 4
IN_2 = 5

# Left Motor Pins to control direction
IN_3 = 6
IN_4 = 7

# Main application 
def main():

    fs = FS
    app = pg.mkQApp()
    win = QtWidgets.QMainWindow()
    win.setWindowTitle("FSR Real-Time Dashboard")
    win.resize(1200, 700)

    cw = QtWidgets.QWidget()
    win.setCentralWidget(cw)
    layout = QtWidgets.QVBoxLayout()
    cw.setLayout(layout)

    plotWidget = RealTimeWidget("FSR Dashboard", window_seconds=WINDOW_SECONDS)
    tabs = QtWidgets.QTabWidget()
    layout.addWidget(tabs)
    tabs.addTab(plotWidget.getWidget(), "Time Domain")
    spectrumWidget = SpectrumWidget(FS)
    tabs.addTab(spectrumWidget.getWidget(), "Spectrum")

    demoMode = False
    try:
        board = Arduino(PORT, debug=False)
        board.samplingOn(int(1000 / fs))
        for a in board.analog:
            a.disable_reporting()

    except Exception as e:
        print("Arduino connection failed:", e)
        board = None
        demoMode = True
        fs = 100 
   
    demoLabel = QtWidgets.QLabel("DEMO MODE: Arduino not connected")
    demoLabel.setStyleSheet("color: yellow; background: rgba(50,50,50,200); font-size: 16px; padding: 4px;")
    demoLabel.setVisible(demoMode)
    layout.addWidget(demoLabel)

    # IIR Filter
    sos = butter(ORDER, LOWPASS_CUTOFF / (0.5 * fs), btype='low', output='sos')
    iirFilter = IIR_Filter(sos)

    # Motor Controller
    motorController = MotorController(board, pwm_pin_left=MOTOR_LSPEED, pwm_pin_right=MOTOR_RSPEED, motorR_in1=IN_1, motorR_in2=IN_2, motorL_in3=IN_3, motorL_in4=IN_4, smoothing=0.85, sensor_min=0.001, sensor_max=0.6, invert=False)

    # Sample Rate Monitor
    sampleRateMonitor = SampleRateMonitor(fs, window_s=3)
    sampleRateLabel = QtWidgets.QLabel("Sample Rate: -- Hz")

    def FSRcallback(d):
        try:
            startTime = time.time()
            if d is None:
                return
            
            raw = float(d)
            filtered = iirFilter.do_filter(raw)
            
            # Safely add samples to widgets
            try:
                spectrumWidget.addSample(raw, filtered)
            except Exception:
                pass
                
            try:
                motorVal = motorController.set_from_sensor(filtered)
            except Exception:
                motorVal = 0.0

            try:
                plotWidget.addData(raw, filtered, motorVal)
            except Exception:
                pass

            endTime = time.time()
            sampleRateMonitor.addCallbackTime(endTime - startTime)

            if not demoMode:
                try:
                    result = sampleRateMonitor.analyseRate()
                    avgRate = result[0]
                    jitter_ms = result[1]
                    sampleText = f"Sample Rate: {avgRate:.1f} Hz | Callback Time: {(endTime - startTime)*1000:.1f} ms | Jitter: {jitter_ms:.2f} ms"
                    sampleRateLabel.setText(sampleText)
                except Exception:
                    pass
        except Exception as e:
            # Prevent callback crashes from taking down the entire application
            print(f"FSR callback error: {e}")

    if board:
        try:
            board.analog[FSR_PIN].register_callback(FSRcallback)
            board.analog[FSR_PIN].enable_reporting()
        except Exception as e:
            print(f"Failed to setup FSR pin: {e}")
            demoMode = True
            demoLabel.setVisible(True)
    else:
        # Demo Setup - demonstrates the filtering functionality
        timer = QtCore.QTimer()
        def demoData():
            t = time.time()
            slowComponent = 0.5 + 0.25*np.sin(2*np.pi*0.25*t)
            jitter = 0.02 * np.sin(2*np.pi*15*t)
            noise = 0.015 * np.random.randn()
            spike = 0.0
            if np.random.rand() < 0.01:
                spike = np.random.uniform(-0.1, 0.1)

            # Test signal to demonstrate filtering.
            raw = slowComponent + jitter + noise + spike
            FSRcallback(raw)

        timer.timeout.connect(demoData)
        timer.start(int(1000 / fs)) 

    # Controls
    controlsLayout = QtWidgets.QHBoxLayout()
    layout.addLayout(controlsLayout)

    # Sample Rate Label
    controlsLayout.addWidget(sampleRateLabel)

    # Switch Motor Direction Button
    switchDirectionButton = QtWidgets.QPushButton("Switch Motor Direction")
    controlsLayout.addWidget(switchDirectionButton)
    def switchDirections():
        motorController.invert_left = not motorController.invert_left
        motorController.invert_right = not motorController.invert_right
    switchDirectionButton.clicked.connect(switchDirections)

    # Save SVGs button
    saveButton = QtWidgets.QPushButton("Save SVGs")
    def saveSVG():
        try:
            os.makedirs("exports", exist_ok=True)

            exporterRaw = SVGExporter(plotWidget.raw_plot)
            exporterRaw.export(os.path.join("exports", f"raw_plot.svg"))
            exporterFilt = SVGExporter(plotWidget.filtered_plot)
            exporterFilt.export(os.path.join("exports", f"filtered_plot.svg"))
            exporterMotor = SVGExporter(plotWidget.motor_plot)
            exporterMotor.export(os.path.join("exports", f"motor_plot.svg"))       
            exporterFFT = SVGExporter(spectrumWidget.rawPlot)
            exporterFFT.export(os.path.join("exports", "fft_raw_spectrum.svg"))
            exporterFFTFilt = SVGExporter(spectrumWidget.filteredPlot)
            exporterFFTFilt.export(os.path.join("exports", "fft_filtered_spectrum.svg"))

            print("SVG exports completed.")
        except Exception as e:
            print(f"Error exporting SVGs: {e}")

    saveButton.clicked.connect(saveSVG)
    controlsLayout.addWidget(saveButton)

    win.show()
    pg.exec()
    if board and not demoMode:
        try:
            board.exit()
        except:
            pass
    

if __name__ == "__main__":
    runUnitTests() # runs unit tests
    main()