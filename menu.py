import tkinter as tk
import subprocess
import sys

# Crear la ventana principal
root = tk.Tk()
root.title("MapsIA")
root.geometry("1200x800")  # Ventana grande pero no pantalla completa

# Label de título
title_label = tk.Label(root, text="MapsIA", font=("Arial", 36, "bold"))
title_label.pack(pady=20)

# Imagen en el centro (asumiendo que hay un archivo 'image.png' en el directorio)
try:
    photo = tk.PhotoImage(file="image.png")
    image_label = tk.Label(root, image=photo)
    image_label.pack(expand=True)
except Exception as e:
    # Si no hay imagen, mostrar un placeholder
    image_label = tk.Label(root, text="Imagen no encontrada", font=("Arial", 24))
    image_label.pack(expand=True)

# Función para navegar a menu2.py
def navigate():
    root.destroy()
    subprocess.run([sys.executable, 'menu2.py'])

# Botón abajo
button = tk.Button(root, text="navegar", font=("Arial", 18), command=navigate)
button.pack(pady=20)

# Ejecutar la aplicación
root.mainloop()