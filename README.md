# FSR Real-Time Signal Processing & Motor Control Dashboard

A real-time data acquisition and signal processing system for Force-Sensitive Resistor (FSR) sensors with Arduino integration, IIR filtering, FFT spectrum analysis, and dual motor control.

To view a demonstration of the real-time application, watch this video: https://youtu.be/mXsSlrucs-U 

## Features

- **Real-Time Data Acquisition**: Reads analog FSR sensor data from Arduino at configurable sampling rates
- **Digital Signal Processing**: 
  - Butterworth IIR lowpass filter (configurable order and cutoff frequency)
  - Real-time FFT spectrum analysis with separate raw and filtered views
- **Motor Control**: 
  - Dual motor controller with PWM speed control
  - Direction control (forward/reverse)
  - Exponential smoothing for gentle transitions
  - Configurable sensor-to-speed mapping
- **Live Visualization**:
  - Time-domain plots (raw, filtered, and motor output signals)
  - Frequency-domain FFT magnitude spectrum
  - Sample rate monitoring with jitter analysis
- **Data Export**: SVG export for all plots and graphs
- **Demo Mode**: Run without Arduino hardware for testing and development

## Hardware Requirements

- **Arduino Board** Nano Every Board with Firmata
- **FSR Sensor** connected to analog pin A0
- **Dual Motor Driver** (e.g., L298N or similar):
  - Enable pins: D3 (Motor A), D10 (Motor B)
  - Direction pins: D4, D5 (Motor A), D6, D7 (Motor B)

## Software Requirements

### Python Version
- Python 3.7 or higher

### Required Libraries

Install all dependencies using:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install numpy scipy matplotlib pyqtgraph pyfirmata2 pyserial PyQt5
```

#### Core Dependencies:
- **numpy** - Numerical computing and array operations
- **scipy** - Signal processing (Butterworth filter design, IIR filtering)
- **pyqtgraph** - High-performance real-time plotting and visualization
- **PyQt5** - GUI framework (installed automatically with pyqtgraph)
- **pyfirmata2** - Arduino communication via Firmata protocol
- **pyserial** - Serial port communication
- **matplotlib** - Additional plotting utilities (optional, for demos)

#### Built-in Libraries (no installation needed):
- `time` - Timing and delays
- `os` - File operations
- `threading` - Thread safety for concurrent operations

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Hardware Requirements
- Connect FSR sensor to **A0** (analog pin 0)
- Connect motor driver enable pins to **D3** and **D10** (PWM-capable)
- Connect motor direction pins to **D4, D5, D6, D7**

## Project Structure

```
AE3/
├── main.py                 # Main application entry point
├── realTimeWidget.py       # Time-domain plotting widget
├── FFTWidget.py            # Frequency spectrum visualization
├── IIRfilter.py            # IIR filter implementation
├── motorController.py      # Dual motor control logic
├── sampleMonitor.py        # Sample rate monitoring
├── unitTests.py            # Unit tests for signal processing
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Usage

### Run the Application
```bash
python main.py
```

The application will:
1. Run unit tests automatically
2. Attempt to auto-detect Arduino on available COM ports
3. Launch GUI with time-domain and spectrum tabs
4. Start real-time data acquisition and motor control

### Demo Mode
If no Arduino is detected, the application automatically runs in **Demo Mode** with simulated sensor data.

### GUI Controls

#### Time Domain Tab
- **Raw Signal** (cyan): Unfiltered FSR sensor readings
- **Filtered Signal** (magenta): IIR lowpass filtered output
- **Motor Output** (yellow): Current motor speed command

#### Spectrum Tab
- **Raw Spectrum**: FFT magnitude of unfiltered signal
- **Filtered Spectrum**: FFT magnitude after filtering

#### Control Buttons
- **Switch Motor Direction**: Toggle motor forward/reverse
- **Save SVGs**: Export all plots to `exports/` folder

#### Status Display
- **Sample Rate**: Actual acquisition rate (Hz)
- **Callback Time**: Processing time per sample (ms)
- **Jitter**: Standard deviation of sample periods (ms)

## Configuration

Edit `main.py` to customize settings:

```python
# Sampling Configuration
FS = 50                    # Sample rate (Hz)
WINDOW_SECONDS = 5         # Plot window duration

# Filter Configuration
ORDER = 2                  # Butterworth filter order
LOWPASS_CUTOFF = 5         # Cutoff frequency (Hz)

# Hardware Pins
FSR_PIN = 0                # Analog pin for FSR sensor
MOTOR_RSPEED = 10          # Right motor enable pin (PWM)
MOTOR_LSPEED = 3           # Left motor enable pin (PWM)
IN_1, IN_2 = 4, 5          # Right motor direction pins
IN_3, IN_4 = 6, 7          # Left motor direction pins
```

### Motor Controller Tuning
Edit `motorController.py` initialization in `main.py`:

```python
motorController = MotorController(
    board, 
    smoothing=0.85,         # 0.0 = no smoothing, 1.0 = max smoothing
    sensor_min=0.001,       # Minimum expected sensor value
    sensor_max=0.6,         # Maximum expected sensor value
    invert=False            # Invert motor direction
)
```


