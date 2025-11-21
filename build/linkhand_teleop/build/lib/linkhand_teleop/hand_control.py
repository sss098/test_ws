#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
import threading
import time
import serial
import struct

from sensor_msgs.msg import JointState
from .drivers.demo_485 import openSerial, write6


class HandController(threading.Thread):
    def __init__(self, hand_type, serial_port, node, id_value='01', baudrate=115200):
        super(HandController, self).__init__()
        self.hand_type = hand_type  # 'left' or 'right'
        self.topic_name = f'/cb_{hand_type}_hand_control_cmd'
        self.serial_port = serial_port
        # allow id_value like '01' or 1
        self.id_value = int(id_value) if isinstance(id_value, (str, int)) else 1
        self.baudrate = baudrate
        self.active = True
        self.node = node  # 保存节点引用用于日志

        # 使用导入的openSerial初始化串口
        try:
            self.ser = openSerial(serial_port, self.baudrate)
        except Exception as e:
            self.node.get_logger().error(f"{hand_type} serial open failed: {e}")
            self.ser = None

        # 若成功打开，设置初始速度
        if self.ser:
            self.node.get_logger().info(f"Initializing {hand_type} hand speeds")
            self.set_initial_speed()
            time.sleep(0.1)

        # 控制参数
        self.latest_angles = None
        self.lock = threading.Lock()

        # 订阅控制话题 - 使用QoS配置
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            depth=1
        )
        self.subscriber = self.node.create_subscription(
            JointState,
            self.topic_name,
            self.control_cmd_callback,
            qos_profile
        )
        self.node.get_logger().info(f"{hand_type.capitalize()} hand controller ready")

    def set_initial_speed(self):
        """设置初始运动速度"""
        speeds = [1000, 1000, 1000, 1000, 1000, 1000]
        for _ in range(2):  # 尝试两次
            try:
                self.node.get_logger().debug(f"{self.hand_type} set_initial_speed -> id={self.id_value} speeds={speeds}")
                # 注意：write6(ser, id, str, val)
                if write6(self.ser, self.id_value, 'speedSet', speeds):
                    return True
            except Exception as e:
                self.node.get_logger().warn(f"{self.hand_type} set_initial_speed exception: {e}")
            time.sleep(0.1)
        return False

    def reconnect_serial(self):
        """重新连接串口"""
        if self.ser and hasattr(self.ser, 'is_open') and self.ser.is_open:
            try:
                self.ser.close()
            except Exception:
                pass

        self.node.get_logger().warn(f"Reconnecting to {self.hand_type} hand serial port...")
        try:
            self.ser = openSerial(self.serial_port, self.baudrate)
        except TypeError:
            # 兼容不同签名的 openSerial（尽量不要发生）
            try:
                self.ser = openSerial(self.serial_port)
            except Exception as e:
                self.node.get_logger().error(f"{self.hand_type} reconnect_serial openSerial failed: {e}")
                self.ser = None
        except Exception as e:
            self.node.get_logger().error(f"{self.hand_type} reconnect_serial failed: {e}")
            self.ser = None

        if self.ser:
            self.set_initial_speed()
            return True
        return False

    def map_value(self, value):
        """将 0-255 映射到 0-1000范围，或返回 -1 表示占位"""
        try:
            if value is None:
                return -1
            val = float(value)
            val = max(0.0, min(255.0, val))
            mapped = int((val / 255.0) * 1000.0)
            return max(0, min(1000, mapped))
        except Exception:
            return -1

    def sanitize_angles(self, angles):
        """确保 angles 为长度6的 int list，每个元素为 -1 或 [0,1000]"""
        if not isinstance(angles, (list, tuple)) or len(angles) != 6:
            return [-1, -1, -1, -1, -1, -1]
        out = []
        for a in angles:
            try:
                if a is None:
                    out.append(-1)
                    continue
                ai = int(round(float(a)))
                if ai == -1:
                    out.append(-1)
                else:
                    out.append(max(0, min(1000, ai)))
            except Exception:
                out.append(-1)
        return out

    def control_cmd_callback(self, msg):
        """处理接收到的控制命令"""
        try:
            if len(msg.position) < 6:
                self.node.get_logger().warn(f"Insufficient joint data for {self.hand_type} hand: {len(msg.position)}/6")
                return

            mapped_angles = [
                self.map_value(msg.position[5]),  # angle0
                self.map_value(msg.position[4]),  # angle1
                self.map_value(msg.position[3]),  # angle2
                self.map_value(msg.position[3]),  # angle3
                self.map_value(msg.position[1]),  # angle4
                self.map_value(msg.position[0])   # angle5
            ]

            # 若业务确实需要放缩，放缩后做 clamp
            mapped_angles[4] = int(round(mapped_angles[4] * 2.0))
            mapped_angles[4] = max(0, min(1000, mapped_angles[4]))

            mapped_angles[5] = int(round(mapped_angles[5] * 0.1))
            mapped_angles[5] = max(0, min(1000, mapped_angles[5]))

            sanitized = self.sanitize_angles(mapped_angles)

            with self.lock:
                self.latest_angles = sanitized

        except Exception as e:
            self.node.get_logger().error(f"{self.hand_type} hand callback error: {str(e)}")

    def run(self):
        """线程运行函数 - 以10Hz发送角度指令"""
        period = 0.1  # 10Hz = 0.1秒
        consecutive_errors = 0

        self.node.get_logger().info(f"{self.hand_type.capitalize()} hand controller thread started")

        while rclpy.ok() and self.active:
            if self.ser is None or not getattr(self.ser, 'is_open', True):
                if consecutive_errors > 5:
                    self.node.get_logger().error(f"{self.hand_type} hand serial not connected, attempting reconnect...")
                    if self.reconnect_serial():
                        consecutive_errors = 0
                else:
                    consecutive_errors += 1
                    time.sleep(period)
                    continue

            with self.lock:
                angles = self.latest_angles or [0, 0, 0, 0, 0, 0]

            try:
                to_send = self.sanitize_angles(angles)
                self.node.get_logger().debug(f"About to send to {self.hand_type}: id={self.id_value}, cmd='angleSet', val={to_send}")
                # 注意正确顺序：write6(ser, id, str, val)
                success = write6(self.ser, self.id_value, 'angleSet', to_send)
                if not success:
                    consecutive_errors += 1
                    self.node.get_logger().warn(f"Failed to send {self.hand_type} hand command, error {consecutive_errors}/10. params: id={self.id_value} cmd='angleSet' val={to_send}")
                else:
                    consecutive_errors = 0
            except Exception as e:
                consecutive_errors += 1
                self.node.get_logger().warn(f"Exception in send_worker: {str(e)}")

            if consecutive_errors > 10:
                self.node.get_logger().error(f"Too many errors for {self.hand_type} hand, attempting reconnect...")
                if self.reconnect_serial():
                    consecutive_errors = 0

            time.sleep(period)

    def shutdown(self):
        """关闭控制器"""
        self.active = False
        if self.is_alive():
            self.join(timeout=1.0)
        if self.ser and getattr(self.ser, 'is_open', False):
            try:
                self.ser.close()
            except Exception:
                pass
        self.node.get_logger().info(f"{self.hand_type.capitalize()} hand controller shutdown")


class HandControlNode(Node):
    def __init__(self):
        super().__init__('dual_hand_control_node')
        
        # 初始化左右手控制器线程
        self.get_logger().info("Initializing dual-hand controllers...")
        self.left_hand = HandController('left', '/dev/ttyUSB1', self, id_value=1)
        self.right_hand = HandController('right', '/dev/ttyUSB0', self, id_value=1)
        
        # 启动控制线程
        self.left_hand.start()
        self.right_hand.start()
        
        self.get_logger().info("Dual-hand control started")

    def shutdown(self):
        """关闭节点时清理资源"""
        self.get_logger().info("Shutting down hand controllers...")
        self.left_hand.shutdown()
        self.right_hand.shutdown()
        self.get_logger().info("Node shutdown complete")
        
def main():
    rclpy.init()
    node = None
    try:
        node = HandControlNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        if node:
            node.get_logger().info("ROS interrupted")
    except Exception as e:
        if node:
            node.get_logger().fatal(f"Fatal error: {str(e)}")
        else:
            print(f"Fatal error: {str(e)}")
    finally:
        if node:
            node.shutdown()
            node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
