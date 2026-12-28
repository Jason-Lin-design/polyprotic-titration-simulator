import copy
import numpy as np
from scipy.signal import find_peaks
from core.species import Inert
from core.solver import EquilibriumSystem


def simulate_titration(
    analyte_species,
    V0_mL,
    titrant_conc,
    V_max_mL,
    n_points=500,
    titrant_type="strong_base",
    Kw=1.0e-14,
):
    """
    模擬電位滴定過程（自動計入體積稀釋效應）
    參數:
        analyte_species: list，待測液中的物種列表 (Acid 或 Inert)
        V0_mL: float，待測液初始體積 (mL)
        titrant_conc: float，滴定劑濃度 (M)
        V_max_mL: float，最大滴定體積 (mL)
        n_points: int，取樣點數
        titrant_type: "strong_base" (如 NaOH) 或 "strong_acid" (如 HCl)
    回傳:
        dict: 包含 V_mL, pH, alphas (各酸的 alpha 陣列), Cb_added (累積加入當量濃度)
    """
    V_arr = np.linspace(0.0, V_max_mL, n_points)
    pH_arr = np.zeros_like(V_arr)
    titrant_charge = +1 if titrant_type == "strong_base" else -1

    # 預先初始化各 Acid 的 alpha 紀錄空間
    acid_names = [sp.name for sp in analyte_species if hasattr(sp, "alpha")]
    alphas_dict = {name: [] for name in acid_names}

    for idx, V in enumerate(V_arr):
        V_total = V0_mL + V
        dilution = V0_mL / V_total

        # 複製並稀釋待測液物種（避免汙染原始物件）
        current_species = []
        for sp in analyte_species:
            sp_copy = copy.deepcopy(sp)
            sp_copy.conc = sp.conc * dilution
            current_species.append(sp_copy)

        # 加入滴定劑惰性離子 (Na+ 或 Cl-)
        if V > 0:
            c_titrant = titrant_conc * (V / V_total)
            current_species.append(
                Inert(charge=titrant_charge, conc=c_titrant, name="Titrant")
            )

        sys = EquilibriumSystem(*current_species, Kw=Kw)
        pH = sys.solve_pH()
        pH_arr[idx] = pH

        # 紀錄當下各 Acid 物種的 alpha 分率
        fracs = sys.get_species_fractions(pH)
        for name in acid_names:
            alphas_dict[name].append(fracs[name])

    for name in acid_names:
        alphas_dict[name] = np.array(alphas_dict[name])  # shape: (n_points, n+1)

    return {
        "V_mL": V_arr,
        "pH": pH_arr,
        "alphas": alphas_dict,
    }


def compute_derivatives(V_mL, pH):
    """計算一階導數 dpH/dV 與二階導數 d^2pH/dV^2"""
    dpH_dV = np.gradient(pH, V_mL)
    d2pH_dV2 = np.gradient(dpH_dV, V_mL)
    return dpH_dV, d2pH_dV2


def find_equivalence_points(V_mL, pH, min_prominence=0.3):
    """
    透過一階導數 |dpH/dV| 的局部極大值自動偵測當量點
    回傳: list of dict [{"V_eq": ..., "pH_eq": ..., "slope": ...}, ...]
    """
    dpH_dV, _ = compute_derivatives(V_mL, pH)
    abs_deriv = np.abs(dpH_dV)

    peaks, _ = find_peaks(abs_deriv, prominence=min_prominence)
    eq_points = []
    for p in peaks:
        eq_points.append({
            "V_eq": float(V_mL[p]),
            "pH_eq": float(pH[p]),
            "slope": float(dpH_dV[p]),
        })
    return eq_points


def compute_buffer_capacity(V_mL, pH, V0_mL, titrant_conc):
    """
    計算緩衝容量 beta = dC_b / dpH
    其中 C_b = (titrant_conc * V_mL) / V0_mL (以初始體積為基準的當量濃度)
    """
    C_b = (titrant_conc * V_mL) / V0_mL
    dpH = np.gradient(pH)
    dCb = np.gradient(C_b)
    # 避免極端值除以零
    beta = np.where(np.abs(dpH) > 1e-12, np.abs(dCb / dpH), 0.0)
    return beta

def compare_with_lab_data(sim_V, sim_pH, lab_V, lab_pH):
    """
    將理論模擬曲線內插至實驗體積點，計算實驗數據與理論值的誤差指標
    回傳: dict (RMSE, MAE, max_error, residuals)
    """
    pred_pH = np.interp(lab_V, sim_V, sim_pH)
    residuals = lab_pH - pred_pH
    rmse = float(np.sqrt(np.mean(residuals ** 2)))
    mae = float(np.mean(np.abs(residuals)))
    max_err = float(np.max(np.abs(residuals)))
    return {
        "RMSE": rmse,
        "MAE": mae,
        "max_error": max_err,
        "residuals": residuals,
    }