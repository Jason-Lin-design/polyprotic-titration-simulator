# 通用型多質子酸鹼平衡與電位滴定全自動模擬分析系統
**(Universal Polyprotic Acid-Base Equilibrium & Potentiometric Titration Simulator)**

## 1. 程式功能與目的

在普通化學與分析化學中，酸鹼平衡手算高度依賴「忽略微弱解離」或「Henderson-Hasselbalch 方程式」等近似假設。然而，面對**多質子酸（如磷酸 $\text{H}_3\text{PO}_4$）、兩性物質、多組分混合溶液或極稀溶液**時，各解離階段可能重疊或必須計入水的自解離（$K_w$），傳統近似法會產生嚴重偏差。

本專題開發一套「無需任何近似假設」的 Python 數值模擬與實驗分析系統，主要功能如下：
1. **通用電荷平衡求解**：輸入任意數量的單/多質子酸鹼與惰性離子，精確求出溶液 pH 值與各物種解離分率。
2. **電位滴定動態模擬與當量點自動偵測**：模擬滴定過程中的體積稀釋效應，並透過數值微分自動標記所有顯著當量點。
3. **物種分布圖（Alpha Plot）與緩衝容量（$\beta$）分析**：視覺化各解離態離子消長與溶液在不同 pH 下的抗酸鹼能力。
4. **實驗數據匯入與誤差比對**：讀取外部 `.csv` 實驗數據（如 pH 計實測值），疊圖比對並計算 RMSE、MAE 與最大誤差。

---

## 2. 主要原理與理論依據

本程式所有計算皆建立在嚴格的物理化學平衡方程式與數值分析方法上，不使用簡化近似公式。

### 2.1 物種解離分率（Alpha Fraction）
對於一個全質子態帶電荷 $z_0$ 的 $n$ 質子酸 $\text{H}_n\text{A}$，定義各階段酸解離常數為 $K_{a1}, K_{a2}, \dots, K_{an}$。在氫離子濃度 $h = [\text{H}^+]$ 下，分母項 $D(h)$ 與第 $i$ 階解離態分率 $\alpha_i$ 為：

$$D(h) = \sum_{i=0}^{n} \left( \prod_{j=1}^{i} K_{aj} \right) h^{n-i}$$

$$\alpha_i(h) = \frac{\left(\prod_{j=1}^{i} K_{aj}\right) h^{n-i}}{D(h)}, \quad i = 0, 1, \dots, n$$

其中 $\prod_{j=1}^{0} K_{aj} \equiv 1$。該酸物種對溶液總淨電荷的貢獻為：

$$Q_{\text{acid}}(h) = C_{\text{total}} \sum_{i=0}^{n} (z_0 - i) \cdot \alpha_i(h)$$

### 2.2 無近似電荷平衡方程式與對數域求根
依據電中性原理，溶液中所有陽離子總電荷必等於陰離子總電荷。定義殘差函數 $f(\text{pH})$ 如下：

$$f(\text{pH}) = 10^{-\text{pH}} - \frac{K_w}{10^{-\text{pH}}} + \sum_{k} z_k C_{\text{inert}, k} + \sum_{m} Q_{\text{acid}, m}(10^{-\text{pH}}) = 0$$

* **變數定義**：
  * $\text{pH}$：欲求解之酸鹼值，與氫離子濃度關係為 $h = 10^{-\text{pH}}$。
  * $K_w$：水的離子積常數（$25^\circ\text{C}$ 時為 $1.0 \times 10^{-14}$）。
  * $z_k, C_{\text{inert}, k}$：第 $k$ 種不參與水解之惰性離子（如 $\text{Na}^+$, $\text{Cl}^-$）的價數與莫耳濃度（M）。
  * $C_{\text{total}}$：多質子酸的總分析濃度（M），滴定過程中隨體積稀釋修正為 $C_{\text{total}}(V) = C_0 \cdot \frac{V_0}{V_0 + V}$。
* **數值策略**：若直接以 $h$ 作為求解變數，數值會跨越 $10^0 \sim 10^{-14}\text{ M}$ 導致浮點數溢位或不收斂。本程式改以 $\text{pH}$ 為自變數，並採用 **Brent 法（`scipy.optimize.brentq`）** 在 $[-1.5, 15.5]$ 區間求根，兼具二分法的穩定性與割線法的收斂速度。

### 2.3 當量點數值微分偵測與緩衝容量
* **一階與二階數值導數**：
  $$\text{一階導數：}\frac{d\text{pH}}{dV}, \qquad \text{二階導數：}\frac{d^2\text{pH}}{dV^2}$$
  當量點位於滴定曲線斜率最陡峭處，即 $\left\vert{}\frac{d\text{pH}}{dV}\right\vert{}$ 的局部極大值（且 $\frac{d^2\text{pH}}{dV^2} = 0$）。
* **緩衝容量（Buffer Capacity, $\beta$）**：衡量溶液抵抗酸鹼加入使 pH 變化的能力：
  $$\beta = \left\vert{}\frac{dC_b}{d\text{pH}}\right\vert{}, \qquad C_b = \frac{C_{\text{titrant}} \cdot V}{V_0}$$
* **實驗誤差評估指標**：將理論曲線透過線性內插至實驗體積點得到預測值 $\hat{y}_i$，與實測值 $y_i$ 計算：

$$\text{RMSE} = \sqrt{\frac{1}{N}\sum_{i=1}^{N}\left(y_i - \hat{y}_i\right)^2}, \qquad \text{MAE} = \frac{1}{N}\sum_{i=1}^{N}\left|y_i - \hat{y}_i\right|$$

---

## 3. 安裝與使用方式

### 執行環境與必要套件
* **Python**：3.12 以上（本專案於 Windows 使用 `uv` 管理 `.venv` 虛擬環境）
* **必要套件**：`numpy`、`scipy`、`matplotlib`、`pandas`

### 安裝與執行步驟
```bash
# 1. 下載專案
git clone [https://github.com/Jason-Lin-design/polyprotic-titration-simulator.git](https://github.com/Jason-Lin-design/polyprotic-titration-simulator.git)
cd polyprotic-titration-simulator

# 2. 同步安裝環境與套件 (使用 uv)
uv sync

# 3. 執行核心求解器驗證測試 (驗證極稀強酸、弱酸、多質子酸與稀弱鹼)
uv run python test_core.py

# 4. 執行主程式 (輸出磷酸滴定 2x2 儀表板圖表與 CSV 誤差分析)
uv run python main.py

