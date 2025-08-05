#!/usr/bin/python
# encoding: utf-8

from random import randint
import pygame
from pygame.locals import *

import rds_controls
from rds_environment import basic_floorplan
from rds_platforms import basic_vacuum

# user defined data
display_size = (800, 800)
dispay_density = -1  # auto
FPS = 15

# init system
my_simulation = rds_controls.coordinator(display_size, dispay_density, FPS)
my_simulation.start()

# init models
my_floorplan = basic_floorplan(my_simulation, "cfg_0.py", debugging=False)
my_simulation.register_static_objects(my_floorplan)

my_robot = basic_vacuum(my_simulation, (3, 3), 0, debugging=True)
my_robot.set_stop_when_collision()
my_simulation.register_robot(my_robot)

my_robot.start()

my_simulation.loop = True

# State variable to control whether the robot is following the wall
following_wall = False
rotate_right = False

while my_simulation.loop:

    # Update proximity sensor data
    my_robot.update_proximity_sensor()
    right_obstacle = my_robot.sensor['proximity'][0]
    front_obstacle = my_robot.sensor['proximity'][1]
    left_obstacle = my_robot.sensor['proximity'][2]

    # Wall-following logic
    if front_obstacle:  # Obstacle in front, rotate left
        my_robot.rotate(90)
        rotate_right = False
    elif rotate_right and not right_obstacle:
        my_robot.rotate(-90)
        rotate_right = False
    elif not right_obstacle and not front_obstacle:  # No wall on the right, rotate right to find a wall
        rotate_right = True

    # Teleoperation (keyboard control)
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if my_robot.running:
                    my_robot.stop()
                else:
                    my_robot.start()
            elif event.key == pygame.K_q:
                my_simulation.loop = False
        elif event.type == pygame.QUIT:
            my_simulation.loop = False

    # Update the simulation
    my_simulation.update()

# End the simulation
pygame.quit()

# Exit stats
if my_robot.collisions > 0:
    print(f"El robot se ha golpeado {my_robot.collisions} veces")
