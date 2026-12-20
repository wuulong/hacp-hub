# 哈知庫（HACP Hub）

**哈知庫**是結合台灣跨部會開放資料庫（政府開放資料、金管會、農業部、內政部、經濟部、環境部、衛福部、法規資料庫）與 AI 深度推論的智慧查詢服務，提供 **LINE Bot 即時對話** 與 **HACP CLI / API** 雙通路存取。

---

## 📱 一、LINE 官方帳號「哈知庫」

### 方案與點數說明（1 點 = NT\$ 1，點數即台幣，用完再購買）
- **起始體驗（`trial`）**：新用戶加入一次性贈送 **100 點**（不限天數，可體驗包含 `/qa`、`/ai` 在內的全功能）。
- **免費版（`free`）**：點數用完後自動轉為免費版，仍可免費使用地端查詢與工作流（僅鎖定 `/qa`、`/ai`）。
- **Pro 點數包（`pro`，NT\$ 300）**：核發 **300 點**（用完再購買，不限天數），解鎖 `/qa`、`/ai` 與專屬 **`hacp_api_key`**（可接入本地終端機、Python 腳本或 AI Agent）。
- **付款與開通**：匯款至中國信託（822）`299510122221` 後，於 LINE 輸入「`/客服 已付款，帳號後五碼 XXXXX`」，管理員確認後將於 24 小時內為您開通。

### 扣點標準
| 服務類型 | 扣點 | 說明 |
| :--- | :---: | :--- |
| **直接指令 / 自然語言查詢** | **0.01 點 / 次** | `/2.x`、`/3.x`、`/4.x` 與自然語言轉譯 |
| **地端工作流** | **0.05 點 / 次** | `/G.*`（Goose）、`/A.*`（Aider） |
| **`/qa`、`/ai` 雲端 AI 推論** | **真實 Gemini 費用 × 2** | 依實際 Token 用量精算（預估 `/qa` 約 0.03～0.06 點、`/ai` 約 2.2～5.0 點） |

### 常用 LINE 指令一覽
| 指令 | 說明 |
| :--- | :--- |
| `/help` | 查看完整功能選單 |
| `/2`、`3`、`4` | 展開 GP02（開放資料/API）、GP03（各部會資料庫）、GP04（法規資料庫） |
| `/qa <問題>` | `[Pro]` 快速智慧問答（3～5 秒回覆） |
| `/ai <問題>` | `[Pro]` 深度推論分析（自動載入 Skills、跨部會查證與即時開放資料解析） |
| `/ans` | 取得背景任務執行結果（任務完成後亦會於下次回覆自動附帶） |
| `/M` | 查看個人專屬快捷指令清單 |
| `/save <名稱>` | 將最近一次 `/ai` 查詢存成個人快捷指令 `/M.x` |
| `/del M.x` | 刪除指定的個人快捷指令 |
| `/billing` | 查詢目前會員等級、到期日與累計查詢次數 |
| `/upgrade` | 查看 Pro 方案與您的專屬識別碼 |
| `/客服 <內容>` | 問題回報與聯繫管理員（系統將自動核發工單編號 `TYYMMDD-seq`，處理後透過 LINE 主動回覆並附帶 GitHub Issue 追蹤連結） |

> 💡 亦可直接輸入自然語言（例如：「幫我查普拿疼」、「採購法第10條」），系統將自動路由至對應查詢。

---

## 💻 二、HACP CLI 快速開始（Pro 會員專屬）

Pro 會員取得專屬 `hacp_api_key` 後，可於本地端直接透過 `hacp_cli.py` 呼叫 HACP Gateway：

### 1. 安裝相依套件
```bash
pip install -r requirements.txt
```

### 2. 設定環境變數
複製 `.env.example` 為 `.env` 並填入您的金鑰：
```bash
cp .env.example .env
# 編輯 .env 設定 HACP_GATEWAY_URL 與 HACP_API_KEY
```

### 3. 常用 CLI 指令
```bash
# 列出所有可用能力
python hacp_cli.py list

# 關鍵字搜尋能力與呼叫範例
python hacp_cli.py search "普拿疼"

# 查詢單一能力的分層 Schema（L1 子命令清單 / L2 指定子命令參數）
python hacp_cli.py schema gp03.med.cli
python hacp_cli.py schema gp03.med.cli search

# 執行查詢
python hacp_cli.py exec gp03.med.cli --params '{"subcommand": "search", "keyword": "普拿疼"}' --max-items 5
```
