import rclpy
from rclpy.node import Node
from elevator_interfaces.srv import SetDoor

class CallElevator(Node): 
    def __init__(self):
        super().__init__("call_elevator") 

            
def main(args=None):
    rclpy.init(args=args)
    node = CallElevator() 
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
