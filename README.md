# ☕ 협동 로봇의 핸드 '그립' 커피 자동화 (Robot Hand-Drip Coffee System)

## 1. 프로젝트 소개

> **과정:** [두산로보틱스] 지능형 로보틱스 엔지니어 — 협동-1: ROS2를 활용한 로봇 자동화 공정 시스템 구현

Doosan **M0609** 협동로봇과 **OnRobot RG2** 그리퍼로 핸드드립 커피 추출 전 과정
(원두 계량 → 분쇄 → 필터 투입 → 나선 드립 → 서빙)을 **비전 센서 없이 순수 로봇 제어만으로** 자동화한 프로젝트입니다.

| 항목 | 내용 |
|:---|:---|
| ROS2 패키지명 | `rokey` (ament_python) |
| 워크스페이스 | `<ROS_WS>` (예: `~/ws_dsr`) |
| 로봇 제어 노드 | `ros2 run rokey coffee_system` → `rokey/coffee/` 패키지 |
| 웹 UI · 브릿지 | `ros2 run rokey web_ui` → `rokey/web/` 패키지 (+ `monitor_pjt` 동시 기동) |
| 상태 모니터 | `rokey/monitor_pjt/system_monitor.py` |
| 자체 구현 코드 규모 | 약 7,900 라인 (Python 6,695 · HTML 1,202, 외부 드라이버 제외) |

## 2. 시연 영상

> 시연 영상은 프로젝트 최종 촬영 후 추가할 예정입니다.
>
> **추가 위치:** 아래 플레이스홀더를 YouTube 또는 GitHub 영상 링크와 대표 이미지로 교체합니다.

