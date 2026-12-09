from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterFile
from nav2_common.launch import ReplaceString, RewrittenYaml
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    robot_prefix = LaunchConfiguration('robot_prefix')
    use_sim_time = LaunchConfiguration('use_sim_time')
    params_file = LaunchConfiguration('params_file')

    # <robot_prefix> в navigation.yaml -> '/' (root) или '/tiago/' (namespace)
    params_file = ReplaceString(
        source_file=params_file,
        replacements={'<robot_prefix>': robot_prefix}
    )

    configured_params = ParameterFile(
        RewrittenYaml(
            source_file=params_file,
            root_key='',
            param_rewrites={'use_sim_time': use_sim_time},
            convert_types=True,
        ),
        allow_substs=True,
    )

    declare_robot_prefix_cmd = DeclareLaunchArgument(
        name='robot_prefix',
        default_value='/',
        description="Префикс топиков робота: '/' для root namespace, '/<ns>/' для namespace"
    )

    declare_use_sim_time_cmd = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='true',
        description='Использовать время симуляции (Gazebo), если true'
    )

    declare_params_file_cmd = DeclareLaunchArgument(
        name='params_file',
        default_value=os.path.join(
            get_package_share_directory('tiago_omni_navigation'),
            'config', 'navigation.yaml'),
        description='Файл параметров Nav2'
    )

    remappings = [('/tf', 'tf'), ('/tf_static', 'tf_static')]
    # mecanum_drive_controller слушает <controller>/reference и ожидает
    # geometry_msgs/msg/TwistStamped (см. enable_stamped_cmd_vel: true).
    cmd_vel_remappings = remappings + [
        ('cmd_vel', 'mecanum_drive_controller/reference')
    ]

    bt_navigator_cmd = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[configured_params],
        remappings=remappings,
    )

    planner_cmd = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[configured_params],
        remappings=remappings,
    )

    # Сглаживатель пути: нужен узлу SmoothPath в дереве поведения.
    smoother_cmd = Node(
        package='nav2_smoother',
        executable='smoother_server',
        name='smoother_server',
        output='screen',
        parameters=[configured_params],
        remappings=remappings,
    )

    controller_cmd = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        parameters=[configured_params],
        remappings=cmd_vel_remappings,
    )

    behavior_cmd = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[configured_params],
        remappings=cmd_vel_remappings,
    )

    lifecycle_manager_cmd = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[configured_params],
    )

    ld = LaunchDescription()

    ld.add_action(declare_robot_prefix_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_params_file_cmd)

    ld.add_action(bt_navigator_cmd)
    ld.add_action(planner_cmd)
    ld.add_action(smoother_cmd)
    ld.add_action(controller_cmd)
    ld.add_action(behavior_cmd)
    ld.add_action(lifecycle_manager_cmd)

    return ld
