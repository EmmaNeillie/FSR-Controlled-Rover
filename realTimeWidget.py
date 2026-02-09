import time
import pyqtgraph as pg
from pyqtgraph.Qt import QtCore

# Real-time widget
class RealTimeWidget:
    def __init__(self, title, window_seconds=10, auto_scale=True, y_pad=0.15, smoothing=0.3):

        self.window_seconds = window_seconds
        self.auto_scale = auto_scale
        self.y_pad = float(y_pad)
        self.smoothing = float(smoothing)
        self.start_time = time.time()

        # Graphics layout holds multiple subplots
        self.win = pg.GraphicsLayoutWidget()
        self.win.setWindowTitle(title)

        # RAW plot (top)
        self.raw_plot = self.win.addPlot(row=0, col=0, title="FSR Raw Input")
        self.raw_plot.setLabel('bottom', 'Time', units='s')
        self.raw_plot.setLabel('left', 'Raw Value', units='V')
        self.raw_plot.showGrid(x=True, y=True)
        self.raw_curve = self.raw_plot.plot(pen=pg.mkPen('y', width=1))

        # FILTERED plot (middle)
        self.filtered_plot = self.win.addPlot(row=1, col=0, title="FSR Filtered Signal")
        self.filtered_plot.setLabel('bottom', 'Time', units='s')
        self.filtered_plot.setLabel('left', 'Filtered Value', units='V')
        self.filtered_plot.showGrid(x=True, y=True)
        self.filtered_curve = self.filtered_plot.plot(pen=pg.mkPen('c', width=2))

        # MOTOR OUTPUT plot (bottom)
        self.motor_plot = self.win.addPlot(row=2, col=0, title="Motor Mapping Output")
        self.motor_plot.setLabel('bottom', 'Time', units='s')
        self.motor_plot.setLabel('left', 'PWM [%]')
        self.motor_plot.showGrid(x=True, y=True)
        self.motor_curve = self.motor_plot.plot(pen=pg.mkPen('m', width=2))

        # Data buffers
        self.timestamps = []
        self.data_raw = []
        self.data_filtered = []
        self.data_motor = []

        self._raw_min = None
        self._raw_max = None
        self._filt_min = None
        self._filt_max = None
        self._motor_min = None
        self._motor_max = None

        # Timer for UI updates
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start()

        # Pause flag
        self.paused = False

    def getWidget(self):
        return self.win

    def addData(self, raw_val, filtered_val, motor_val):
        if self.paused or raw_val is None or filtered_val is None:
            return
        t = time.time() - self.start_time
        self.timestamps.append(t)
        self.data_raw.append(raw_val)
        self.data_filtered.append(filtered_val)
        self.data_motor.append(motor_val)  

    def _updateYRange(self, plot, data, type):
            ymin = min(data)
            ymax = max(data)
            if ymin == ymax:
                ymin -= 0.1
                ymax += 0.1

            yrange = ymax - ymin
            pad = yrange * self.y_pad

            target_min = ymin - pad
            target_max = ymax + pad

            if type == "raw":
                if self._raw_min is None or self._raw_max is None:
                    self._raw_min = float(target_min)
                    self._raw_max = float(target_max)
                else:
                    self._raw_min = self.smoothing * self._raw_min + (1 - self.smoothing) * target_min
                    self._raw_max = self.smoothing * self._raw_max + (1 - self.smoothing) * target_max
                plot.setYRange(self._raw_min, self._raw_max)

            elif type == "filt":
                if self._filt_min is None or self._filt_max is None:
                    self._filt_min = float(target_min)
                    self._filt_max = float(target_max)
                else:
                    self._filt_min = self.smoothing * self._filt_min + (1 - self.smoothing) * target_min
                    self._filt_max = self.smoothing * self._filt_max + (1 - self.smoothing) * target_max
                plot.setYRange(self._filt_min, self._filt_max)

            elif type == "motor":
                if self._motor_min is None or self._motor_max is None:
                    self._motor_min = float(target_min)
                    self._motor_max = float(target_max)
                else:
                    self._motor_min = self.smoothing * self._motor_min + (1 - self.smoothing) * target_min
                    self._motor_max = self.smoothing * self._motor_max + (1 - self.smoothing) * target_max
                plot.setYRange(self._motor_min, self._motor_max)

    def update(self):
        if not self.timestamps:
            return

        current_time = self.timestamps[-1]
        window_start = current_time - self.window_seconds

        idx = 0
        for i, t in enumerate(self.timestamps):
            if t >= window_start:
                idx = i
                break

        x = self.timestamps[idx:]
        y_raw = self.data_raw[idx:]
        y_filt = self.data_filtered[idx:]
        y_motor = self.data_motor[idx:]

        n = min(len(x), len(y_raw), len(y_filt), len(y_motor))
        x = x[-n:]
        y_raw = y_raw[-n:]
        y_filt = y_filt[-n:]
        y_motor = y_motor[-n:]

        # Update curves
        self.raw_curve.setData(x=x, y=y_raw)
        self.filtered_curve.setData(x=x, y=y_filt)
        self.motor_curve.setData(x=x, y=y_motor)

        if self.auto_scale:
            self._updateYRange(self.raw_plot, y_raw, type="raw")
            self._updateYRange(self.filtered_plot, y_filt, type="filt")
            self._updateYRange(self.motor_plot, y_motor, type="motor")

     