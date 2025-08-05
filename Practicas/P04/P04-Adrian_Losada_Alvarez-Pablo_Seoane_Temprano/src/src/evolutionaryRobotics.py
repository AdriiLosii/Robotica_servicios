#!/usr/bin/env python3
import time
import numpy as np
import rospy
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_srvs.srv import Empty
from rosgraph_msgs.msg import Clock

# Initialize ROS node
rospy.init_node('evolutionary_robotics')

# Velocity publisher
pub_vel = rospy.Publisher('/robot/cmd_vel', Twist, queue_size=10)

# Global variables
scan = np.zeros(6)  # Front and back sensor readings
scan_front_new = False
scan_back_new = False
crash = False
crash_distance = 0.25
fness = 0.0

# Metrics for reinforcement
total_distance = 0.0
avg_obstacle_distance = 0.0
min_obstacle_distance = float('inf')
previous_position = None
current_velocity = Twist()

# Neural Network Class
class MLP:
    def __init__(self, units=None):
        self.weights = []
        self.activation = []
        if units:
            self.units = units
            self.layers = len(units) - 1
            for i in range(self.layers):
                W = np.random.rand(self.units[i+1], self.units[i] + 1)
                self.weights.append(0.05 * (W - 0.5))
                self.activation.append(np.tanh if i < self.layers - 1 else lambda x: x)
        else:
            self.units = []
            self.layers = 0

    def __call__(self, x):
        y = np.copy(x)
        for l in range(self.layers):
            yHat = np.insert(y, 0, 1.0)
            y = self.activation[l](np.matmul(self.weights[l], yHat))
        return y

    def save(self, filename):
        with open(filename, "w") as fd:
            fd.write("MLPv0\nunits:\n{}\n".format(self.units))
            for i in range(self.layers):
                fd.write("W{{{}}}:\n".format(i))
                np.savetxt(fd, self.weights[i])
                fd.write("A{{{}}}:\n{}\n".format(i, 'tanh' if self.activation[i] == np.tanh else 'lin'))


    def number_of_weights(self):
        return sum((self.units[i] + 1) * self.units[i + 1] for i in range(self.layers))

    def vector_as_weights(self, w):
        size = self.number_of_weights()
        if len(w) != size:
            raise ValueError(f"Tamaño del vector ({len(w)}) no coincide con el esperado ({size}).")
        idx = 0
        for l in range(self.layers):
            layer_size = (self.units[l] + 1) * self.units[l + 1]
            self.weights[l] = w[idx: idx + layer_size].reshape((self.units[l + 1], self.units[l] + 1))
            idx += layer_size

# Constantes de fitness
# probar k1=1.518321664926436, k2=7.702553039146964, k3=12.364186245344719
# 'k1': 6.527779836101111, 'k2': 1.0955370191560558, 'k3': 9.52618342409902
k1 = 2  # Peso para las distancias normalizadas
k2 = 4  # Peso para la velocidad lineal
k3 = 13  # Peso para la velocidad angular
max_linear_velocity = 0.5  # Máxima velocidad lineal
max_angular_velocity = 0.5  # Máxima velocidad angular

# Callbacks actualizados
def laser_cb(L):
    global scan, scan_front_new, crash

    if 'front' in L.header.frame_id:
        scan[:6] = L.ranges[:6]
        scan_front_new = True

    if scan_front_new:
        scan_front_new = False

        min_dist = min(scan)
        max_scan = np.max(scan)
        normalized_scan = scan / (max_scan if max_scan > 0 else 1.0)  # Normalización segura
        output = nn(normalized_scan)
        current_velocity.linear.x = max(0.1, min(output[0] * max_linear_velocity, max_linear_velocity))
        current_velocity.angular.z = max(-max_angular_velocity, min(output[1] * max_angular_velocity, max_angular_velocity))
        pub_vel.publish(current_velocity)

        if min_dist < crash_distance or np.isnan(min_dist):
            crash = True

Tinit = None
clock_state = 0

def clock_cb(t):
    global Tinit, clock_state, crash
    simulation_time = 120   # Change this to set your simulation time
                         # to compute the fitness
    if clock_state == 0:
        return
    elif clock_state == 1:
        Tinit = t.clock
        clock_state = 2
    elif clock_state == 2:
        if t.clock.secs - Tinit.secs > simulation_time or crash:
            clock_state = 0

# Subscribers
sub_front = rospy.Subscriber('/robot/laser_front/scan', LaserScan, laser_cb)
sub_clock = rospy.Subscriber('/clock', Clock, clock_cb)

