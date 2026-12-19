# 口令小隊（原型）

用嘴喊口令指揮剪影小隊的獨立小原型。單一檔案 `index.html`，無外部依賴。

- 線上玩：https://xyz6693ai-jpg.github.io/kouling-squad/
- 口令：走／打／擋／退（可自訂，存在 localStorage）
- 輸入：語音辨識（Web Speech API, zh-TW, 連續＋中間結果）／只聽大聲（拍手＝打）／只用按鈕
- 鼓點 0.6 秒一拍；準＝效果×1.5；連續 4 次準＝狂熱 10 秒（攻擊×2）
- 選單有「語音測試 20 次」用來量認對率與延遲

`tools/playtest.py`：無頭 Chrome 自動對打＋橫向截圖（按鈕模式）。
