# 開發歷程紀錄 (DEVELOPMENT.md)

## 1. 題目發想與需求分析
* **背景**：結合大一計算機程式課程（NumPy、SciPy 數值方法、Matplotlib 繪圖）與普通化學酸鹼平衡實驗。
* **問題痛點**：傳統手算近似公式在多質子酸重疊解離、極稀溶液（需計入 $K_w$）時會失準，且實驗室手動尋找滴定反曲點與計算緩衝容量較耗時。
* **目標**：在 12/14 構想書階段確立四大核心功能：無近似電荷平衡求解器、導數當量點偵測、Alpha 物種分布與緩衝容量 $\beta$ 分析、真實實驗數據 `.csv` 匯入比對。

## 2. 網路與開源資源參考與改進說明
在構思初期參考了 GitHub 上的 `rnelsonchem/pHcalc` 與 `pgiraldi/titration-curve`。
* **保留與學習**：學習將酸鹼物種（`Acid`）與惰性離子（`Inert`）封裝為物件，統一回傳對電荷平衡的貢獻量。
* **自主開發與新增功能**：
  1. 捨棄直接對 $[H^+]$ 求根（易溢位），改寫為對 `pH` 使用 `scipy.optimize.brentq` 在 $[-1.5, 15.5]$ 區間內求根，確保全域收斂。
  2. 新增 `core/analysis.py` 模組：實作體積稀釋修正、一階/二階數值微分（`np.gradient`）搭配 `scipy.signal.find_peaks` 自動偵測當量點，以及緩衝容量 $\beta = dC_b / dpH$ 計算。
  3. 新增 `plotting/visualizer.py`：建立 2x2 儀表板，將滴定曲線、導數圖、Alpha 分率圖與緩衝容量整合呈現。
  4. 新增 `compare_with_lab_data`：支援 `.csv` 實驗數據讀取與 `np.interp` 內插誤差分析（RMSE、MAE、Max Error）。

## 3. 開發過程與問題排解紀錄
* **環境建置**：使用 Windows 與 `uv` 建立 `.venv` 虛擬環境，安裝 `numpy`、`scipy`、`matplotlib`、`pandas`。
* **核心驗證 (`test_core.py`)**：實作完成後以 4 個經典普化題目驗證。測試 $6.7 \times 10^{-8}\text{ M HCl}$ 時成功算出 `pH = 6.8571`，證實有正確納入水的自解離平衡；$0.10\text{ M H}_3\text{PO}_4$ 亦精確得出 `pH = 1.6326`。
* **視覺化排版修正**：首次執行 `main.py` 產生 2x2 圖表時，上排子圖的 x 軸標題（`Titrant Volume V (mL)`）與下排子圖標題發生重疊。透過將畫布尺寸由 `(13, 9)` 調整為 `(14, 10.5)`，並以 `plt.subplots_adjust(..., hspace=0.38)` 取代預設 `tight_layout`，成功解決文字重疊問題。