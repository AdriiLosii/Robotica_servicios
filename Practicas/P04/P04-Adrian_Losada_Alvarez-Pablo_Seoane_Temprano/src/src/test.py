#!/usr/bin/env python3
import rospy
import numpy as np
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class MLP:
    def __init__(self, filename):
        self.weights = []
        self.activation = []
        self.load(filename)

    def load(self, filename):
        with open(filename, "r") as fd:
            lines = fd.readlines()
        idx_units = lines.index("units:\n") + 1
        self.units = eval(lines[idx_units].strip())
        self.layers = len(self.units) - 1

        current_line = idx_units + 1
        for l in range(self.layers):
            # Buscar W{l}:
            while not lines[current_line].startswith(f"W{{{l}}}"):
                current_line += 1
            current_line += 1
            # Leer pesos
            layer_size = (self.units[l+1], self.units[l] + 1)
            wlines = lines[current_line:current_line+layer_size[0]]
            W = np.array([np.fromstring(wl.strip(), sep=' ') for wl in wlines])
            self.weights.append(W)
            current_line += layer_size[0]

            # Buscar A{l}:
            while not lines[current_line].startswith(f"A{{{l}}}"):
                current_line += 1
            current_line += 1
            act_line = lines[current_line].strip()
            if act_line == 'tanh':
                self.activation.append(np.tanh)
            else:
                self.activation.append(lambda x: x)
            current_line += 1

    def __call__(self, x):
        y = np.copy(x)
        for l in range(self.layers):
            yHat = np.insert(y, 0, 1.0)
            y = self.activation[l](np.matmul(self.weights[l], yHat))
        return y

max_linear_velocity = 0.5
max_angular_velocity = 0.5

class BestIndividualController:
    def __init__(self):
        rospy.init_node("best_individual_controller")

        self.pub_cmd = rospy.Publisher("/robot/cmd_vel", Twist, queue_size=10)
        self.sub_laser = rospy.Subscriber("/robot/laser_front/scan", LaserScan, self.laser_cb)

        # Cargamos desde "best_individual.net"
        self.nn = MLP("best.net")
        rospy.spin()

    def laser_cb(self, msg):
        scan = np.array(msg.ranges[:6])
        max_scan = np.max(scan) if np.max(scan) > 0 else 1.0
        normalized_scan = scan / max_scan

        output = self.nn(normalized_scan)
        cmd = Twist()
        cmd.linear.x = max(0.1, min(output[0] * max_linear_velocity, max_linear_velocity))
        cmd.angular.z = max(-max_angular_velocity, min(output[1] * max_angular_velocity, max_angular_velocity))
        self.pub_cmd.publish(cmd)

if __name__ == "__main__":
    BestIndividualController()
