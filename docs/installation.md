# 설치 및 의존성

[README로 돌아가기](../README.md)

## 기준 환경

- Ubuntu 22.04 LTS
- ROS 2 Humble Hawksbill
- Python 3.10
- Doosan M0609 / OnRobot RG2

## 시스템 패키지

```bash
sudo apt update
sudo apt install libpoco-dev \
    ros-humble-joint-state-publisher-gui \
    ros-humble-xacro \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-hardware-interface \
    ros-humble-ros2-control \
    ros-humble-ros2-controllers
```

## Python 패키지

```bash
pip3 install -r requirements.txt
```

주요 패키지는 FastAPI, Uvicorn, websockets, NumPy, matplotlib과 `pymodbus==3.6.9`입니다.
`pymodbus` 버전은 포함된 `onrobot_rg_control/setup.py`와 일치시켜야 합니다.

## ROS 2 의존성

| 구분 | 패키지 |
|:---|:---|
| 기본 | `rclpy`, `std_msgs`, `sensor_msgs`, `action_msgs` |
| 로봇 | `dsr_msgs2`, `dsr_common2` |
| 그리퍼 | `onrobot_rg_msgs` |
| 실행 | `python3-numpy`, `python3-matplotlib`, `python3-tk` |

```bash
cd <ROS_WS>
rosdep install -r --from-paths src --ignore-src --rosdistro humble -y
colcon build --symlink-install
source install/setup.bash
```

## Real 모드 네트워크 설정

```bash
sudo sysctl -w net.ipv4.ip_unprivileged_port_start=0
echo 'net.ipv4.ip_unprivileged_port_start=0' | \
    sudo tee /etc/sysctl.d/99-ros2-doosan.conf
```

기본 네트워크 주소는 M0609 `192.168.1.100`, RG2 Compute Box `192.168.1.1`, Web UI `0.0.0.0:8000`입니다.
