import matplotlib.pyplot as plt
import numpy as np


def plot_titration_dashboard(
    sim_result,
    dpH_dV,
    d2pH_dV2,
    eq_points,
    beta,
    acid_name="H3PO4",
    pKa_list=None,
    lab_data=None,
    title="Polyprotic Acid-Base Titration Dashboard",
    save_path=None,
):
    """
    繪製 2x2 滴定分析儀表板：
      (1) pH 滴定曲線 + 當量點標記 (+ 可選的真實實驗數據疊圖)
      (2) 一階導數 dpH/dV 與二階導數 d^2pH/dV^2
      (3) 物種分布圖 (Alpha Plot)
      (4) 緩衝容量 beta vs. pH
    """
    V = sim_result["V_mL"]
    pH = sim_result["pH"]
    alphas = sim_result["alphas"].get(acid_name, None)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10.5))
    fig.suptitle(title, fontsize=14, fontweight="bold")

    # ── 子圖 1: 滴定曲線 (pH vs V) ────────────────────────────
    ax1 = axes[0, 0]
    ax1.plot(V, pH, color="#1f77b4", lw=2.2, label="Simulated Curve")

    if lab_data is not None:
        ax1.scatter(
            lab_data["V_mL"],
            lab_data["pH"],
            color="#d62728",
            s=28,
            zorder=5,
            label="Experimental Data",
        )

    for i, eq in enumerate(eq_points, start=1):
        ax1.axvline(eq["V_eq"], color="#ff7f0e", ls="--", lw=1.2, alpha=0.8)
        ax1.scatter([eq["V_eq"]], [eq["pH_eq"]], color="#ff7f0e", s=55, zorder=6)
        ax1.annotate(
            f"Eq{i}: {eq['V_eq']:.1f} mL\n(pH {eq['pH_eq']:.2f})",
            xy=(eq["V_eq"], eq["pH_eq"]),
            xytext=(6, -18 if i % 2 else 8),
            textcoords="offset points",
            fontsize=8.5,
            color="#b35300",
            fontweight="bold",
        )

    if pKa_list is not None:
        for pKa in pKa_list:
            ax1.axhline(pKa, color="gray", ls=":", lw=0.9, alpha=0.6)

    ax1.set_title("Titration Curve & Equivalence Points")
    ax1.set_xlabel("Titrant Volume V (mL)")
    ax1.set_ylabel("pH")
    ax1.set_ylim(0, 14)
    ax1.grid(True, alpha=0.3)
    ax1.legend(loc="best", fontsize=9)

    # ── 子圖 2: 一階與二階導數圖 ───────────────────────────────
    ax2 = axes[0, 1]
    l1 = ax2.plot(V, dpH_dV, color="#2ca02c", lw=2.0, label="dpH/dV (1st deriv.)")
    ax2.set_xlabel("Titrant Volume V (mL)")
    ax2.set_ylabel("dpH / dV", color="#2ca02c")
    ax2.tick_params(axis="y", labelcolor="#2ca02c")
    ax2.grid(True, alpha=0.3)

    ax2_twin = ax2.twinx()
    l2 = ax2_twin.plot(
        V, d2pH_dV2, color="#9467bd", lw=1.2, alpha=0.75, label="d²pH/dV² (2nd deriv.)"
    )
    ax2_twin.axhline(0, color="gray", ls="--", lw=0.8, alpha=0.6)
    ax2_twin.set_ylabel("d²pH / dV²", color="#9467bd")
    ax2_twin.tick_params(axis="y", labelcolor="#9467bd")

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax2.legend(lines, labels, loc="upper left", fontsize=8.5)
    ax2.set_title("Derivative Curves for Endpoint Detection")

    # ── 子圖 3: 物種分布圖 (Alpha Plot) ────────────────────────
    ax3 = axes[1, 0]
    if alphas is not None:
        n_species = alphas.shape[1]
        for i in range(n_species):
            label = f"α_{i} (H_{n_species-1-i}A)" if n_species - 1 - i > 0 else f"α_{i} (A)"
            ax3.plot(pH, alphas[:, i], lw=2.0, label=label)
        if pKa_list is not None:
            for idx, pKa in enumerate(pKa_list, start=1):
                ax3.axvline(pKa, color="gray", ls=":", lw=1.0, alpha=0.7)
                ax3.text(pKa, 1.02, f"pKa{idx}", ha="center", fontsize=8, color="#444444")
    ax3.set_title(f"Species Distribution (Alpha Plot) - {acid_name}")
    ax3.set_xlabel("pH")
    ax3.set_ylabel("Fraction α")
    ax3.set_ylim(-0.02, 1.1)
    ax3.grid(True, alpha=0.3)
    ax3.legend(loc="center right", fontsize=8.5)

    # ── 子圖 4: 緩衝容量曲線 (Buffer Capacity) ─────────────────
    ax4 = axes[1, 1]
    ax4.plot(pH, beta, color="#d62728", lw=2.0, label="Buffer Capacity β = dCb/dpH")
    ax4.fill_between(pH, beta, color="#d62728", alpha=0.12)
    if pKa_list is not None:
        for idx, pKa in enumerate(pKa_list, start=1):
            ax4.axvline(pKa, color="gray", ls=":", lw=1.0, alpha=0.7)
            ax4.text(pKa, np.max(beta) * 0.92, f"pKa{idx}", ha="center", fontsize=8, color="#444444")
    ax4.set_title("Buffer Capacity Profile")
    ax4.set_xlabel("pH")
    ax4.set_ylabel("Buffer Capacity β (M / pH unit)")
    ax4.set_ylim(bottom=0)
    ax4.grid(True, alpha=0.3)
    ax4.legend(loc="best", fontsize=9)

    plt.subplots_adjust(
        left=0.07,
        right=0.93,
        top=0.89,
        bottom=0.07,
        wspace=0.25,
        hspace=0.38,  # 重點：拉開上下兩排圖的間距，避免 x 軸標題和下圖標題重疊
    )

    if save_path:
        plt.savefig(save_path, dpi=200)
        print(f"[INFO] 圖表已儲存至: {save_path}")

    plt.show()