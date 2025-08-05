#!/usr/bin/python
# encoding: utf-8

import importlib
from random import randint
import pygame
from pygame.locals import *

import rds_controls
from rds_environment import basic_floorplan
from rds_platforms import basic_vacuum

# user defined data
display_size = (800, 800)
dispay_density = -1  # auto
FPS = 120

# init system
my_simulation = rds_controls.coordinator(display_size, dispay_density, FPS)
my_simulation.start()

mapa = "cfg_2"

# init models
my_floorplan = basic_floorplan(my_simulation, mapa + ".py", debugging=False)
my_simulation.register_static_objects(my_floorplan)

my_robot = basic_vacuum(my_simulation, (1.5, 3.5), 0, debugging=True)
# my_robot = basic_vacuum(my_simulation, (14, 3.5), 270, debugging=True)
my_robot.set_stop_when_collision()
my_simulation.register_robot(my_robot)

my_robot.start()

celdas_visitadas = []
original_position = (-1, -1)
length_from_original_position = 0

paso_1 = True
paso_2 = False
paso_3 = False

# primera parte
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
                my_simulation.loop = False
            else:
                paso_1 = False
                paso_2 = True
                original_position = my_robot.sensor['cells'][0]
                length_from_original_position = 0

    if paso_2:
        # frente a pared: rotar hasta poder avanzar
        if my_robot.check_collision():
            my_robot.rotate(90)
        else:
            paso_2 = False
            paso_3 = True

    if paso_3:
        # avanzar mientras tenga pared a la derecha
        my_robot.check_collision()
        if my_robot.sensor['proximity'][2] == False:
            my_robot.update()
            my_robot.rotate(-90)
        else:
            if my_robot.sensor['cells'][0] == original_position:
                if length_from_original_position > 4:
                    paso_3 = False
                    break
            if my_robot.sensor['proximity'][1] == False:
                paso_3 = False
                paso_2 = True

    my_simulation.update()

celdas_visitadas_2 = []
original_position = (-1, -1)
length_from_original_position = 0

paso_4 = True
paso_5 = False
paso_6 = False
n = 1

# segunda parte
my_simulation.loop = True
while my_simulation.loop:
    # recordar celdas
    if not paso_4:
        for i in my_robot.sensor['cells']:
            if i not in celdas_visitadas_2:
                celdas_visitadas_2.append(i)
                length_from_original_position += 1

    if paso_4:
        # separarme una celda
        my_robot.rotate(90)
        if my_robot.check_collision():
            break
        my_robot.update()
        if my_robot.check_collision():
            break
        my_robot.update()
        my_robot.rotate(-90)
        paso_4 = False
        paso_5 = True
        original_position = my_robot.sensor['cells'][0]

        if my_robot.sensor['orientation'] == 0:
            original_position = (original_position[0] - 1, original_position[1])
        elif my_robot.sensor['orientation'] == 90:
            original_position = (original_position[0], original_position[1] + 1)
        elif my_robot.sensor['orientation'] == 180:
            original_position = (original_position[0] + 1, original_position[1])
        elif my_robot.sensor['orientation'] == 270:
            original_position = (original_position[0], original_position[1] - 1)
        length_from_original_position = 0

    if paso_5:
        if my_robot.sensor['cells'][0] == original_position:
            if length_from_original_position > 4:
                n += 1
                paso_5 = False
                paso_4 = True
                antes = len(celdas_visitadas)
                for i in celdas_visitadas_2:
                    if i not in celdas_visitadas:
                        celdas_visitadas.append(i)
                despues = len(celdas_visitadas)
                celdas_visitadas_2 = []
                if antes == despues:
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
            break

        if celda_frontal_a in celdas_visitadas:
            my_robot.rotate(90)
        else:
            if celda_frontal_b not in celdas_visitadas:
                my_robot.rotate(-90)

    my_simulation.update()

# end
pygame.quit()

max_x, max_y = None, None
for i in celdas_visitadas:
    if max_x is None or i[0] > max_x:
        max_x = i[0]
    if max_y is None or i[1] > max_y:
        max_y = i[1]

mapa_celdas = [[0 for j in range(max_x + 1)] for i in range(max_y + 1)]
for i in celdas_visitadas:
    mapa_celdas[i[1]][i[0]] = 1

# Identificar posiciones originales de 'O' en config_walls
original_positions_o = []

# Importar el módulo de forma dinámica
config_module = importlib.import_module(mapa)

# Ahora puedes acceder a `config_walls` desde el módulo importado
config_walls = config_module.config_walls

for y, row in enumerate(config_walls):
    for x, cell in enumerate(row):
        if cell == 'O':
            original_positions_o.append((x, y))

# Algoritmo para llenar áreas cerradas
def fill_enclosed_areas(grid, max_y, max_x):
    # Crear un clon del grid y llenar bordes con 2 para diferenciar
    for i in range(max_x + 1):
        if grid[0][i] == 0:
            flood_fill(grid, 0, i, 2)
        if grid[max_y][i] == 0:
            flood_fill(grid, max_y, i, 2)
    for i in range(max_y + 1):
        if grid[i][0] == 0:
            flood_fill(grid, i, 0, 2)
        if grid[i][max_x] == 0:
            flood_fill(grid, i, max_x, 2)
    # Convertir 0s rodeados en 1 y los 2s de vuelta en 0
    for i in range(max_y + 1):
        for j in range(max_x + 1):
            if grid[i][j] == 0:
                grid[i][j] = 1
            elif grid[i][j] == 2:
                grid[i][j] = 0

def flood_fill(grid, x, y, fill_value):
    if x < 0 or x >= len(grid) or y < 0 or y >= len(grid[0]) or grid[x][y] != 0:
        return
    grid[x][y] = fill_value
    flood_fill(grid, x + 1, y, fill_value)
    flood_fill(grid, x - 1, y, fill_value)
    flood_fill(grid, x, y + 1, fill_value)
    flood_fill(grid, x, y - 1, fill_value)

# Llenar áreas cerradas
fill_enclosed_areas(mapa_celdas, max_y, max_x)

# Colocar 'O' en el mapa generado en las posiciones originales
for (x, y) in original_positions_o:
    if y < len(mapa_celdas) and x < len(mapa_celdas[0]):
        mapa_celdas[y][x] = '#'

with open("map.txt", "w") as f:
    for row in mapa_celdas:
        for cell in row:
            if cell == 1:
                f.write("O")
            elif cell == '#':
                f.write("#")  # punto de carga
            else:
                f.write(" ")
        f.write("\n")

# exit stats
if my_robot.collisions > 0:
    print(f"el robot se ha golpeado {my_robot.collisions} veces")

if my_robot.check_battery:
    print(f"nivel de batería final: {my_robot.sensor['battery']}")
