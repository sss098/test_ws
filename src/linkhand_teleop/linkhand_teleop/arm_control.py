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

# ==========================================
# 全局配置与变量
# ==========================================
global_index = 0
global_dst_ip = "192.168.100.60"    # 广播 IP 请根据广播设置自行修改
global_dst_port = 7001  # 广播端口请根据广播设置自行修改
global_local_port = 0
global_world_space = 0

# --- 新增：工作空间限制配置 (单位: 米) ---
# 请根据实际安装环境调整这些值，以防止碰撞
WORKSPACE_LIMITS = {
    "left": {
        "x_min": -0.6, "x_max": 0.6,  # 前后范围
        "y_min": -0.6, "y_max": 0.6,  # 左右范围
        "z_min": 0.1,  "z_max": 0.8   # 上下范围 (0.1 防止撞击底座平面)
    },
    "right": {
        "x_min": -0.6, "x_max": 0.6,
        "y_min": -0.6, "y_max": 0.6,
        "z_min": 0.1,  "z_max": 0.8
    }
}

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

# ==========================================
# 辅助函数
# ==========================================

def apply_workspace_limits(position, arm_side):
    """
    对位置坐标应用工作空间限制（虚拟墙）
    Args:
        position (list): [x, y, z]
        arm_side (str): 'left' 或 'right'
    Returns:
        list: 限制后的 [x, y, z]
    """
    if arm_side not in WORKSPACE_LIMITS:
        return position
    
    limits = WORKSPACE_LIMITS[arm_side]
    x, y, z = position
    
    # 限制 X 轴
    x = max(limits['x_min'], min(x, limits['x_max']))
    # 限制 Y 轴
    y = max(limits['y_min'], min(y, limits['y_max']))
    # 限制 Z 轴
    z = max(limits['z_min'], min(z, limits['z_max']))
    
    return [x, y, z]

def connect_arm_left(ip, port, level=3, mode=None, node=None):
    """连接到机械臂"""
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
    """连接到机械臂"""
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
    """断开机械臂连接"""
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
    """将位置和旋转四元数转换为齐次变换矩阵"""
    w, x, y, z = rotation_quaternion
    
    xx = x * x
    xy = x * y
    xz = x * z
    xw = x * w
    yy = y * y
    yz = y * z
    yw = y * w
    zz = z * z
    zw = z * w
    
    rot_matrix = [
        [1 - 2 * (yy + zz), 2 * (xy - zw), 2 * (xz + yw), 0],
        [2 * (xy + zw), 1 - 2 * (xx + zz), 2 * (yz - xw), 0],
        [2 * (xz - yw), 2 * (yz + xw), 1 - 2 * (xx + yy), 0],
        [0, 0, 0, 1]
    ]
    
    matrix = np.eye(4)
    matrix[:3, :3] = np.array(rot_matrix)[:3, :3]
    matrix[0][3] = position[0]
    matrix[1][3] = position[1]
    matrix[2][3] = position[2]
    
    return matrix

def quaternion_to_euler_zyx(q):
    """将四元数转换为欧拉角(ZYX顺序)"""
    x, y, z, w = q
    sinr_cosp = 2 * (w * x + y * z)
    cosr_cosp = 1 - 2 * (x * x + y * y)
    rx = math.atan2(sinr_cosp, cosr_cosp)
    
    sinp = 2 * (w * y - z * x)
    if abs(sinp) >= 1:
        ry = math.copysign(math.pi / 2, sinp)
    else:
        ry = math.asin(sinp)
    
    siny_cosp = 2 * (w * z + x * y)
    cosy_cosp = 1 - 2 * (y * y + z * z)
    rz = math.atan2(siny_cosp, cosy_cosp)
    
    return rz, ry, rx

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
    """从4x4齐次变换矩阵中提取位置和四元数"""
    position = matrix[:3, 3].tolist()
    rot_matrix = matrix[:3, :3]
    
    tr = rot_matrix[0, 0] + rot_matrix[1, 1] + rot_matrix[2, 2]
    
    if tr > 0:
        S = math.sqrt(tr + 1.0) * 2
        qw = 0.25 * S
        qx = (rot_matrix[2, 1] - rot_matrix[1, 2]) / S
        qy = (rot_matrix[0, 2] - rot_matrix[2, 0]) / S
        qz = (rot_matrix[1, 0] - rot_matrix[0, 1]) / S
    elif (rot_matrix[0, 0] > rot_matrix[1, 1]) and (rot_matrix[0, 0] > rot_matrix[2, 2]):
        S = math.sqrt(1.0 + rot_matrix[0, 0] - rot_matrix[1, 1] - rot_matrix[2, 2]) * 2
        qw = (rot_matrix[2, 1] - rot_matrix[1, 2]) / S
        qx = 0.25 * S
        qy = (rot_matrix[0, 1] + rot_matrix[1, 0]) / S
        qz = (rot_matrix[0, 2] + rot_matrix[2, 0]) / S
    elif rot_matrix[1, 1] > rot_matrix[2, 2]:
        S = math.sqrt(1.0 + rot_matrix[1, 1] - rot_matrix[0, 0] - rot_matrix[2, 2]) * 2
        qw = (rot_matrix[0, 2] - rot_matrix[2, 0]) / S
        qx = (rot_matrix[0, 1] + rot_matrix[1, 0]) / S
        qy = 0.25 * S
        qz = (rot_matrix[1, 2] + rot_matrix[2, 1]) / S
    else:
        S = math.sqrt(1.0 + rot_matrix[2, 2] - rot_matrix[0, 0] - rot_matrix[1, 1]) * 2
        qw = (rot_matrix[1, 0] - rot_matrix[0, 1]) / S
        qx = (rot_matrix[0, 2] + rot_matrix[2, 0]) / S
        qy = (rot_matrix[1, 2] + rot_matrix[2, 1]) / S
        qz = 0.25 * S
    
    return position, [qx, qy, qz, qw]

