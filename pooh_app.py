"""图形界面文件。

本文件负责：
- 创建 Tkinter 界面
- 驱动 PID + 物理模型迭代
- 将高度状态以可视化方式展示（小熊上下移动）
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from flight_bear import FlightBear
from signal_pid import SignalPID

from camera_qr import QRScanner

import queue

class SignalApp:
    """应用主界面类。

    负责管理控件、用户交互、仿真循环和画布渲染。
    """

    def __init__(self, root: tk.Tk) -> None:
        """初始化应用状态并构建界面。"""
        self.root = root
        self.root.title("Signal Bear Demo")
        self.root.geometry("620x860")

        self.bear = FlightBear(height=0.0, velocity=0.0, mass=1.0)
        self.pid = SignalPID(setpoint=14.0)
        self.running = False
        self.last_control = 0.0
        self.dt = 0.05
        self.max_visual_height = 20.0
        self.current_theme = "SUN"

        self.target_var = tk.StringVar(value="14.0")
        self.status_var = tk.StringVar(
            value="Height: 0.00  Velocity: 0.00  Control: 0.00  Mode: SUN"
        )

        self._build_ui()
        self._update_view()

        # 新增：QR 扫描器
        self.scanner = QRScanner(camera_id=0)
        self._check_qr_commands()                # 开始轮询命令
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        # 可以自动开始扫描，或由按钮触发
        # self.scanner.start()

    # 新增方法
    def toggle_scanner(self):
        if not self.scanner._running:
            try:
                self.scanner.start()
            except RuntimeError as e:
                print(e)
        else:
            self.scanner.stop()

    def _check_qr_commands(self):
        try:
            while True:
                cmd = self.scanner.command_queue.get_nowait()
                self._execute_qr_command(cmd)
        except queue.Empty:
            pass
        self.root.after(200, self._check_qr_commands)

    def _execute_qr_command(self, cmd: str):
        cmd = cmd.upper().strip()
        if cmd == "SUN":
            self.set_sun_mode()
        elif cmd == "CLOUD":
            self.set_cloud_mode()
        elif cmd == "START":
            self.start()
        elif cmd == "STOP":
            self.reset()

    def _on_closing(self):
        self.scanner.stop()
        self.root.destroy()

    def _build_ui(self) -> None:
        """创建窗口中的所有控件和画布图元。"""
        frame = ttk.Frame(self.root, padding=12)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Target height").grid(row=0, column=0, sticky="w")
        target_entry = ttk.Entry(frame, textvariable=self.target_var, width=12)
        target_entry.grid(row=0, column=1, sticky="w", padx=8)

        ttk.Button(frame, text="SUN", command=self.set_sun_mode).grid(row=0, column=2, sticky="ew")
        ttk.Button(frame, text="CLOUD", command=self.set_cloud_mode).grid(row=0, column=3, padx=8, sticky="ew")

        ttk.Button(frame, text="Start", command=self.start).grid(row=1, column=0, pady=10, sticky="ew")
        ttk.Button(frame, text="Step", command=self.step_once).grid(row=1, column=1, pady=10, sticky="ew")
        ttk.Button(frame, text="Reset", command=self.reset).grid(row=1, column=2, pady=10, sticky="ew")
        ttk.Button(frame, text="Scan QR", command=self.toggle_scanner).grid(row=1, column=3, pady=10, sticky="ew")

        ttk.Label(frame, textvariable=self.status_var).grid(row=2, column=0, columnspan=4, sticky="w", pady=10)

        self.bar = tk.Canvas(
            frame,
            width=360,
            height=560,
            bg="#bfe7ff",
            highlightthickness=1,
            highlightbackground="#bbbbbb",
        )
        self.bar.grid(row=3, column=0, columnspan=4, sticky="n")

        self.bar.create_rectangle(20, 500, 340, 560, fill="#7bb661", outline="")
        self.bar.create_text(20, 20, text="SUN", anchor="nw", font=("Segoe UI", 12, "bold"), fill="#333333")
        self.sun = self.bar.create_oval(255, 25, 330, 100, fill="#ffd54f", outline="#f4b400", width=2)
        self.cloud = self._create_cloud(center_x=85, center_y=70)

        self.target_line = self.bar.create_line(35, 520, 325, 520, fill="#cc3333", width=2)
        self.target_label = self.bar.create_text(328, 520, text="Target", anchor="w", fill="#cc3333")
        self.height_text = self.bar.create_text(22, 490, text="0.0 m", anchor="w", fill="#1c355e")

        self.bear_parts = self._create_bear(center_x=180, center_y=500)
        
    def _create_cloud(self, center_x: float, center_y: float) -> list[int]:
        """在画布上创建云朵，并返回图元 ID 列表。"""
        parts = [
            self.bar.create_oval(center_x - 40, center_y - 18, center_x - 5, center_y + 18, fill="#ffffff", outline="#d6d6d6"),
            self.bar.create_oval(center_x - 18, center_y - 28, center_x + 24, center_y + 16, fill="#ffffff", outline="#d6d6d6"),
            self.bar.create_oval(center_x + 8, center_y - 18, center_x + 45, center_y + 18, fill="#ffffff", outline="#d6d6d6"),
        ]
        return parts

    def _create_bear(self, center_x: float, center_y: float) -> list[int]:
        """在画布上创建小熊维尼图形，并返回图元 ID 列表。"""
        body = self.bar.create_oval(center_x - 16, center_y - 27, center_x + 16, center_y + 16, fill="#d39a6a", outline="#7a5233", width=2)
        head = self.bar.create_oval(center_x - 15, center_y - 57, center_x + 15, center_y - 30, fill="#d39a6a", outline="#7a5233", width=2)
        ear_left = self.bar.create_oval(center_x - 18, center_y - 64, center_x - 7, center_y - 53, fill="#d39a6a", outline="#7a5233", width=2)
        ear_right = self.bar.create_oval(center_x + 7, center_y - 64, center_x + 18, center_y - 53, fill="#d39a6a", outline="#7a5233", width=2)
        shirt = self.bar.create_rectangle(center_x - 15, center_y - 15, center_x + 15, center_y + 3, fill="#d54b2a", outline="")
        eye_left = self.bar.create_oval(center_x - 8, center_y - 47, center_x - 5, center_y - 44, fill="#111111", outline="")
        eye_right = self.bar.create_oval(center_x + 5, center_y - 47, center_x + 8, center_y - 44, fill="#111111", outline="")
        nose = self.bar.create_oval(center_x - 2, center_y - 42, center_x + 2, center_y - 38, fill="#1f1f1f", outline="")
        return [ear_left, ear_right, body, head, shirt, eye_left, eye_right, nose]

    def _move_bear(self, center_x: float, center_y: float) -> None:
        """将小熊移动到指定中心位置。"""
        coords = [
            (center_x - 18, center_y - 64, center_x - 7, center_y - 53),
            (center_x + 7, center_y - 64, center_x + 18, center_y - 53),
            (center_x - 16, center_y - 27, center_x + 16, center_y + 16),
            (center_x - 15, center_y - 57, center_x + 15, center_y - 30),
            (center_x - 15, center_y - 15, center_x + 15, center_y + 3),
            (center_x - 8, center_y - 47, center_x - 5, center_y - 44),
            (center_x + 5, center_y - 47, center_x + 8, center_y - 44),
            (center_x - 2, center_y - 42, center_x + 2, center_y - 38),
        ]
        for item, item_coords in zip(self.bear_parts, coords):
            self.bar.coords(item, *item_coords)

    def set_sun_mode(self) -> None:
        """切换到晴天模式。

        会更新背景、太阳/云朵显示状态，并设置更高目标高度。
        """
        self.current_theme = "SUN"
        self.target_var.set("14.0")
        self.pid.setpoint = 14.0
        self.bar.configure(bg="#bfe7ff")
        self.bar.itemconfig(self.sun, state="normal")
        for cloud_part in self.cloud:
            self.bar.itemconfig(cloud_part, state="hidden")
        self._update_view()

    def set_cloud_mode(self) -> None:
        """切换到云层模式。

        会更新背景、太阳/云朵显示状态，并设置较低目标高度。
        """
        self.current_theme = "CLOUD"
        self.target_var.set("7.0")
        self.pid.setpoint = 7.0
        self.bar.configure(bg="#dbe6ef")
        self.bar.itemconfig(self.sun, state="hidden")
        for cloud_part in self.cloud:
            self.bar.itemconfig(cloud_part, state="normal")
        self._update_view()

    def _read_target(self) -> None:
        """读取并校验输入框中的目标高度，然后写入控制器。"""
        try:
            target = float(self.target_var.get())
        except ValueError as exc:
            raise ValueError("target height must be a number") from exc
        if target < 0:
            raise ValueError("target height must be non-negative")
        self.pid.setpoint = target

    def _update_view(self) -> None:
        """根据当前仿真状态刷新画布和状态文本。"""
        usable_pixels = 420
        ratio = min(max(self.bear.height / self.max_visual_height, 0.0), 1.0)
        center_y = 500 - usable_pixels * ratio
        self._move_bear(center_x=180, center_y=center_y)
        self.bar.itemconfig(self.height_text, text=f"{self.bear.height:.2f} m")

        target_ratio = min(max(self.pid.setpoint / self.max_visual_height, 0.0), 1.0)
        target_y = 500 - usable_pixels * target_ratio
        self.bar.coords(self.target_line, 35, target_y, 325, target_y)
        self.bar.coords(self.target_label, 328, target_y)

        self.status_var.set(
            f"Height: {self.bear.height:.2f}  Velocity: {self.bear.velocity:.2f}  Control: {self.last_control:.2f}  Mode: {self.current_theme}"
        )

    def step_once(self) -> None:
        """执行一次仿真步进（读取目标、计算控制、更新运动、刷新界面）。"""
        self._read_target()
        self.last_control = self.pid.update(self.bear.height, dt=self.dt)
        self.bear.step(self.last_control, dt=self.dt)
        self._update_view()

    def _loop(self) -> None:
        """自动运行循环：若处于运行状态则持续调度下一帧。"""
        if not self.running:
            return
        self.step_once()
        self.root.after(int(self.dt * 1000), self._loop)

    def start(self) -> None:
        """启动连续仿真。"""
        self.running = True
        self._loop()

    def reset(self) -> None:
        """重置仿真状态到初始值并刷新界面。"""
        self.running = False
        self.bear = FlightBear(height=0.0, velocity=0.0, mass=1.0)
        self.pid.reset()
        self.last_control = 0.0
        self._update_view()


def main() -> None:
    """程序入口：创建窗口并启动 Tk 事件循环。"""
    root = tk.Tk()
    SignalApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
