from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    gazebo_launch = PathJoinSubstitution([
        FindPackageShare('tiago_omni_gazebo'), 'launch', 'gazebo.launch.py'
    ])
    spawn_launch = PathJoinSubstitution([
        FindPackageShare('tiago_omni_gazebo'), 'launch', 'spawn.launch.py'
    ])
    bridge_config = PathJoinSubstitution([
        FindPackageShare('tiago_omni_gazebo'), 'config', 'ros_gz_bridge.yaml'
    ])
    control_config = PathJoinSubstitution([
        FindPackageShare('tiago_omni_control'), 'config', 'controllers.yaml'
    ])
    return LaunchDescription([
        DeclareLaunchArgument('x', default_value='0.0'),
        DeclareLaunchArgument('y', default_value='0.0'),
        DeclareLaunchArgument('z', default_value='0.0'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(gazebo_launch)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(spawn_launch),
            launch_arguments={'x': LaunchConfiguration('x'),
                              'y': LaunchConfiguration('y'),
                              'z': LaunchConfiguration('z')}.items()),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['--ros-args', '-p', ['config_file:=', bridge_config]],
             output='screen'),
        # gz_ros2_control creates controller_manager after the model is spawned.
        TimerAction(period=5.0, actions=[
            Node(package='controller_manager', executable='spawner',
                 arguments=['joint_state_broadcaster', '--controller-manager',
                            '/controller_manager'], output='screen'),
            Node(package='controller_manager', executable='spawner',
                 arguments=['mecanum_drive_controller', '--controller-manager',
                            '/controller_manager', '--param-file', control_config],
                 output='screen')
        ])
    ])
