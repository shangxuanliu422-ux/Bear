"""垂直运动模型文件。

本文件定义了 FlightBear 类，用于维护高度、速度、质量，
并根据控制力进行一步状态更新。
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FlightBear:
    """小型物理模型类。

    该类表示一个在竖直方向运动的对象，核心状态包含：
    - height: 当前高度
    - velocity: 当前速度
    - mass: 质量
    """

    height: float = 0.0
    velocity: float = 0.0
    mass: float = 1.0

    def step(self, control_force: float, dt: float) -> tuple[float, float]:
        """执行一次离散时间更新。

        参数：
        - control_force: 控制器施加的竖直方向力
        - dt: 时间步长（秒）

        返回：
        - (height, velocity): 更新后的高度和速度

        更新公式：
        acceleration = control_force / mass - gravity
        """

        if dt <= 0:
            raise ValueError("dt must be positive")
        if self.mass <= 0:
            raise ValueError("mass must be positive")

        gravity = 9.81
        acceleration = control_force / self.mass - gravity
        self.velocity += acceleration * dt
        self.height += self.velocity * dt

        if self.height < 0:
            self.height = 0.0
            self.velocity = 0.0

        return self.height, self.velocity
