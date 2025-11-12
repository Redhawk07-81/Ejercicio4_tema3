class Barco:
    def __init__(self, nombre, x, y, velocidad, rumbo, municion):
        self.nombre = nombre
        self.posicionX = x
        self.posicionY = y
        self.velocidad = max(0, min(velocidad, 20))  
        self.rumbo = max(1, min(rumbo, 359))         
        self.municion = municion

    def __str__(self):
        return (f"Barco '{self.nombre}': posición=({self.posicionX}, {self.posicionY}), "
                f"velocidad={self.velocidad} km/h, rumbo={self.rumbo}°, munición={self.municion}")

    def disparar(self):
        if self.municion > 0:
            self.municion -= 1
            print(f"{self.nombre} ha disparado. Munición restante: {self.municion}")
        else:
            print(f"{self.nombre} no puede disparar: sin munición.")

    def setVelocidad(self, v):
        if 0 <= v <= 20:
            self.velocidad = v
            print(f"{self.nombre} cambia velocidad a {self.velocidad} km/h.")
        else:
            print("Velocidad debe estar entre 0 y 20 km/h.")

    def setRumbo(self, r):
        if 1 <= r <= 359:
            self.rumbo = r
            print(f"{self.nombre} cambia rumbo a {self.rumbo}°.")
        else:
            print("Rumbo debe estar entre 1 y 359°.")


if __name__ == "__main__":
    b1 = Barco("Titanic", 0, 0, 10, 90, 3)
    b2 = Barco("Poseidón", 5, 2, 15, 180, 2)
    b3 = Barco("Acorazado", 10, 4, 20, 270, 1)

    for barco in [b1, b2, b3]:
        print("\n", barco)

    b1.disparar()
    b1.setVelocidad(18)
    b1.setRumbo(120)
    print(b1)

    b2.disparar()
    b2.disparar()
    b2.disparar()
    b2.setVelocidad(25)
    print(b2)

    b3.disparar()
    b3.setRumbo(45)
    b3.setVelocidad(5)
    print(b3)
