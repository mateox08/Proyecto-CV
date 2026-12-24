# Perímetro de la Ventana de Viviani con una suma de Riemann
#
# Curva:              r(t) = (R cos²t, R sen t cos t, R sen t),  t de 0 a 2π
# Longitud de arco:   L = integral de 0 a 2π de R √(1 + cos²t) dt
# Suma de Riemann:    L ≈ f(t1) Δt + f(t2) Δt + ... + f(tn) Δt

import math


# Función subintegral de la longitud de arco: f(t) = R √(1 + cos²t)
def f(t, R):
    return R * math.sqrt(1 + math.cos(t) ** 2)


# Suma de Riemann con n rectángulos
def calcular_perimetro(R, n):
    delta_t = 2 * math.pi / n  # ancho: el intervalo [0, 2π] dividido en n partes
    suma = 0
    for i in range(1, n + 1):
        t_i = (i - 0.5) * delta_t  # punto medio del subintervalo i
        suma = suma + f(t_i, R) * delta_t  # área: altura por base
    return suma


# Esta parte solo se ejecuta al abrir este archivo directamente.
# La aplicación usa calcular_perimetro sin pedir los datos por teclado.
if __name__ == "__main__":
    try:
        R = float(input("Ingrese el radio R (cm): "))
        n = int(input("Ingrese el número de subintervalos n: "))

        if R <= 0 or n <= 0:
            print("R y n deben ser mayores que cero.")
        else:
            print("Perímetro aproximado:", round(calcular_perimetro(R, n), 6), "cm")
    except ValueError:  # lo que se escribió no se pudo convertir en número
        print("R debe ser un número (ejemplo: 7.5) y n un entero (ejemplo: 20).")
