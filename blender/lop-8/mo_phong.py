"""Mô phỏng máy bắn đá để lấy chuyển động cho hoạt ảnh `ban`. Chỉ cần numpy, không cần Blender.

Mặt phẳng XZ: x là hướng bắn, z hướng lên. Ba góc đo ngược chiều kim đồng hồ từ trục x:
tay đòn (hướng về đầu dài), dây ném (từ đầu tay đòn tới đạn), thanh treo đối trọng.
Đạn trượt trên máng, nhấc khỏi máng, văng theo dây, rời dây đúng lúc để bay trúng tâm bia.
"""
from math import asin, atan2, degrees, pi

import numpy as np

G = 9.81
TRUC = np.array([-2.0, 2.2])             # trục quay
DAI, NGAN = 2.5, 0.8                     # hai phía của tay đòn
DAY, TREO = 0.9, 0.68                    # dây ném; từ chốt treo tới trọng tâm đối trọng
Z_DAN = 0.35                             # tâm viên đạn khi nằm trên máng
Z_DAU = 0.5                              # đầu dài tay đòn lúc chờ
BIA = np.array([3.9, 1.35])              # tâm viên đạn lúc chạm bia
M_DAN, M_DON, M_DOI = 1.6, 3.0, 20.0     # đạn, tay đòn, đối trọng (chỉ để ra chuyển động đẹp)
BUOC = 0.001


def huong(a):
    return np.array([np.cos(a), np.sin(a)])


def vuong(a):
    return np.array([-np.sin(a), np.cos(a)])


GOC_DAU = np.array([pi + asin((TRUC[1] - Z_DAU) / DAI), -asin((Z_DAU - Z_DAN) / DAY), -pi / 2])


def vi_tri(q):
    dau = TRUC + DAI * huong(q[0])
    return dau, dau + DAY * huong(q[1]), TRUC - NGAN * huong(q[0])


def gia_toc(q, v, m_doi, m_dan, tren_mang, can=0.0):
    """Giải phương trình chuyển động. Trả về gia tốc góc và lực đỡ của máng."""
    M = np.zeros((3, 3))
    f = np.zeros(3)
    quan_tinh = M_DON * ((DAI + NGAN) ** 2 / 12 + ((DAI - NGAN) / 2) ** 2)
    M[0, 0] += quan_tinh
    f[0] += -M_DON * G * (DAI - NGAN) / 2 * np.cos(q[0])
    for m, cac in ((m_dan, ((0, DAI), (1, DAY))), (m_doi, ((0, -NGAN), (2, TREO)))):
        J = np.zeros((2, 3))
        du = np.zeros(2)
        for i, l in cac:
            J[:, i] = l * vuong(q[i])
            du -= l * huong(q[i]) * v[i] ** 2
        M += m * J.T @ J
        f += J.T @ (np.array([0, -m * G]) - m * du)
    M[2, 2] += 0.02 * m_doi
    f -= can * v * np.array([1, 0.02, 0.12])
    if not tren_mang:
        return np.linalg.solve(M, f), 0.0
    # Ràng buộc: độ cao đạn không đổi khi còn trên máng
    c = np.array([DAI * np.cos(q[0]), DAY * np.cos(q[1]), 0])
    d = DAI * np.sin(q[0]) * v[0] ** 2 + DAY * np.sin(q[1]) * v[1] ** 2
    A = np.block([[M, -c[:, None]], [c[None, :], np.zeros((1, 1))]])
    x = np.linalg.solve(A, np.append(f, d))
    return x[:3], x[3]


def buoc(q, v, *ts):
    h = BUOC
    a1, luc = gia_toc(q, v, *ts)
    a2, _ = gia_toc(q + v * h / 2, v + a1 * h / 2, *ts)
    a3, _ = gia_toc(q + v * h / 2 + a1 * h * h / 4, v + a2 * h / 2, *ts)
    a4, _ = gia_toc(q + v * h + a2 * h * h / 2, v + a3 * h, *ts)
    return q + v * h + (a1 + a2 + a3) * h * h / 6, v + (a1 + 2 * a2 + 2 * a3 + a4) * h / 6, luc


def nem(m_doi=M_DOI):
    """Bắn: tìm lúc rời dây (tay đòn đã gần thẳng đứng) để đạn bay trúng bia. Trả về None nếu không trúng."""
    q, v = GOC_DAU.copy(), np.zeros(3)
    mang, ds, lech_cu = True, [q], None
    for _ in range(int(4 / BUOC)):
        q, v, luc = buoc(q, v, m_doi, M_DAN, mang)
        ds.append(q)
        mang = mang and luc > 0
        if mang or q[0] > pi * 0.6:
            continue
        p = vi_tri(q)[1]
        u = DAI * vuong(q[0]) * v[0] + DAY * vuong(q[1]) * v[1]
        if u[0] < 0.5:
            return None
        t = (BIA[0] - p[0]) / u[0]
        lech = p[1] + u[1] * t - G * t * t / 2 - BIA[1]
        if lech_cu is not None and lech * lech_cu < 0:
            return dict(goc=ds, q=q, v=v, p=p, u=u, bay=t, toi=len(ds) * BUOC)
        lech_cu = lech
    return None


def sau_khi_nem(q, v, giay, m_doi=M_DOI):
    """Tay đòn lắc rồi dừng. Dây không còn đạn nên rũ xuống, tựa vào cạnh tay đòn chứ không xuyên qua."""
    ds, hep = [], 0.33
    q, v = q.copy(), v.copy()
    for _ in range(int(giay / BUOC) + 2):
        q, v, _ = buoc(q, v, m_doi, 0.12, False, 60.0)
        lech = (q[1] - q[0] - pi + pi) % (2 * pi) - pi    # 0: dây chập lên tay đòn
        if abs(lech) < hep:
            q[1] += (hep if lech > 0 else -hep) - lech
            v[1] = v[0]
        ds.append(q.copy())
    return ds


if __name__ == "__main__":
    r = nem()
    print("rời dây sau", round(r["toi"], 2), "s, bay", round(r["bay"], 2), "s, tốc độ", round(float(np.hypot(*r["u"])), 1),
          "m/s, góc bắn", round(degrees(atan2(r["u"][1], r["u"][0]))), "độ, tay đòn", round(degrees(r["q"][0])),
          "độ, cao nhất", round(r["p"][1] + r["u"][1] ** 2 / 2 / G, 2), "m, rời tại", r["p"].round(2))
    for i, q in enumerate(sau_khi_nem(r["q"], r["v"], 2.6)):
        if i % 250 == 0:
            print([round(degrees(a)) for a in q])