# Genetic Algorithm Class
class GeneticAlgorithm:
    def __init__(self, params):
        self.dim = params['dim']
        self.pop_size = params['pop_size']
        self.max_iter = params['max_iter']
        self.mutation_rate = params['mutation_rate']
        self.mutation_sigma = params['mutation_sigma']
        self.performace_stop = params['performace_stop']
        self.similarity_stop = params['similarity_stop']
        self.population = [np.random.uniform(-1, 1, self.dim) for _ in range(self.pop_size)]
        self.score = np.zeros(self.pop_size)
        self.score_prev = np.zeros(self.pop_size)

    def random_individual(self):
        return np.random.uniform(-1, 1, self.dim)

    def parents(self):
        total_fitness = np.sum(self.score)
        
        # Si total_fitness es 0 o NaN, seleccionar padres aleatoriamente
        if total_fitness <= 0 or np.isnan(total_fitness):
            print("Advertencia: total_fitness es 0 o NaN. Seleccionando padres aleatoriamente.")
            indices = np.random.choice(range(self.pop_size), size=2, replace=False)
        else:
            # Calcular probabilidades, asegurándose de que sean válidas
            probabilities = self.score / total_fitness
            probabilities = np.nan_to_num(probabilities, nan=0.0, posinf=0.0, neginf=0.0)
            probabilities = np.clip(probabilities, 0.0, 1.0)  # Asegurar valores entre 0 y 1
            if np.sum(probabilities) == 0:
                probabilities = np.ones(self.pop_size) / self.pop_size  # Uniforme si no hay fitness distinguible
            
            indices = np.random.choice(range(self.pop_size), size=2, p=probabilities, replace=False)
        
        return self.population[indices[0]], self.population[indices[1]]

    def crossover(self, p1, p2):
        crossover_point = np.random.randint(1, self.dim)
        child1 = np.concatenate((p1[:crossover_point], p2[crossover_point:]))
        child2 = np.concatenate((p2[:crossover_point], p1[crossover_point:]))
        return child1, child2

    def mutation(self, c):
        mutations = np.random.rand(self.dim) < self.mutation_rate
        c[mutations] += np.random.normal(0, self.mutation_sigma, size=mutations.sum())
        return c

    def fitness(self, w):
        rospy.wait_for_service('/gazebo/reset_world')
        reset_world = rospy.ServiceProxy('/gazebo/reset_world', Empty)
        reset_world()

        global clock_state, crash, fness, nn, Tinit

        nn.vector_as_weights(w)
        crash = False
        fness = 0
        total_normalized_distance = 0.0
        total_linear_velocity = 0.0
        total_angular_velocity = 0.0
        stationary_time = 0  # Tiempo acumulado en estado estacionario

        clock_state = 1  # Inicia simulación
        rospy.sleep(0.1)  # Pausa inicial para estabilizar

        # Historial de lecturas láser para detectar estancamientos
        previous_scan = np.zeros_like(scan)
        no_change_count = 0  # Contador para lecturas láser sin cambios
        no_change_threshold = 5  # Número de iteraciones sin cambios para penalizar

        while clock_state != 0:
            if crash:
                print("Colisión detectada. Finalizando simulación de este individuo.")
                clock_state = 0
                break

            # Leer velocidades
            twist_msg = rospy.wait_for_message('/robot/cmd_vel', Twist, timeout=0.1)
            total_linear_velocity += twist_msg.linear.x / max_linear_velocity
            total_angular_velocity += abs(twist_msg.angular.z) / max_angular_velocity

            # Leer escáner láser
            scan_data = np.copy(scan)
            max_scan = np.max(scan_data)
            normalized_scan = scan_data / (max_scan if max_scan > 0 else 1.0)
            total_normalized_distance += np.sum(normalized_scan)

            # Detectar estancamientos (poco cambio en lecturas láser)
            if np.allclose(scan_data, previous_scan, atol=0.01):  # Cambio insignificante
                no_change_count += 1
            else:
                no_change_count = 0  # Reiniciar si hay cambios
            previous_scan = np.copy(scan_data)

            if no_change_count >= no_change_threshold:
                stationary_time += 1  # Penalizar tiempo estacionario

            rospy.sleep(0.1)  # Reducir carga de CPU

        # Ajustar fitness según métricas recolectadas
        fness += k1 * total_normalized_distance
        fness += k2 * total_linear_velocity
        fness -= k3 * total_angular_velocity

        # Validar valores de fitness
        if np.isnan(fness) or np.isinf(fness) or fness < 0:
            fness = 0.0

        print(f"Fitness calculado: {fness}")
        return fness

    def optimize(self):
        best_individual = None
        best_fitness = float('-inf')  # Inicializamos con un valor muy bajo para el fitness

        for iteration in range(self.max_iter):
            print(f"\n=== Iteración {iteration + 1} / {self.max_iter} ===")
            self.score_prev = np.copy(self.score)

            for i, individual in enumerate(self.population):
                self.score[i] = self.fitness(individual)
                if np.isnan(self.score[i]):
                    print(f"Advertencia: Fitness NaN para el individuo {i}. Asignando valor por defecto.")
                    self.score[i] = -1000

                # Actualizamos el mejor individuo y su fitness si encontramos uno mejor
                if self.score[i] > best_fitness:
                    best_fitness = self.score[i]
                    best_individual = individual

            print(f"Fitness de la población: {self.score}")
            print(f"Suma de fitness: {np.sum(self.score)}")

            if np.abs(np.mean(self.score) - np.mean(self.score_prev)) < self.performace_stop:
                print("Condición de parada alcanzada: mejora promedio del fitness es mínima.")
                break

            new_population = []
            while len(new_population) < self.pop_size:
                p1, p2 = self.parents()
                child1, child2 = self.crossover(p1, p2)
                new_population.append(self.mutation(child1))
                if len(new_population) < self.pop_size:
                    new_population.append(self.mutation(child2))

            self.population = new_population

        # Al final devolvemos el mejor individuo encontrado durante todas las generaciones
        print(f"Mejor fitness final: {best_fitness}")
        return best_individual

# Main Program
if __name__ == '__main__':
    units = [6, 5, 4, 3, 2]
    nn = MLP(units)

    # Configuraciones iniciales del algoritmo genético
    base_GAParams = {
        'dim': nn.number_of_weights(),  # Dimensión según la red neuronal
        'pop_size': 20,                # Tamaño de la población
        'max_iter': 50,                # Número máximo de iteraciones
        'mutation_rate': 0.1,        # Tasa de mutación
        'mutation_sigma': 0.5,         # Desviación estándar de la mutación
        'performace_stop': 1e-3,       # Condición de parada por rendimiento
        'similarity_stop': 0.8         # Condición de parada por similitud
    }

    # Iniciar algoritmo genético
    ga = GeneticAlgorithm(base_GAParams)
    best_individual = ga.optimize()

    # Guardar mejor individuo
    nn.vector_as_weights(best_individual)
    nn.save("best_individual.net")
