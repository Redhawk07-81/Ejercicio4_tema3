import tkinter as tk
from tkinter import simpledialog
from math import radians, cos, sin, atan2, degrees, sqrt
from random import randint, choice, random, uniform

# ---- Clase Disparo ----
class Disparo:
    def __init__(self, x, y, objetivo, rumbo):
        self.x = x
        self.y = y
        self.objetivo = objetivo
        self.velocidad = 8
        self.rumbo = rumbo
        self.activo = True

    def mover(self):
        if not self.objetivo or not self.activo:
            self.activo = False
            return
        dx = self.objetivo.posicionX - self.x
        dy = self.objetivo.posicionY - self.y
        dist = sqrt(dx**2 + dy**2)
        if dist < 10:
            self.objetivo.vida -= 10
            self.activo = False
            print(f"{self.objetivo.nombre} ha sido impactado. Vida restante: {self.objetivo.vida}")
            return
        if dist > 0:
            self.x += (dx / dist) * self.velocidad
            self.y += (dy / dist) * self.velocidad


# ---- Clase Estela ----
class Estela:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tiempo_vida = 40
        self.dx = uniform(-0.3, 0.3)
        self.dy = uniform(-0.3, 0.3)

    def tick(self):
        self.x += self.dx
        self.y += self.dy
        self.tiempo_vida -= 1
        return self.tiempo_vida > 0


# ---- Clase Barco ----
class Barco:
    def __init__(self, nombre, x, y, velocidad, rumbo, municion):
        self.nombre = nombre
        self.posicionX = x
        self.posicionY = y
        self.velocidad = max(0, min(velocidad, 20))
        self.rumbo = max(1, min(rumbo, 359))
        self.municion = municion
        self.autonomo = True
        self.tiempo_disparo = 0
        self.vida = 100
        self.disparos = []
        self.estela = []
        self.ancho = 22
        self.alto = 12

    def disparar(self, objetivo):
        if self.municion > 0 and self.tiempo_disparo <= 0:
            ang = radians(self.rumbo)
            proa_x = self.posicionX + cos(ang) * (self.ancho / 2)
            proa_y = self.posicionY + sin(ang) * (self.ancho / 2)
            self.municion -= 1
            self.tiempo_disparo = 20
            self.disparos.append(Disparo(proa_x, proa_y, objetivo, self.rumbo))
            return True
        return False

    def setVelocidad(self, v):
        self.velocidad = max(0, min(20, v))

    def setRumbo(self, r):
        self.rumbo = (r - 1) % 359 + 1

    def tick_disparo(self):
        if self.tiempo_disparo > 0:
            self.tiempo_disparo -= 1

    def regenerar_vida(self):
        if self.vida < 100:
            self.vida += 0.05

    def get_ellipse_points(self, num_points=20):
        ang = radians(self.rumbo)
        cos_a, sin_a = cos(ang), sin(ang)
        puntos = []
        for i in range(num_points):
            t = 2 * 3.1416 * i / num_points
            x = (self.ancho / 2) * cos(t)
            y = (self.alto / 2) * sin(t)
            xr = x * cos_a - y * sin_a + self.posicionX
            yr = x * sin_a + y * cos_a + self.posicionY
            puntos.append((xr, yr))
        return puntos


