import rclpy
from rclpy.node import Node
from elevator_interfaces.msg import ElevatorState
from elevator_interfaces.srv import GetStats

class ElevatorMonitor(Node): 
    def __init__(self):
        super().__init__("elevator_monitor") 

        self.run_monitor_subscriber_ = self.create_subscription(ElevatorState, "/elevator/state", self.callback_state_monitor, 10)
        self.run_monitor_service_ = self.create_service(GetStats, "/elevator/get_stats", self.callback_run_monitor)
            
        self.message_received_ = 0
        self.trips_ = 0
        self.most_visited_floor_ = -1
        self.moving_anterior_ = None
        self.dict_de_visitas_ = {
            
        }
        
        self.get_logger().info("ElevatorMonitor has been started.")

    # Completar logica
    def callback_state_monitor(self, msg: ElevatorState):

        # Acumulamos solo las estadisticas que nos interesan
        
        self.message_received_ += 1
        self.trips_ = self.trips_ + 1 if self.moving_anterior_ != msg.moving and self.moving_anterior_ is not None else 0

        if msg.moving == False:
            self.dict_de_visitas_[msg.current_floor] += 1
        
        self.moving_anterior_ = msg.moving
        
    def callback_run_monitor(self, request: GetStats.Request, response: GetStats.Response):
        
        response.message_received = self.message_received_
        response.trips = self.trips_

        max_visitas = 0 
        for i in len(self.dict_de_visitas_):
            if self.dict_de_visitas_[i] > max_visitas:
                max_visitas = self.dict_de_visitas_[i]
                response.most_visited_floor = i
        
        return response

def main(args=None):
    rclpy.init(args=args)
    node = ElevatorMonitor() 
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main()
