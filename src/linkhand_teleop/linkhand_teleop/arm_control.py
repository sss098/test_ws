from .drivers.vdmocapsdk_dataread import *
from .drivers.vdmocapsdk_nodelist import *

from Robotic_Arm.rm_robot_interface import *
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point, Vector3
import math
import numpy as np
import threading
import time
import copy
# 全局变量
global_index = 0
global_dst_ip = "172.24.9.172"    # 广播 IP 请根据广播设置自行修改
global_dst_port = 7001  # 广播端口请根据广播设置自行修改
global_local_port = 0
global_world_space = 0

# 下面三个骨架是地理坐标系下的身体、右手和左手的关节坐标数据
a = 1.0
global_initial_position_body = [
        [0*a, 0*a, 1.022*a],
        [0.074*a, 0*a, 1.002*a],
        [0.097*a, 0*a, 0.593*a],
        [0.104*a, 0*a, 0.111*a],  
        [0.114*a, 0.159*a, 0.005*a],
        [-0.074*a, 0*a, 1.002*a],
        [-0.097*a, 0.001*a, 0.593*a],
        [-0.104*a, 0*a, 0.111*a],
        [-0.114*a, 0.158*a, 0.004*a],
        [0*a, 0.033*a, 1.123*a],
        [0*a, 0.03*a, 1.246*a],
        [0*a, 0.014*a, 1.362*a],
        [0*a, -0.048*a, 1.475*a],
        [0*a, -0.048*a, 1.549*a],
        [0*a, -0.016*a, 1.682*a],
        [0.071*a, -0.061*a, 1.526*a],
        [0.178*a, -0.061*a, 1.526*a],
        [0.421*a, -0.061*a, 1.526*a],
        [0.682*a, -0.061*a, 1.526*a],
        [-0.071*a, -0.061*a, 1.526*a],
        [-0.178*a, -0.061*a, 1.526*a],
        [-0.421*a, -0.061*a, 1.526*a],
        [-0.682*a, -0.061*a, 1.526*a],
]
global_initial_position_hand_right = [
        [0.682, -0.061, 1.526],
        [0.71, -0.024, 1.526],
        [0.728, -0.008, 1.526],
        [0.755, 0.013, 1.526],
        [0.707, -0.05, 1.526],
        [0.761, -0.024, 1.525],
        [0.812, -0.023, 1.525],
        [0.837, -0.022, 1.525],
        [0.709, -0.058, 1.526],
        [0.764, -0.046, 1.528],
        [0.816, -0.046, 1.528],
        [0.845, -0.046, 1.528],
        [0.709, -0.064, 1.526],
        [0.761, -0.069, 1.527],
        [0.812, -0.069, 1.527],
        [0.835, -0.069, 1.527],
        [0.708, -0.072, 1.526],
        [0.755, -0.089, 1.522],
        [0.791, -0.089, 1.522],
        [0.81, -0.089, 1.522],
    ]
global_initial_position_hand_left = [
        [-0.682, -0.061, 1.526],
        [-0.71, -0.024, 1.526],
        [-0.728, -0.008, 1.526],
        [-0.755, 0.013, 1.526],
        [-0.707, -0.05, 1.526],
        [-0.761, -0.024, 1.525],
        [-0.812, -0.023, 1.525],
        [-0.837, -0.022, 1.525],
        [-0.709, -0.058, 1.526],
        [-0.764, -0.046, 1.528],
        [-0.816, -0.046, 1.528],
        [-0.845, -0.046, 1.528],
        [-0.709, -0.064, 1.526],
        [-0.761, -0.069, 1.527],
        [-0.812, -0.069, 1.527],
        [-0.835, -0.069, 1.527],
        [-0.708, -0.072, 1.526],
        [-0.755, -0.089, 1.522],
        [-0.791, -0.089, 1.522],
        [-0.81, -0.089, 1.522],
    ]

# 共享数据结构 - 使用全局变量代替队列
global_mocap_data = None
global_mocap_data_lock = threading.Lock()

# 运行标志
running = True
result_right_arm = None
result_left_arm = None

