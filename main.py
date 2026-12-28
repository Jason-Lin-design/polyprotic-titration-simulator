import pandas as pd
from core.species import Acid
from core.analysis import (
    simulate_titration,
    compute_derivatives,
    find_equivalence_points,
    compute_buffer_capacity,
    compare_with_lab_data
)
from plotting.visualizer import plot_titration_dashboard


def run_phosphoric_acid_demo():
    """示範案例：25.0 mL 0.10 M 磷酸 (H3PO4) 以 0.10 M NaOH 滴定"""
    pKa_list = [2.15, 7.20, 12.35]
    V0_mL = 25.0
    C0_acid = 0.10
    C_naoh = 0.10
    V_max_mL = 85.0

    h3po4 = Acid(pKa=pKa_list, charge=0, conc=C0_acid, name="H3PO4")

    print("=== 執行磷酸 (H3PO4) 電位滴定模擬 ===")
    result = simulate_titration(
        analyte_species=[h3po4],
        V0_mL=V0_mL,
        titrant_conc=C_naoh,
        V_max_mL=V_max_mL,
        n_points=600,
        titrant_type="strong_base",
    )

    V = result["V_mL"]
    pH = result["pH"]

    dpH_dV, d2pH_dV2 = compute_derivatives(V, pH)
    eq_points = find_equivalence_points(V, pH, min_prominence=0.35)
    beta = compute_buffer_capacity(V, pH, V0_mL, C_naoh)

    print(f"自動偵測到 {len(eq_points)} 個當量點:")
    for i, eq in enumerate(eq_points, start=1):
        print(
            f"  第 {i} 當量點: V = {eq['V_eq']:.2f} mL, "
            f"pH = {eq['pH_eq']:.2f}, max(dpH/dV) = {eq['slope']:.2f}"
        )

    # 若想疊圖比對實驗數據，可取消下方註解並填入 CSV 路徑 (欄位需為 V_mL, pH)
    # 讀取真實/範例普化實驗數據並進行誤差比對
    lab_data = pd.read_csv("data/sample_lab.csv")
    err = compare_with_lab_data(
        V, pH, lab_data["V_mL"].to_numpy(), lab_data["pH"].to_numpy()
    )
    print("\n=== 實驗數據與理論模擬誤差分析 ===")
    print(f"  RMSE (均方根誤差) : {err['RMSE']:.4f} pH unit")
    print(f"  MAE  (平均絕對誤差): {err['MAE']:.4f} pH unit")
    print(f"  Max Error (最大誤差): {err['max_error']:.4f} pH unit")

    plot_titration_dashboard(
        sim_result=result,
        dpH_dV=dpH_dV,
        d2pH_dV2=d2pH_dV2,
        eq_points=eq_points,
        beta=beta,
        acid_name="H3PO4",
        pKa_list=pKa_list,
        lab_data=lab_data,
        title="25.0 mL 0.10 M H₃PO₄ Titrated with 0.10 M NaOH",
        save_path="h3po4_titration_result.png",
    )


if __name__ == "__main__":
    run_phosphoric_acid_demo()