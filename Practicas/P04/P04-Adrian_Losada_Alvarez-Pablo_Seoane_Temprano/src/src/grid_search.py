#!/usr/bin/env python3

import optuna
import rospy
import numpy as np
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from std_srvs.srv import Empty
from rosgraph_msgs.msg import Clock

# Variables globales
fness = 0.0
scan = np.zeros(6)
crash = False
clock_state = 0
max_linear_velocity = 0.5
max_angular_velocity = 0.5
current_velocity = Twist()
crash_distance = 0.25
scan_front_new = False
nn = None
Tinit = None

# Nodo ROS
rospy.init_node('bayesian_optimization_robot', anonymous=True)

# Publicador de velocidad
pub_vel = rospy.Publisher('/robot/cmd_vel', Twist, queue_size=10)

def laser_cb(L):
    global scan, scan_front_new, crash, nn, current_velocity

    if 'front' in L.header.frame_id:
        scan[:6] = L.ranges[:6]
        scan_front_new = True

    if scan_front_new:
        scan_front_new = False

        if nn is None:
            return

        min_dist = min(scan)
        max_scan = np.max(scan)
        normalized_scan = scan / (max_scan if max_scan > 0 else 1.0)
        output = nn(normalized_scan)
        current_velocity.linear.x = max(0.1, min(output[0] * max_linear_velocity, max_linear_velocity))
        current_velocity.angular.z = max(-max_angular_velocity, min(output[1] * max_angular_velocity, max_angular_velocity))
        pub_vel.publish(current_velocity)

        if min_dist < crash_distance or np.isnan(min_dist):
            crash = True

def clock_cb(t):
    global Tinit, clock_state, crash
    simulation_time = 120
    if clock_state == 0:
        return
    elif clock_state == 1:
        Tinit = t.clock
        clock_state = 2
    elif clock_state == 2:
        if t.clock.secs - Tinit.secs > simulation_time or crash:
            clock_state = 0

def odom_cb(o):
    pass

sub_front = rospy.Subscriber('/robot/laser_front/scan', LaserScan, laser_cb)
sub_odom = rospy.Subscriber('/odom', Odometry, odom_cb)
sub_clock = rospy.Subscriber('/clock', Clock, clock_cb)

