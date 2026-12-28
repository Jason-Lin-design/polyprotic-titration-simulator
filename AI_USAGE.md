# AI 工具使用紀錄 (AI_USAGE.md)

本專案開發過程中使用 **Gemini** 作為協作輔助工具，協助專題發想、架構規劃、程式除錯與文件結構整理。以下紀錄重要對話內容及後續的驗證與修改方式。

## 1. AI 使用紀錄與重要對話

| 開發階段 | 使用工具 | 對話主題與用途 |
| :--- | :--- | :--- |
| 專題構思 | Gemini | 提供課程 Term Project 要求，討論結合化工與普通化學的題目方向，選定多質子酸鹼滴定模擬器並整理一頁式構想書與 GitHub 參考專案（`pHcalc`）。 |
| 架構與數學模型 | Gemini | 討論如何避免 $[H^+]$ 跨數量級導致求根不收斂，決定將模組拆分為 `core/`、`plotting/`、`data/`，並採用 `pH` 對數域搭配 `scipy.optimize.brentq`。 |
| 程式實作與測試 | Gemini | 協助產出 `species.py`、`solver.py`、`analysis.py`、`visualizer.py` 與 `main.py` 程式框架，以及 CSV 內插誤差比對函式 `compare_with_lab_data()`。 |
| 視覺化與 Git 除錯 | Gemini | 協助診斷 2x2 圖表文字重疊截圖（改用 `figsize=(14, 10.5)` 與 `hspace=0.38`），以及排解 Windows Git `PATH` 與 `src refspec main does not match any` 推送錯誤。 |

## 2. AI 輔助內容之採用、修改與驗證

1. **核心數值求解驗證**：針對 AI 協助撰寫的 `core/species.py` 與 `core/solver.py`，本人獨立於本地 `uv` 環境撰寫並執行 `test_core.py`，以 4 個已知解析解/標準答案的普化題目驗證：
   * 極稀強酸 $6.7 \times 10^{-8}\text{ M HCl}$ 得出 `pH = 6.8571`（確認有正確計入 $K_w$）。
   * $0.10\text{ M CH}_3\text{COOH}$ 得出 `pH = 2.8829`、$0.10\text{ M H}_3\text{PO}_4$ 得出 `pH = 1.6326`。
2. **圖表排版修正與人工檢查**：初次執行 AI 提供的 `visualizer.py` 後，透過實際檢視輸出圖片發現上下子圖標題重疊；經回報截圖並手動調整 `figsize` 與 `plt.subplots_adjust(hspace=0.38)` 後重新執行確認排版清晰。
3. **文件內容與真實數據整合**：依據課程最新評分標準，手動補齊 `README.md` 的方程式變數定義與模組理論對應表，並確認 `main.py` 正確串接 `data/sample_lab.csv` 完成誤差分析與 GitHub 上傳。