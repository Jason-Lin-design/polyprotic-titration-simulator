import numpy as np
from scipy.optimize import brentq


class EquilibriumSystem:
    """通用型酸鹼平衡系統：以無近似電荷平衡求解精確 pH"""

    def __init__(self, *species, Kw=1.0e-14):
        self.species = list(species)
        self.Kw = float(Kw)

    def charge_balance(self, pH):
        """
        計算特定 pH 下的淨電荷殘差:
        [H+] - [OH-] + sum(Q_species) = 0
        """
        h = 10.0 ** (-pH)
        oh = self.Kw / h
        residual = h - oh
        for sp in self.species:
            residual += sp.charge_contribution(h)
        return residual

    def solve_pH(self, pH_min=-1.5, pH_max=15.5):
        """使用 Brent 法在 [pH_min, pH_max] 區間求解精確 pH"""
        pH = brentq(self.charge_balance, pH_min, pH_max, xtol=1e-12, rtol=1e-12)
        return pH

    def get_species_fractions(self, pH):
        """回傳系統中所有 Acid 物種在該 pH 下的 alpha 分率字典"""
        h = 10.0 ** (-pH)
        result = {}
        for sp in self.species:
            if hasattr(sp, "alpha"):
                result[sp.name] = sp.alpha(h)
        return result