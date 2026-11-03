from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    robot_description = Command([
        'xacro ',
        PathJoinSubstitution([
            FindPackageShare('tiago_omni_description'),
            'urdf', 'robots', 'tiago_omni.urdf.xacro'
        ])
    ])
    controllers = PathJoinSubstitution([
        FindPackageShare('tiago_omni_control'), 'config', 'controllers.yaml'
    ])

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='false'),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description,
                         'use_sim_time': use_sim_time}],
            output='screen'
        ),
        Node(
            package='controller_manager',
            executable='ros2_control_node',
            parameters=[{'robot_description': robot_description,
                         'use_sim_time': use_sim_time}, controllers],
            output='screen'
        ),
        Node(package='controller_manager', executable='spawner',
             arguments=['joint_state_broadcaster', '--controller-manager',
                        '/controller_manager'], output='screen'),
        Node(package='controller_manager', executable='spawner',
             arguments=['mecanum_drive_controller', '--controller-manager',
                        '/controller_manager'], output='screen'),
    ])
