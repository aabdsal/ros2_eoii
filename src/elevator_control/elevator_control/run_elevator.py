import rclpy
from rclpy.node import Node
from elevator_interfaces.self.msg import ElevatorState
from elevator_interfaces.srv import SetDoor
import random

class Elevator(Node): 
    def __init__(self):
        super().__init__("elevator") 
        self.declare_parameter("num_floors", 6)
        self.declare_parameter("speed", 1.0)
        self.declare_parameter("initial_floor", 0)

        self.num_floors_ = self.get_parameter("num_floor").value
        self.speed_ = self.get_parameter("speed").value
        self.initial_floor_ = self.get_parameter("initial_floor").value
        
        self.timer = 0.2
        
        self.elevator_publisher_ = self.create_publisher(ElevatorState, "/elevator/state", 10)
        self.elevator_timer_ = self.create_timer(self.timer, self.publish_elevator)
        self.get_logger().info("Run elevator has been started.")

        self.elevator_service_ = self.create_service(SetDoor, "/elevator/set_door", self.callback_elevator)
        self.get_logger().info("Elevator node has been started.")

        self.msg = ElevatorState()
    
    # Completar la logica
    def mensaje_estado(self) -> ElevatorState:
        
        # Aso ni d conya esta be pero t igual a mateixa
        self.msg.position = self.initial_floor_ if self.initial_floor == False else random.randint(-0.1, 0.1)

        # Comprobar que no sen ixca dels limits
        self.msg.position = max(self.msg.position, 0)
        self.msg.position = min(self.msg.position, self.num_floors_)
        
        self.msg.current_floor = round(self.msg.position)
        if abs(self.msg.position - self.msg.current_floor) > 0: 
            # Si la diferencia entre la posició real i 
            # el piso es major que 0 en valor absolut, perq pot posat q 
            # position = 2.9 i current_floor = 3 -> diferencia igual a -0.1. 
            # pos fem abs pa q quede 0.1
            # vol dir que esta menejantse
            # aso no se si se quedara pero bueno

            self.msg.moving = True
        else:
            self.msg.moving = False
        
        return self.msg
        
    def publish_elevator(self):
        self.msg = self.mensaje_estado()

        self.get_logger().info(f"current_floor: {self.msg.current_floor}")
        self.get_logger().info(f"position: {self.msg.position}")
        self.get_logger().info(f"direction: {self.msg.direction}")
        self.get_logger().info(f"moving: {'True' if self.msg.moving else 'False'}")
        self.get_logger().info(f"door_open: {'True' if self.msg.door_open else 'False'}")
        
        self.number_publisher_.publish(self.msg)
        
    def callback_elevator(self, request: SetDoor.Request, response: SetDoor.Response):

        if self.msg.moving == False: # Parado 
            if request.open == True:
                response.door_open = True
                response.message = "Se abre la puerta"
            elif request.open == False:
                response.door_open = False
                response.message = "Se cierra la puerta"
            response.success = True
            
        elif self.msg.moving == True: # Movimiento
            if request.open == True:
                response.success = False
                response.message = "No cambia nada porque no ha habido éxito"
            elif request.open == False:
                response.success = True
                response.message = "La puerta sigue cerrada"
            response.door_open = False
        
        # El cambio de la puerta debe verse en el topic de estado
        self.msg.door_open = response.door_open
        
        return response
        

def main(args=None):
    rclpy.init(args=args)
    node = Elevator() 
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
