import rclpy
from rclpy.node import Node
from rclpy.utilities import ok

from elevator_interfaces.msg import ElevatorState
from elevator_interfaces.srv import GetStats


class ElevatorMonitor(Node):
    def __init__(self):
        super().__init__("elevator_monitor")

        self.messages_received = 0
        self.trips = 0
        self.most_visited_floor = -1
        self.visits = {}
        self.prev_moving = None

        self.create_subscription(
            ElevatorState, "/elevator/state", self.state_callback, 10
        )
        self.create_service(
            GetStats, "/elevator/get_stats", self.stats_callback
        )

    def state_callback(self, msg):
        self.messages_received += 1

        if self.prev_moving is True and msg.moving is False:
            self.trips += 1
            floor = int(msg.current_floor)
            self.visits[floor] = self.visits.get(floor, 0) + 1

            if floor == self.most_visited_floor:
                pass
            elif self.most_visited_floor == -1:
                self.most_visited_floor = floor
            else:
                old_count = self.visits.get(self.most_visited_floor, 0)
                if self.visits[floor] > old_count:
                    self.most_visited_floor = floor

        self.prev_moving = msg.moving

    def stats_callback(self, request, response):
        response.messages_received = self.messages_received
        response.trips = self.trips
        response.most_visited_floor = self.most_visited_floor
        return response


def main(args=None):
    rclpy.init(args=args)
    node = ElevatorMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
