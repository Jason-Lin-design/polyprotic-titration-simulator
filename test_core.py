from core.species import Acid, Inert
from core.solver import EquilibriumSystem

# 測試 1: 極稀強酸 6.7e-8 M HCl (必須計入水的自解離 Kw)
hcl_dilute = Inert(charge=-1, conc=6.7e-8, name="Cl-")
sys1 = EquilibriumSystem(hcl_dilute)
print(f"測試 1 (6.7e-8 M HCl)         -> pH = {sys1.solve_pH():.4f}")

# 測試 2: 0.10 M 醋酸 (pKa = 4.76)
acetic = Acid(pKa=4.76, charge=0, conc=0.10, name="CH3COOH")
sys2 = EquilibriumSystem(acetic)
print(f"測試 2 (0.10 M CH3COOH)       -> pH = {sys2.solve_pH():.4f}")

# 測試 3: 0.10 M 磷酸 H3PO4 (多質子酸)
h3po4 = Acid(pKa=[2.15, 7.20, 12.35], charge=0, conc=0.10, name="H3PO4")
sys3 = EquilibriumSystem(h3po4)
print(f"測試 3 (0.10 M H3PO4)         -> pH = {sys3.solve_pH():.4f}")

# 測試 4: 等體積混合 1.0e-4 M NH3 (pKb=4.75 -> pKa=9.25) 與 1.0e-4 M HCl
# 混合後體積加倍，濃度各半 (5.0e-5 M)
nh4 = Acid(pKa=9.25, charge=+1, conc=5.0e-5, name="NH4+")
cl = Inert(charge=-1, conc=5.0e-5, name="Cl-")
sys4 = EquilibriumSystem(nh4, cl)
print(f"測試 4 (等體積稀 NH3 + HCl)   -> pH = {sys4.solve_pH():.4f}")