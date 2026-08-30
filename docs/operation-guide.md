# 상세 실행 가이드

[README로 돌아가기](../README.md)

## 1. 빌드

```bash
cd <ROS_WS>
rosdep install -r --from-paths src --ignore-src --rosdistro humble -y
colcon build --symlink-install
source install/setup.bash
ros2 pkg executables rokey
```

Real 모드에서는 먼저 [네트워크 설정](./installation.md#real-모드-네트워크-설정)을 적용합니다.

## 2. 로봇과 그리퍼 실행

로봇 전원을 켜고 티치펜던트를 AUTO 모드·SERVO ON으로 설정합니다.

```bash
# 실제 로봇
ros2 launch m0609_rg2_bringup bringup.launch.py \
    mode:=real host:=192.168.1.100 model:=m0609

# 가상 모드: DRCF 에뮬레이터 필요
ros2 launch m0609_rg2_bringup bringup.launch.py
```

```bash
ros2 topic hz /OnRobotRGInput
ros2 topic echo /dsr01/joint_states --once
```

두 신호를 확인한 후 다음 단계로 진행합니다.

## 3. 공정 제어와 Web UI 실행

각 명령은 `install/setup.bash`를 source한 별도 터미널에서 실행합니다.

```bash
ros2 run rokey coffee_system
```

> 이 노드는 실제 모션을 수행할 수 있습니다. Tool/TCP, 물체 위치, 사람과 장애물 유무를 먼저 확인합니다.

```bash
ros2 run rokey web_ui
```

| 화면 | URL | 접근 |
|:---|:---|:---|
| 공정 진행 | `http://localhost:8000/` | 같은 네트워크에서 조회 가능 |
| 단계 테스트 | `http://127.0.0.1:8000/test` | 로봇 PC 전용 |
| 관리자 | `http://127.0.0.1:8000/admin` | 로봇 PC 전용 |

동작 명령과 속도 변경 API는 loopback 요청만 허용합니다.

## 4. 정상 공정

1. DI 13~16으로 원두를 선택합니다.
2. 원두 투입 후 DI 13~16으로 분쇄 회전 수를 선택합니다.
3. 분쇄와 필터 투입이 자동 진행됩니다.
4. 안내가 나오면 원두 병을 가볍게 두드려 외력 완료 신호를 전달합니다.
5. 나선 드립과 최종 서빙 후 DI 13으로 새 주문을 시작합니다.

## 5. 단계 테스트와 단위 테스트

`/test`에서 각 공정과 그리퍼 개폐를 개별 실행할 수 있습니다. 물체를 해당 단계의 시작 위치에 배치하고
작업 공간을 비운 뒤 실행합니다.

```bash
cd <ROS_WS>/src/rokey
python3 -m pytest test
python3 -m rokey.monitor_pjt.process_state --selftest
python3 -m rokey.monitor_pjt.system_monitor --selftest
```

마지막 두 명령은 빌드된 ROS 메시지 패키지를 사용할 수 있도록 워크스페이스를 source해야 합니다.

## 종료

Web UI → 공정 제어 → bringup 순으로 각 터미널에서 `Ctrl+C`를 입력합니다.
