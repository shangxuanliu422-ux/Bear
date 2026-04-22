"""测试文件。

本文件使用 pytest 验证：
- 运动模型的基本行为
- 参数非法时的异常处理
- PID 输出限幅
- 闭环控制收敛趋势
"""

from flight_bear import FlightBear
from signal_pid import SignalPID


def test_bear_step_moves_up_when_force_is_large():
    """当控制力足够大时，高度与速度应为正。"""
    bear = FlightBear(height=0.0, velocity=0.0, mass=1.0)
    height, velocity = bear.step(control_force=20.0, dt=1.0)
    assert height > 0
    assert velocity > 0


def test_bear_step_rejects_invalid_dt():
    """时间步长 dt 非法时应抛出 ValueError。"""
    bear = FlightBear()
    try:
        bear.step(control_force=10.0, dt=0.0)
    except ValueError as exc:
        assert "dt" in str(exc)
    else:
        raise AssertionError("ValueError was not raised")


def test_pid_output_is_clamped():
    """PID 输出应被限制在设定区间内。"""
    pid = SignalPID(setpoint=100.0, output_limits=(0.0, 5.0))
    output = pid.update(current_value=0.0, dt=0.1)
    assert 0.0 <= output <= 5.0


def test_pid_pushes_height_toward_target_over_time():
    """在多次迭代后，高度误差应明显减小并接近目标。"""
    bear = FlightBear(height=0.0, velocity=0.0, mass=1.0)
    pid = SignalPID(setpoint=8.0, output_limits=(0.0, 30.0))

    first_error = abs(pid.setpoint - bear.height)
    for _ in range(200):
        force = pid.update(bear.height, dt=0.1)
        bear.step(force, dt=0.1)

    final_error = abs(pid.setpoint - bear.height)
    assert final_error < first_error
    assert final_error < 1.5
