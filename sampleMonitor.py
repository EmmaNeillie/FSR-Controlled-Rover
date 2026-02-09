import numpy as np
import time

class SampleRateMonitor:
    def __init__(self, expectedFs, window_s=5, stabilityTolerance=0.10):
        self.expectedFs = expectedFs
        self.window_s = window_s
        self.sampleTimestamps = []  # timestamps when samples arrive
        self.callbackDurations = []  # how long each callback took
        self.FSRcounter = 0
        self.tolerance = stabilityTolerance

    def addCallbackTime(self, callbackDuration):
        timestamp = time.time()
        self.sampleTimestamps.append(timestamp)
        self.callbackDurations.append(callbackDuration)
        self.FSRcounter += 1
        
        max_samples = int(self.expectedFs * self.window_s)
        if len(self.sampleTimestamps) > max_samples:
            self.sampleTimestamps.pop(0)
            self.callbackDurations.pop(0)
        
    def getAvgRate(self):
        if len(self.sampleTimestamps) < 2:
            return 0.0
        
        total_time = self.sampleTimestamps[-1] - self.sampleTimestamps[0]
        
        # Add the callback execution times (they block the next sample)
        total_callback_time = sum(self.callbackDurations[:-1]) 
        effective_duration = total_time + total_callback_time
        
        if effective_duration <= 0:
            return 0.0
        
        num_intervals = len(self.sampleTimestamps) - 1
        return num_intervals / effective_duration

    def analyseRate(self):
        try:
            avgRate = self.getAvgRate()

            if len(self.sampleTimestamps) < 3:
                return avgRate, 0.0, True

            # Calculate intervals: time between sample arrivals + callback duration
            inter_arrival = np.diff(self.sampleTimestamps)
            
            # Ensure arrays are same length before adding
            min_len = min(len(inter_arrival), len(self.callbackDurations) - 1)
            if min_len <= 0:
                return avgRate, 0.0, True
                
            callback_times = np.array(self.callbackDurations[:min_len])
            inter_arrival = inter_arrival[:min_len]
            
            # Total period = inter-arrival time + callback processing time
            total_periods = inter_arrival + callback_times
            jitter_std = np.std(total_periods)

            return avgRate, (jitter_std * 1000.0)# jitter in ms
        except Exception:
            # Return safe defaults if calculation fails
            return 0.0, 0.0