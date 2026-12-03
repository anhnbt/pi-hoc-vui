"""Khoá loa dùng chung giữa các tiến trình: mỗi lần chỉ một tiến trình phát."""
import os, subprocess

KHOA = os.path.expanduser("~/hoc/loa.lock")


def phat(tep, timeout=30):
    import fcntl  # chỉ có trên Linux/Pi; import ở đây để Windows vẫn import được module
    os.makedirs(os.path.dirname(KHOA), exist_ok=True)
    with open(KHOA, "a") as khoa:
        fcntl.flock(khoa, fcntl.LOCK_EX)
        try:
            subprocess.run(["aplay", "-q", tep], timeout=timeout, check=False)
        finally:
            fcntl.flock(khoa, fcntl.LOCK_UN)
