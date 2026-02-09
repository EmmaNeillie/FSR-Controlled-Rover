import numpy as np
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore
import threading

class SpectrumWidget:
    def __init__(self, fs, n_fft=1024):
        self.fs = fs
        self.n_fft = n_fft
        self.lock = threading.Lock()  # Thread safety for buffer access

        self.win = pg.GraphicsLayoutWidget()
        self.win.setWindowTitle("FFT Spectrum")

        self.rawPlot = self.win.addPlot(title="Magnitude Spectrum")
        self.rawPlot.setLabel('bottom', 'Frequency', units='Hz')
        self.rawPlot.setLabel('left', 'Amplitude')
        self.rawPlot.showGrid(x=True, y=True)

        self.filteredPlot = self.win.addPlot(title="Filtered Spectrum")
        self.filteredPlot.setLabel('bottom', 'Frequency', units='Hz')
        self.filteredPlot.setLabel('left', 'Amplitude')
        self.filteredPlot.showGrid(x=True, y=True)

        self.rawCurve = self.rawPlot.plot(pen='c')
        self.filteredCurve = self.filteredPlot.plot(pen='m')

        self.buffer_raw = []
        self.buffer_filtered = []

        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(50)  # Update at 20 Hz instead of as fast as possible

    def getWidget(self):
        return self.win

    def addSample(self, raw_val, filtered_val):
        with self.lock:
            self.buffer_raw.append(raw_val)
            self.buffer_filtered.append(filtered_val)
            if len(self.buffer_raw) > self.n_fft:
                self.buffer_raw.pop(0)
            if len(self.buffer_filtered) > self.n_fft:
                self.buffer_filtered.pop(0)

    def update(self):
        try:
            with self.lock:
                if len(self.buffer_raw) < self.n_fft:
                    return
                # Copy buffers to avoid holding lock during FFT computation
                raw_copy = self.buffer_raw.copy()
                filtered_copy = self.buffer_filtered.copy()
            
            if len(raw_copy) < self.n_fft or len(filtered_copy) < self.n_fft:
                return

            N = len(raw_copy)
            w = np.hanning(N)
            
            # Compute raw FFT
            X = np.fft.fft(np.array(raw_copy) * w)
            X_pos = X[:N//2 + 1]
            mag = np.abs(X_pos)

            freqRes = self.fs / N
            freqs = np.arange(0, N//2 + 1) * freqRes
            
            self.rawCurve.setData(freqs, mag)
            
            # Compute filtered FFT
            Xf = np.fft.fft(np.array(filtered_copy) * w)
            Xf_pos = Xf[:N//2 + 1]
            mag_filt = np.abs(Xf_pos)

            self.filteredCurve.setData(freqs, mag_filt)
        except Exception as e:
            # Silently handle errors to prevent crash
            pass


