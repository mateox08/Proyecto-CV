"""
Versión mínima: perímetro de la Ventana de Viviani con suma de Riemann.

Una sola ventana con lo indispensable: R, n, botón Calcular y el resultado.
Usa la misma suma de Riemann (punto medio) que el programa de consola.
"""

import tkinter as tk

from perimetro_viviani import RAZON_REFERENCIA, suma_de_riemann


def calcular(*_):
    try:
        radio = float(entrada_radio.get().replace(",", "."))
        n = int(entrada_n.get())
        salida.set("Calculando...")
        ventana.update_idletasks()
        perimetro = suma_de_riemann(radio, n)
    except ValueError as error:
        mensaje = str(error)
        if "could not convert" in mensaje or "invalid literal" in mensaje:
            mensaje = "R debe ser un número y n un entero."
        salida.set(f"Error: {mensaje}")
        return
    referencia = RAZON_REFERENCIA * radio
    error_rel = abs(perimetro - referencia) / referencia * 100
    salida.set(
        f"Perímetro ≈ {perimetro:.6f} cm\n"
        f"Valor de control: {referencia:.6f} cm\n"
        f"Error relativo: {error_rel:.2e} %"
    )


ventana = tk.Tk()
ventana.title("Perímetro de la Ventana de Viviani")
ventana.resizable(False, False)

tk.Label(ventana, text="Radio R (cm):").grid(
    row=0, column=0, sticky="e", padx=8, pady=4
)
entrada_radio = tk.Entry(ventana, width=15)
entrada_radio.grid(row=0, column=1, padx=8, pady=4)

tk.Label(ventana, text="Subintervalos n:").grid(
    row=1, column=0, sticky="e", padx=8, pady=4
)
entrada_n = tk.Entry(ventana, width=15)
entrada_n.grid(row=1, column=1, padx=8, pady=4)

tk.Button(ventana, text="Calcular", command=calcular).grid(
    row=2, column=0, columnspan=2, pady=6
)

salida = tk.StringVar()
tk.Label(ventana, textvariable=salida, justify="left").grid(
    row=3, column=0, columnspan=2, padx=8, pady=(0, 8)
)

ventana.bind("<Return>", calcular)
entrada_radio.focus()

if __name__ == "__main__":
    ventana.mainloop()
