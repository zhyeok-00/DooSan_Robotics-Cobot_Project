# ROS 2 인터페이스

[README로 돌아가기](../README.md)

## 노드

| 노드 | 구현 | 역할 |
|:---|:---|:---|
| `dsr01/m0609_coffee_system_single_tilt_v2` | `coffee/app.py` | 실제 공정 순차 실행 |
| `…_web_control` | `coffee/control_bridge.py` | 웹 명령을 받는 별도 ROS 노드 |
| `coffee_webui_bridge` | `web/bridge.py` | 브라우저와 ROS 사이 상태·명령 중계 |
| `system_monitor` | `monitor_pjt/system_monitor.py` | 10 Hz 상태 스냅샷과 수동 제어 중계 |
| `dsr_controller2` | 외부 드라이버 | M0609 모션·힘·I/O·시스템 서비스 제공 |
| `OnRobotRGControllerServer` | 외부 드라이버 | RG2 Modbus TCP 제어와 상태 발행 |

## 토픽

| 토픽 | 타입 | 방향 | 용도 |
|:---|:---|:---|:---|
| `/coffee_system/status` | `std_msgs/String` JSON | 로봇 → Web UI | 공정 상태와 진행률 |
| `/coffee_system/control` | `std_msgs/String` JSON | Web UI → 로봇 | 단계 테스트와 속도 변경 |
| `/system_monitor/status` | `std_msgs/String` JSON | monitor → Web UI | 로봇 상태 스냅샷, 10 Hz |
| `/system_monitor/log` | `std_msgs/String` | monitor → Web UI | 이벤트·오류 로그 |
| `/system_monitor/cmd` | `std_msgs/String` JSON | Web UI → monitor | 정지, 모드, 조그와 그리퍼 명령 |
| `/coffee_process/state` | `std_msgs/String` JSON | 공정 → monitor | 공정 상태 보고, transient local |
| `/dsr01/msg/robot_state` 외 2종 | `dsr_msgs2/RobotState` | controller → 로봇 | DI 13~16 입력 상태 |
| `/OnRobotRGInput` | `onrobot_rg_msgs/OnRobotRGInput` | RG2 → 로봇 | 통신·안전 권위 신호 |
| `/onrobot/grip_detected` | `std_msgs/Bool` | RG2 → 로봇 | 파지 판정 1순위 신호 |
| `/onrobot_joint_states` | `sensor_msgs/JointState` | RG2 → 로봇 | effort·position 보조 판정 |

## 서비스

| 분류 | 서비스 | 용도 |
|:---|:---|:---|
| 모션 | `motion/move_joint`, `move_line`, `move_circle`, `move_spline_task`, `move_periodic` | 관절·직선·원호·스플라인·주기 운동 |
| 모션 상태 | `motion/check_motion`, `motion/move_stop` | 진행 확인과 안전 정지 |
| 속도·특이점 | `motion/change_operation_speed`, `motion/set_singularity_handling` | 속도 변경과 특이점 회피 |
| 관리자 이동 | `motion/jog`, `motion/fkin` | 조그와 순기구학 |
| 힘 제어 | `force/task_compliance_ctrl`, `release_compliance_ctrl`, `set_stiffnessx` | 그라인더 순응 제어 |
| I/O | `io/set_ctrl_box_digital_output`, `io/get_ctrl_box_digital_input` | RG2 제어와 버튼 폴백 입력 |
| 상태 조회 | `aux_control/get_current_posx`, `get_current_posj`, `get_current_velx`, `get_tool_force` | 자세·속도·외력 조회 |
| TCP/Tool | `tcp/*`, `tool/*` | `GripperDA_v1`, `pot`, `mug` 전환 |
| DRL | `drl/drl_start`, `drl/get_drl_state` | AUTO 모드 TCP 변경 폴백 |
| 시스템 | `system/*` | 로봇 상태·모드·제어 상태 관리 |
| 그리퍼 | `/onrobot/sendCommand` | 관리자 화면 수동 개폐 |

필드 수준의 통신 규약은 [커피 시스템 통신 정의서](./커피%20시스템%20통신%20정의서.pdf)를 참고하세요.
