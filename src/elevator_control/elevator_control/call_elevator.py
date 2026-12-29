import os

import rclpy
from action_msgs.msg import GoalStatus
from rclpy.action.client import ActionClient
from rclpy.node import Node
from rclpy.utilities import ok

from elevator_interfaces.action import GoToFloor


class CallElevator(Node):
    def __init__(self):
        super().__init__("call_elevator")

        self.declare_parameter("target_floor", -1)
        self.declare_parameter("cancel_after", -1.0)

        self.target_floor = int(self.get_parameter("target_floor").value)
        raw_cancel = float(self.get_parameter("cancel_after").value)
        self.cancel_after = raw_cancel if raw_cancel >= 0.0 else None

        self.action_client = ActionClient(self, GoToFloor, "/elevator/go_to_floor")
        self.goal_handle = None
        self.cancel_timer = None
        self.done = False

    def send_goal(self):
        if not self.action_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().warning("RECHAZADO el servidor no responde")
            self.get_logger().warning("RESULTADO: REJECTED planta=-1 tiempo=0.0")
            self.done = True
            return

        goal_msg = GoToFloor.Goal()
        goal_msg.target_floor = self.target_floor
        send_future = self.action_client.send_goal_async(
            goal_msg, feedback_callback=self.feedback_callback
        )
        send_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().warning(f"RECHAZADO ir a la planta {self.target_floor}")
            self.get_logger().warning("RESULTADO: REJECTED planta=-1 tiempo=0.0")
            self.done = True
            return

        self.goal_handle = goal_handle
        self.get_logger().info(f"ACEPTADO trayecto a la planta {self.target_floor}")

        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)

        if self.cancel_after is not None:
            if self.cancel_after <= 0.0:
                self.request_cancel()
            else:
                self.cancel_timer = self.create_timer(
                    self.cancel_after, self.request_cancel
                )

    def feedback_callback(self, feedback_msg):
        if self.done:
            return
        fb = feedback_msg.feedback
        state = fb.state
        self.get_logger().info(
            f"FEEDBACK posicion={state.position:.2f} "
            f"planta={state.current_floor} "
            f"faltan={fb.remaining:.2f}"
        )

    def request_cancel(self):
        if self.cancel_timer is not None:
            self.cancel_timer.cancel()
            self.cancel_timer = None

        if self.done or self.goal_handle is None:
            return

        self.get_logger().info(f"CANCELANDO trayecto tras {self.cancel_after} s")
        cancel_future = self.goal_handle.cancel_goal_async()
        cancel_future.add_done_callback(self.cancel_response_callback)

    def cancel_response_callback(self, future):
        if self.done:
            return
        if future.result().goals_canceling:
            self.get_logger().info("CANCELACION ACEPTADA")
        else:
            self.get_logger().warning("CANCELACION RECHAZADA")

    def result_callback(self, future):
        if self.cancel_timer is not None:
            self.cancel_timer.cancel()
            self.cancel_timer = None

        action_result = future.result()
        status = action_result.status
        res = action_result.result

        if status == GoalStatus.STATUS_SUCCEEDED:
            estado = "SUCCEEDED"
        elif status == GoalStatus.STATUS_CANCELED:
            estado = "CANCELED"
        else:
            estado = "ABORTED"

        self.get_logger().info(
            f"RESULTADO: {estado} planta={res.final_floor} tiempo={res.elapsed_time:.1f}",
        )
        self.done = True


def main(args=None):
    rclpy.init(args=args)
    node = CallElevator()
    try:
        node.send_goal()
        while ok() and not node.done:
            rclpy.spin_once(node, timeout_sec=0.1)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
