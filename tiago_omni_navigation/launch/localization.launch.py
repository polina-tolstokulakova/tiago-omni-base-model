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
    map_file = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')

    # <robot_prefix> в localization.yaml -> '/' (root) или '/tiago/' (namespace)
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

    declare_map_file_cmd = DeclareLaunchArgument(
        name='map',
        default_value=os.path.join(
            get_package_share_directory('tiago_omni_navigation'),
            'maps', 'empty', 'empty.yaml'),
        description='Полный путь к yaml-файлу карты'
    )

    declare_params_file_cmd = DeclareLaunchArgument(
        name='params_file',
        default_value=os.path.join(
            get_package_share_directory('tiago_omni_navigation'),
            'config', 'localization.yaml'),
        description='Файл параметров локализации'
    )

    remappings = [('/tf', 'tf'), ('/tf_static', 'tf_static')]

    map_server_cmd = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[configured_params, {'yaml_filename': map_file}],
        remappings=remappings,
    )

    amcl_cmd = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[configured_params],
        remappings=remappings,
    )

    lifecycle_manager_cmd = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        output='screen',
        parameters=[configured_params],
    )

    ld = LaunchDescription()

    ld.add_action(declare_robot_prefix_cmd)
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_map_file_cmd)
    ld.add_action(declare_params_file_cmd)

    ld.add_action(map_server_cmd)
    ld.add_action(amcl_cmd)
    ld.add_action(lifecycle_manager_cmd)

    return ld
