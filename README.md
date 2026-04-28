# ROS2 Gesture-Based LfD with Physics Simulation

This project implements a Learning from Demonstration (LfD) system using:
- ROS2 Humble
- MoveIt 2
- Gazebo

Features:
- Gesture recording & playback
- Physics-based object manipulation
- Task Orchestrator for high-level control

Task:
Robot pushes a T-shaped object into a target zone using learned trajectories.

## 1. Physics Parameters for T-Shape

The T-shape object was configured as a dynamic Gazebo object with collision and inertial properties.

Used parameters:

* Mass: `2.0 kg`
* Friction: `mu = 0.7`, `mu2 = 0.7`
* Contact stiffness: `kp = 10000.0`
* Contact damping: `kd = 1.0`

These values helped reduce jitter, prevent excessive bouncing, and allow stable sliding when pushed by the robot end rod.

## 2. Architecture: Task Orchestrator and GestureManager

### GestureManager

The `GestureManager` handles low-level gesture operations:

* `/start_recording`
* `/stop_save_recording`
* `/play_gesture`

It records robot joint trajectories and saves them as YAML files.

Saved gesture: align_t_task.yaml

### Task Orchestrator

The `Task Orchestrator` handles high-level task execution.

It maps: align_t → align_t_task.yaml

When `/execute_task` is called, the orchestrator:

1. Deletes the old T-shape
2. Spawns a fresh T-shape at the start position
3. Calls `/play_gesture`
4. GestureManager replays the saved trajectory

## 3. Launch and Execution Instructions

Run each command in a **separate terminal**.

### Terminal 1: Launch Gazebo Simulation

```bash
source /opt/ros/humble/setup.bash
source ~/ws_gesture/install/setup.bash
ros2 launch gesture_sim sim_demo.launch.py
```

### Terminal 2: Launch RViz MoveIt Interface

```bash
source /opt/ros/humble/setup.bash
source ~/ws_gesture/install/setup.bash
ros2 launch simple_moveit_config moveit_rviz.launch.py
```

### Terminal 3: Run Task Orchestrator

```bash
source /opt/ros/humble/setup.bash
source ~/ws_gesture/install/setup.bash
ros2 run gesture_interface task_orchestrator
```

### Terminal 4: Execute Align T Task

```bash
source /opt/ros/humble/setup.bash
source ~/ws_gesture/install/setup.bash
ros2 service call /execute_task gesture_interface_msgs/srv/ExecuteTask "{task_name: 'align_t'}"
```

## Expected Output

After calling `/execute_task`:

1. T-shape resets
2. Robot executes `align_t_task.yaml`
3. T-shape moves toward the green target marker

## Working


https://github.com/user-attachments/assets/06614b8d-b365-49a9-b1e4-779efd0e787b





