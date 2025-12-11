# ros2_ws

融合 `inspire_ros2` 与 `link_ws` 的 ROS2 工作区

## 构建与环境

### colcon & source
```bash
cd /home/s/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## 使用

### 快速启动（手 + 桥接 + 机械臂）
```bash
ros2 launch linkhand_teleop retarget_teleop.launch.py \
    run_arm_control:=true \
    left_hand_port:=/dev/ttyUSB0 \
    right_hand_port:=/dev/ttyUSB1 \
    udp_ip:=192.168.100.60
```

### 仅手部控制（旧 485 协议）
```bash
ros2 launch linkhand_teleop retarget_teleop.launch.py \
    run_arm_control:=false \
    left_hand_port:=/dev/ttyUSB0 \
    right_hand_port:=/dev/ttyUSB1
```

### 单独运行 inspire 节点
```bash
# Left
ros2 run inspire hand --ros-args \
    -r __ns:=/inspire/left_hand \
    -r __node:=left_hand \
    -p port:=/dev/ttyUSB0

# Right
ros2 run inspire hand --ros-args \
    -r __ns:=/inspire/right_hand \
    -r __node:=right_hand \
    -p port:=/dev/ttyUSB1
```

### 仅运行桥接节点
```bash
ros2 run inspire_bridge hand_bridge_node
```

### 兼容模式（不用 inspire 桥接）
```bash
ros2 launch linkhand_teleop retarget_teleop.launch.py \
    use_inspire_bridge:=false \
    run_arm_control:=false
```

## 话题

### left_hand (`/inspire/left_hand/*`)

- **订阅**:
  - `/inspire/left_hand/set_angle` (`inspire_interfaces/UInt16x6`)
  - `/inspire/left_hand/set_force` (`inspire_interfaces/UInt16x6`)
  - `/inspire/left_hand/set_speed` (`inspire_interfaces/UInt16x6`)

- **发布**:
  - `/inspire/left_hand/joint_states` (`sensor_msgs/JointState`)
  - `/inspire/left_hand/tactile_*` (`sensor_msgs/Image`)

### right_hand (`/inspire/right_hand/*`)

同左手。

### bridge_node

- **订阅**: `/cb_left_hand_control_cmd`, `/cb_right_hand_control_cmd` (`sensor_msgs/JointState`)
- **发布**: `/inspire/left_hand/set_angle`, `/inspire/right_hand/set_angle` (`inspire_interfaces/UInt16x6`)

## 测试

### 测试指令
```bash
# left_hand_angles
ros2 topic pub --once /inspire/left_hand/set_angle inspire_interfaces/msg/UInt16x6 '{data: [500,500,500,500,500,500]}'

# left_joint_states
ros2 topic echo /inspire/left_hand/joint_states

# left_hand_tactile
ros2 topic echo /inspire/left_hand/tactile_12
```

## 配置

### 快速修改 IP/端口
```bash
ros2 launch linkhand_teleop retarget_teleop.launch.py udp_ip:=192.168.0.55 udp_port:=8001
```

```bash
ros2 run linkhand_retarget handretarget_node --ros-args -p udp_ip:=192.168.0.55 -p udp_port:=8001
```

## 依赖

### Linker_SDK
```bash
pip install third_party/linkerhand-*.whl
```

## 关于 libexec 目录缺失的修复

- 问题：先前 `linkhand_retarget`、`linkhand_teleop`、`inspire_bridge` 的 `setup.py` 把 `install_scripts` 写成相对路径，导致可执行没有安装到 `install/<pkg>/lib/<pkg>/`，`ros2 launch` 会报 “libexec 目录不存在”。
- 做的修改：三个 `setup.py` 里把脚本安装目录改为 `sys.prefix/lib/<pkg>`（绝对路径）。
- 在新机器或重新拉代码后，建议清理旧构建再编译：
  ```bash
  cd ~/test_ws  # 自己的工作区路径
  source /opt/ros/humble/setup.bash
  rm -rf install/linkhand_retarget install/linkhand_teleop install/inspire_bridge \
         build/linkhand_retarget build/linkhand_teleop build/inspire_bridge \
         log/latest_build/linkhand_retarget log/latest_build/linkhand_teleop log/latest_build/inspire_bridge
  colcon build --packages-select linkhand_retarget linkhand_teleop inspire_bridge
  source install/setup.bash
  ```
- 这样会生成 `install/<pkg>/lib/<pkg>/handretarget_node`、`arm_control_node`、`hand_control_node`、`hand_bridge_node` 等，`ros2 launch linkhand_teleop retarget_teleop.launch.py ...` 即可正常运行。
