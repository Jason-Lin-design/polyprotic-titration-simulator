# AI 協作使用宣告 (AI_USAGE.md)

本專案在構思、架構設計、程式實作與除錯過程中，使用 **Gemini** 作為協作工具，以下紀錄主要對話與協作內容：

1. **專題發想與構想書撰寫**
   * **使用方式**：提供課程 Term Project 要求，請 AI 協助發想結合化學工程與普通化學的 Python 專題方向。
   * **結果**：選定「通用型多質子酸鹼平衡與電位滴定全自動模擬分析系統」，並整理出 12/14 繳交之一頁式構想書架構與相關 GitHub 開源參考（`pHcalc` 等）。

2. **專案架構規劃與數學模型確認**
   * **使用方式**：討論如何將多質子酸的電荷平衡方程式轉化為可穩定收斂的數值求根問題。
   * **結果**：規劃出 `core/`（`species.py`、`solver.py`、`analysis.py`）、`plotting/`（`visualizer.py`）、`data/` 的模組化架構，並採用對數 Domain（`pH`）搭配 `scipy.optimize.brentq` 實作求解核心。

3. **核心程式碼實作與測試驗證**
   * **使用方式**：請 AI 協助生成 `species.py`、`solver.py`、`analysis.py` 與 `visualizer.py` 初稿，並由開發者在本地端以 `uv` 環境執行 `test_core.py` 驗證數值精確度（極稀強酸、弱酸、磷酸、稀弱鹼）。

4. **圖表排版除錯**
   * **使用方式**：執行 `main.py` 後發現 2x2 子圖的 x 軸標籤與下圖標題重疊，將截圖提供給 AI 協助診斷。
   * **結果**：調整 `figsize` 並改用 `plt.subplots_adjust(hspace=0.38)` 改善版面間距。

5. **實驗數據比對與文件整理**
   * **使用方式**：請 AI 協助補上 `.csv` 數據內插誤差計算函式（RMSE、MAE、Max Error），並整理 `README.md`、`DEVELOPMENT.md` 與本文件 `AI_USAGE.md` 的 Markdown 架構。