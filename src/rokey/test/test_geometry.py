import math

import numpy as np
import pytest

from rokey.coffee.geometry import (
    _pose6_from_dsr,
    _rotm_to_rotvec,
    _rotvec_to_rotm,
    _smoothstep5,
    _zyz_to_rotm,
)


def test_smoothstep_clamps_and_has_expected_midpoint():
    assert _smoothstep5(-1.0) == 0.0
    assert _smoothstep5(0.0) == 0.0
    assert _smoothstep5(0.5) == pytest.approx(0.5)
    assert _smoothstep5(1.0) == 1.0
    assert _smoothstep5(2.0) == 1.0


@pytest.mark.parametrize(
    "rotvec",
    (
        [0.0, 0.0, 0.0],
        [0.1, -0.2, 0.3],
        [math.pi / 2.0, 0.0, 0.0],
    ),
)
def test_rotation_vector_round_trip(rotvec):
    rotation = _rotvec_to_rotm(rotvec)
    restored = _rotvec_to_rotm(_rotm_to_rotvec(rotation))
    np.testing.assert_allclose(restored, rotation, atol=1.0e-8)


def test_zyz_conversion_returns_rotation_matrix():
    rotation = _zyz_to_rotm([30.0, 45.0, -20.0])
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(3), atol=1.0e-10)
    assert np.linalg.det(rotation) == pytest.approx(1.0)


def test_pose_parser_supports_dsr_return_shapes():
    pose = [1, 2, 3, 4, 5, 6]
    assert _pose6_from_dsr(pose) == (1, 2, 3, 4, 5, 6)
    assert _pose6_from_dsr((pose, 0)) == (1, 2, 3, 4, 5, 6)


def test_pose_parser_rejects_invalid_values():
    with pytest.raises(RuntimeError):
        _pose6_from_dsr([1, 2, 3])
    with pytest.raises(RuntimeError):
        _pose6_from_dsr([1, 2, 3, 4, 5, math.nan])
