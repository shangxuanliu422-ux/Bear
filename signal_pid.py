"""PID 控制器文件。

本文件提供 SignalPID 类，用于根据目标高度和当前高度计算控制输出。
包含基础 PID、输出限幅以及简化的抗积分饱和逻辑。
"""

from __future__ import annotations


class SignalPID:
    """简化 PID 控制器。

    主要用于本项目的高度闭环控制。
    """

    def __init__(
        self,
        kp: float = 0.9,
        ki: float = 0.3,
        kd: float = 1.1,
        setpoint: float = 10.0,
        output_limits: tuple[float, float] = (0.0, 20.0),
        bias: float = 9.81,
    ) -> None:
        """初始化 PID 参数与内部状态。

        参数：
        - kp, ki, kd: PID 三个增益
        - setpoint: 目标值
        - output_limits: 输出上下限
        - bias: 前馈偏置（本项目中用于抵消重力）
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.setpoint = setpoint
        self.output_limits = output_limits
        self.bias = bias
        self._integral = 0.0
        self._previous_error: float | None = None

    def reset(self) -> None:
        """重置积分项和历史误差。

        用于重新开始控制过程，避免历史状态影响新一轮控制。
        """
        self._integral = 0.0
        self._previous_error = None

    def update(self, current_value: float, dt: float) -> float:
        """根据当前测量值计算新的控制输出。

        参数：
        - current_value: 当前测量值
        - dt: 控制周期（秒）

        返回：
        - 控制输出（已做限幅）
        """
        if dt <= 0:
            raise ValueError("dt must be positive")

        error = self.setpoint - current_value
        candidate_integral = self._integral + error * dt
        derivative = 0.0
        if self._previous_error is not None:
            derivative = (error - self._previous_error) / dt

        pid_term = (
            self.kp * error
            + self.ki * candidate_integral
            + self.kd * derivative
        )
        raw_output = self.bias + pid_term

        low, high = self.output_limits
        if raw_output < low:
            # Anti-windup: do not accumulate integral further into saturation.
            if error > 0:
                self._integral = candidate_integral
            self._previous_error = error
            return low
        if raw_output > high:
            # Anti-windup: do not accumulate integral further into saturation.
            if error < 0:
                self._integral = candidate_integral
            self._previous_error = error
            return high

        self._integral = candidate_integral
        self._previous_error = error
        return raw_output
