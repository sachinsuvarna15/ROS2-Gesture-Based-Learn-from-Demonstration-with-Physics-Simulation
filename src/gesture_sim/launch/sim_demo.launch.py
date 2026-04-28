import os
import xacro

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    robot_pkg = "simple_moveitmanual"
    moveit_pkg = "simple_moveit_config"
    sim_pkg = "gesture_sim"

    robot_share = get_package_share_directory(robot_pkg)
    moveit_share = get_package_share_directory(moveit_pkg)
    sim_share = get_package_share_directory(sim_pkg)

    xacro_file = os.path.join(robot_share, "urdf", "simplearm.urdf.xacro")
    robot_description_config = xacro.process_file(xacro_file)
    robot_description = {
        "robot_description": robot_description_config.documentElement.toxml()
    }

    moveit_config = (
        MoveItConfigsBuilder("simplearm", package_name=moveit_pkg)
        .robot_description(file_path=os.path.join(robot_share, "urdf", "simplearm.urdf.xacro"))
        .robot_description_semantic(file_path=os.path.join(moveit_share, "config", "simplearm.srdf"))
        .trajectory_execution(file_path=os.path.join(moveit_share, "config", "moveit_controllers.yaml"))
        .joint_limits(file_path=os.path.join(moveit_share, "config", "joint_limits.yaml"))
        .robot_description_kinematics(file_path=os.path.join(moveit_share, "config", "kinematics.yaml"))
        .to_moveit_configs()
    )

    rviz_config = os.path.join(moveit_share, "config", "moveit.rviz")
    world_file = os.path.join(sim_share, "worlds", "align_t.world")
    t_shape_model = os.path.join(sim_share, "models", "t_shape", "t_shape_model.sdf")
    target_model = os.path.join(sim_share, "models", "target_t_marker", "target_t_marker_model.sdf")

    gazebo = ExecuteProcess(
        cmd=["gazebo", "--verbose", world_file, "-s", "libgazebo_ros_factory.so", "-s", "libgazebo_ros_init.so",],
        output="screen",
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[robot_description, {"use_sim_time": True}],
    )

    spawn_robot = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=["-topic", "robot_description", "-entity", "simplearm"],
        output="screen",
    )

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
        output="screen",
    )

    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["arm_controller"],
        output="screen",
    )

    delayed_controllers = TimerAction(
        period=5.0,
        actions=[joint_state_broadcaster_spawner, arm_controller_spawner],
    )

    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[moveit_config.to_dict(), {"use_sim_time": True}],
    )

    spawn_t_shape = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-entity", "t_shape",
            "-file", t_shape_model,
            "-x", "0.70",
            "-y", "0.00",
            "-z", "0.03",
            "-Y", "0.0",
        ],
        output="screen",
    )

    spawn_target_marker = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        arguments=[
            "-entity", "target_t_marker",
            "-file", target_model,
            "-x", "0.90",
            "-y", "0.0",
            "-z", "0.001",
            "-Y", "0.0",
        ],
        output="screen",
    )

    delayed_objects = TimerAction(
        period=7.0,
        actions=[spawn_t_shape, spawn_target_marker],
    )

    gesture_manager = Node(
        package="gesture_interface",
        executable="gesture_manager_node",
        output="screen",
    )

    delayed_gesture_manager = TimerAction(
        period=8.0,
        actions=[gesture_manager],
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_robot,
        delayed_controllers,
        move_group_node,
        delayed_objects,
        delayed_gesture_manager,
    ])