def connect_arm_left(ip, port, level=3, mode=None, node=None):
    """
    连接到机械臂
    
    Args:
        ip (str): 机械臂IP地址
        port (int): 端口
        level (int, optional): 连接级别
        mode (int, optional): 线程模式
        node (Node, optional): ROS2节点用于日志
        
    Returns:
        RoboticArm: 机械臂实例
    """
    try:
        if mode is not None:
            thread_mode = rm_thread_mode_e(mode)
            robot = RoboticArm(thread_mode)
        else:
            robot = RoboticArm()
        
        handle_left = robot.rm_create_robot_arm(ip, port, level)
        
        if handle_left.id == -1:
            if node:
                node.get_logger().error(f"Failed to connect to arm at {ip}:{port}")
            return None
        else:
            if node:
                node.get_logger().info(f"Successfully connected to arm at {ip}:{port} - Handle ID: {handle_left.id}")
            return robot, handle_left
    except Exception as e:
        if node:
            node.get_logger().error(f"Error connecting to arm: {str(e)}")
        return None
def connect_arm_right(ip, port, level=3, mode=None, node=None):
    """
    连接到机械臂
    
    Args:
        ip (str): 机械臂IP地址
        port (int): 端口
        level (int, optional): 连接级别
        mode (int, optional): 线程模式
        node (Node, optional): ROS2节点用于日志
        
    Returns:
        RoboticArm: 机械臂实例
    """
    try:
        if mode is not None:
            thread_mode = rm_thread_mode_e(mode)
            robot = RoboticArm(thread_mode)
        else:
            robot = RoboticArm()
        
        handle_right = robot.rm_create_robot_arm(ip, port, level)
        
        if handle_right.id == -1:   
            if node:
                node.get_logger().error(f"Failed to connect to arm at {ip}:{port}")
            return None
        else:
            if node:
                node.get_logger().info(f"Successfully connected to arm at {ip}:{port} - Handle ID: {handle_right.id}")
            return robot, handle_right
    except Exception as e:
        if node:
            node.get_logger().error(f"Error connecting to arm: {str(e)}")
        return None
def disconnect_arm(robot, handle, node=None):
    """
    断开机械臂连接
    
    Args:
        robot (RoboticArm): 机械臂实例
        node (Node, optional): ROS2节点用于日志
    """
    try:
        result = robot.rm_delete_robot_arm()
        if result == 0:
            if node:
                node.get_logger().info("Arm disconnected successfully")
        else:
            if node:
                node.get_logger().warn(f"Arm disconnect failed with error: {result}")
    except Exception as e:
        if node:
            node.get_logger().error(f"Error disconnecting arm: {str(e)}")

def pose_to_matrix(position, rotation_quaternion):
    """
    将位置和旋转四元数转换为齐次变换矩阵
    输入: 
        position: [x, y, z]
        rotation_quaternion: (w, x, y, z) 顺序
    输出: 4x4齐次变换矩阵
    """
    # 提取四元数分量
    w, x, y, z = rotation_quaternion
    
    # 计算旋转矩阵元素
    xx = x * x
    xy = x * y
    xz = x * z
    xw = x * w
    yy = y * y
    yz = y * z
    yw = y * w
    zz = z * z
    zw = z * w
    
    # 计算旋转矩阵
    rot_matrix = [
        [1 - 2 * (yy + zz), 2 * (xy - zw), 2 * (xz + yw), 0],
        [2 * (xy + zw), 1 - 2 * (xx + zz), 2 * (yz - xw), 0],
        [2 * (xz - yw), 2 * (yz + xw), 1 - 2 * (xx + yy), 0],
        [0, 0, 0, 1]
    ]
    
    # 添加位置分量
    matrix = np.eye(4)
    matrix[:3, :3] = np.array(rot_matrix)[:3, :3]
    matrix[0][3] = position[0]
    matrix[1][3] = position[1]
    matrix[2][3] = position[2]
    
    return matrix
# ...（之前的所有代码保持不变，直到手臂控制线程部分）...

