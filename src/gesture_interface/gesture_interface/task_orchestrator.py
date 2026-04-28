#!/usr/bin/env python3

import os
import time
import subprocess

import rclpy
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor

from gesture_interface_msgs.srv import ExecuteTask, PlayGesture


class TaskOrchestrator(Node):
    def __init__(self):
        super().__init__("task_orchestrator")

        self.task_map = {
            "align_t": "align_t_task",
        }

        self.t_shape_model_path = os.path.expanduser(
            "~/ws_gesture/src/gesture_sim/models/t_shape/t_shape_model.sdf"
        )

        # T-shape start/reset pose
        self.t_start_x = 0.70
        self.t_start_y = 0.00
        self.t_start_z = 0.03
        self.t_start_yaw = 0.0

        self.play_client = self.create_client(PlayGesture, "/play_gesture")

        self.execute_srv = self.create_service(
            ExecuteTask,
            "/execute_task",
            self.execute_task_callback,
        )

        self.get_logger().info("Task Orchestrator Ready: /execute_task")

    def delete_t_shape(self):
        self.get_logger().info("Deleting old t_shape...")

        try:
            subprocess.run(
                [
                    "ros2", "service", "call",
                    "/delete_entity",
                    "gazebo_msgs/srv/DeleteEntity",
                    "{name: 't_shape'}",
                ],
                timeout=4,
                check=False,
            )
        except subprocess.TimeoutExpired:
            self.get_logger().warn("Delete timeout. Continuing anyway.")

        time.sleep(1.0)
        return True

    def spawn_t_shape(self):
        self.get_logger().info("Spawning fresh t_shape...")

        if not os.path.exists(self.t_shape_model_path):
            return False, f"T-shape model not found: {self.t_shape_model_path}"

        try:
            subprocess.run(
                [
                    "ros2", "run", "gazebo_ros", "spawn_entity.py",
                    "-entity", "t_shape",
                    "-file", self.t_shape_model_path,
                    "-x", str(self.t_start_x),
                    "-y", str(self.t_start_y),
                    "-z", str(self.t_start_z),
                    "-Y", str(self.t_start_yaw),
                ],
                timeout=10,
                check=True,
            )
        except subprocess.TimeoutExpired:
            return False, "Spawn t_shape timed out"
        except subprocess.CalledProcessError:
            return False, "Spawn t_shape failed"

        time.sleep(1.0)
        self.get_logger().info("Spawned fresh t_shape at start pose")
        return True, "t_shape reset complete"

    def play_gesture(self, gesture_name):
        self.get_logger().info(f"Calling /play_gesture via CLI: {gesture_name}")

        try:
            subprocess.Popen([
                "ros2", "service", "call",
                "/play_gesture",
                "gesture_interface_msgs/srv/PlayGesture",
                "{name: '" + gesture_name + "'}"
            ])
        except Exception as e:
            return False, f"Failed to start /play_gesture: {e}"

        time.sleep(1.0)
        return True, f"Started gesture playback: {gesture_name}"

    def execute_task_callback(self, request, response):
        task_name = request.task_name.strip()

        if task_name not in self.task_map:
            response.success = False
            response.message = (
                f"Unknown task '{task_name}'. "
                f"Available tasks: {list(self.task_map.keys())}"
            )
            return response

        gesture_name = self.task_map[task_name]

        self.get_logger().info(f"Executing task: {task_name}")

        self.get_logger().info("Step 1: Resetting T-shape")
        self.delete_t_shape()

        ok, msg = self.spawn_t_shape()
        if not ok:
            response.success = False
            response.message = msg
            return response

        self.get_logger().info(f"Step 2: Playing gesture: {gesture_name}")
        ok, msg = self.play_gesture(gesture_name)

        response.success = ok
        response.message = f"Task '{task_name}' result: {msg}"
        return response


def main(args=None):
    rclpy.init(args=args)

    node = TaskOrchestrator()

    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)

    try:
        executor.spin()
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
