"""M0609 커피 시스템 패키지.

로봇 실행 진입점은 지연 import하여 순수 수학 모듈을 ROS 없이도 테스트할
수 있게 한다.
"""

from __future__ import annotations

__all__ = ["main"]


def __getattr__(name):
    if name == "main":
        from .app import main

        return main
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
