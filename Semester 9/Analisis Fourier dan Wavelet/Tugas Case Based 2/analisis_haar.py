"""Perhitungan, verifikasi, dan visualisasi DWT Haar tiga level.

Jalankan: python3 analisis_haar.py
Seluruh gambar disimpan di direktori yang sama dengan skrip ini.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


OUT = Path(__file__).resolve().parent
SQRT2 = np.sqrt(2.0)
A = np.array([5, 7, 6, 8, 9, 7, 8, 6, 7, 9, 8, 10, 9, 7, 8, 6], dtype=float)
B = np.array([5, 7, 6, 8, 9, 7, 8, 6, 7, 9, 14, 16, 9, 7, 8, 6], dtype=float)


def satu_tahap(c):
    """Dekomposisi Haar ortonormal: c_{j+1} menjadi (c_j, d_j)."""
    if len(c) % 2:
        raise ValueError("Panjang barisan pada setiap tahap harus genap.")
    return ((c[::2] + c[1::2]) / SQRT2,
            (c[::2] - c[1::2]) / SQRT2)


def dekomposisi(c4):
    hasil = {}
    c = np.array(c4, dtype=float)
    for j in (3, 2, 1):
        c, d = satu_tahap(c)
        hasil[f"c{j}"] = c
        hasil[f"d{j}"] = d
    return hasil


def invers_satu_tahap(c, d):
    """Rekonstruksi: (c_j, d_j) menjadi c_{j+1}."""
    x = np.empty(2 * len(c), dtype=float)
    x[::2] = (c + d) / SQRT2
    x[1::2] = (c - d) / SQRT2
    return x


def rekonstruksi(hasil):
    c2 = invers_satu_tahap(hasil["c1"], hasil["d1"])
    c3 = invers_satu_tahap(c2, hasil["d2"])
    return invers_satu_tahap(c3, hasil["d3"])


def energi_koefisien(hasil):
    return sum(float(np.sum(hasil[k] ** 2)) for k in ("c1", "d1", "d2", "d3"))


def grafik_data():
    x = np.arange(1, 17)
    fig, ax = plt.subplots(figsize=(9.2, 4.7), dpi=180)
    ax.axvspan(10.5, 12.5, color="#fbbf24", alpha=0.19,
               label="Perubahan pada pengamatan 11-12", zorder=0)
    ax.plot(x, A, "o-", color="#1d4ed8", lw=1.9, ms=5.2, label="Data A")
    ax.plot(x, B, "s--", color="#dc2626", lw=1.9, ms=5.0, label="Data B")
    for i in (11, 12):
        ax.annotate("+6", xy=(i, B[i - 1]), xytext=(i + 0.25, B[i - 1] + 0.35),
                    fontsize=9, weight="bold", color="#991b1b")
    ax.set(xlabel="Nomor pengamatan", ylabel="Nilai pengamatan", xlim=(0.7, 16.3),
           ylim=(4, 18.5), title="Perbandingan Data A dan Data B")
    ax.set_xticks(x)
    ax.grid(alpha=0.24)
    ax.legend(loc="upper left", fontsize=8.5, framealpha=0.95)
    fig.tight_layout()
    fig.savefig(OUT / "grafik_data_AB.png", bbox_inches="tight")
    plt.close(fig)


def grafik_detail(a, b):
    fig, axes = plt.subplots(3, 1, figsize=(9.1, 7.4), dpi=180)
    for ax, j in zip(axes, (3, 2, 1)):
        a_j, b_j = a[f"d{j}"], b[f"d{j}"]
        idx = np.arange(len(a_j))
        ax.bar(idx - 0.19, a_j, width=0.36, color="#2563eb", label="Data A")
        ax.bar(idx + 0.19, b_j, width=0.36, color="#ef4444", label="Data B")
        ax.set_xticks(idx, [str(k) for k in idx])
        ax.set_ylabel(rf"$d_{{{j},k}}$")
        ax.set_title(f"Detail d{j} — blok {2 ** (4 - j)} pengamatan", fontsize=10)
        ax.axhline(0, color="#334155", lw=0.8)
        ax.grid(axis="y", alpha=0.23)
        ax.set_axisbelow(True)
        ax.legend(loc="upper right", fontsize=8)
    axes[-1].set_xlabel("Indeks blok k (dimulai dari 0)")
    fig.suptitle("Perbandingan koefisien detail pada tiga resolusi", fontsize=12, y=0.995)
    fig.tight_layout()
    fig.savefig(OUT / "grafik_koefisien_detail.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    h_a, h_b = dekomposisi(A), dekomposisi(B)
    np.testing.assert_allclose(h_a["d3"], h_b["d3"], atol=1e-12)
    np.testing.assert_allclose(h_b["d2"] - h_a["d2"], [0, 0, -6, 0], atol=1e-12)
    np.testing.assert_allclose(h_b["d1"] - h_a["d1"], [0, 3 * SQRT2], atol=1e-12)
    for nama, x, h in (("A", A, h_a), ("B", B, h_b)):
        rek = rekonstruksi(h)
        galat = float(np.max(np.abs(rek - x)))
        assert galat < 1e-12
        np.testing.assert_allclose(np.sum(x ** 2), energi_koefisien(h), atol=1e-10)
        print(f"Data {nama}: galat maks = {galat:.3e}; energi = {energi_koefisien(h):.0f}")
        for j in (3, 2, 1):
            print(f"  c{j} = {np.round(h[f'c{j}'], 6)}")
            print(f"  d{j} = {np.round(h[f'd{j}'], 6)}")
    grafik_data()
    grafik_detail(h_a, h_b)
    print(f"Grafik tersimpan pada: {OUT}")
