# 通用型多質子酸鹼平衡與電位滴定全自動模擬分析系統
**(Universal Polyprotic Acid-Base Equilibrium & Potentiometric Titration Simulator)**

## 1. 程式的功能與技術原理

傳統普通化學計算高度依賴「忽略微弱解離」或「Henderson-Hasselbalch 方程式」等近似假設，面對多質子酸（如磷酸 $\text{H}_3\text{PO}_4$）、多組分混合液或極稀溶液時會產生嚴重誤差。

本專案直接建立**無近似電荷平衡方程式（Charge Balance）**，並結合數值求根、數值微分與科學繪圖，提供以下核心功能：
1. **無近似平衡求解核心**：結合質量守恆、水的自解離（$K_w$）與電中性原理，對於任意 $n$ 質子酸計算各解離態分率 $\alpha_i$：
   $$f(\text{pH}) = 10^{-\text{pH}} - \frac{K_w}{10^{-\text{pH}}} + \sum Q_{\text{inert}} + \sum Q_{\text{acid}}(10^{-\text{pH}}) = 0$$
   透過將變數轉換為 $\text{pH}$ 並採用 `scipy.optimize.brentq` 求根，克服濃度橫跨 $10^0 \sim 10^{-14}\text{ M}$ 時的數值溢位與不收斂問題。
2. **電位滴定模擬與微分當量點自動偵測**：模擬滴定稀釋效應，計算一階導數 $\frac{dpH}{dV}$ 與二階導數 $\frac{d^2pH}{dV^2}$，自動偵測並標註當量點。
3. **物種分布圖（Alpha Plot）與緩衝容量（$\beta$）分析**：同步繪製 $\alpha_0 \sim \alpha_n$ 隨 pH 的消長與緩衝容量 $\beta = \frac{dC_b}{dpH}$。
4. **實驗數據匯入與誤差比對**：支援讀取 `.csv` 實驗數據，自動內插計算均方根誤差（RMSE）、平均絕對誤差（MAE）與最大誤差，並疊圖視覺化。

## 2. 安裝與使用方式

本專案使用 `uv` 管理 Python 虛擬環境與套件（建議 Python 3.12+）：

```bash
# 安裝相依套件
uv sync

# 執行核心求解器驗證測試（極稀強酸、弱酸、多質子酸、稀弱鹼）
uv run python test_core.py

# 執行主程式（產生磷酸滴定 2x2 儀表板與誤差分析）
uv run python main.py