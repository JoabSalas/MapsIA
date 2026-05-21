import tkinter as tk
import networkx as nx
import random
import json
import os

HISTORIAL_FILE = "historial.json"

# Crear grafo ficticio 10x10
G = nx.grid_2d_graph(10, 10)
letters = "ABCDEFGHIJ"
for (x, y) in G.nodes():
    G.nodes[(x, y)]["label"] = f"{letters[y]}{x+1}"

# Pesos iniciales
for u, v in G.edges():
    G.edges[u, v]["time"] = 1

# Cargar historial si existe
if os.path.exists(HISTORIAL_FILE):
    with open(HISTORIAL_FILE, "r") as f:
        historial_trafico = json.load(f)
    for calle, tiempos in historial_trafico.items():
        promedio = sum(tiempos) / len(tiempos)
        u, v = eval(calle)
        G.edges[u, v]["time"] = promedio
else:
    historial_trafico = {}

# Tráfico actual aleatorio
trafico_pesado = random.sample(list(G.edges()), k=20)
for u, v in trafico_pesado:
    G.edges[u, v]["time"] += 4

# Semáforos en 7 puntos
semaforos = random.sample(list(G.nodes()), k=7)

def get_node_by_label(label):
    for n, d in G.nodes(data=True):
        if d["label"] == label:
            return n
    return None

def dibujar_mapa():
    canvas.delete("all")
    for i in range(11):
        canvas.create_line(0, i*cell_size, 10*cell_size, i*cell_size, fill="gray")
        if i < 10:
            canvas.create_text(-10+cell_size/2, i*cell_size+cell_size/2,
                               text=letters[i], anchor="e", font=("Arial", 10, "bold"))
    for j in range(11):
        canvas.create_line(j*cell_size, 0, j*cell_size, 10*cell_size, fill="gray")
        if j < 10:
            canvas.create_text(j*cell_size+cell_size/2, -10+cell_size/2,
                               text=str(j+1), anchor="s", font=("Arial", 10, "bold"))
    # Calles con tráfico pesado
    for u, v in trafico_pesado:
        x1, y1 = u
        x2, y2 = v
        canvas.create_line(x1*cell_size+cell_size/2, y1*cell_size+cell_size/2,
                           x2*cell_size+cell_size/2, y2*cell_size+cell_size/2,
                           fill="orange", width=3)
    # Semáforos como círculos rojos
    for x, y in semaforos:
        canvas.create_oval(x*cell_size+25, y*cell_size+25,
                           x*cell_size+35, y*cell_size+35, fill="red")

def registrar_trafico(ruta):
    for i in range(len(ruta)-1):
        u, v = ruta[i], ruta[i+1]
        calle = str((u, v))
        if calle not in historial_trafico:
            historial_trafico[calle] = []
        historial_trafico[calle].append(G.edges[u, v]["time"])
    with open(HISTORIAL_FILE, "w") as f:
        json.dump(historial_trafico, f)

