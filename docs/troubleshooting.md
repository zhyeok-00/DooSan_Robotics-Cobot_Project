# 상세 트러블슈팅

[README로 돌아가기](../README.md)

## 빌드와 패키징

| 증상 | 원인 | 조치 |
|:---|:---|:---|
| `can't copy 'resource/rokey'` | ament_python marker 누락 | `src/rokey/resource/rokey`를 확인하고 저장소를 다시 clone |
| 템플릿 `FileNotFoundError` | HTML package data 누락 또는 미빌드 | `setup.py`의 `package_data` 확인 후 재빌드 |
| 상대 import 오류 | 모듈 파일 직접 실행 | `ros2 run rokey ...` 또는 `python3 -m rokey...` 사용 |
| `ros2 run` 실행 파일 없음 | console script 미반영 | `colcon build --symlink-install` 후 setup source |
| `rokey.coffee.stages` 없음 | Python package 파일 누락 | 각 패키지의 `__init__.py` 확인 |

## 로봇과 그리퍼

| 증상 | 원인 | 조치 |
|:---|:---|:---|
| 컨트롤러 서비스 대기 반복 | bringup 미실행 또는 namespace 불일치 | `ros2 service list`에서 `motion/move_joint` 확인 |
| 기동 중 대기 | DDS discovery 미완료 | 컨트롤러와 bringup을 재기동하고 서비스 발견 확인 |
| 즉시 그리퍼 상태 오류 | `/OnRobotRGInput` 미수신 | 전원, Ethernet, `192.168.1.1` 연결 확인 |
| 파지 실패 | grip bit, effort, position 모두 기준 미충족 | RG2 재보정 후 position gap 임계값 재측정 |
| TCP 미반영 | AUTO 모드에서 TCP 변경 거부 또는 프리셋 누락 | `pot`, `mug`, `GripperDA_v1` 프리셋 확인 |

## API와 네트워크

| 증상 | 원인 | 조치 |
|:---|:---|:---|
| `movesx()` 인자 오류 | DSR API 버전별 signature 차이 | 로그에서 signature를 확인하고 드라이버 버전 점검 |
| Real 모드 연결 실패 | UDP 특권 포트 또는 IP 설정 문제 | [설치 문서](./installation.md)의 네트워크 설정 적용 |
| 원격 테스트·속도 명령 403 | 안전을 위해 loopback만 허용 | 로봇 PC의 `127.0.0.1`에서 실행 |
