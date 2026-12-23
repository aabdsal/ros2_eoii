import rclpy
from rclpy.node import Node
from elevator_interfaces.msg import ElevatorState
from elevator_interfaces.srv import GetStats

class ElevatorMonitor(Node): 
    def __init__(self):
        super().__init__("elevator_monitor") 

        self.run_monitor_subscriber_ = self.create_subscription(ElevatorState, "/elevator/state", self.callback_state_monitor, 10)
        self.run_monitor_service_ = self.create_service(GetStats, "/elevator/get_stats", self.callback_run_monitor)
            
        self.elevator_state_ = ElevatorState()
        
        self.get_logger().info("ElevatorMonitor has been started.")

    # Completar logica
    def callback_state_monitor(self, msg: ElevatorState):

        self.elevator_state_.current_floor = msg.current_floor 
        self.elevator_state_.position = msg.position 
        self.elevator_state_.direction = msg.direction 
        self.elevator_state_.moving = msg.moving 
        self.elevator_state_.door_open = msg.door_open 
        
        self.get_logger().info("Counter:  " + str(self.counter_))  
        
    def callback_run_monitor(self, request: GetStats.Request, response: GetStats.Response):
        
        response.message_received =  
        response.trips =
        response.most_visited_floor =
        
        return response

def main(args=None):
    rclpy.init(args=args)
    node = ElevatorMonitor() 
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
