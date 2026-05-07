# camera_qr.py
import cv2
import threading
import queue
import time

class QRScanner:
    """在后台线程中持续扫描二维码，并将命令放入队列。"""

    def __init__(self, camera_id=0, interval=0.1):
        self.camera_id = camera_id
        self.interval = interval
        self.cap = None
        self.detector = cv2.QRCodeDetector()
        self._running = False
        self._thread = None
        self.command_queue = queue.Queue()

    def start(self):
        """启动摄像头并开始扫描线程。"""
        if self._running:
            return
        self.cap = cv2.VideoCapture(self.camera_id)
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open camera {self.camera_id}")
        self._running = True
        self._thread = threading.Thread(target=self._scan_loop, daemon=True)
        self._thread.start()
        print(f"Camera {self.camera_id} started. Show QR code to scan.")

    def stop(self):
        """停止扫描并释放摄像头。"""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2)
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        print("Camera stopped.")

    def _scan_loop(self):
        while self._running:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.1)
                continue

            data, bbox, _ = self.detector.detectAndDecode(frame)
            if data:
                self.command_queue.put(data.strip())
                print(f"QR Code detected: {data.strip()}")
                if bbox is not None:
                    for i in range(len(bbox[0])):
                        pt1 = tuple(bbox[0][i].astype(int))
                        pt2 = tuple(bbox[0][(i+1) % len(bbox[0])].astype(int))
                        cv2.line(frame, pt1, pt2, (0, 255, 0), 2)
                time.sleep(1)  # 防止同一个二维码重复触发

            time.sleep(self.interval)