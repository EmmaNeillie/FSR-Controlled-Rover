import math

class MotorController:
    def __init__(self, board, pwm_pin_left, pwm_pin_right, motorR_in1, motorR_in2, motorL_in3, motorL_in4, smoothing=0.2, sensor_min=0.0, sensor_max=1.0, invert=False):

        self.board = board
        self.left_pin = pwm_pin_left
        self.right_pin = pwm_pin_right
        self.motorR = (motorR_in1, motorR_in2)
        self.motorL = (motorL_in3, motorL_in4)
        self.smoothing = float(max(0.0, min(1.0, smoothing)))
        self.sensor_min = float(sensor_min)
        self.sensor_max = float(sensor_max)
        self.invert_left = bool(invert)
        self.invert_right = bool(invert)

        # internal smoothed values
        self._left = 0.0
        self._right = 0.0

        # Try to prepare pins for PWM (pyfirmata2 digital pins)
        try:
            # write 0 to ensure PWM mode (pyfirmata2 switches mode automatically)
            if hasattr(board, 'digital'):

                board.digital[self.left_pin].write(0)
                board.digital[self.right_pin].write(0)

                # Mkaes sure motors are stopped
                self.stop()

        except Exception:
            # ignore; board might not expose digital mapping in some mocks
            pass

    def apply_pwm(self, enable_pin, mapped_value):

        MOTOR_DEADBAND = 0.3  # 30%
        if mapped_value > 0:
            mapped_value = MOTOR_DEADBAND + mapped_value * (1 - MOTOR_DEADBAND)
        try:
            self.board.digital[enable_pin].write(mapped_value)

        except Exception:
            pass

    def set_speed(self, left=None, right=None):

        try:

            if left is not None:
                target_left = max(-1.0, min(1.0, float(left)))
                
                # Apply Exponential Smoothing (smooths transitions)
                self._left = (1.0 - self.smoothing) * self._left + self.smoothing * target_left
                
                # 1. Determine direction (sign) and absolute speed (magnitude)
                speed_magnitude_left = abs(self._left)
                speed_sign_left = math.copysign(1, self._left) if speed_magnitude_left > 0.01 else 0

                # Apply inversion flag
                if self.invert_left:
                    speed_sign_left *= -1

                # 2. Set the direction pins (IN3/IN4)
                self.set_direction(self.motorL, speed_sign_left)
                
                # 3. Apply the smoothed PWM magnitude to the enable pin
                self.apply_pwm(self.left_pin, speed_magnitude_left)

            # --- Handle Right Motor Speed ---
            if right is not None:
                target_right = max(-1.0, min(1.0, float(right)))
                
                # Apply Exponential Smoothing
                self._right = (1.0 - self.smoothing) * self._right + self.smoothing * target_right
                
                # 1. Determine direction (sign) and absolute speed (magnitude)
                speed_magnitude_right = abs(self._right)
                speed_sign_right = math.copysign(1, self._right) if speed_magnitude_right > 0.01 else 0

                # Apply inversion flag
                if self.invert_right:
                    speed_sign_right *= -1

                # 2. Set the direction pins (IN1/IN2)
                self.set_direction(self.motorR, speed_sign_right)
                
                # 3. Apply the smoothed PWM magnitude to the enable pin
                self.apply_pwm(self.right_pin, speed_magnitude_right)

        except Exception:
            pass
        

    def stop(self):
        self.set_speed(0.0, 0.0)

    def map_sensor_to_speed(self, sensor_value):
        # Input and output range
        pwm_min = 0.3
        pwm_max = 1.0
    
        # Clamp input value to prevent overshoot of max speed
        # Takes the max value whichever it is : min sensor value, max sensor value of current sensor value
        clamped_val = max(self.sensor_min, min(self.sensor_max, sensor_value))

        # Scale the sensor value into a 0-1 range (float)
        mapped_value = (clamped_val - self.sensor_min) * (pwm_max - pwm_min) / (self.sensor_max - self.sensor_min) + pwm_min

        # Map sensor value to PWM output
        return mapped_value

    def set_from_sensor(self, sensor_value, left_scale=1.0, right_scale=1.0):

        #Setting speed from sensor
        try:

            base_speed = self.map_sensor_to_speed(sensor_value)

            #Scaling can be used for turning or any compensation
            left_speed = base_speed*left_scale
            right_speed = base_speed*right_scale

            self.set_speed(left_speed,right_speed)

        except Exception:
            pass

        return base_speed

    def configure_sensor_range(self, sensor_min, sensor_max):
        self.sensor_min = float(sensor_min)
        self.sensor_max = float(sensor_max)

    def set_smoothing(self, smoothing):
        self.smoothing = float(max(0.0, min(1.0, smoothing)))
    
    def set_direction(self, motor, direction):

        try: 
            in1, in2 = motor

            if direction > 0: # Forwrd

                self.board.digital[in1].write(1)
                self.board.digital[in2].write(0)

            elif direction < 0: # Reverse
                self.board.digital[in1].write(0)
                self.board.digital[in2].write(1)
            else: # Stop/Brake
                self.board.digital[in1].write(0)
                self.board.digital[in2].write(0)

        except Exception:
            pass
