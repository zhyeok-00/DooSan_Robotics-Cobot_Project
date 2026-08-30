from dataclasses import asdict

from rokey.monitor_pjt.snapshot import Snapshot


def test_snapshot_round_trip_preserves_schema():
    original = Snapshot(
        robot_state=3,
        robot_state_str="STANDBY",
        step="GRINDING",
        task_progress=50.0,
        joint_pos_deg=[0.0] * 6,
    )

    restored = Snapshot(**asdict(original))

    assert restored == original
    assert restored.joint_pos_deg is not original.joint_pos_deg


def test_snapshot_lists_are_not_shared_between_instances():
    first = Snapshot()
    second = Snapshot()

    first.di.append(1)

    assert second.di == []
