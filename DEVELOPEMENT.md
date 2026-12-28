# 開發歷程紀錄 (DEVELOPMENT.md)

## 1. 開發歷程與問題解決

### 1.1 專案規劃與環境建置
* **開發動機**：結合大一計算機程式課程（NumPy、SciPy 數值方法、Matplotlib 視覺化）與普通化學酸鹼平衡實驗，解決手算近似公式在多質子酸與極稀溶液中的誤差問題。
* **環境設定**：於 Windows 上使用 `uv` 建立 `.venv` 虛擬環境，安裝 `numpy`、`scipy`、`matplotlib`、`pandas`，並將專案拆分為 `core/`、`plotting/`、`data/` 三個獨立模組以利維護與測試。

### 1.2 開發過程遭遇的困難與解決方法
1. **問題一：氫離子濃度跨越 14 個數量級導致求根不穩定**
   * *原因分析*：直接對 $h = [\text{H}^+]$ 求根時，數值可能橫跨 $10^0 \sim 10^{-14}\text{ M}$，傳統牛頓法極易因初始猜測值偏差而發散或出現負濃度。
   * *解決方法*：改以 $\text{pH}$ 作為求解變數（$h = 10^{-\text{pH}}$），將搜尋區間限縮在物理合理的 $[-1.5, 15.5]$，並選用保證收斂的 **Brent 求根法（`scipy.optimize.brentq`）**，容許誤差設為 `1e-12`。
2. **問題二：滴定稀釋計算時汙染原始物種物件狀態**
   * *原因分析*：在迴圈內逐步增加滴定劑體積 $V$ 時，若直接修改 `sp.conc`，會導致下一次迭代的初始濃度錯誤。
   * *解決方法*：在 `simulate_titration()` 內使用 `copy.deepcopy(sp)` 複製物種物件後再乘以稀釋因子 $V_0 / (V_0 + V)$。
3. **問題三：2x2 儀表板圖表文字重疊**
   * *現象*：首次繪製 `h3po4_titration_result.png` 時，上排子圖的 x 軸標籤 `Titrant Volume V (mL)` 與下排子圖標題發生重疊。
   * *解決方法*：將畫布尺寸由 `(13, 9)` 放大至 `(14, 10.5)`，並改用 `plt.subplots_adjust(..., hspace=0.38)` 取代預設 `tight_layout()`，拉開上下排子圖間距。
4. **問題四：Windows 終端機無法辨識 `git` 指令與推送錯誤**
   * *現象*：安裝 Git 後 VS Code 終端機尚未載入新環境變數，且首次 `git push -u origin main` 出現 `src refspec main does not match any`。
   * *解決方法*：重啟 VS Code 重新載入 `PATH`，並先執行 `git add .`、`git commit` 建立提交紀錄後，以 `git branch -M main` 統一分支名稱完成推送。

---

## 2. 原創貢獻與功能增強

本專案參考了 GitHub 開源專案 [`rnelsonchem/pHcalc`](https://github.com/rnelsonchem/pHcalc) 與 [`pgiraldi/titration-curve`](https://github.com/pgiraldi/titration-curve)，以下具體說明參考範圍與自行開發的新功能：

* **參考的部分**：
  * 借鏡 `pHcalc` 將酸鹼物種（`Acid`）與惰性離子（`Inert`）封裝為類別，統一回傳對電荷平衡的貢獻量，而非把所有方程式寫死在單一函式中。
* **自行開發、改善與新增的功能**：
  1. **對數域 Brent 求根核心（`core/solver.py`）**：完全重新撰寫電荷平衡求解器，改用 `pH` 對數域搭配 `scipy.optimize.brentq`，提升極稀溶液與多質子酸系統的收斂穩定度。
  2. **自動化滴定微分與當量點偵測模組（`core/analysis.py`）**：`pHcalc` 本身僅支援單點 pH 計算；本專案新增完整的滴定模擬迴圈、一階/二階數值微分（`np.gradient`）與 `scipy.signal.find_peaks` 演算法，模擬實驗室自動滴定儀尋找當量點。
  3. **緩衝容量 $\beta$ 分析功能（`core/analysis.py`）**：自行實作 $\beta = |dC_b / d\text{pH}|$ 計算模組，可量化評估任意多質子酸配方在不同 pH 區間的緩衝能力。
  4. **CSV 實驗數據匯入與誤差分析（`core/analysis.py`）**：新增 `compare_with_lab_data()`，可讀取普化實驗室 `.csv` 紀錄，透過 `np.interp` 內插比對並輸出 RMSE、MAE 與最大誤差。
  5. **2x2 整合式科學儀表板（`plotting/visualizer.py`）**：整合滴定曲線（含實驗數據疊圖）、雙 Y 軸一/二階導數圖、Alpha 物種分率分布圖與緩衝容量填充曲線，並自動標註 $pK_a$ 輔助線與當量點座標。