"""Lấy hoa văn từ model trống tải về, xếp thành các dải lặp ngang trong 2 tấm ảnh.

blender --background --factory-startup --python blender/lop-5/lay_hoa_van.py -- <trong_dong.glb>

Chỉ chạy lại khi đổi hoa văn. Nguồn và giấy phép: docs/NGUON_TAI_NGUYEN.md.
Mỗi tấm có ảnh màu (nền tối, nét sáng) và ảnh pháp tuyến để nét nổi lên.
Vị trí các dải ghi vào anh/dai.json cho dung_lop5.py đọc.
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ANH = Path(__file__).resolve().parent / "anh"
N = 1024
CACH = 10                     # khoảng trống giữa hai dải, để ảnh thu nhỏ không lem sang nhau
TAM, PI = (611.0, 592.0), np.pi  # tâm mặt trống trong ảnh gốc 2048 px


def lam_mem(a, s):
    """Làm mờ Gauss, trục ngang lặp vòng vì các dải nối tiếp nhau."""
    k = np.arange(-int(3 * s + 1), int(3 * s + 1) + 1)
    g = np.exp(-k ** 2 / (2 * s * s))
    g /= g.sum()
    a = sum(w * np.roll(a, i, 1) for w, i in zip(g, k))
    dem = np.pad(a, ((len(k), len(k)), (0, 0)), "edge")
    return sum(w * np.roll(dem, i, 0) for w, i in zip(g, k))[len(k):-len(k)]


def lay_mau(goc, x, y):
    """Đọc ảnh tại toạ độ lẻ, nội suy hai chiều."""
    x, y = np.clip(x, 0, 2046), np.clip(y, 0, 2046)
    i, j = x.astype(int), y.astype(int)
    a, b = x - i, y - j
    return ((goc[j, i] * (1 - a) + goc[j, i + 1] * a) * (1 - b)
            + (goc[j + 1, i] * (1 - a) + goc[j + 1, i + 1] * a) * b)


def net(a, nguong=0.55, mem=0.12):
    return np.clip((a - nguong + mem) / (2 * mem), 0, 1)


def dai_cong(goc, r1, r2, tu, rong, cao, lap=1):
    """Trải phẳng một phần vành: từ góc `tu`, rộng `rong` độ. Mép trên là phía ngoài."""
    r = np.linspace(r2, r1, cao)[:, None]
    t = np.radians(tu + rong * lap * (np.arange(N) + 0.5) / N)[None, :]
    return net(lay_mau(goc, TAM[0] + r * np.cos(t), TAM[1] + r * np.sin(t)))


def dai_phang(goc, x1, x2, y1, y2, cao, lan=1, quay=False):
    w = N // lan
    x = np.linspace(x1, x2, w)[None, :].repeat(cao, 0)
    y = np.linspace(y1, y2, cao)[:, None].repeat(w, 1)
    a = net(lay_mau(goc, x, y))
    return np.tile(a[::-1, ::-1] if quay else a, (1, lan))


def rang_cua(cao, so=18):
    """Hàng tam giác, đỉnh hướng lên, chấm tròn ở khe."""
    y, x = np.mgrid[0:cao, 0:N]
    p, v = (x + 0.5) / N * so % 1, 1 - (y + 0.5) / cao
    tam_giac = np.clip((0.44 * (1 - v / 0.92) - abs(p - 0.5)) * N / so + 0.5, 0, 1)
    d = np.hypot(((p + 0.5) % 1 - 0.5) * N / so, (v - 0.72) * cao)
    return np.maximum(tam_giac, np.clip(cao * 0.055 - d + 0.5, 0, 1))


def vong_tron(cao, so=9):
    """Vòng tròn có chấm giữa, nối nhau bằng đường tiếp tuyến chéo."""
    y, x = np.mgrid[0:cao, 0:N]
    b = N / so
    px, py = ((x + 0.5) % b) - b / 2, y + 0.5 - cao / 2
    r, day = cao * 0.36, cao * 0.075
    d = np.hypot(px, py)
    ra = np.clip(day / 2 - abs(d - r) + 0.5, 0, 1)
    ra = np.maximum(ra, np.clip(cao * 0.13 - d + 0.5, 0, 1))
    # Đoạn nối: từ đỉnh vòng này xuống đáy vòng kế bên
    qx = ((x + 0.5) % b) - b
    qx = np.where(qx < -b / 2, qx + b, qx)
    dx, dy = b, 2 * r
    dai = np.hypot(dx, dy)
    cach = abs((qx * dy - py * dx) / dai)
    noi = np.clip(day / 2 - cach + 0.5, 0, 1) * (d > r + day * 0.4)
    return np.maximum(ra, noi)


def luu(ten, a, du_lieu):
    im = bpy.data.images.new(ten, N, N)
    if du_lieu:
        im.colorspace_settings.name = "Non-Color"
    px = np.ones((N, N, 4), np.float32)
    px[..., :3] = a[::-1] if a.ndim == 3 else a[::-1, :, None]
    im.pixels.foreach_set(px.ravel())
    im.file_format = "JPEG"
    im.filepath_raw = str(ANH / f"{ten}.jpg")
    im.save(quality=90)


def ghep(ten, cac_dai):
    """Xếp các dải từ trên xuống, ghi ảnh màu và ảnh pháp tuyến."""
    tam, vi_tri, y = np.zeros((N, N)), {}, CACH
    for k, a in cac_dai.items():
        cao = len(a)
        if y + cao + CACH > N:
            sys.exit(f"{ten}: các dải cao quá {N} px")
        tam[y:y + cao] = a
        vi_tri[k] = [1 - (y + cao) / N, 1 - y / N]
        y += cao + 2 * CACH
    rd = np.random.default_rng(5)
    nhieu = lam_mem(rd.random((N, N)), 1.2)
    nhieu = (nhieu - nhieu.mean()) / nhieu.std()
    bo = lam_mem(tam, 3.5)                        # chân nét tối hơn, như đồng cũ bám bụi
    mau = 0.50 + 0.50 * tam - 0.20 * bo * (1 - tam) + 0.018 * nhieu
    luu(ten + "_mau", np.clip(mau, 0, 1), False)
    cao_do = lam_mem(tam, 1.3) * 5 + 0.10 * nhieu
    gx = (np.roll(cao_do, -1, 1) - np.roll(cao_do, 1, 1)) / 2
    gy = -np.gradient(cao_do, axis=0)             # v tăng lên trên, hàng ảnh tăng xuống dưới
    n = np.dstack((-gx, -gy, np.ones_like(gx)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    luu(ten + "_phap_tuyen", n * 0.5 + 0.5, True)
    return vi_tri


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=sys.argv[sys.argv.index("--") + 1])
    vl = next(m for m in bpy.data.materials if m.name.startswith("Scene"))
    bsdf = next(n for n in vl.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    nut = bsdf.inputs["Base Color"].links[0].from_node
    while nut.type != "TEX_IMAGE":
        nut = next(l.from_node for i in nut.inputs for l in i.links)
    im = nut.image
    if tuple(im.size) != (2048, 2048):
        sys.exit(f"Ảnh gốc phải là 2048 px, đang là {tuple(im.size)}")
    px = np.empty(2048 * 2048 * 4, np.float32)
    im.pixels.foreach_get(px)
    goc = px.reshape(2048, 2048, 4)[::-1, :, :3].mean(2)

    mot_canh = 360 / 14                           # mặt trống gốc có ngôi sao 14 cánh
    trang = lambda cao: np.zeros((cao, N))
    ANH.mkdir(exist_ok=True)
    dai = {
        "hoa_van_mat": ghep("hoa_van_mat", {
            "chim": dai_cong(goc, 404, 468, 0, 45, 190),
            "huou": dai_cong(goc, 334, 386, 0, 72, 118),
            "canh_sao": dai_cong(goc, 66, 158, 0, mot_canh, 230, lap=2),
            "rang_cua": rang_cua(90),
            "vong_tron": vong_tron(100),
            "tron": trang(60)}),
        "hoa_van_than": ghep("hoa_van_than", {
            "thuyen": dai_phang(goc, 150, 1130, 1130 + 95, 1130 + 480, 400, quay=True),
            "nguoi": dai_phang(goc, 1272, 2012, 1130 + 24, 1130 + 374, 240, lan=2),
            "tam_giac": dai_phang(goc, 1276, 2008, 1130 + 402, 1130 + 513, 80, lan=2),
            "vong_tron": vong_tron(90),
            "tron": trang(50)}),
    }
    (ANH / "dai.json").write_text(json.dumps(dai, indent=1), "utf-8")
    print("Đã tạo hoa văn:", {k: list(v) for k, v in dai.items()})


main()
