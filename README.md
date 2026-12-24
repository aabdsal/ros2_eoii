# ROS2: el ascensor

- Este trabajo reúne los contenidos fundamentales de la asignatura sobre ROS2: la
creación de interfaces propias y la comunicación por topics, servicios y acciones, con
feedback y cancelación y se desarrolla en Python.

## Participantes
- Ali Abdelhamid
- Andreu Martinez

## Estructura del trabajo

El proyecto está organizado en las siguientes carpetas y componentes:

```bash
ros2_eoii/
├─ componentes.txt
└─ src/ 
    ├─ elevator_control/
    │   └─ elevator_control/
    │       │  call_elevator.py
    │       │  run_elevator.py
    │       └─ run_monitor.py
    └─ elevator_interfaces/
        │  action/
        │   └─  GoToFloor.action
        │  msg/
        │   └─ ElevatorState.msg
        └─ srv/
            │  GetStats.srv
            └─ SetDoor.srv
```