def calculate_relative_pose(root_pos, root_quat, target_pos, target_quat):
    """计算目标点相对于根坐标系的位姿"""
    root_matrix = pose_to_matrix(root_pos, root_quat)
    target_matrix = pose_to_matrix(target_pos, target_quat)
    root_inv = matrix_inverse(root_matrix)
    relative_matrix = matrix_multiply(root_inv, target_matrix)
    relative_pos, relative_quat_xyzw = matrix_to_pose(relative_matrix)
    return relative_pos, relative_quat_xyzw

def create_coordinate_transform_matrix():
    angle_y = -math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([[cos_y, 0, sin_y, 0], [0, 1, 0, 0], [-sin_y, 0, cos_y, 0], [0, 0, 0, 1]])
    
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([[cos_z, -sin_z, 0, 0], [sin_z, cos_z, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    
    return matrix_multiply(rot_z, rot_y)

def create_coordinate_transform_matrix1():
    angle_y = math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([[cos_y, 0, sin_y, 0], [0, 1, 0, 0], [-sin_y, 0, cos_y, 0], [0, 0, 0, 1]])
    
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([[cos_z, -sin_z, 0, 0], [sin_z, cos_z, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    
    return matrix_multiply(rot_y, rot_z)

def create_coordinate_transform_matrix2():
    angle_y = math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([[cos_y, 0, sin_y, 0], [0, 1, 0, 0], [-sin_y, 0, cos_y, 0], [0, 0, 0, 1]])
    
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([[cos_z, -sin_z, 0, 0], [sin_z, cos_z, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    
    return matrix_multiply(rot_z, rot_y)

def create_coordinate_transform_matrix3():
    angle_y = -math.pi / 2
    cos_y = math.cos(angle_y)
    sin_y = math.sin(angle_y)
    rot_y = np.array([[cos_y, 0, sin_y, 0], [0, 1, 0, 0], [-sin_y, 0, cos_y, 0], [0, 0, 0, 1]])
    
    angle_z = math.pi/2
    cos_z = math.cos(angle_z)
    sin_z = math.sin(angle_z)
    rot_z = np.array([[cos_z, -sin_z, 0, 0], [sin_z, cos_z, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    
    return matrix_multiply(rot_y, rot_z)

def is_pose_significant(current_pos, current_quat, last_pos, last_quat, pos_threshold=0.01, rot_threshold=0.1):
    if last_pos is None or last_quat is None:
        return True
    pos_diff = np.linalg.norm(np.array(current_pos) - np.array(last_pos))
    q1 = last_quat
    q2 = current_quat
    dot_product = q1[0]*q2[0] + q1[1]*q2[1] + q1[2]*q2[2] + q1[3]*q2[3]
    angle_diff = 2 * math.acos(min(1.0, abs(dot_product)))
    return pos_diff > pos_threshold or angle_diff > rot_threshold

# ==========================================
# 控制线程
# ==========================================

def arm_control_thread_left(arm_side, robot, handle, stop_event, node):
    """独立控制左臂的线程函数"""
    node.get_logger().info(f"{arm_side.capitalize()} arm control thread started")
    
    root_joint_idx = 13
    wrist_joint_idx = 22
    
    last_pos = None
    last_quat = None
    last_command_time = time.time()
    FLAG=0
    try:
        while not stop_event.is_set() and rclpy.ok():
            try:
                with global_mocap_data_lock:
                    mocap_data = copy.deepcopy(global_mocap_data)
                    
                if mocap_data is None or not mocap_data.isUpdate:
                    time.sleep(0.01)
                    continue
                
                root_pos = mocap_data.position_body[root_joint_idx]
                root_quat = mocap_data.quaternion_body[root_joint_idx]
                wrist_pos = mocap_data.position_body[wrist_joint_idx]
                wrist_quat = mocap_data.quaternion_body[wrist_joint_idx]
                
                rel_pos, rel_quat = calculate_relative_pose(root_pos, root_quat, wrist_pos, wrist_quat)
                rel_matrix = pose_to_matrix(rel_pos, [rel_quat[3], rel_quat[0], rel_quat[1], rel_quat[2]])
                
                T_transform = create_coordinate_transform_matrix2()
                T_transform1 = create_coordinate_transform_matrix3()
                transformed_matrix = matrix_multiply(T_transform, rel_matrix)
                transformed_matrix1 = matrix_multiply(transformed_matrix, T_transform1)
                
                transformed_pos, _ = matrix_to_pose(transformed_matrix)
                _, transformed_quat = matrix_to_pose(transformed_matrix1)
                rz, ry, rx = quaternion_to_euler_zyx(transformed_quat)

                # --- 新增：应用工作空间限制 ---
                # 在发送指令前，强制将坐标限制在安全范围内
                transformed_pos = apply_workspace_limits(transformed_pos, "left")

                if 1:
                    rm_clear_system_err(handle)
                    pos=[transformed_pos[0], transformed_pos[1], transformed_pos[2], rx, ry, rz]
                    
                    if(FLAG%500==0):
                        movej_result = robot.rm_movej_p(pos, 20, 1, 0, 1) 
                    FLAG=FLAG+1
                    
                    movej_result = robot.rm_movep_follow(pos)
                    
                    last_pos = transformed_pos
                    last_quat = transformed_quat
                    last_command_time = time.time()

                    try:
                        ret, current_state = robot.rm_get_current_arm_state()
                        if ret == 0 and 'pose' in current_state:
                            pose = current_state['pose']
                            pos_msg = Point(x=pose[0], y=pose[1], z=pose[2])
                            rpy_msg = Vector3(x=pose[3], y=pose[4], z=pose[5])
                            node.left_ee_pos_pub.publish(pos_msg)
                            node.left_ee_rpy_pub.publish(rpy_msg)
                        else:
                            node.get_logger().debug(f"{arm_side} arm rm_get_current_arm_state failed: {ret}")
                    except Exception as e:
                        node.get_logger().warn(f"{arm_side} arm state publish error: {e}")
                
            except Exception as e:
                node.get_logger().error(f"Error in {arm_side} arm control: {str(e)}")
                time.sleep(0.1)
        
        node.get_logger().info(f"{arm_side.capitalize()} arm control thread exiting")
    except KeyboardInterrupt:
        node.get_logger().info(f"{arm_side.capitalize()} arm control interrupted")

def arm_control_thread_right(arm_side, robot, handle, stop_event, node):
    """独立控制右臂的线程函数"""
    node.get_logger().info(f"{arm_side.capitalize()} arm control thread started")
    
    root_joint_idx = 13
    wrist_joint_idx = 18 
    
    last_pos = None
    last_quat = None
    last_command_time = time.time()
    FLAG=0
    try:
        while not stop_event.is_set() and rclpy.ok():
            try:
                with global_mocap_data_lock:
                    mocap_data = copy.deepcopy(global_mocap_data)
                    
                if mocap_data is None or not mocap_data.isUpdate:
                    time.sleep(0.01)
                    continue
                
                root_pos = mocap_data.position_body[root_joint_idx]
                root_quat = mocap_data.quaternion_body[root_joint_idx]
                wrist_pos = mocap_data.position_body[wrist_joint_idx]
                wrist_quat = mocap_data.quaternion_body[wrist_joint_idx]
                
                rel_pos, rel_quat = calculate_relative_pose(root_pos, root_quat, wrist_pos, wrist_quat)
                rel_matrix = pose_to_matrix(rel_pos, [rel_quat[3], rel_quat[0], rel_quat[1], rel_quat[2]])
                    
                T_transform = create_coordinate_transform_matrix()
                T_transform1 = create_coordinate_transform_matrix1()
                transformed_matrix = matrix_multiply(T_transform, rel_matrix)
                transformed_matrix1 = matrix_multiply(transformed_matrix, T_transform1)
                
                transformed_pos, _ = matrix_to_pose(transformed_matrix)
                _, transformed_quat = matrix_to_pose(transformed_matrix1)
                rz, ry, rx = quaternion_to_euler_zyx(transformed_quat)
                               
                # --- 新增：应用工作空间限制 ---
                # 在发送指令前，强制将坐标限制在安全范围内
                transformed_pos = apply_workspace_limits(transformed_pos, "right")

                if 1:
                    rm_clear_system_err(handle)
                    pos=[transformed_pos[0], transformed_pos[1], transformed_pos[2], rx, ry, rz]
                    
                    if(FLAG==0):
                        movej_result = robot.rm_movej_p(pos, 20, 1, 0, 1) 
                    FLAG=FLAG+1
                    
                    movej_result = robot.rm_movep_follow(pos)
                    rm_clear_system_err(handle)
                    
                    if movej_result == 0:
                        node.get_logger().info(f"{arm_side.capitalize()} arm move command succeeded")
                    else:
                        node.get_logger().warn(f"{arm_side.capitalize()} arm move command failed: {movej_result}")
                    
                    last_pos = transformed_pos
                    last_quat = transformed_quat
                    last_command_time = time.time()

                    try:
                        ret, current_state = robot.rm_get_current_arm_state()
                        if ret == 0 and 'pose' in current_state:
                            pose = current_state['pose']
                            pos_msg = Point(x=pose[0], y=pose[1], z=pose[2])
                            rpy_msg = Vector3(x=pose[3], y=pose[4], z=pose[5])
                            node.right_ee_pos_pub.publish(pos_msg)
                            node.right_ee_rpy_pub.publish(rpy_msg)
                        else:
                            node.get_logger().debug(f"{arm_side} arm rm_get_current_arm_state failed: {ret}")
                    except Exception as e:
                        node.get_logger().warn(f"{arm_side} arm state publish error: {e}")
                
            except Exception as e:
                node.get_logger().error(f"Error in {arm_side} arm control: {str(e)}")
                time.sleep(0.1)
        
        node.get_logger().info(f"{arm_side.capitalize()} arm control thread exiting")
    except KeyboardInterrupt:
        node.get_logger().info(f"{arm_side.capitalize()} arm control interrupted")

def mocap_data_acquisition(node):
    """动捕数据采集线程函数"""
    global global_index, global_dst_ip, global_dst_port, running, global_mocap_data
    
    mocap_data = MocapData()
    
    if not udp_is_open(global_index):
        if not udp_open(global_index, global_local_port):
            node.get_logger().error("Failed to open UDP connection")
            return
    
    udp_set_position_in_initial_tpose(global_index, global_dst_ip, global_dst_port,
                                      global_world_space, global_initial_position_body,
                                      global_initial_position_hand_right,
                                      global_initial_position_hand_left)
    
    if not udp_send_request_connect(global_index, global_dst_ip, global_dst_port):
        node.get_logger().error("Failed to establish UDP connection")
        return
    
    node.get_logger().info("Mocap data acquisition started")
    
    try:
        while running and rclpy.ok():
            if udp_recv_mocap_data(global_index, global_dst_ip, global_dst_port, mocap_data):
                if mocap_data.isUpdate:
                    with global_mocap_data_lock:
                        global_mocap_data = copy.deepcopy(mocap_data)
            time.sleep(0.01)
    
    except Exception as e:
        node.get_logger().error(f"Error in mocap acquisition: {str(e)}")
    finally:
        if udp_remove(global_index, global_dst_ip, global_dst_port):
            udp_close(global_index)
        node.get_logger().info("Mocap acquisition exited")

class MocapRmNode(Node):
    def __init__(self):
        super().__init__('mocap_to_rm_inspire')
        
        self.RIGHT_ARM_IP = "192.168.1.18"
        self.LEFT_ARM_IP = "192.168.2.19"
        self.PORT = 8080
        self.LEVEL = 3
        self.THREAD_MODE = 2
        
        self.running = True
        self.robot_right = None
        self.robot_left = None
        self.handle_right = None
        self.handle_left = None
        self.stop_event = threading.Event()
        
        self.right_ee_pos_pub = self.create_publisher(Point, 'right_arm/ee_position', 10)
        self.right_ee_rpy_pub = self.create_publisher(Vector3, 'right_arm/ee_rpy', 10)
        self.left_ee_pos_pub = self.create_publisher(Point, 'left_arm/ee_position', 10)
        self.left_ee_rpy_pub = self.create_publisher(Vector3, 'left_arm/ee_rpy', 10)
        
    def main(self):
        global running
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
        
        mocap_thread = threading.Thread(target=mocap_data_acquisition, args=(self,))
        mocap_thread.daemon = True
        mocap_thread.start()
        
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
        self.mocap_thread = mocap_thread
        self.arm_threads = arm_threads
        
    def cleanup(self):
        global running
        running = False
        self.stop_event.set()
        self.get_logger().info("Waiting for threads to finish...")
        if hasattr(self, 'mocap_thread'):
            self.mocap_thread.join(timeout=1.0)
        if hasattr(self, 'arm_threads'):
            for t in self.arm_threads:
                t.join(timeout=1.0)
        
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
        node.main()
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
