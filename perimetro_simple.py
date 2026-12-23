# Perímetro de la Ventana de Viviani con una suma de Riemann
#
# Curva:              r(t) = (R cos²t, R sen t cos t, R sen t),  t de 0 a 2π
# Longitud de arco:   L = integral de 0 a 2π de R √(1 + cos²t) dt
# Suma de Riemann:    L ≈ f(t1) Δt + f(t2) Δt + ... + f(tn) Δt

import math


# Función subintegral de la longitud de arco: f(t) = R √(1 + cos²t)
def f(t, R):
    return R * math.sqrt(1 + math.cos(t) ** 2)


# 1. El usuario ingresa los datos
R = float(input("Ingrese el radio R (cm): "))
n = int(input("Ingrese el número de subintervalos n: "))

if R <= 0 or n <= 0:
    print("R y n deben ser mayores que cero.")
else:
    # 2. Ancho de cada subintervalo: el intervalo [0, 2π] dividido en n partes
    delta_t = 2 * math.pi / n

    # 3. Se suman las áreas de los n rectángulos
    suma = 0
    for i in range(1, n + 1):
        t_i = (i - 0.5) * delta_t  # punto medio del subintervalo i
        suma = suma + f(t_i, R) * delta_t  # altura por base

    # 4. Se muestra el resultado
    print("Perímetro aproximado:", round(suma, 6), "cm")