def calcular_ruta():
    start_label = entry_inicio.get().strip().upper()
    end_label = entry_destino.get().strip().upper()
    start = get_node_by_label(start_label)
    end = get_node_by_label(end_label)

    if not start or not end:
        comentarios_text.delete("1.0", tk.END)
        comentarios_text.insert(tk.END, "Error: coordenadas inválidas")
        return

    # Ruta más corta
    ruta_corta = nx.shortest_path(G, start, end)
    distancia_corta = len(ruta_corta) - 1

    # Ruta optimizada con tráfico y semáforos
    def peso(u, v, d):
        tiempo = d["time"]
        if u in semaforos or v in semaforos:
            tiempo += 3
        return tiempo

    ruta_rapida = nx.shortest_path(G, start, end, weight=peso)
    tiempo_total = sum(peso(ruta_rapida[i], ruta_rapida[i+1], G.edges[ruta_rapida[i], ruta_rapida[i+1]]) for i in range(len(ruta_rapida)-1))

    registrar_trafico(ruta_rapida)
    dibujar_mapa()

    # Dibujar ruta rápida
    for k in range(len(ruta_rapida)-1):
        x1, y1 = ruta_rapida[k]
        x2, y2 = ruta_rapida[k+1]
        canvas.create_line(x1*cell_size+cell_size/2, y1*cell_size+cell_size/2,
                           x2*cell_size+cell_size/2, y2*cell_size+cell_size/2,
                           fill="red", width=3)

    # Marcadores
    sx, sy = start
    ex, ey = end
    canvas.create_oval(sx*cell_size+20, sy*cell_size+20,
                       sx*cell_size+40, sy*cell_size+40, fill="green")
    canvas.create_text(sx*cell_size+30, sy*cell_size+10, text=start_label, font=("Arial", 10, "bold"))

    canvas.create_oval(ex*cell_size+20, ey*cell_size+20,
                       ex*cell_size+40, ey*cell_size+40, fill="blue")
    canvas.create_text(ex*cell_size+30, ey*cell_size+10, text=end_label, font=("Arial", 10, "bold"))

    # Panel lateral
    comentarios_text.delete("1.0", tk.END)
    comentarios_text.insert(tk.END, f"Comparativo de rutas:\n")
    comentarios_text.insert(tk.END, f"- Ruta más corta: {distancia_corta} cuadras\n")
    comentarios_text.insert(tk.END, f"- Ruta más rápida: {tiempo_total:.1f} min\n\n")

    comentarios_text.insert(tk.END, "Semáforos en el mapa:\n")
    for x, y in semaforos:
        comentarios_text.insert(tk.END, f"{G.nodes[(x,y)]['label']} (retraso +3 min)\n")
    comentarios_text.insert(tk.END, "\nCondiciones actuales (aleatorias):\n")
    for u, v in trafico_pesado:
        comentarios_text.insert(tk.END, f"{G.nodes[u]['label']} ↔ {G.nodes[v]['label']}: {G.edges[u,v]['time']} min\n")
    comentarios_text.insert(tk.END, "\nHistorial aprendido:\n")
    for calle, tiempos in historial_trafico.items():
        promedio = sum(tiempos) / len(tiempos)
        u, v = eval(calle)
        comentarios_text.insert(tk.END, f"{G.nodes[u]['label']} ↔ {G.nodes[v]['label']}: {promedio:.1f} min\n")

# Interfaz
root = tk.Tk()
root.title("Mapa ficticio 10x10 con IA y semáforos")
root.geometry("1150x750")

cell_size = 60

frame_main = tk.Frame(root)
frame_main.pack(fill="both", expand=True)

canvas = tk.Canvas(frame_main, width=650, height=650, bg="white")
canvas.grid(row=0, column=0, padx=10, pady=10)

frame_side = tk.Frame(frame_main, width=400, height=650, bg="lightgray")
frame_side.grid(row=0, column=1, padx=10, pady=10, sticky="n")

comentarios_text = tk.Text(frame_side, wrap="word", width=50, height=35)
comentarios_text.pack(padx=10, pady=10)

dibujar_mapa()

frame_inputs = tk.Frame(root)
frame_inputs.pack(pady=10)

tk.Label(frame_inputs, text="Inicio (ej: A1):").grid(row=0, column=0, padx=5)
entry_inicio = tk.Entry(frame_inputs)
entry_inicio.grid(row=0, column=1, padx=5)

tk.Label(frame_inputs, text="Destino (ej: J10):").grid(row=0, column=2, padx=5)
entry_destino = tk.Entry(frame_inputs)
entry_destino.grid(row=0, column=3, padx=5)

btn_calcular = tk.Button(frame_inputs, text="Calcular Ruta", command=calcular_ruta)
btn_calcular.grid(row=0, column=4, padx=5)

root.mainloop()