def quaternion_to_euler_zyx(q):
    """
    将四元数转换为欧拉角(ZYX顺序)
    
    Args:
        q (list): 四元数 [qx, qy, qz, qw]
        
    Returns:
        tuple: (rx, ry, rz) 欧拉角(弧度)，按ZYX顺序
    """
    x, y, z, w = q
    
    # 计算roll (x-axis rotation)
    sinr_cosp = 2 * (w * x + y * z)
    cosr_cosp = 1 - 2 * (x * x + y * y)
    rx = math.atan2(sinr_cosp, cosr_cosp)
    
    # 计算pitch (y-axis rotation)
    sinp = 2 * (w * y - z * x)
    if abs(sinp) >= 1:
        ry = math.copysign(math.pi / 2, sinp)  # 使用90度代替
    else:
        ry = math.asin(sinp)
    
    # 计算yaw (z-axis rotation)
    siny_cosp = 2 * (w * z + x * y)
    cosy_cosp = 1 - 2 * (y * y + z * z)
    rz = math.atan2(siny_cosp, cosy_cosp)
    
    return rz, ry, rx  # 按ZYX顺序返回
def matrix_inverse(matrix):
    """计算4x4齐次变换矩阵的逆"""
    rot = matrix[:3, :3]
    pos = matrix[:3, 3]
    
    inv_rot = rot.T
    inv_pos = -inv_rot.dot(pos)
    
    inv_matrix = np.eye(4)
    inv_matrix[:3, :3] = inv_rot
    inv_matrix[:3, 3] = inv_pos
    
    return inv_matrix

def matrix_multiply(matrix1, matrix2):
    """矩阵乘法 (4x4)"""
    return np.dot(matrix1, matrix2)

def matrix_to_pose(matrix):
    """
    从4x4齐次变换矩阵中提取位置和四元数
    返回: (position [x,y,z], quaternion [x,y,z,w])
    """
    # 提取位置
    position = matrix[:3, 3].tolist()
    
    # 提取旋转矩阵并转换为四元数
    rot_matrix = matrix[:3, :3]
    
    tr = rot_matrix[0, 0] + rot_matrix[1, 1] + rot_matrix[2, 2]
    
    if tr > 0:
        S = math.sqrt(tr + 1.0) * 2  # S=4*qw
        qw = 0.25 * S
        qx = (rot_matrix[2, 1] - rot_matrix[1, 2]) / S
        qy = (rot_matrix[0, 2] - rot_matrix[2, 0]) / S
        qz = (rot_matrix[1, 0] - rot_matrix[0, 1]) / S
    elif (rot_matrix[0, 0] > rot_matrix[1, 1]) and (rot_matrix[0, 0] > rot_matrix[2, 2]):
        S = math.sqrt(1.0 + rot_matrix[0, 0] - rot_matrix[1, 1] - rot_matrix[2, 2]) * 2  # S=4*qx
        qw = (rot_matrix[2, 1] - rot_matrix[1, 2]) / S
        qx = 0.25 * S
        qy = (rot_matrix[0, 1] + rot_matrix[1, 0]) / S
        qz = (rot_matrix[0, 2] + rot_matrix[2, 0]) / S
    elif rot_matrix[1, 1] > rot_matrix[2, 2]:
        S = math.sqrt(1.0 + rot_matrix[1, 1] - rot_matrix[0, 0] - rot_matrix[2, 2]) * 2  # S=4*qy
        qw = (rot_matrix[0, 2] - rot_matrix[2, 0]) / S
        qx = (rot_matrix[0, 1] + rot_matrix[1, 0]) / S
        qy = 0.25 * S
        qz = (rot_matrix[1, 2] + rot_matrix[2, 1]) / S
    else:
        S = math.sqrt(1.0 + rot_matrix[2, 2] - rot_matrix[0, 0] - rot_matrix[1, 1]) * 2  # S=4*qz
        qw = (rot_matrix[1, 0] - rot_matrix[0, 1]) / S
        qx = (rot_matrix[0, 2] + rot_matrix[2, 0]) / S
        qy = (rot_matrix[1, 2] + rot_matrix[2, 1]) / S
        qz = 0.25 * S
    
    return position, [qx, qy, qz, qw]

