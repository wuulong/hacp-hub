# HACP 有效使用範例集 (Verified Examples)

本文件收錄經過實測確認可正常回傳真實資料的 **LINE Bot 指令** 與 **HACP CLI (`hacp_cli.py`)** 使用範例，依選單結構（[hacp_menu.yaml](hacp_menu.yaml)）分類整理。

---

## 🌐 GP02：開放資料與開放 API

### `2.1` 開放資料集搜尋 (`gp02.opendata.search`)
- **LINE Bot**：`/2.1 空氣品質`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp02.opendata.search -p '{"keyword": "空氣品質"}'
  ```
- **查詢說明**：搜尋政府資料開放平台（data.gov.tw）靜態資料集。

---

## 🏛️ GP03：台灣政府開放資料庫

### `3.1` 政府機關名錄查詢 (`gp03.govdb.search`)
- **LINE Bot**：`/3.1.1 行政院`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.govdb.search -p '{"keyword": "行政院"}'
  ```

### `3.2` 金融機構與公司查詢 (`gp03.fsc.search`)
- **LINE Bot**：`/3.2.1 富邦`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.fsc.search -p '{"keyword": "富邦"}'
  ```

### `3.3` 農業產銷與食安溯源 (農業部)

#### `3.3.1` 農產品批發菜價與行情查詢 (`gp03.agro.search`)
- **LINE Bot**：`/3.3.1 甘藍`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.agro.search -p '{"keyword": "甘藍"}'
  ```
- **查詢說明**：查詢蔬菜、水果、漁產批發市場交易均價與交易量（如 `甘藍`、`香蕉`、`草莓`）。

#### `3.3.2` 農藥殘留與用藥安全查詢 (`gp03.agro.pesticide`)
- **LINE Bot**：`/3.3.2 陶斯松`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.agro.pesticide -p '{"keyword": "陶斯松"}'
  ```
- **查詢說明**：查詢核准農藥許可證（劑型、濃度、廠商、有效/廢止狀態）與農藥殘留抽驗紀錄。請輸入**農藥成分或藥劑名稱**（如 `陶斯松`、`蘇力菌`）。

#### `3.3.3` 有機農產品認證查詢 (`gp03.agro.organic`)
- **LINE Bot**：`/3.3.3 硫酸銨`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.agro.organic -p '{"keyword": "硫酸銨"}'
  ```
- **查詢說明**：查詢有機農業資材名冊（年度、數量、產值）。請輸入**資材或肥料名稱**（如 `硫酸銨`）。

### `3.4` 行政區與地名標準化 (`gp03.moi.search`)
- **LINE Bot**：`/3.4.1 新竹市`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.moi.search -p '{"keyword": "新竹市"}'
  ```

### `3.5` 企業與能源資料 (`gp03.moea.search`)
- **LINE Bot**：`/3.5.1 台電`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.moea.search -p '{"keyword": "台電"}'
  ```

### `3.6` 環境監測與噪音測站 (`gp03.moenv.search`)
- **LINE Bot**：`/3.6.1 臺北`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.moenv.search -p '{"keyword": "臺北"}'
  ```

### `3.7` 藥品許可證與成分查詢 (`gp03.med.search`)
- **LINE Bot**：`/3.7.1 普拿疼`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp03.med.search -p '{"keyword": "普拿疼"}'
  ```

---

## ⚖️ GP04：法規與實務見解

### `4.1` 法條關鍵字搜尋 (`gp04.lawdb.search`)
- **LINE Bot**：`/4.1 政府採購法`
- **HACP CLI**：
  ```bash
  python hacp_cli.py exec gp04.lawdb.search -p '{"keyword": "政府採購法"}'
  ```

---

## 🤖 進階 AI 智慧問答（LINE Bot 專屬）

- **快速問答 (`/qa` 或 `/q`)**：`/q 查富邦`
- **深度推論 (`/ai`)**：`/ai 翡翠水庫目前水位`
- **取得背景任務結果 (`/ans` 或 `/r`)**：`/r`
