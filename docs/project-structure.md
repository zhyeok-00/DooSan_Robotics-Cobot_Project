# 상세 디렉터리 구조

[README로 돌아가기](../README.md)

```text
DooSan_Robotics_Cobot_Project/
├── .github/workflows/       # ROS 비의존 단위 테스트 CI
├── docs/                    # 설계·설치·통신 문서
├── images/                  # README와 설계 문서 이미지
├── videos/                  # 프로젝트 시연 영상
├── requirements.txt
└── src/
    ├── rokey/
    │   ├── package.xml
    │   ├── setup.py
    │   ├── resource/rokey
    │   ├── test/            # geometry·snapshot 단위 테스트
    │   └── rokey/
    │       ├── coffee_system.py
    │       ├── web_ui.py
    │       ├── coffee/
    │       │   ├── config.py
    │       │   ├── geometry.py
    │       │   ├── errors.py
    │       │   ├── speed.py
    │       │   ├── status.py
    │       │   ├── buttons.py
    │       │   ├── grip_monitor.py
    │       │   ├── control_bridge.py
    │       │   ├── robot.py
    │       │   ├── recovery.py
    │       │   ├── app.py
    │       │   └── stages/
    │       │       ├── bean_drop.py
    │       │       ├── grinder.py
    │       │       ├── dripper_in.py
    │       │       ├── spiral_pour.py
    │       │       └── final_drip.py
    │       ├── web/
    │       │   ├── app.py
    │       │   ├── bridge.py
    │       │   ├── constants.py
    │       │   ├── pages.py
    │       │   └── templates/
    │       └── monitor_pjt/
    │           ├── system_monitor.py
    │           ├── snapshot.py
    │           └── process_state.py
    ├── rg2/                 # M0609 + RG2 bringup 및 MoveIt 구성
    ├── doosan-robot2/       # 외부: Doosan Robotics ROS 2 드라이버
    └── onrobot-ros2/        # 외부: OnRobot RG2 ROS 2 드라이버
```

## 자체 구현 영역

- `src/rokey/`: 공정 제어, 안전·복구, Web UI와 상태 모니터
- `src/rg2/`: M0609와 RG2를 함께 구동하기 위한 통합 설정
- 루트 문서, `docs/` 설계 자료와 `images/`

## 외부 코드

| 디렉터리 | 원본 | 라이선스 |
|:---|:---|:---|
| `src/doosan-robot2/` | [doosan-robotics/doosan-robot2](https://github.com/doosan-robotics/doosan-robot2) | BSD 3-Clause |
| `src/onrobot-ros2/` | [ABC-iRobotics/onrobot-ros2](https://github.com/ABC-iRobotics/onrobot-ros2) | MIT |

외부 코드는 각 디렉터리의 `LICENSE`를 따르며 루트 MIT 라이선스의 적용 범위에 포함되지 않습니다.
