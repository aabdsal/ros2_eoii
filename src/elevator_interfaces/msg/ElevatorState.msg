int32 current_floor # Planta más cercana a la cabina (redondeo de position)
float64 position # Posición continua en plantas: 2.5 significa entre la 2 y la 3
int8 direction # 1 subiendo, -1 bajando, 0 parado
bool moving # Cierto mientras haya un trayecto en curso
bool door_open # Cierto si la puerta está abierta