# Servicio de reinicio
rospy.wait_for_service('/gazebo/reset_world')
reset_world = rospy.ServiceProxy('/gazebo/reset_world', Empty)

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
            raise ValueError("Tamano del vector ({}) no coincide con el esperado ({}).".format(len(w), size))
        idx = 0
        for l in range(self.layers):
            layer_size = (self.units[l] + 1) * self.units[l + 1]
            self.weights[l] = w[idx: idx + layer_size].reshape((self.units[l + 1], self.units[l] + 1))
            idx += layer_size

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
        self.k1 = 1
        self.k2 = 1
        self.k3 = 5
    
    def random_individual(self):
        return np.random.uniform(-1, 1, self.dim)
    
    def parents(self):
        total_fitness = np.sum(self.score)
        
        if total_fitness <= 0 or np.isnan(total_fitness):
            print("Advertencia: total_fitness es 0 o NaN. Seleccionando padres aleatoriamente.")
            indices = np.random.choice(range(self.pop_size), size=2, replace=False)
        else:
            probabilities = self.score / total_fitness
            probabilities = np.nan_to_num(probabilities, nan=0.0, posinf=0.0, neginf=0.0)
            probabilities = np.clip(probabilities, 0.0, 1.0)
            if np.sum(probabilities) == 0:
                probabilities = np.ones(self.pop_size) / self.pop_size
            
            indices = np.random.choice(range(self.pop_size), size=2, p=probabilities, replace=False)
        
        return self.population[indices[0]], self.population[indices[1]]

    def crossover(self, p1, p2):
        crossover_point = np.random.randint(1, self.dim)
        child1 = np.concatenate((p1[:crossover_point], p2[crossover_point:]))
        child2 = np.concatenate((p2[:crossover_point], p1[crossover_point:]))
        return child1, child2
    
    def mutate(self, c):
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
        fness = 0.0
        total_normalized_distance = 0.0
        total_linear_velocity = 0.0
        total_angular_velocity = 0.0
        stationary_time = 0

        total_distance = 0.0

        clock_state = 1
        rospy.sleep(0.1)

        previous_scan = np.zeros_like(scan)
        no_change_count = 0
        no_change_threshold = 5

        # Variables para medir distancia cada 5 segundos
        start_position = None
        start_time = rospy.get_time()

        while clock_state != 0:
            if crash:
                print("Colision detectada. Finalizando simulacion de este individuo.")
                clock_state = 0
                break

            try:
                odom_msg = rospy.wait_for_message('/robot/odom', Odometry, timeout=0.1)
                position = (odom_msg.pose.pose.position.x, odom_msg.pose.pose.position.y)
                
                # Medir distancia cada 5 segundos
                current_time = rospy.get_time()
                if start_position is None:
                    # Primera asignacion
                    start_position = position
                    start_time = current_time
                else:
                    # Comprobar si han pasado 5 segundos
                    if (current_time - start_time) >= 10.0:
                        dx_5s = position[0] - start_position[0]
                        dy_5s = position[1] - start_position[1]
                        distance_5s = np.sqrt(dx_5s**2 + dy_5s**2)
                        total_distance += distance_5s
                        #print(f"Distancia recorrida en los ultimos 5s: {distance_5s}")
                        # Actualizar inicio para la siguiente medicion
                        start_position = position
                        start_time = current_time

            except rospy.ROSException:
                print("Advertencia: No se pudo leer el mensaje de odometria.")
                pass

            try:
                twist_msg = rospy.wait_for_message('/robot/cmd_vel', Twist, timeout=0.1)
                total_linear_velocity += twist_msg.linear.x / max_linear_velocity
                total_angular_velocity += abs(twist_msg.angular.z) / max_angular_velocity
            except rospy.ROSException:
                pass

            scan_data = np.copy(scan)
            max_scan_val = np.max(scan_data)
            normalized_scan = scan_data / (max_scan_val if max_scan_val > 0 else 1.0)
            total_normalized_distance += np.sum(normalized_scan)

            if np.allclose(scan_data, previous_scan, atol=0.01):
                no_change_count += 1
            else:
                no_change_count = 0
            previous_scan = np.copy(scan_data)

            if no_change_count >= no_change_threshold:
                stationary_time += 1

            rospy.sleep(0.1)

        # Ajustar fitness usando los atributos self.k1, self.k2, self.k3
        fness += self.k1 * total_normalized_distance
        fness += self.k2 * total_linear_velocity
        fness -= self.k3 * total_angular_velocity

        if np.isnan(fness) or np.isinf(fness) or fness < 0:
            fness = 0.0

        #print(f"Fitness calculado: {fness}, Distancia total recorrida (no usada en fness): {total_distance}")
        return fness

    def optimize(self):
        for iteration in range(self.max_iter):
            #print("\n=== Iteracion {} / {} ===".format(iteration + 1, self.max_iter))
            self.score_prev = np.copy(self.score)

            for i, individual in enumerate(self.population):
                f_val = self.fitness(individual)
                if np.isnan(f_val):
                    print("Advertencia: Fitness NaN para el individuo {}. Asignando valor por defecto.".format(i))
                    f_val = -1000
                self.score[i] = f_val

            #print("Fitness de la poblacion: {}".format(self.score))
            #print("Suma de fitness: {}".format(np.sum(self.score)))

            new_population = []
            while len(new_population) < self.pop_size:
                p1, p2 = self.parents()
                child1, child2 = self.crossover(p1, p2)
                new_population.append(self.mutate(child1))
                if len(new_population) < self.pop_size:
                    new_population.append(self.mutate(child2))

            self.population = new_population

        best_idx = np.argmax(self.score)
        return self.population[best_idx]
    
    def test_individual(self, w):
        rospy.wait_for_service('/gazebo/reset_world')
        reset_world = rospy.ServiceProxy('/gazebo/reset_world', Empty)
        reset_world()

        global clock_state, crash, nn

        nn.vector_as_weights(w)
        crash = False
        total_distance = 0.0
        positions = []

        clock_state = 1
        rospy.sleep(0.1)  # Pausa inicial

        # Variables para medir distancia cada 5 segundos
        start_position = None
        start_time = rospy.get_time()

        while clock_state != 0:
            if crash:
                print("Colision detectada. Finalizando prueba de este individuo.")
                clock_state = 0
                break

            # Lectura de odom para calcular distancia recorrida
            try:
                odom_msg = rospy.wait_for_message('/robot/odom', Odometry, timeout=0.1)
                position = (odom_msg.pose.pose.position.x, odom_msg.pose.pose.position.y)
                
                # Medir distancia cada 5 segundos
                current_time = rospy.get_time()
                if start_position is None:
                    # Primera asignacion
                    start_position = position
                    start_time = current_time
                else:
                    # Comprobar si han pasado 10 segundos
                    if (current_time - start_time) >= 10.0:
                        dx_5s = position[0] - start_position[0]
                        dy_5s = position[1] - start_position[1]
                        distance_5s = np.sqrt(dx_5s**2 + dy_5s**2)
                        total_distance += distance_5s
                        #print(f"Distancia recorrida en los ultimos 5s: {distance_5s}")
                        # Actualizar inicio para la siguiente medicion
                        start_position = position
                        start_time = current_time

            except rospy.ROSException:
                print("Advertencia: No se pudo leer el mensaje de odometria.")
                pass

            rospy.sleep(0.1)

        print(f"Desplazamiento total del individuo: {total_distance}")
        return total_distance

def objective(trial):
    global nn

    k1 = trial.suggest_float('k1', 1, 10)
    k2 = trial.suggest_float('k2', 1, 10)
    k3 = trial.suggest_float('k3', 4, 20)

    nn = MLP([6, 5, 4, 3, 2])

    ga = GeneticAlgorithm({
        'dim': nn.number_of_weights(),
        'pop_size': 10,
        'max_iter': 15,
        'mutation_rate': 0.1,
        'mutation_sigma': 0.5,
        'performace_stop': 1e-3,
        'similarity_stop': 0.8
    })
    ga.k1 = k1
    ga.k2 = k2
    ga.k3 = k3

    # Ejecutar entrenamiento completo (optimizacion GA)
    best_candidate = ga.optimize()

    # Evaluar el mejor candidato luego del entrenamiento
    avg_displacement = ga.test_individual(best_candidate)
    print("Evaluacion final con k1={}, k2={}, k3={} -> Desplazamiento: {}".format(k1, k2, k3, avg_displacement))

    # Retornamos el desplazamiento como el valor a maximizar por Optuna
    return avg_displacement

# Ejecutar Optuna
study = optuna.create_study(direction='maximize')
study.optimize(objective, n_trials=60)

# Imprimir mejores parametros
print("Mejores parametros encontrados: {}".format(study.best_params))
print("Mejor desplazamiento promedio: {}".format(study.best_value))
