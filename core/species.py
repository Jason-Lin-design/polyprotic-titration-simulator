import numpy as np


class Acid:
    """代表單質子或多質子酸 (H_n A)"""

    def __init__(self, pKa, charge=0, conc=0.0, name="Acid"):
        """
        參數:
            pKa: float 或 list/tuple，各階段的 pKa 值 (由小到大排列)
            charge: int，全質子態 (H_n A) 的電荷
                    - 一般弱酸如 H3PO4: charge = 0
                    - 弱鹼共軛酸如 NH4+: charge = +1
                    - 胺基酸陽離子態: charge = +1
            conc: float，總分析濃度 (M)
            name: str，物種名稱
        """
        if isinstance(pKa, (int, float)):
            self.pKa = np.array([float(pKa)], dtype=float)
        else:
            self.pKa = np.sort(np.array(pKa, dtype=float))

        self.Ka = 10.0 ** (-self.pKa)
        self.n = len(self.Ka)
        self.charge = int(charge)
        self.conc = float(conc)
        self.name = name

    def alpha(self, h):
        """
        計算在特定 [H+] = h 下的各解離態分率 alpha_0, alpha_1, ..., alpha_n
        支援單一數值 h 或 numpy 陣列 h
        """
        h = np.asarray(h, dtype=float)
        # 計算各項權重: [h^n, Ka1*h^(n-1), Ka1*Ka2*h^(n-2), ..., Ka1*...*Kan]
        # 為了避免高次方溢位，用對數或累乘方式計算
        terms = []
        cum_ka = 1.0
        for i in range(self.n + 1):
            if i > 0:
                cum_ka *= self.Ka[i - 1]
            terms.append(cum_ka * (h ** (self.n - i)))

        terms = np.array(terms)  # shape: (n+1, ...)
        denom = np.sum(terms, axis=0)
        return terms / denom

    def charge_contribution(self, h):
        """計算該物種在總濃度 self.conc 下對電荷平衡的貢獻 (sum of z_i * [species_i])"""
        if self.conc == 0:
            return 0.0
        alphas = self.alpha(h)
        # 第 i 個解離態的電荷為 (全質子態電荷 - i)
        charges = np.array([self.charge - i for i in range(self.n + 1)], dtype=float)
        # 利用廣播機制計算平均電荷
        avg_charge = np.tensordot(charges, alphas, axes=(0, 0))
        return self.conc * avg_charge


class Inert:
    """代表不參與酸鹼水解反應的惰性離子 (例如 Na+, K+, Cl-)"""

    def __init__(self, charge, conc=0.0, name="Inert"):
        self.charge = int(charge)
        self.conc = float(conc)
        self.name = name

    def charge_contribution(self, h=None):
        return self.charge * self.conc