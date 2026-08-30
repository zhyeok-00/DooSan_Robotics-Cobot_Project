# 시스템 아키텍처

[README로 돌아가기](../README.md)

## 설계 원칙

1. 설정, 순수 수학, ROS 통신, 로봇 제어, 공정 로직을 계층별로 분리합니다.
2. 의존성을 단방향으로 유지해 순환 import를 방지합니다.
3. 공정 한 단계를 `stages/`의 파일 하나로 구성해 개별 실행과 복구가 가능하게 합니다.
4. 모션 API, 교시 포즈, 상태 발행기와 감시자를 `RobotContext`로 주입합니다.

## L0~L4 계층

| 계층 | 구성 | 책임 |
|:---:|:---|:---|
| L0 | `config.py`, `geometry.py`, `errors.py` | 설정값, 순수 수학, 공통 예외 정의 |
| L1 | `speed.py`, `status.py`, `buttons.py`, `grip_monitor.py`, `control_bridge.py` | 속도 환산, 상태·입력·안전 감시와 명령 중계 |
| L2 | `robot.py` | `RobotApi`, `TeachPoses`, `RobotContext`와 하드웨어 제어 헬퍼 |
| L3 | `stages/*.py` | 원두 투입, 분쇄, 필터 투입, 나선 드립, 최종 서빙 |
| L4 | `recovery.py`, `app.py` | 단계 복구, 공정 디스패치와 애플리케이션 생명주기 |

## 의존 방향

```text
config ──┬──> speed ──> control_bridge ──┐
         ├──> status ────────────────────┤
         ├──> buttons ───────────────────┼──> robot ──> stages ──┐
         ├──> grip_monitor ──────────────┤       ▲               ├──> app
errors ──┴──> recovery ─────────────────┴───────┘               │
                  └──────────────────────────────────────────────┘
geometry ──> stages   (ROS/로봇 의존 없음)
```

## 모듈별 책임

### `rokey/coffee/`

- `config.py`: 교시 좌표, 속도, 임계값과 토픽 이름
- `geometry.py`: ZYZ 회전행렬, 회전벡터, smoothstep과 경로 계산
- `status.py`: Web UI용 JSON 상태 발행
- `buttons.py`: DI 13~16 물리 버튼 입력
- `grip_monitor.py`: 파지 판정과 20 Hz 통신 watchdog
- `control_bridge.py`: 웹 테스트와 속도 명령 중계
- `robot.py`: 모션 API, TCP/Tool, 그리퍼와 외력 제어
- `stages/`: 5개 공정 단계
- `recovery.py`: 실패 단계 복구 및 실행 컨텍스트 원복
- `app.py`: 공정 상태머신과 실행 진입점

### `rokey/web/`

FastAPI 앱이 사용자 화면, 단계 테스트와 관리자 화면을 제공합니다. `CoffeeWebBridge`와
`SystemMonitor`를 `MultiThreadedExecutor`에서 실행하고 종료 시 executor, node, `rclpy` 순으로 정리합니다.
HTML 템플릿은 `setup.py`의 `package_data`를 통해 패키지와 함께 설치됩니다.

### `rokey/monitor_pjt/`

- `system_monitor.py`: 로봇 상태 10 Hz 발행과 수동 제어 중계
- `snapshot.py`: 화면에 전달할 상태 스키마 dataclass
- `process_state.py`: 공정 상태머신과 `/coffee_process/state` 보고 규약

## 시스템 통신 구조

<p align="center">
  <img src="../images/system_design.png" alt="시스템 설계도" width="720">
</p>

브라우저는 HTTP로 FastAPI Web UI에 접속합니다. Web UI와 Robot Control Node는
`/coffee_system/status`, `/coffee_system/control` ROS 2 토픽으로 통신합니다. Robot Control Node는
`dsr_controller2` 서비스를 통해 TCP/IP로 M0609를 제어하며, RG2는 DO 1·2 접점과 Modbus TCP 상태 신호로 제어·감시합니다.

## 상세 상태 흐름

<p align="center">
  <img src="../images/flow_chart_detail.png" alt="상세 상태 흐름도" width="480">
</p>

각 장비 서브루틴은 `stages/`의 공정 모듈에 대응하며 파지 실행, 파지 검증, 실패 복구 분기를 포함합니다.

더 세밀한 시퀀스와 화면 전이는 [`coffee_system_architecture.drawio`](./coffee_system_architecture.drawio)에서 확인할 수 있습니다.

## 공정 플로우 상세

### 기동

`rclpy.init()`과 `dsr01` 노드 생성 후 `DSR_ROBOT2`를 초기화합니다. 대표 서비스인
`motion/move_joint`가 발견될 때까지 기다린 다음 제어 브릿지, 파지 감시자, 상태 발행기와 버튼 입력을 생성합니다.
모션 함수는 `guarded_motion()`으로 감싸 각 호출 전후에 그리퍼 통신 상태를 검사합니다.

### 입력 분기

`wait_for_button_or_command()`는 Web UI의 단계 테스트와 DI 13~16 물리 버튼 입력을 함께 기다립니다.
웹 명령은 선택한 단계만 실행하고, 물리 버튼 입력은 Tool/TCP를 확인한 뒤 전체 공정을 시작합니다.

### 본 공정

1. `bean_drop`: 스푼으로 원두 투입
2. `grinder`: 선택한 3·5·7·10 회전으로 분쇄
3. `dripper_in`: 원두 병 이송과 외력 기반 완료 감지
4. `spiral_pour`: 6D 내향 나선 경로 실행
5. `final_drip`: mug TCP 기준 최종 추출과 서빙

완료 후 `WAIT_NEW_ORDER` 상태에서 DI 13 입력을 기다립니다. 모든 단계는 `run_protected_stage()`로 실행되며
파지 실패나 통신 두절 시 해당 단계만 복구·재실행합니다.

### 흐름도 색상

| 색 | 의미 |
|:---|:---|
| 초록 | 시작과 종료 |
| 파랑 | 일반 처리 |
| 주황 | 로봇 모션 |
| 보라 | 상태 발행 |
| 빨강 | 예외와 복구 경로 |

교시 좌표는 `System.drvar`에서 취득하며, 현재 구성은 비전 센서 없이 고정 교시 좌표를 기준으로 동작합니다.
