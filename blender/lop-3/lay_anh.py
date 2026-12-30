"""Chỉnh ảnh bề mặt các hành tinh tải từ Solar System Scope rồi lưu vào thư mục anh.

blender --background --factory-startup --python blender/lop-3/lay_anh.py -- <thư mục chứa các ảnh 2k_*>

Chỉ cần chạy lại khi muốn đổi màu, độ nét. Nguồn và giấy phép: docs/NGUON_TAI_NGUYEN.md.
Tăng tương phản và độ rực cho dễ nhìn, phủ mây lên Trái Đất, suy độ gồ ghề từ độ sáng tối của ảnh.
"""
import sys
from math import pi
from pathlib import Path

import bpy
import numpy as np

NGUON = Path(sys.argv[sys.argv.index("--") + 1])
ANH = Path(__file__).resolve().parent / "anh"
# tên: (ảnh gốc, bề ngang, gamma, tương phản, độ rực, nhân màu, độ gồ ghề)
BANG = {
    "sao_thuy": ("2k_mercury", 1024, 0.80, 1.55, 1.0, (1.03, 0.99, 0.94), 2.6),
    "sao_kim": ("2k_venus_atmosphere", 1024, 1.10, 1.45, 1.15, (1.04, 0.97, 0.86), 0),
    "trai_dat": ("2k_earth_daymap", 2048, 0.70, 1.12, 1.25, (1, 1, 1), 1.6),
    "mat_trang": ("2k_moon", 1024, 1.0, 1.15, 0.6, (1, 0.99, 0.96), 2.6),
    "sao_hoa": ("2k_mars", 2048, 0.92, 1.18, 0.95, (1.04, 1.0, 0.95), 2.0),
    "sao_moc": ("2k_jupiter", 2048, 1.12, 1.35, 1.45, (1.07, 0.99, 0.88), 0),
    "sao_tho": ("2k_saturn", 1024, 1.15, 1.35, 1.35, (1.05, 0.98, 0.85), 0),
    "sao_thien_vuong": ("2k_uranus", 1024, 1.0, 1.1, 1.35, (0.88, 1.02, 1.05), 0),
    "sao_hai_vuong": ("2k_neptune", 1024, 0.80, 1.2, 1.0, (0.85, 1.05, 1.05), 0),
}


def doc(ten, rong=None):
    """Mảng (cao, rộng, 4), hàng đầu là cực Bắc."""
    anh = bpy.data.images.load(str(NGUON / ten))
    if rong and anh.size[0] != rong:
        anh.scale(rong, rong // 2)
    r, c = anh.size
    px = np.empty(r * c * 4, np.float32)
    anh.pixels.foreach_get(px)
    return px.reshape(c, r, 4)[::-1].copy()


def ghi(ten, px, chat_luong=86):
    px = np.clip(px, 0, 1)
    c, r = px.shape[:2]
    if px.shape[2] == 3:
        px = np.dstack([px, np.ones((c, r), np.float32)])
    png = ten.endswith(".png")
    anh = bpy.data.images.new(ten, r, c, alpha=png)
    anh.pixels.foreach_set(px[::-1].astype(np.float32).ravel())
    anh.file_format = "PNG" if png else "JPEG"
    anh.filepath_raw = str(ANH / ten)
    anh.save(quality=chat_luong)
    print("Đã lưu", ten, (ANH / ten).stat().st_size // 1024, "KB")


def lam_min(a, r):
    """Làm mờ bằng trung bình trượt, nối vòng theo chiều ngang."""
    for truc in (0, 1):
        a = sum(np.roll(a, k, truc) if truc else np.pad(a, ((r, r), (0, 0)), "edge")[r + k:r + k + a.shape[0]]
                for k in range(-r, r + 1)) / (2 * r + 1)
    return a


def ban_do_gho(cao, manh):
    """Bản đồ pháp tuyến 1024 px từ độ cao; gần cực giảm dần vì ảnh bị kéo ngang."""
    cao = cao - lam_min(cao, 24)                 # bỏ các mảng màu lớn, chỉ giữ hố và núi
    cao = lam_min(cao, 1)
    giam = np.clip(np.sin(pi * (np.arange(len(cao)) + .5) / len(cao)) * 1.6, 0, 1)[:, None]
    gx = (np.roll(cao, -1, 1) - np.roll(cao, 1, 1)) * manh * 4 * giam
    gy = np.gradient(cao, axis=0) * 2 * manh * 4 * giam
    n = np.dstack([-gx, gy, np.ones_like(cao)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def dai_may(px, manh, hat=5):
    """Thêm dải mây mờ theo vĩ độ cho hành tinh khí có ảnh gốc quá trơn."""
    rd = np.random.default_rng(hat)
    y = np.linspace(0, 1, len(px))[:, None]
    x = np.linspace(0, 2 * pi, px.shape[1], endpoint=False)[None]
    d = 0
    for tan in (5, 9, 15, 26, 43):
        lech = 0.006 * np.sin(x * rd.integers(1, 5) + rd.uniform(0, 6))
        d = d + np.sin((y + lech) * tan * pi + rd.uniform(0, 6)) / tan ** .6
    return px * (1 + manh * d[:, :, None])


for ten, (goc, rong, gamma, tuong_phan, ruc, nhan, gho) in BANG.items():
    px = doc(goc + ".jpg", rong)[:, :, :3]
    if gho:
        xam = doc(goc + ".jpg", 1024)[:, :, :3].mean(2)
        if ten == "trai_dat":
            bien = doc(goc + ".jpg", 1024)
            xam = np.where(bien[:, :, 2] > bien[:, :, 0] * 1.6, 0.25, xam)      # mặt biển phẳng
        ghi(ten + "_gho.jpg", ban_do_gho(xam, gho), 84)
    px = px ** gamma
    tb = px.mean((0, 1), keepdims=True)
    px = np.clip(tb + (px - tb) * tuong_phan, 0, 1)
    xam = px.mean(2, keepdims=True)
    px = np.clip(xam + (px - xam) * ruc, 0, 1) * np.array(nhan, np.float32)
    if ten == "sao_thien_vuong":
        px = dai_may(px, 0.045)
    if ten == "trai_dat":
        # Biển đậm dần ra khơi, rồi phủ mây; mây thưa bớt để vẫn nhận ra các châu lục
        bien = (px[:, :, 2:] > px[:, :, :1] * 1.9).astype(np.float32)
        gan_bo = 1 - lam_min(lam_min(bien[:, :, 0], 9), 9)[:, :, None]
        px = px * (1 - bien) + bien * (np.array([.05, .24, .55]) + gan_bo * np.array([.06, .42, .30]))
        may = np.clip((doc("2k_earth_clouds.jpg", rong)[:, :, :1] - .16) / .84, 0, 1) ** .95 * .82
        vd = np.linspace(90, -90, len(px))[:, None, None]
        may = may * np.clip((78 - np.abs(vd)) / 12, 0, 1)
        px = px * (1 - may) + may
    ghi(ten + ".jpg", px)

vanh = doc("2k_saturn_ring_alpha.png")
vanh = vanh[60:61].repeat(8, 0)
cot = np.linspace(0, vanh.shape[1] - 1, 1024).astype(int)
vanh = np.stack([vanh[:, np.clip(cot + k, 0, vanh.shape[1] - 1)] for k in (0, 1)]).mean(0)
mau, a = vanh[:, :, :3], vanh[:, :, 3:]
vanh = np.dstack([np.clip(mau, 0, 1) ** .62 * np.array([1.12, 1.0, .82]), np.clip(a * 1.25, 0, 1)])
ghi("vanh_sao_tho.png", vanh)
