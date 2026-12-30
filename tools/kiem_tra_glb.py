"""Kiểm tra GLB trước khi bàn giao. Không cần cài thêm thư viện.

python tools/kiem_tra_glb.py lop4 web-tho/models/lop4.glb
Thêm --nhap khi mới có khối thô, chưa có hoạt ảnh.
"""
import json
import re
import struct
import sys
from pathlib import Path


def doc_glb(duong_dan):
    du_lieu = Path(duong_dan).read_bytes()
    if len(du_lieu) < 20 or du_lieu[:4] != b"glTF":
        sys.exit("Đây không phải file GLB")
    dai = struct.unpack_from("<I", du_lieu, 12)[0]
    return json.loads(du_lieu[20:20 + dai]), len(du_lieu), du_lieu[28 + dai:]


def tam_giac_node(g, node):
    if "mesh" not in node:
        return 0
    tong = 0
    for p in g["meshes"][node["mesh"]]["primitives"]:
        if p.get("mode", 4) != 4:
            continue
        nguon = p.get("indices", p["attributes"]["POSITION"])
        tong += g["accessors"][nguon]["count"] // 3
    return tong


def so_tam_giac(g):
    """Đếm theo node, nên mesh dùng chung nhiều lần được tính đủ."""
    return sum(tam_giac_node(g, n) for n in g.get("nodes", []))


def co_hinh(g, node):
    """Vật có hình nếu chính nó hoặc vật con của nó có tam giác."""
    return tam_giac_node(g, node) > 0 or any(
        co_hinh(g, g["nodes"][c]) for c in node.get("children", []))


def do_dai(g, hoat_anh):
    """Thời điểm keyframe cuối, tính bằng giây. Hoạt ảnh rỗng trả về 0."""
    return max((g["accessors"][hoat_anh["samplers"][c["sampler"]]["input"]]["max"][0]
                for c in hoat_anh["channels"]), default=0)


def mat_shape_key(g, hoat_anh):
    """Tên vật có hoạt ảnh shape key nhưng mesh không còn shape key."""
    ten = set()
    for c in hoat_anh["channels"]:
        dich = c["target"]
        if dich["path"] != "weights" or "node" not in dich:
            continue
        node = g["nodes"][dich["node"]]
        if "mesh" not in node or not any(
                p.get("targets") for p in g["meshes"][node["mesh"]]["primitives"]):
            ten.add(node.get("name", ""))
    return ten


def shape_key_dung_yen(g, hoat_anh, nhi_phan):
    """Tên vật có kênh shape key mà giá trị không hề thay đổi, thường do lỗi lúc xuất."""
    ten = set()
    for c in hoat_anh["channels"]:
        if c["target"]["path"] != "weights" or "node" not in c["target"]:
            continue
        a = g["accessors"][hoat_anh["samplers"][c["sampler"]]["output"]]
        if "bufferView" not in a or a["componentType"] != 5126:
            continue
        dau = g["bufferViews"][a["bufferView"]].get("byteOffset", 0) + a.get("byteOffset", 0)
        gia_tri = struct.unpack_from(f"<{a['count']}f", nhi_phan, dau)
        so = len(gia_tri) // g["accessors"][hoat_anh["samplers"][c["sampler"]]["input"]]["count"]
        if all(abs(v - gia_tri[i % so]) < 1e-5 for i, v in enumerate(gia_tri)):
            ten.add(g["nodes"][c["target"]["node"]].get("name", ""))
    return ten


def main():
    # Windows hay dùng cp1252 khi chuyển hướng output, in tiếng Việt sẽ lỗi
    for luong in (sys.stdout, sys.stderr):
        luong.reconfigure(encoding="utf-8")
    doi_so = [a for a in sys.argv[1:] if a != "--nhap"]
    nhap = "--nhap" in sys.argv  # khối thô: chưa cần hoạt ảnh
    if len(doi_so) != 2:
        sys.exit(__doc__)
    bai, duong_dan = doi_so
    ds = json.loads((Path(__file__).parent / "danh_sach_vat_the.json").read_text("utf-8"))
    if bai not in ds or bai.startswith("_"):
        sys.exit(f"Không có bài '{bai}' trong danh_sach_vat_the.json")
    gh = ds["_gioi_han"]
    g, byte, nhi_phan = doc_glb(duong_dan)
    ten = [n.get("name", "") for n in g.get("nodes", [])]
    mb, tg = byte / 1e6, so_tam_giac(g)

    loi = []
    thieu = [t for t in ds[bai]["vat_the"] if t not in ten]
    if thieu:
        loi.append("Thiếu vật thể: " + ", ".join(thieu))
    rong = [n["name"] for n in g.get("nodes", [])
            if n.get("name") in ds[bai]["vat_the"] and not co_hinh(g, n)]
    if rong:
        loi.append("Vật thể không có hình: " + ", ".join(rong))
    clip = [a.get("name", "") for a in g.get("animations", [])]
    thieu = [c for c in ds[bai]["hoat_anh"] if c not in clip]
    if thieu and not nhap:
        loi.append("Thiếu hoạt ảnh: " + ", ".join(thieu))
    rong = [a.get("name", "") for a in g.get("animations", []) if do_dai(g, a) <= 0]
    if rong and not nhap:
        loi.append("Hoạt ảnh rỗng: " + ", ".join(rong))
    mat = sorted(set().union(*(mat_shape_key(g, a) for a in g.get("animations", []))))
    if mat:
        loi.append("Hoạt ảnh shape key nhưng mesh đã mất shape key: " + ", ".join(mat))
    yen = sorted(set().union(*(shape_key_dung_yen(g, a, nhi_phan) for a in g.get("animations", []))))
    if yen:
        loi.append("Hoạt ảnh shape key đứng yên suốt: " + ", ".join(yen))
    sai = [t for t in ten + clip if not re.fullmatch(r"[a-z0-9_]+", t)]
    if sai:
        loi.append("Tên sai quy tắc: " + ", ".join(sai))
    if tg > gh["tam_giac"]:
        loi.append(f"Quá nhiều tam giác: {tg:,} > {gh['tam_giac']:,}")
    if mb > gh["dung_luong_mb"]:
        loi.append(f"File quá nặng: {mb:.1f} MB > {gh['dung_luong_mb']} MB")

    print(f"{bai}: {len(ten)} vật thể, {len(clip)} hoạt ảnh, {tg:,} tam giác, {mb:.2f} MB")
    for l in loi:
        print(" -", l)
    print("KHÔNG ĐẠT" if loi else "ĐẠT")
    sys.exit(1 if loi else 0)


main()
