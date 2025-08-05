from random import randint
import pygame
from pygame.locals import *

import rds_controls
from rds_environment import basic_floorplan
from rds_platforms import basic_vacuum

import time

# user defined data
display_size = (800, 800)
dispay_density = -1  # auto
FPS = 15

# Function to load route commands from route.txt
def load_route(file_path):
    with open(file_path, 'r') as f:
        return [line.strip() for line in f.readlines()]

# Adjust robot orientation
def adjust_orientation(robot, target_orientation):
    current_orientation = robot.sensor['orientation']
    rotation_needed = (target_orientation - current_orientation) % 360
    robot.rotate(rotation_needed)

# Mapping commands to orientations
command_to_orientation = {
    "UP": 90,
    "RIGHT": 0,
    "DOWN": 270,
    "LEFT": 180
}

# init system
my_simulation = rds_controls.coordinator(display_size, dispay_density, FPS)
my_simulation.start()

# init models
my_floorplan = basic_floorplan(my_simulation, "cfg_0.py", debugging=False)
my_simulation.register_static_objects(my_floorplan)

# Place robot at the center of charging points
my_robot = basic_vacuum(my_simulation, (24,24), 0, debugging=True)
#my_robot.set_stop_when_collision()
my_robot.set_simulate_battery_status(False)
my_simulation.register_robot(my_robot)

# Ensure the robot is stationary initially
my_robot.stop()

# Load route from file
route_file = "route.txt"
commands = load_route(route_file)

# Execute route commands
for command in commands:
    if command in command_to_orientation:
        target_orientation = command_to_orientation[command]
        adjust_orientation(my_robot, target_orientation)  # Adjust orientation
        my_robot.start()
        print(f"Moving {command} two steps forward")
        for _ in range(4):  # Simulate two steps forward
            my_robot.update()
        my_robot.stop()

    my_simulation.update()

# end
pygame.quit()

# exit stats
if my_robot.collisions > 0:
    print(f"El robot se ha golpeado {my_robot.collisions} veces")

if my_robot.check_battery:
    print(f"Nivel de batería final: {my_robot.sensor['battery']}")
