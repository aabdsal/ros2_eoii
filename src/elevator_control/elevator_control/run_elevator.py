import rclpy
from rclpy.node import Node
from elevator_interfaces.msg import ElevatorState

class Elevator(Node): 
    def __init__(self):
        super().__init__("elevator") 
        self.declare_parameter("num_floors", 6)
        self.declare_parameter("speed", 1.0)
        self.declare_parameter("initial_floor", 0)

        self.num_floors_ = self.get_parameter("num_floor").value
        self.speed_ = self.get_parameter("speed").value
        self.initial_floor_ = self.get_parameter("initial_floor").value
        self.timer = 0.05
        
        self.elevator_publisher_ = self.create_publisher(ElevatorState, "/elevator/state", 10)
        self.elevator_timer_ = self.create_timer(self.timer, self.publish_elevator)
        self.get_logger().info("Run elevator has been started.")

        self.elevator_service_ = self.create_service(SetDoor, "/elevator/set_door", self.callback_elevator)
        self.get_logger().info("Elevator node has been started.")
    
    # Completar la logica
        
    def callback_elevator(self, request: SetDoor.Request, response: SetDoor.Response):
        """
         Este servicio modifica el estado y debe validar la petición: la puerta no puede
         abrirse mientras el ascensor se mueve. El cambio de la puerta debe verse enseguida en el
         topic de estado.
        """

        if request.open == True:
            response.success = True
            response.door_open = True
        elif request.open == False:
            response.success = False
            response.door_open = False
        
        return response
        
    def publish_elevator(self):

        
        msg = ElevatorState()
        msg.current_floor = 
        msg.position = 
        msg.direction = 
        msg.moving = 
        msg.door_open = 
        
        self.number_publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = Elevator() 
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