def calculate_relative_pose(root_pos, root_quat, target_pos, target_quat):
    """
    使用齐次变换矩阵计算目标点相对于根坐标系的位姿
    返回: (相对位置, 相对旋转四元数(x,y,z,w))
    """
    # 转换为齐次变换矩阵
    root_matrix = pose_to_matrix(root_pos, root_quat)  # 骨盆在世界坐标系下的位姿
    target_matrix = pose_to_matrix(target_pos, target_quat)  # 手腕在世界坐标系下的位姿
    
    # 计算相对变换：inv(T_root) * T_target
    root_inv = matrix_inverse(root_matrix)
    relative_matrix = matrix_multiply(root_inv, target_matrix)
    
    # 从相对变换矩阵中提取位姿
    relative_pos, relative_quat_xyzw = matrix_to_pose(relative_matrix)
    
    return relative_pos, relative_quat_xyzw

def create_coordinate_transform_matrix():
    """
    创建从动捕坐标系到机械臂坐标系的齐次变换矩阵
    1. 绕Y轴旋转-90° (交换X和Z轴)
    2. 绕Z轴旋转180° (调整方向)
    """
    # 绕Y轴旋转-90度
    angle_y = -math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([
        [cos_y, 0, sin_y, 0],
        [0, 1, 0, 0],
        [-sin_y, 0, cos_y, 0],
        [0, 0, 0, 1]
    ])
    
    # 绕Z轴旋转180度
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([
        [cos_z, -sin_z, 0, 0],
        [sin_z, cos_z, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    
    # 组合变换：先绕Y轴转，再绕Z轴转
    transform_matrix = matrix_multiply(rot_z, rot_y)
    return transform_matrix

def create_coordinate_transform_matrix1():
    """
    创建从动捕坐标系到机械臂坐标系的齐次变换矩阵
    1. 绕Y轴旋转-90° (交换X和Z轴)
    2. 绕Z轴旋转180° (调整方向)
    """
    # 绕Y轴旋转-90度
    angle_y = math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([
        [cos_y, 0, sin_y, 0],
        [0, 1, 0, 0],
        [-sin_y, 0, cos_y, 0],
        [0, 0, 0, 1]
    ])
    
    # 绕Z轴旋转180度
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([
        [cos_z, -sin_z, 0, 0],
        [sin_z, cos_z, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    
    # 组合变换：先绕Y轴转，再绕Z轴转
    transform_matrix = matrix_multiply(rot_y, rot_z)
    return transform_matrix

def create_coordinate_transform_matrix2():
    """
    创建从动捕坐标系到机械臂坐标系的齐次变换矩阵
    1. 绕Y轴旋转-90° (交换X和Z轴)
    2. 绕Z轴旋转180° (调整方向)
    """
    # 绕Y轴旋转-90度
    angle_y = math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([
        [cos_y, 0, sin_y, 0],
        [0, 1, 0, 0],
        [-sin_y, 0, cos_y, 0],
        [0, 0, 0, 1]
    ])
    
    # 绕Z轴旋转180度
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([
        [cos_z, -sin_z, 0, 0],
        [sin_z, cos_z, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    
    # 组合变换：先绕Y轴转，再绕Z轴转
    transform_matrix = matrix_multiply(rot_z, rot_y)
    return transform_matrix

def create_coordinate_transform_matrix3():
    """
    创建从动捕坐标系到机械臂坐标系的齐次变换矩阵
    1. 绕Y轴旋转-90° (交换X和Z轴)
    2. 绕Z轴旋转180° (调整方向)
    """
    # 绕Y轴旋转-90度
    angle_y = -math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([
        [cos_y, 0, sin_y, 0],
        [0, 1, 0, 0],
        [-sin_y, 0, cos_y, 0],
        [0, 0, 0, 1]
    ])
    
    # 绕Z轴旋转180度
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([
        [cos_z, -sin_z, 0, 0],
        [sin_z, cos_z, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]
    ])
    
    # 组合变换：先绕Y轴转，再绕Z轴转
    transform_matrix = matrix_multiply(rot_y, rot_z)
    return transform_matrix
def is_pose_significant(current_pos, current_quat, last_pos, last_quat, pos_threshold=0.01, rot_threshold=0.1):
    """
    检测位姿变化是否显著
    
    Args:
        current_pos: 当前位置 [x, y, z]
        current_quat: 当前四元数 [x, y, z, w]
        last_pos: 上次位置 [x, y, z]
        last_quat: 上次四元数 [x, y, z, w]
        pos_threshold: 位置变化阈值 (米)
        rot_threshold: 旋转变化阈值 (弧度)
        
    Returns:
        bool: 如果位姿变化显著返回True，否则False
    """
    if last_pos is None or last_quat is None:
        return True
    
    # 计算位置变化
    pos_diff = np.linalg.norm(np.array(current_pos) - np.array(last_pos))
    
    # 计算旋转角度变化
    q1 = last_quat
    q2 = current_quat
    dot_product = q1[0]*q2[0] + q1[1]*q2[1] + q1[2]*q2[2] + q1[3]*q2[3]
    angle_diff = 2 * math.acos(min(1.0, abs(dot_product)))
    
    return pos_diff > pos_threshold or angle_diff > rot_threshold

def arm_control_thread_left(arm_side, robot, handle, stop_event, node):
    """
    独立控制单臂的线程函数
    
    Args:
        arm_side (str): 'right' 或 'left'
        robot (RoboticArm): 机械臂实例
        stop_event (threading.Event): 停止事件
        node (Node): ROS2节点用于日志
    """
    node.get_logger().info(f"{arm_side.capitalize()} arm control thread started")
    
    # 手臂特定参数
    root_joint_idx = 13  # 骨盆关节索引
    wrist_joint_idx = 22
    
    # 本地状态跟踪
    last_pos = None
    last_quat = None
    last_command_time = time.time()
    FLAG=0
    try:
        while not stop_event.is_set() and rclpy.ok():
            try:
                # 从全局变量获取动捕数据
                with global_mocap_data_lock:
                    mocap_data = copy.deepcopy(global_mocap_data)
                    
                if mocap_data is None or not mocap_data.isUpdate:
                    time.sleep(0.01)
                    continue
                
                # 获取关节数据
                root_pos = mocap_data.position_body[root_joint_idx]
                root_quat = mocap_data.quaternion_body[root_joint_idx]  # (w, x, y, z)
                wrist_pos = mocap_data.position_body[wrist_joint_idx]
                wrist_quat = mocap_data.quaternion_body[wrist_joint_idx]  # (w, x, y, z)
                
                # 计算手腕相对于骨盆的位姿
                rel_pos, rel_quat = calculate_relative_pose(
                    root_pos, root_quat, 
                    wrist_pos, wrist_quat
                )
                # 创建相对位姿的齐次变换矩阵
                rel_matrix = pose_to_matrix(rel_pos, [rel_quat[3], rel_quat[0], rel_quat[1], rel_quat[2]])
                # 应用坐标系变换
                T_transform = create_coordinate_transform_matrix2()
                T_transform1 = create_coordinate_transform_matrix3()
                transformed_matrix = matrix_multiply(T_transform, rel_matrix)
                transformed_matrix1 = matrix_multiply(transformed_matrix, T_transform1)
                # 提取变换后的位置和旋转
                transformed_pos, _ = matrix_to_pose(transformed_matrix)
                # print("transformed_matrix1:", "\n", transformed_matrix1)

                _, transformed_quat = matrix_to_pose(transformed_matrix1)
                rz, ry, rx = quaternion_to_euler_zyx(transformed_quat)

                # 检查位姿变化是否显著
                if 1:


                    rm_clear_system_err(handle)
                    # 调用机械臂API进行移动
                    #print(f"{arm_side.capitalize()} arm position: {transformed_pos}, RPY: [rx={rx:.3f}, ry={ry:.3f}, rz={rz:.3f}] rad")
                    pos=[transformed_pos[0], transformed_pos[1], transformed_pos[2], rx, ry, rz]
                    # 使用新的函数发送位置和欧拉角
                    if(FLAG%500==0):
                        movej_result = robot.rm_movej_p(
                            pos,  # 按XYZ顺序发送欧拉角  
                            20,  # 速度
                            1,     # 加速度（不使用）
                            0,     # 加加速度（不使用）
                            1      # 使用基坐标系
                        ) 
                    FLAG=FLAG+1
                    movej_result = robot.rm_movep_follow(pos)
                    #time.sleep(0.03)
                    # if movej_result == 0:
                    #     node.get_logger().info(f"{arm_side.capitalize()} arm move command succeeded")
                    # else:
                    #     node.get_logger().warn(f"{arm_side.capitalize()} arm move command failed: {movej_result}")
                    
                    # 更新状态
                    last_pos = transformed_pos
                    last_quat = transformed_quat
                    last_command_time = time.time()

                    # 发布当前机械臂末端位姿（来自机械臂反馈）
                    try:
                        ret, current_state = robot.rm_get_current_arm_state()
                        if ret == 0 and 'pose' in current_state:
                            pose = current_state['pose']  # [x, y, z, rx, ry, rz]
                            pos_msg = Point(x=pose[0], y=pose[1], z=pose[2])
                            rpy_msg = Vector3(rx=pose[3], ry=pose[4], rz=pose[5])
                            if arm_side == "left":
                                node.left_ee_pos_pub.publish(pos_msg)
                                node.left_ee_rpy_pub.publish(rpy_msg)
                            else:
                                node.right_ee_pos_pub.publish(pos_msg)
                                node.right_ee_rpy_pub.publish(rpy_msg)
                        else:
                            node.get_logger().debug(
                                f"{arm_side} arm rm_get_current_arm_state failed: {ret}"
                            )
                    except Exception as e:
                        node.get_logger().warn(
                            f"{arm_side} arm state publish error: {e}"
                        )
                
            except Exception as e:
                node.get_logger().error(f"Error in {arm_side} arm control: {str(e)}")
                time.sleep(0.1)  # 错误后短暂休眠
        
        node.get_logger().info(f"{arm_side.capitalize()} arm control thread exiting")
    except KeyboardInterrupt:
        node.get_logger().info(f"{arm_side.capitalize()} arm control interrupted")

def arm_control_thread_right(arm_side, robot, handle, stop_event, node):
    """
    独立控制单臂的线程函数
    
    Args:
        arm_side (str): 'right' 或 'left'
        robot (RoboticArm): 机械臂实例
        stop_event (threading.Event): 停止事件
        node (Node): ROS2节点用于日志
    """
    node.get_logger().info(f"{arm_side.capitalize()} arm control thread started")
    
    # 手臂特定参数
    root_joint_idx = 13  # 骨盆关节索引
    wrist_joint_idx = 18 
    
    # 本地状态跟踪
    last_pos = None
    last_quat = None
    last_command_time = time.time()
    FLAG=0
    try:
        while not stop_event.is_set() and rclpy.ok():
            try:
                # 从全局变量获取动捕数据
                with global_mocap_data_lock:
                    mocap_data = copy.deepcopy(global_mocap_data)
                    
                if mocap_data is None or not mocap_data.isUpdate:
                    time.sleep(0.01)
                    continue
                
                # 获取关节数据
                root_pos = mocap_data.position_body[root_joint_idx]
                root_quat = mocap_data.quaternion_body[root_joint_idx]  # (w, x, y, z)
                wrist_pos = mocap_data.position_body[wrist_joint_idx]
                wrist_quat = mocap_data.quaternion_body[wrist_joint_idx]  # (w, x, y, z)
                
                # 计算手腕相对于骨盆的位姿
                rel_pos, rel_quat = calculate_relative_pose(
                    root_pos, root_quat, 
                    wrist_pos, wrist_quat
                )
            
                # 创建相对位姿的齐次变换矩阵
                rel_matrix = pose_to_matrix(rel_pos, [rel_quat[3], rel_quat[0], rel_quat[1], rel_quat[2]])
                    
                # 应用坐标系变换
                T_transform = create_coordinate_transform_matrix()
                T_transform1 = create_coordinate_transform_matrix1()
                transformed_matrix = matrix_multiply(T_transform, rel_matrix)
                transformed_matrix1 = matrix_multiply(transformed_matrix, T_transform1)
                # 提取变换后的位置和旋转
                transformed_pos, _ = matrix_to_pose(transformed_matrix)
                _, transformed_quat = matrix_to_pose(transformed_matrix1)
                rz, ry, rx = quaternion_to_euler_zyx(transformed_quat)
                               
                # 检查位姿变化是否显著
                if 1:
                    
                    # 调用机械臂API进行移动
                    rm_clear_system_err(handle)
                    # print(f"{arm_side.capitalize()} arm position: {transformed_pos}, RPY: [rx={rx:.3f}, ry={ry:.3f}, rz={rz:.3f}] rad")
                    pos=[transformed_pos[0], transformed_pos[1], transformed_pos[2], rx, ry, rz]
                    # 使用新的函数发送位置和欧拉角
                    if(FLAG==0):
                        movej_result = robot.rm_movej_p(
                            pos,  # 按XYZ顺序发送欧拉角  
                            20,  # 速度
                            1,     # 加速度（不使用）
                            0,     # 加加速度（不使用）
                            1      # 使用基坐标系
                        ) 
                    FLAG=FLAG+1
                    movej_result = robot.rm_movep_follow(pos)
                    rm_clear_system_err(handle)
                    # time.sleep(0.01)
                    if movej_result == 0:
                        node.get_logger().info(f"{arm_side.capitalize()} arm move command succeeded")
                    else:
                        node.get_logger().warn(f"{arm_side.capitalize()} arm move command failed: {movej_result}")
                    
                    # 更新状态
                    last_pos = transformed_pos
                    last_quat = transformed_quat
                    last_command_time = time.time()

                    # 发布当前机械臂末端位姿（来自机械臂反馈）
                    try:
                        ret, current_state = robot.rm_get_current_arm_state()
                        if ret == 0 and 'pose' in current_state:
                            pose = current_state['pose']  # [x, y, z, rx, ry, rz]
                            pos_msg = Point(x=pose[0], y=pose[1], z=pose[2])
                            rpy_msg = Vector3(rx=pose[3], ry=pose[4], rz=pose[5])
                            if arm_side == "right":
                                node.right_ee_pos_pub.publish(pos_msg)
                                node.right_ee_rpy_pub.publish(rpy_msg)
                            else:
                                node.left_ee_pos_pub.publish(pos_msg)
                                node.left_ee_rpy_pub.publish(rpy_msg)
                        else:
                            node.get_logger().debug(
                                f"{arm_side} arm rm_get_current_arm_state failed: {ret}"
                            )
                    except Exception as e:
                        node.get_logger().warn(
                            f"{arm_side} arm state publish error: {e}"
                        )
                
            except Exception as e:
                node.get_logger().error(f"Error in {arm_side} arm control: {str(e)}")
                time.sleep(0.1)  # 错误后短暂休眠
        
        node.get_logger().info(f"{arm_side.capitalize()} arm control thread exiting")
    except KeyboardInterrupt:
        node.get_logger().info(f"{arm_side.capitalize()} arm control interrupted")


def mocap_data_acquisition(node):
    """
    动捕数据采集线程函数
    
    Args:
        node (Node): ROS2节点用于日志
    """
    global global_index, global_dst_ip, global_dst_port, running, global_mocap_data
    
    mocap_data = MocapData()
    
    # 打开UDP连接
    if not udp_is_open(global_index):
        if not udp_open(global_index, global_local_port):
            node.get_logger().error("Failed to open UDP connection")
            return
    
    # 设置重定向骨架
    udp_set_position_in_initial_tpose(global_index, global_dst_ip, global_dst_port,
                                      global_world_space, global_initial_position_body,
                                      global_initial_position_hand_right,
                                      global_initial_position_hand_left)
    
    # 请求UDP连接
    if not udp_send_request_connect(global_index, global_dst_ip, global_dst_port):
        node.get_logger().error("Failed to establish UDP connection")
        return
    
    node.get_logger().info("Mocap data acquisition started")
    
    try:
        while running and rclpy.ok():
            # 获取动捕数据
            if udp_recv_mocap_data(global_index, global_dst_ip, global_dst_port, mocap_data):
                if mocap_data.isUpdate:
                    # 更新全局变量
                    with global_mocap_data_lock:
                        global_mocap_data = copy.deepcopy(mocap_data)
            
            time.sleep(0.01)  # 控制采集频率
    
    except Exception as e:
        node.get_logger().error(f"Error in mocap acquisition: {str(e)}")
    finally:
        # 关闭UDP连接
        if udp_remove(global_index, global_dst_ip, global_dst_port):
            udp_close(global_index)
        node.get_logger().info("Mocap acquisition exited")

class MocapRmNode(Node):
    def __init__(self):
        super().__init__('mocap_to_rm_inspire')
        
        # 机械臂配置
        self.RIGHT_ARM_IP = "192.168.1.18"
        self.LEFT_ARM_IP = "192.168.2.19"
        self.PORT = 8080
        self.LEVEL = 3
        self.THREAD_MODE = 2  # rm_thread_mode_e.TRIPLE
        
        self.running = True
        self.robot_right = None
        self.robot_left = None
        self.handle_right = None
        self.handle_left = None
        self.stop_event = threading.Event()
        
        # 末端位姿发布器（位置 xyz 与姿态 rpy）
        self.right_ee_pos_pub = self.create_publisher(
            Point, 'right_arm/ee_position', 10
        )
        self.right_ee_rpy_pub = self.create_publisher(
            Vector3, 'right_arm/ee_rpy', 10
        )
        self.left_ee_pos_pub = self.create_publisher(
            Point, 'left_arm/ee_position', 10
        )
        self.left_ee_rpy_pub = self.create_publisher(
            Vector3, 'left_arm/ee_rpy', 10
        )
        
    def main(self):
        global running
        
        # 连接机械臂
        self.get_logger().info("Connecting to robotic arms...")
        result_right = connect_arm_right(self.RIGHT_ARM_IP, self.PORT, self.LEVEL, self.THREAD_MODE, self)
        result_left = connect_arm_left(self.LEFT_ARM_IP, self.PORT, self.LEVEL, self.THREAD_MODE, self)
        
        if result_right:
            self.robot_right, self.handle_right = result_right
        if result_left:
            self.robot_left, self.handle_left = result_left
        
        if not self.robot_right and not self.robot_left:
            self.get_logger().error("No arms connected, exiting...")
            return
        
        # 启动动捕数据采集线程
        mocap_thread = threading.Thread(target=mocap_data_acquisition, args=(self,))
        mocap_thread.daemon = True
        mocap_thread.start()
        
        # 创建并启动手臂控制线程
        arm_threads = []
        
        if self.robot_right:
            right_arm_thread = threading.Thread(target=arm_control_thread_right, 
                                              args=("right", self.robot_right, self.handle_right, self.stop_event, self))
            right_arm_thread.daemon = True
            right_arm_thread.start()
            arm_threads.append(right_arm_thread)
        
        if self.robot_left:
            left_arm_thread = threading.Thread(target=arm_control_thread_left, 
                                             args=("left", self.robot_left, self.handle_left, self.stop_event, self))
            left_arm_thread.daemon = True
            left_arm_thread.start()
            arm_threads.append(left_arm_thread)
        
        self.get_logger().info("All threads started")
        
        # 保存线程引用以便后续清理
        self.mocap_thread = mocap_thread
        self.arm_threads = arm_threads
        
    def cleanup(self):
        """清理资源"""
        # 设置停止事件
        global running
        running = False
        self.stop_event.set()
        
        # 等待所有线程结束
        self.get_logger().info("Waiting for threads to finish...")
        if hasattr(self, 'mocap_thread'):
            self.mocap_thread.join(timeout=1.0)
        if hasattr(self, 'arm_threads'):
            for t in self.arm_threads:
                t.join(timeout=1.0)
        
        # 断开机械臂连接
        if self.robot_right:
            disconnect_arm(self.robot_right, self.handle_right, self)
        if self.robot_left:
            disconnect_arm(self.robot_left, self.handle_left, self)
        
        self.get_logger().info("All connections closed, program exited")

def main():
    rclpy.init()
    node = None
    try:
        node = MocapRmNode()
        node.main()  # 初始化并启动线程
        # 主线程进入spin，直到收到终止信号
        rclpy.spin(node)
    except KeyboardInterrupt:
        if node:
            node.get_logger().info("Shutdown signal received")
    except Exception as e:
        if node:
            node.get_logger().fatal(f"Fatal error: {str(e)}")
        else:
            print(f"Fatal error: {str(e)}")
    finally:
        if node:
            node.cleanup()
            node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