<!-- DEMO_VIDEO_START
[![Robot Hand-Drip Coffee System Demo](./images/demo_thumbnail.png)](https://youtu.be/VIDEO_ID)
DEMO_VIDEO_END -->

시연 영상에는 `원두 선택 → 원두 투입 → 분쇄 → 필터 투입 → 나선 드립 → 서빙` 전체 사이클과
그리퍼 파지 실패·통신 두절 복구 화면을 함께 담을 예정입니다.

## 3. 핵심 성과와 검증 결과

| 문제 | 적용한 해결책 | 확인 방법 |
|:---|:---|:---|
| 내장 나선 명령으로 주전자 위치와 기울기를 동시에 제어하기 어려움 | 6D 경유점 생성, 등호길이 재표본화, 5차 smoothstep을 결합한 `movesx` 경로 | 실행 전 경유점 간 이동·회전량 수치 검증 및 실행 후 TCP 이탈 경고 |
| 단일 그리퍼 신호만으로 파지를 신뢰하기 어려움 | grip bit → effort → position gap의 3단 폴백 판정 | 파지 진단값과 실패 원인을 상태 메시지로 기록 |
| 통신 두절 후 다음 모션이 실행될 위험 | 20 Hz watchdog, fail-closed 오류 래치, 전체 모션 API guard | 신호 1초 이상 미수신 시 정지 서비스 호출 및 오류 화면 고정 |
| 공정 일부 실패 시 전체 사이클을 재실행해야 함 | 단계 단위 실행 컨텍스트와 복구 디스패처 | 실패 단계만 재시작하고 TCP/Tool 기본값 복원 |

> **정량 성능 기록 예정:** 전체 사이클 시간, 연속 성공 횟수/성공률, TCP 반복 편차,
> 오류 감지·정지 시간, 단계 복구 성공률은 동일 조건의 반복 실험 후 시연 영상과 함께 기입합니다.

**현재 검증 상태:** 공정 상태머신 self-test 통과. 순수 수학 모듈 pytest와 GitHub Actions 자동 검증을 제공하며,
실제 로봇 통합 시험의 정량 결과는 동일 조건 반복 측정 후 추가할 예정입니다.

**모듈화로 확보한 것**
1. 공정 단계 수정 시 해당 `stages/*.py` 1개 파일만 열면 됨 (기존: 수천 줄 단일 파일)
2. `geometry.py` / `snapshot.py`는 ROS 없이, `process_state.py`는 실제 로봇 없이 검증 가능
3. 설정값이 `config.py` 한 곳에 모여 튜닝 지점이 명확해짐
4. HTML이 템플릿 파일로 분리되어 UI 수정 시 Python 재빌드 부담 감소

---

## 4. 핵심 기술

### 자동 커피 추출 5단계 공정

각 단계는 `rokey/coffee/stages/` 아래 **파일 1개 = 공정 1단계**로 분리되어 있습니다.

| 단계 | 모듈 | 함수 | 내용 |
|:---:|:---|:---|:---|
| ① | `stages/bean_drop.py` | `bean_drop(ctx)` | 스푼 파지 → 원두 계량 → **이동 + 관절 회전 동시 실행**으로 스푼 끝 위치를 고정한 채 그라인더 호퍼에 투입 |
| ② | `stages/grinder.py` | `grinder(ctx, turns)` | 그라인더 손잡이 파지 → **순응 제어(`task_compliance_ctrl`) 진입** → `movec`/`amovec` 원호 모션으로 분쇄, `check_motion()` 폴링으로 실시간 회전 진행률(%) 산출 |
| ③ | `stages/dripper_in.py` | `dripper_in(ctx)` | 분쇄 원두 병 파지 → 드리퍼 위 `move_periodic` 주기 운동(Rx 2° 단축 진동) → **외력(4 N) 기반 "두드림" 완료 감지** |
| ④ | `stages/spiral_pour.py` | `spiral_pour(ctx)` | 주전자 파지 → `pot` TCP로 전환 → **100개 6D 경유점 `movesx` 내향 스파이럴 드립** (r = 44 mm, 5회전, 15 s) → 원위치 반환 |
| ⑤ | `stages/final_drip.py` | `final_drip(ctx)` | `mug` TCP를 컵 입구로 재정의 → 배출 지점을 고정한 채 자세만 55° 기울여 붓기 → 저장한 시작 자세로 직접 복귀 |

> 모든 단계 함수는 **`ctx` 하나만 인자로 받습니다.** 모션 API·교시 포즈·상태 발행기·감시자가
> `RobotContext`에 묶여 주입되므로, 단계 모듈은 `DSR_ROBOT2`를 직접 import하지 않습니다.

### 제어 핵심 3가지

<p align="center">
  <img src="./images/control_core.png" alt="제어 핵심 3가지" width="720">
</p>

* **4.0 N — 순응 / 힘 제어**: 스푼 파지, 크랭크 회전, 병 원위치 구간에서 외력 변화를 임계값과 비교해 성공/실패 판정 (`coffee/robot.py`의 외력 헬퍼)
* **3·5·7·10 — 회전 기반 그라인딩**: 분쇄 굵기를 크랭크 회전 수로 매핑(1회전 = `movec` 360°) 후 현재/전체 회전량 카운트 (`stages/grinder.py`)
* **DI 13~16 — 버튼 기반 명령**: 원두 종류(에티오피아·콜롬비아·브라질·과테말라)와 분쇄 굵기를 물리 버튼 하나로 선택 (`coffee/buttons.py`)

### 나선 드립 궤적 생성

> 궤적 계산에 쓰는 순수 수학 함수는 전부 **`coffee/geometry.py`** 로 분리되어 있습니다
> (ZYZ ↔ 회전행렬 변환, 회전벡터 변환, 5차 smoothstep, 등호길이 재표본화 보조 함수 등).
> ROS·로봇 의존이 전혀 없어 로봇 없이 단독 검증이 가능합니다.

<p align="center">
  <img src="./images/spiral_resampling.png" alt="등호길이 재표본화" width="760">
</p>

* Doosan 내장 `move_spiral()`은 **자세(A, B, C) 파라미터가 없어** "나선 이동 + 주전자 기울임"을 하나로 표현할 수 없음 → 곡선 명령 개념을 원천 제거
* 위치는 **삼각함수**로, 자세는 **회전행렬**로 직접 계산해 6D 경유점 `P_i = [X, Y, Z, A, B, C]` 생성 → `movesx` 단일 연속 경로로 실행
* **등호길이 재표본화**: 4,000개 임시점 → 인접 거리 누적 → 이동거리 등간격 100개 경유점 재배치 (각도 간격은 다르지만 실제 이동거리는 균일 → 유량 일정)

<p align="center">
  <img src="./images/smoothstep.png" alt="5차 Smoothstep" width="760">
</p>

* **5차 Smoothstep** (`10u³ − 15u⁴ + 6u⁵`, `geometry._smoothstep5`)으로 기울기 blend → 시작·끝에서 속도·가속도가 모두 0으로 수렴, 급출발/급정지 없이 물줄기 제어
* 실행 전 전 구간 수치 검증(경유점 간 이동량 5 mm / 회전량 3° 이내), 실행 후 실제 TCP 이탈량 3 mm 초과 시 경고

### 웹 인터페이스

| 화면 | 경로 | 템플릿 | 접근 |
|:---|:---|:---|:---|
| 공정 진행 화면 | `/` | `web/templates/index.html` | 공개 |
| 단계별 테스트 | `/test` | `web/templates/test.html` | 로봇 PC(127.0.0.1) 전용 |
| 관리자 대시보드 | `/admin` | `web/templates/admin.html` | 로봇 PC(127.0.0.1) 전용 |


* `/ws` WebSocket으로 **0.2초 간격 상태 변경분만 push**
* 전체 공정 속도 **10~100% 실시간 변경** (`motion/change_operation_speed`)
* 관리자 화면: 소프트 E-Stop, Jog(J1~J6 / XYZ·RxRyRz), AUTO↔MANUAL 전환, 그리퍼 수동 개폐, 이벤트 로그 스트리밍(최대 300줄)

<p align="center">
  <img src="./images/s01_bean_select.png" alt="원두 선택 화면" width="300" height="320">
  <img src="./images/stage_test_page.png" alt="단계별 테스트 화면" width="300" height="320">
  <img src="./images/admin_page.png" alt="관리자 대시보드" width="300" height="320">
</p>

---

## 5. 시스템 아키텍처

### 모듈 구조

설정·통신·로봇 제어·공정 로직을 분리하고 의존 방향을 단방향으로 유지했습니다.
각 공정은 `stages/` 아래 독립 모듈이며, `RobotContext`를 주입받아 실행됩니다.

| 영역 | 역할 |
|:---|:---|
| `rokey/coffee/` | 로봇 제어, 공정 5단계, 안전 감시와 단계 복구 |
| `rokey/web/` | FastAPI 사용자·테스트·관리자 UI와 ROS 브릿지 |
| `rokey/monitor_pjt/` | 로봇 상태 스냅샷과 공정 상태 모니터링 |

L0~L4 계층, 모듈별 책임, 의존성 그래프와 통신 구조는 [상세 아키텍처 문서](./docs/architecture.md)를 참고하세요.

---

### 시스템 설계 및 플로우 차트

#### 공정 플로우 (Process Flow)

<p align="center">
  <img src="./images/flow_chart.png" alt="플로우 차트" width="880">
</p>

**④ 예외 경로 (빨강 점선)**
5개 단계는 모두 `run_protected_stage()`로 감싸져 있어 `GripFailureError` / `GripperSignalLostError` 발생 시
**해당 단계만 처음부터 재실행**합니다. 복구 불가 예외는 상위에서 포착해 `finish_cycle('ERROR')` → `ERROR` 발행(screen=9, `error=f'{type}: {msg}'`) 후 `TEST_READY`로 돌아갑니다.
`KeyboardInterrupt`는 `executor.shutdown()` → `destroy_node()` → `rclpy.shutdown()` 순으로 정리합니다.

#### 워크스페이스 배치도 (Workcell Layout)

<p align="center">
  <img src="./images/workspace_layout.png" alt="작업 공간 도면" width="820">
</p>

* *설명: 1210 × 650 mm 작업대 위 5개 구역 — **[1]** Roasted Bean Spoon, **[2]** Grinder / Grinded Bean Bottle(Ø250 Grinding Area), **[3]** Warm Water Cup, **[4]** Drip Area, **[5]** Serve Area. M0609 가동 반경 Ø1558, Joint1 간섭 영역 Ø411. RG2 그리퍼 폭은 Grip 5 mm / Spoon·Cup Ready 35 mm / Handle·Bottle Ready 70 mm로 운용합니다. (역설계 도면이므로 치수는 실제 코드값과 완전히 일치하지 않습니다.)*

<p align="center">
  <img src="./images/project_structure.png" alt="실제 워크셀 사진" width="760">
</p>

---

## 6. 기술 스택

### 운영체제 환경 (OS Environment)

| 항목 | 버전 |
|:---|:---|
| **OS** | Ubuntu 22.04 LTS |
| **ROS Version** | ROS 2 Humble Hawksbill |
| **Language** | Python 3.10.12 |
| **Web Framework** | FastAPI + Uvicorn (ASGI) |
| **로봇 제어** | DRL (Doosan Robot Language) / `DSR_ROBOT2` Python API |
| **로봇 드라이버** | `doosan-robot2` (dsr_controller2) |
| **그리퍼 드라이버** | `onrobot-ros2` (Modbus TCP) |
| **IDE** | VS Code |
| **네트워크** | 로봇 `192.168.1.100` · 그리퍼 컴퓨트박스 `192.168.1.1` · Web UI `0.0.0.0:8000` |

---

### 사용 장비 목록 (Hardware List)

| 장비 | 용도 |
|:---|:---|
| **Doosan M0609** | 6축 협동로봇, 커피 공정 수행 |
| **OnRobot RG2** | 스푼·병·주전자·컵 파지 |
| **제어 PC** | ROS 2 제어 노드와 FastAPI Web UI 실행 |
| **DI 버튼 4개** | 원두·분쇄도 선택과 오류 복구 입력 |
| **커피 도구·고정 지그** | 공정 물체 배치와 반복 위치 확보 |

장비 사양과 Tool/TCP 구성은 [상세 장비 구성](./docs/hardware.md)을 참고하세요.

---

### 의존성 (Dependencies)

```bash
pip3 install -r requirements.txt
rosdep install -r --from-paths src --ignore-src --rosdistro $ROS_DISTRO -y
```

Ubuntu 22.04, ROS 2 Humble과 Python 3.10을 기준으로 합니다. APT 패키지 목록, Python 버전 조건과
Modbus 호환 정보는 [설치 및 의존성 문서](./docs/installation.md)를 참고하세요.

---

## 7. 빠른 실행 방법

```bash
# 1. 저장소 복제
git clone https://github.com/zhyeok-00/DooSan_Robotics-Cobot_Project.git
cd DooSan_Robotics-Cobot_Project

# 2. 의존성 설치 및 빌드
rosdep install -r --from-paths src --ignore-src --rosdistro $ROS_DISTRO -y
colcon build --symlink-install
source install/setup.bash

# 3. 터미널 1: 로봇과 그리퍼
ros2 launch m0609_rg2_bringup bringup.launch.py mode:=real host:=192.168.1.100 model:=m0609

# 4. 터미널 2: 공정 제어
ros2 run rokey coffee_system

# 5. 터미널 3: Web UI
ros2 run rokey web_ui
```

> ⚠️ `coffee_system`은 실행 직후 실제 모션을 수행할 수 있습니다. Tool/TCP와 물체 위치를 확인하고,
> 작업 공간에서 사람과 장애물을 제거한 후 AUTO 모드·SERVO ON 상태에서 실행하세요.

Web UI는 `http://localhost:8000`에서 확인합니다. 사전 네트워크 설정, 가상 모드, 토픽 확인,
테스트와 정상 종료 절차는 [상세 실행 가이드](./docs/operation-guide.md)를 참고하세요.

---

### ROS 인터페이스 요약

| 경로 | 방향 | 역할 |
|:---|:---|:---|
| `/coffee_system/status` | 로봇 → Web UI | 공정 상태와 진행률 전달 |
| `/coffee_system/control` | Web UI → 로봇 | 단계 테스트와 속도 명령 전달 |
| `/OnRobotRGInput` | RG2 → 로봇 | 그리퍼 상태 감시와 fail-safe 판정 |

전체 노드, 토픽, 서비스와 메시지 규약은 [ROS 인터페이스 문서](./docs/ros-interface.md) 및
[커피 시스템 통신 정의서](./docs/커피%20시스템%20통신%20정의서.pdf)를 참고하세요.

---

## 8. 안전 설계

### 예외 처리 & Fail-Safe

**① 3단 폴백 파지 검증 (`coffee/grip_monitor.py` — `GripMonitor.verify_grip`)**

<p align="center">
  <img src="./images/grip_detection.png" alt="그리퍼 파지 판정" width="760">
</p>

| 순위 | 신호 | 판정 |
|:---:|:---|:---|
| 최우선 | `/onrobot/grip_detected` (하드웨어 grip 비트) | Modbus로 읽은 값이 있으면 즉시 확정 |
| 차선 | `/onrobot_joint_states` → `effort` | 물체 파지 시 40 유지(stall), 빈손은 0 |
| 최후 | `/onrobot_joint_states` → `position` 갭 | 빈손 정착 0.7587 rad vs 40 N 파지 0.7141 rad, 갭 ≈ **0.045 rad**의 절반을 마진으로 사용 |

**② 그리퍼 신호 워치독 (20 Hz, fail-closed)**

<p align="center">
  <img src="./images/gripper_signal_timeline.png" alt="신호 두절 감지 → 정지" width="760">
</p>

`create_timer(0.05, _watchdog)`로 50 ms마다 감시 → `/OnRobotRGInput` **1.0초 이상 미수신** 또는 **gSTA 세이프티 비트** 감지 시
`이상 감지 → 오류 래치(idempotent) → motion/move_stop(stop_mode=1) → 오류 화면 잠금` 4단계를 한 호흡에 실행

추가로 `RobotApi.guard_motion()`이 **모션 API 전체를 래핑**해, 모든 `movej`/`movel`/`movec`/`movesx` 호출의
**앞뒤에서 신호 두절 여부를 재확인**합니다. 신호가 끊긴 뒤 다음 모션 명령이 이어지는 상황을 구조적으로 차단합니다.

**③ 사이클 전체가 아니라, 실패한 단계만 재실행 (`coffee/recovery.py`)**

<p align="center">
  <img src="./images/stage_retry.png" alt="단계 단위 복구" width="760">
</p>

`run_protected_stage()`가 실패 단계만 처음부터 재실행하며, 전용 TCP를 쓰던 중이었다면
`restore_default_context_after_recovery()`로 기본 TCP/Tool 원복합니다.
복구 트리거가 되는 예외는 `coffee/errors.py`에 3종으로 정의되어 있습니다.

| 예외 | 발생 조건 | 복구 함수 |
|:---|:---|:---|
| `GripFailureError` | 3단 폴백 파지 검증 전부 실패 | `recover_grip_failure()` |
| `GripperSignalLostError` | 그리퍼 통신 두절 / gSTA 세이프티 비트 | `recover_gripper_signal()` |
| `ButtonWaitCancelled` | 버튼 대기 중 웹 명령으로 취소 | 디스패처가 대기 루프 종료 |

**④ 그 외 방어 로직**

| 예외 | 대응 | 위치 |
|:---|:---|:---|
| AUTO 모드에서 `set_tcp()` 거부 | `drl/drl_start`로 인라인 DRL `set_tcp(...)` 강제 실행 후 `get_drl_state`가 PLAY를 벗어날 때까지 대기 | `coffee/robot.py` |
| DSR_ROBOT2 초기 discovery 경쟁 (무한 Hang) | 대표 서비스 `motion/move_joint` 하나를 `wait_for_service()`로 게이팅 (고정 sleep 방식 폐기) | `coffee/robot.py` — `import_dsr2()` |
| 불특정 특이점 발생 | 공정 시작 시 `set_singularity_handling(DR_AVOID)` 사전 적용 | `coffee/app.py` |
| `RobotState` 토픽 미수신 | 3초(`BUTTON_SOURCE_WAIT_SEC`) 내 미수신 시 `io/get_ctrl_box_digital_input` 폴링으로 자동 전환 | `coffee/buttons.py` |
| `movesx()` 인자 시그니처 버전 차이 | `TypeError` 포착 후 대체 인자 조합으로 재시도 | `stages/spiral_pour.py` |
| `get_current_posx()` 반환 형식 차이 | posx 단독 / `(posx, sol_space)` 두 형식 모두 파싱 | `geometry._pose6_from_dsr()` |

| 증상 | 원인 | 조치 |
|:---|:---|:---|
| 컨트롤러 연결 대기 반복 | bringup 미실행 또는 네임스페이스 불일치 | bringup과 `motion/move_joint` 서비스 확인 |
| 그리퍼 통신 오류 | RG2 전원·이더넷·Modbus 연결 이상 | `/OnRobotRGInput`과 Compute Box IP 확인 |
| 파지했는데 `그리퍼 파지 실패` | grip 비트/effort/position 3단 폴백 모두 실패 | RG2 캘리브레이션, `config.py`의 `GRIP_EMPTY_CLOSED_POSITION_RAD` 재측정 |

빌드·패키징, TCP/Tool, API 호환성과 네트워크 문제는 [상세 트러블슈팅](./docs/troubleshooting.md)을 참고하세요.

---

## 9. 프로젝트 구조

```
DooSan_Robotics_Cobot_Project/
├── README.md
├── docs/                 # 설계·설치·통신 상세 문서
├── images/               # README 및 설계 이미지
└── src/
    ├── rokey/            # 팀 자체 구현 ROS 2 패키지
    ├── rg2/              # M0609 + RG2 통합 구성
    ├── doosan-robot2/    # 외부 로봇 드라이버
    └── onrobot-ros2/     # 외부 그리퍼 드라이버
```

파일별 역할과 전체 트리는 [상세 디렉터리 구조](./docs/project-structure.md)를 참고하세요.

## 10. 팀원별 기여

> **조 이름:** F-3 · Team **SPIRAL BUCKS**

---

## 11. 한계 및 개선 계획

1. WorkSpace 확장 구성으로 충돌 여유 확보 (30 mm → 50 mm)
2. 완전 자동화를 위한 **Vision 도입 노드** 명시 필요 (현재는 고정 교시 좌표 기반, 비전 요구량 0)
3. 현재 순수 모듈 테스트에서 `stages/`의 mock 기반 단위·통합 테스트로 범위 확대
4. `/coffee_process/state` 규약이 굳으면 `String+JSON` → 전용 `.msg` 인터페이스 패키지로 승격

---

## 12. 라이선스와 외부 코드

포트폴리오의 핵심 자체 구현 범위는 `src/rokey/`, `src/rg2/`, 루트 문서와 시스템 설계 자료입니다.
다음 디렉터리는 장비 구동과 재현성을 위해 포함한 외부 오픈소스이며, 각 디렉터리의 원 라이선스가 적용됩니다.

| 디렉터리 | 원본 프로젝트 | 라이선스 |
|:---|:---|:---|
| `src/doosan-robot2/` | [doosan-robotics/doosan-robot2](https://github.com/doosan-robotics/doosan-robot2), Humble 브랜치 | BSD 3-Clause (`src/doosan-robot2/LICENSE`) |
| `src/onrobot-ros2/` | [ABC-iRobotics/onrobot-ros2](https://github.com/ABC-iRobotics/onrobot-ros2) | MIT (`src/onrobot-ros2/LICENSE`) |

루트 [MIT License](./LICENSE)는 팀 자체 구현 코드에 적용되며 외부 디렉터리의 저작권과 라이선스를 대체하지 않습니다.
---

<p align="center">
  <b>Team SPIRAL BUCKS · COFFEE AUTOMATION</b><br>
  <i>사람이 매번 흔들리는 나선 푸어링을, 편차 없이 같은 궤적으로 반복한다.</i>
</p>
