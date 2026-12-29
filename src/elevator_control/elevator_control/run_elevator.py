import threading
import time

import rclpy
from rclpy.action.server import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.utilities import ok

from elevator_interfaces.action import GoToFloor
from elevator_interfaces.msg import ElevatorState
from elevator_interfaces.srv import SetDoor


class Elevator(Node):
    def __init__(self):
        super().__init__("elevator")

        self.declare_parameter("num_floors", 6)
        self.declare_parameter("speed", 1.0)
        self.declare_parameter("initial_floor", 0)

        self.num_floors = int(self.get_parameter("num_floors").value)
        self.speed = float(self.get_parameter("speed").value)
        self.initial_floor = int(self.get_parameter("initial_floor").value)

        self.position = float(self.initial_floor)
        self.direction = 0
        self.moving = False
        self.door_open = False
        self.goal_active = False

        self.lock = threading.Lock()
        self.cb_group = ReentrantCallbackGroup()

        self.state_publisher = self.create_publisher(
            ElevatorState, "/elevator/state", 10
        )
        self.state_timer = self.create_timer(
            0.2, self.publish_state, callback_group=self.cb_group
        )

        self.door_service = self.create_service(
            SetDoor,
            "/elevator/set_door",
            self.callback_set_door,
            callback_group=self.cb_group,
        )

        self.action_server = ActionServer(
            self,
            GoToFloor,
            "/elevator/go_to_floor",
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=self.cb_group,
        )

    def build_state_msg(self) -> ElevatorState:
        msg = ElevatorState()
        msg.position = float(self.position)
        msg.current_floor = int(round(self.position))
        msg.direction = int(self.direction)
        msg.moving = bool(self.moving)
        msg.door_open = bool(self.door_open)
        return msg

    def publish_state(self):
        with self.lock:
            msg = self.build_state_msg()
        self.state_publisher.publish(msg)

    def callback_set_door(
        self, request: SetDoor.Request, response: SetDoor.Response
    ) -> SetDoor.Response:
        with self.lock:
            if not self.moving:
                if request.open:
                    self.door_open = True
                    response.success = True
                    response.message = "Puerta abierta."
                else:
                    self.door_open = False
                    response.success = True
                    response.message = "Puerta cerrada."
            else:
                if request.open:
                    response.success = False
                    response.message = "No se puede abrir la puerta mientras se mueve"
                else:
                    self.door_open = False
                    response.success = True
                    response.message = "La puerta sigue cerrada."

            response.door_open = bool(self.door_open)

        return response

    def goal_callback(self, goal_request: GoToFloor.Goal) -> GoalResponse:
        target = goal_request.target_floor

        with self.lock:
            if target < 0 or target >= self.num_floors:
                return GoalResponse.REJECT

            if self.door_open:
                return GoalResponse.REJECT

            if self.goal_active or self.moving:
                return GoalResponse.REJECT

            self.goal_active = True
            current_floor = int(round(self.position))
            if target != current_floor:
                self.moving = True
                self.direction = 1 if target > self.position else -1

        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle) -> CancelResponse:
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle) -> GoToFloor.Result:
        target_floor = int(goal_handle.request.target_floor)
        start_time = time.monotonic()
        result = GoToFloor.Result()

        try:
            with self.lock:
                start_position = self.position
                current_floor = int(round(self.position))

            if target_floor == current_floor:
                with self.lock:
                    self.position = float(current_floor)
                    self.direction = 0
                    self.moving = False
                    self.goal_active = False

                goal_handle.succeed()
                result.final_floor = current_floor
                result.elapsed_time = 0.0
                result.floors_travelled = 0.0
                return result

            direction = 1 if target_floor > start_position else -1
            active_target = target_floor
            canceling = False

            last_time = start_time
            last_feedback_time = start_time

            while ok():
                time.sleep(0.02)
                now = time.monotonic()
                dt = now - last_time
                last_time = now

                with self.lock:
                    if not canceling and goal_handle.is_cancel_requested:
                        canceling = True
                        position_floor = int(self.position)
                        if self.position == position_floor:
                            stop_floor = position_floor
                        elif direction == 1:
                            stop_floor = min(position_floor + 1, target_floor)
                        else:
                            stop_floor = max(position_floor, target_floor)
                        active_target = int(stop_floor)

                    self.position += direction * self.speed * dt

                    arrived = (direction == 1 and self.position >= active_target) or (
                        direction == -1 and self.position <= active_target
                    )
                    if arrived:
                        self.position = float(active_target)

                    state_msg = self.build_state_msg()
                    remaining = abs(float(active_target) - self.position)

                if arrived or (now - last_feedback_time >= 0.1):
                    feedback_msg = GoToFloor.Feedback()
                    feedback_msg.state = state_msg
                    feedback_msg.remaining = float(remaining)
                    goal_handle.publish_feedback(feedback_msg)
                    last_feedback_time = now

                if arrived:
                    break

            elapsed_time = time.monotonic() - start_time

            with self.lock:
                final_floor = int(round(self.position))
                self.position = float(final_floor)
                self.direction = 0
                self.moving = False
                self.goal_active = False

            result.final_floor = final_floor
            result.elapsed_time = float(elapsed_time)
            result.floors_travelled = float(abs(float(final_floor) - start_position))

            if not ok():
                goal_handle.abort()
            elif canceling:
                goal_handle.canceled()
            else:
                goal_handle.succeed()

            return result

        finally:
            with self.lock:
                self.position = float(round(self.position))
                self.direction = 0
                self.moving = False
                self.goal_active = False


def main(args=None):
    rclpy.init(args=args)
    node = Elevator()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        if ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