# ---- Simulador ----
class SimuladorBarcos:
    def __init__(self, master):
        self.master = master
        self.master.title("Simulador de Batalla Naval — Estelas Turbulentas 🌊")
        self.barcos = []
        self.width = 800
        self.height = 500

        self.canvas = tk.Canvas(master, width=self.width, height=self.height)
        self.canvas.pack()

        frame = tk.Frame(master)
        frame.pack(pady=10)

        tk.Button(frame, text="Crear Barco", command=self.crear_barco).grid(row=0, column=0, padx=5)
        tk.Button(frame, text="Duplicar Barco", command=self.duplicar_barco).grid(row=0, column=1, padx=5)
        tk.Button(frame, text="Disparar", command=self.disparar_barco).grid(row=0, column=2, padx=5)
        tk.Button(frame, text="Aumentar Velocidad", command=lambda: self.cambiar_velocidad(1)).grid(row=0, column=3, padx=5)
        tk.Button(frame, text="Disminuir Velocidad", command=lambda: self.cambiar_velocidad(-1)).grid(row=0, column=4, padx=5)
        tk.Button(frame, text="Girar Derecha", command=lambda: self.cambiar_rumbo(10)).grid(row=0, column=5, padx=5)
        tk.Button(frame, text="Girar Izquierda", command=lambda: self.cambiar_rumbo(-10)).grid(row=0, column=6, padx=5)

        self.selector = tk.StringVar()
        self.selector.set("Selecciona un barco")
        self.option_menu = tk.OptionMenu(frame, self.selector, ())
        self.option_menu.grid(row=1, column=0, columnspan=7, pady=10)

        self.actualizar_canvas()

    # ---------- Controles ----------
    def actualizar_selector(self):
        menu = self.option_menu["menu"]
        menu.delete(0, "end")
        for barco in self.barcos:
            menu.add_command(label=barco.nombre, command=lambda b=barco: self.selector.set(b.nombre))

    def crear_barco(self):
        nombre = simpledialog.askstring("Nombre", "Introduce el nombre del barco:")
        if not nombre:
            return
        x = randint(50, self.width - 50)
        y = randint(50, self.height - 50)
        velocidad = simpledialog.askinteger("Velocidad", "Introduce la velocidad (0-20):", minvalue=0, maxvalue=20)
        rumbo = randint(1, 359)
        municion = simpledialog.askinteger("Munición", "Introduce la cantidad de munición:", minvalue=0)
        barco = Barco(nombre, x, y, velocidad, rumbo, municion)
        self.barcos.append(barco)
        self.actualizar_selector()

    def duplicar_barco(self):
        barco = self.obtener_barco_activo()
        if barco:
            nuevo_nombre = barco.nombre + "_copy"
            copy_barco = Barco(nuevo_nombre, barco.posicionX + 30, barco.posicionY + 30,
                               barco.velocidad, barco.rumbo, barco.municion)
            self.barcos.append(copy_barco)
            self.actualizar_selector()

    def obtener_barco_activo(self):
        nombre = self.selector.get()
        for barco in self.barcos:
            if barco.nombre == nombre:
                return barco
        return None

    def disparar_barco(self):
        barco = self.obtener_barco_activo()
        if barco and len(self.barcos) > 1:
            enemigos = [b for b in self.barcos if b != barco]
            objetivo = choice(enemigos)
            barco.disparar(objetivo)

    def cambiar_velocidad(self, delta):
        barco = self.obtener_barco_activo()
        if barco:
            barco.setVelocidad(max(0, min(20, barco.velocidad + delta)))
            barco.autonomo = False

    def cambiar_rumbo(self, delta):
        barco = self.obtener_barco_activo()
        if barco:
            barco.setRumbo((barco.rumbo + delta - 1) % 359 + 1)
            barco.autonomo = False

    # ---------- Movimiento ----------
    def mover_barcos(self):
        for barco in list(self.barcos):
            barco.tick_disparo()
            barco.regenerar_vida()

            if barco.vida <= 0:
                self.barcos.remove(barco)
                continue

            # Inteligencia simple
            if barco.autonomo and self.barcos:
                enemigos = [b for b in self.barcos if b != barco]
                if enemigos:
                    objetivo = min(enemigos, key=lambda b: sqrt((b.posicionX - barco.posicionX)**2 + (b.posicionY - barco.posicionY)**2))
                    dx = objetivo.posicionX - barco.posicionX
                    dy = objetivo.posicionY - barco.posicionY
                    distancia = sqrt(dx**2 + dy**2)

                    cerca = False
                    for otro in enemigos:
                        dist2 = sqrt((otro.posicionX - barco.posicionX)**2 + (otro.posicionY - barco.posicionY)**2)
                        if dist2 < 50:
                            cerca = True
                            giro = 25 if random() < 0.5 else -25
                            barco.setRumbo(barco.rumbo + giro)
                            break

                    if not cerca:
                        angulo = degrees(atan2(dy, dx))
                        barco.setRumbo(angulo)

                    if distancia < 200:
                        barco.disparar(objetivo)

            rad = radians(barco.rumbo)
            barco.posicionX += barco.velocidad * cos(rad) * 0.1
            barco.posicionY += barco.velocidad * sin(rad) * 0.1

            # Generar estela turbulenta
            if barco.velocidad > 0.5:
                popa_x = barco.posicionX - cos(rad) * (barco.ancho / 2)
                popa_y = barco.posicionY - sin(rad) * (barco.ancho / 2)
                barco.estela.append(Estela(popa_x, popa_y))

            barco.estela = [e for e in barco.estela if e.tick()]

            # Rebotes
            if barco.posicionX <= 0 or barco.posicionX >= self.width:
                barco.rumbo = (180 - barco.rumbo) % 360
            if barco.posicionY <= 0 or barco.posicionY >= self.height:
                barco.rumbo = (-barco.rumbo) % 360

            # Colisiones simples
            for otro in self.barcos:
                if otro == barco:
                    continue
                dist = sqrt((barco.posicionX - otro.posicionX)**2 + (barco.posicionY - otro.posicionY)**2)
                if dist < 20:
                    daño = (barco.velocidad + otro.velocidad) * 0.5
                    barco.vida -= daño
                    otro.vida -= daño

            for disparo in barco.disparos:
                disparo.mover()
            barco.disparos = [d for d in barco.disparos if d.activo]

    # ---------- Dibujo ----------
    def actualizar_canvas(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, self.width, self.height, fill="#b0cfff", outline="")

        self.mover_barcos()

        for barco in self.barcos:
            for e in barco.estela:
                alpha = max(0, min(255, int((e.tiempo_vida / 40) * 255)))
                color = f"#{alpha:02x}{alpha:02x}ff"
                self.canvas.create_oval(e.x - 2, e.y - 2, e.x + 2, e.y + 2, fill=color, outline="")

            puntos = barco.get_ellipse_points()
            coords = [coord for p in puntos for coord in p]
            self.canvas.create_polygon(coords, fill="navy", outline="white")

            ang = radians(barco.rumbo)
            proa_x = barco.posicionX + cos(ang) * (barco.ancho / 2)
            proa_y = barco.posicionY + sin(ang) * (barco.ancho / 2)
            self.canvas.create_oval(proa_x - 2, proa_y - 2, proa_x + 2, proa_y + 2, fill="yellow")

            self.canvas.create_text(barco.posicionX, barco.posicionY - 15,
                                     text=f"{barco.nombre} ({int(barco.vida)})")

            for disparo in barco.disparos:
                self.canvas.create_oval(disparo.x - 3, disparo.y - 3,
                                        disparo.x + 3, disparo.y + 3,
                                        fill="red")

        self.master.after(100, self.actualizar_canvas)


# ---- Ejecutar ----
root = tk.Tk()
app = SimuladorBarcos(root)
root.mainloop()
