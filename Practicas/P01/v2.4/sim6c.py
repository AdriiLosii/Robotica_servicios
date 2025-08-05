#!/usr/bin/python
# encoding: utf-8

from random import randint
import pygame
from pygame.locals import *

import rds_controls
from rds_environment import basic_floorplan
from rds_platforms import basic_vacuum

# user defined data
display_size = (700, 700)
#dispay_density = 10 # pixels per meter
dispay_density = -1 # auto
FPS = 40

# init system
my_simulation = rds_controls.coordinator(display_size, dispay_density, FPS)
my_simulation.start()

# init models
my_floorplan = basic_floorplan(my_simulation, "cfg_0.py", debugging = False)
#my_floorplan = basic_floorplan(my_simulation, "cfg_6.py", debugging = False)
my_simulation.register_static_objects(my_floorplan)

#my_robot = basic_vacuum(my_simulation, (10, 5), 0, debugging = True)
my_robot = basic_vacuum(my_simulation, (1.5, 3.5), 0, debugging = True)
my_robot.set_stop_when_collision()
my_simulation.register_robot(my_robot)

my_robot.start()

celdas_visitadas = []
original_position = (-1, -1)
length_from_original_position = 0

paso_1 = True
paso_2 = False
paso_3 = False

#
# primera parte
#
my_simulation.loop = True
while my_simulation.loop:

    # recordar celdas
    if not paso_1:
        for i in my_robot.sensor['cells']:
            if i not in celdas_visitadas:
                celdas_visitadas.append(i)
                length_from_original_position += 1

    if paso_1:
        # buscar pared inicial
        if my_robot.check_collision():
            if my_robot.sensor['detection'] != 'wall':
                # hemos tropezado con algo que no es un muro
                my_simulation.loop = False
            else:
                # pared
                paso_1 = False
                paso_2 = True
                original_position = my_robot.sensor['cells'][0]
                length_from_original_position = 0

    if paso_2:
        # frente a pared: rotar hasta poder avanzar
        if my_robot.check_collision():
            # hay colisión: rotar a la izquierda
            my_robot.rotate(90)
        else:
            # ahora puedo avanzar con la pared a la derecha
            paso_2 = False
            paso_3 = True

    if paso_3:
        # avanzar mientras tenga pared a la derecha
        my_robot.check_collision()
        # y si desaparece??
        if my_robot.sensor['proximity'][2] == False:
            # avanzar un paso extra
            my_robot.update()   # se añaden a celdas_visitadas[] en la siguiente iteración
            # rotar
            my_robot.rotate(-90)
        else:
            # seguir la pared
            if my_robot.sensor['cells'][0] == original_position:
                if length_from_original_position > 4:
                    # he terminado la pared
                    print("DEBUG: he regresado al punto original [paso 3]")
                    paso_3 = False
                    break
            if my_robot.sensor['proximity'][1] == False:
                # hay una pared frontal: rotar a la izquierda hasta poder avanzar (paso 2)
                paso_3 = False
                paso_2 = True
                
    #
    # update world
    # press Q to quit, B to recharge and SPACE to stop/run
    #
    my_simulation.update()
    
celdas_visitadas_2 = []
original_position = (-1, -1)
length_from_original_position = 0

paso_4 = True
paso_5 = False
paso_6 = False
n = 1

#
# segunda parte
#
my_simulation.loop = True
while my_simulation.loop:

    # recordar celdas
    if not paso_4:
        for i in my_robot.sensor['cells']:
            if i not in celdas_visitadas_2:
                celdas_visitadas_2.append(i)
                length_from_original_position += 1

    if paso_4:
        # separarme una celda (contrario al paso 1)
        # girar a la izquierda
        my_robot.rotate(90)
        if my_robot.check_collision():
            print("DEBUG: demasiado complejo... otro día lo hago")
            break
        my_robot.update()
        if my_robot.check_collision():
            print("DEBUG: demasiado complejo... otro día lo hago")
            break
        my_robot.update()
        # girar a la derecha
        my_robot.rotate(-90)
        paso_4 = False
        paso_5 = True
        original_position = my_robot.sensor['cells'][0]
        #
        # retroceder original position
        #
        if my_robot.sensor['orientation'] == 0:
            original_position = (original_position[0]-1, original_position[1])
        elif my_robot.sensor['orientation'] == 90:
            original_position = (original_position[0], original_position[1]+1)
        elif my_robot.sensor['orientation'] == 180:
            original_position = (original_position[0]+1, original_position[1])
        elif my_robot.sensor['orientation'] == 270:
            original_position = (original_position[0], original_position[1]-1)
        length_from_original_position = 0

    if paso_5:
        # el movimiento depende de las dos celdas celdas (y orientación)
        if my_robot.sensor['cells'][0] == original_position:
            if length_from_original_position > 4:
                # he terminado la "pared"
                print(f"DEBUG: he regresado al punto original [paso 5] [nivel {n}]")
                n += 1
                #
                # nueva vuelta
                #
                paso_5 = False
                paso_4 = True
                antes = len(celdas_visitadas)
                for i in celdas_visitadas_2:
                    if i not in celdas_visitadas:
                        celdas_visitadas.append(i)
                despues = len(celdas_visitadas)
                celdas_visitadas_2 = []
                if antes == despues:
                    print("DEBUG: ya no tengo más celdas libres [paso 5]")
                    break
                continue

        if my_robot.sensor['orientation'] == 0:
            celda_frontal_a = my_robot.sensor['cells'][1]
            celda_frontal_b = my_robot.sensor['cells'][3]
        elif my_robot.sensor['orientation'] == 90:
            celda_frontal_a = my_robot.sensor['cells'][0]
            celda_frontal_b = my_robot.sensor['cells'][1]
        elif my_robot.sensor['orientation'] == 180:
            celda_frontal_a = my_robot.sensor['cells'][2]
            celda_frontal_b = my_robot.sensor['cells'][0]
        elif my_robot.sensor['orientation'] == 270:
            celda_frontal_a = my_robot.sensor['cells'][3]
            celda_frontal_b = my_robot.sensor['cells'][2]
        else:
            # ángulo arbitrario
            print("DEBUG: demasiado complejo... otro día lo hago")
            break
        # movimiento
        if celda_frontal_a in celdas_visitadas:
            my_robot.rotate(90)
        else:
            if celda_frontal_b not in celdas_visitadas:
                my_robot.rotate(-90)

    #
    # update world
    # press Q to quit, B to recharge and SPACE to stop/run
    #
    my_simulation.update()

# end
pygame.quit()

max_x, max_y = None, None
for i in celdas_visitadas:
    if max_x == None or i[0] > max_x: max_x = i[0]
    if max_y == None or i[1] > max_y: max_y = i[1]

mapa_celdas = [[0 for j in range(max_x+1)] for i in range(max_y+1)]
for i in celdas_visitadas:
    mapa_celdas[i[1]][i[0]] = 1

with open("sim6c.txt", "w") as f:
    for i in range(max_y+1):
        for j in range(max_x+1):
            if mapa_celdas[i][j] == 1:
                f.write("O")
            else:
                f.write(" ")
        f.write("\n")

# exit stats
if my_robot.collisions > 0:
    print(f"el robot se ha golpeado {my_robot.collisions} veces")

if my_robot.check_battery:
    print(f"nivel de batería final: {my_robot.sensor['battery']}")

