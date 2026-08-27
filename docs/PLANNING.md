# YouTube Companion — 完整規劃（PLANNING）

> 獨立 spin-off 專案，**不修改** [yingtingjun](https://github.com/caculus/yingtingjun)。  
> 整合方式：產出英聽君相容的 `output/{stem}.json` + `uploads/` 音訊。

---

## 1. 產品定位

### 1.1 一句話

**把 YouTube 英文片變成可在英聽君裡反覆解碼的私人雙語聽力教材。**

### 1.2 與英聽君分工

| 本工具（yt-decoder） | 英聽君（yingtingjun） |
|---------------------|----------------------|
| 貼 YouTube URL | 匯入真實錄音 |
| probe、拉字幕、抽音訊 | Whisper 全片轉寫、話者 diarization |
| 字幕 → 雙語 turns（快徑） | 詞級光棒、筆記、詞典 |
| 無字幕 → 呼叫 Whisper（慢徑） | 局部重辨 UI |
| （M3）可選低清影片預覽 | 主播放器與學習工作流 |

### 1.3 與 Language Reactor 的關係

Language Reactor = 瀏覽器擴充，在 Netflix/YouTube **頁面內**雙語字幕 + 查詞。

本工具 **不做** 瀏覽器 overlay；路線是：

- **本機** subtitle / ASR pipeline
- **匯出** 到英听君做深度跟讀與筆記
- **賣點**：局部重辨修正爛自動字幕、完全 local-first、與「真實錄音解碼」同一套學習器

### 1.4 刻意不做

- 播放清單批量、頻道訂閱、推薦庫
- 會員／登入 Cookie 繞過
- 雲端片庫、社群分享片單
- 修改或依賴英聽君 `serve_player.py` 原始碼（僅檔案契約）

---

## 2. 技術方案：規劃二（字幕優先 + 可選影片）

### 2.1 雙路徑

```
URL
 ├─ 有 en 字幕（manual 優先）─→ 下載 VTT → 解析 turns → NLLB 翻譯 → 寫 JSON
 │                              └→ 仍下載音訊（供 seek / 英聽君播放）
 └─ 無 en 字幕 ─→ yt-dlp 抽音訊 → Whisper（同英聽君 transcribe）→ 寫 JSON
```

### 2.2 分階段交付

| 階段 | 交付物 |
|------|--------|
| **M1** | CLI：`import URL` → caption 快徑 + 音訊 + JSON；無 Web 播放器 |
| **M2** | Whisper fallback、自動字幕品質警告、`retranscribe-range` 契約、yt-dlp 打包 |
| **M3a** | 提案 A 極簡本機單頁（`yt-decoder serve`）：匯入 + 進度；**不做**頁內播放／筆記 |
| **M3b+** | 可選 360p mp4、簡易 preview（延後） |

---

## 3. 架構

```mermaid
flowchart TB
    CLI["cli.py import / probe"]
    Probe["probe.py — yt-dlp --dump-json"]
    Cap["captions.py — VTT/json3 → turns"]
    Fetch["fetch.py — audio / optional video"]
    Trans["whisper path — subprocess transcribe.py"]
    Export["export.py — yingtingjun JSON"]
    Out["~/Documents/Yingtingjun/data/"]

    CLI --> Probe
    Probe -->|caption| Cap --> Export
    Probe -->|no caption| Fetch --> Trans --> Export
    Cap --> Fetch
    Fetch --> Export
    Export --> Out
```

### 3.1 模組職責

| 模組 | 職責 |
|------|------|
| `probe.py` | URL 正規化、`video_id`、title、duration、字幕軌列表、拒絕 playlist/live |
| `captions.py` | 下載／解析 VTT、清理 HTML、合併過短 cue、→ `list[turn]` |
| `fetch.py` | yt-dlp 抽音訊（m4a/wav）；M3 低清 mp4 |
| `export.py` | `write_outputs` 相容 JSON + sidecar metadata |
| `translate.py` | 逐 turn 繁中（NLLB 或呼叫英聽君 `translate_en_to_zh`） |
| `cli.py` | `probe`、`import`、`export` 子命令 |

### 3.2 依賴

| 依賴 | 用途 |
|------|------|
| `yt-dlp` | metadata、字幕、音訊、影片 |
| `ffmpeg` | 轉檔（可選；英聽君已假設使用者環境或有 bundled） |
| NLLB / 英聽君 venv | 翻譯（M1 可 `--skip-translate` 先驗證管線） |

**不** 把 MLX Whisper / faster-whisper **打進本 package**；Whisper fallback 建議 **subprocess 英聽君 `transcribe.py`**，避免雙份模型。

---

## 4. EXPORT_FORMAT（英聽君相容契約）

### 4.1 主檔 `output/{stem}.json`

對齊 yingtingjun `transcribe.write_outputs()`：

```json
{
  "language": "en",
  "bilingual": true,
  "text": "全文拼接 …",
  "turns": [
    {
      "speaker": "SPEAKER_01",
      "start": 0.0,
      "end": 2.02,
      "text": "English sentence.",
      "text_zh": "中文翻譯。",
      "words": []
    }
  ]
}
```

**Caption 路徑**：`speaker` 固定 `SPEAKER_01`；`words` 通常 `[]`（播放器會句級 fallback）。  
**Whisper 路徑**：與英聽君原生輸出一致（含 `words[]`、多 speaker）。

### 4.2 建議擴充（top-level，英聽君會忽略未知欄位）

```json
{
  "source": {
    "type": "youtube_caption | youtube_whisper",
    "url": "https://www.youtube.com/watch?v=...",
    "video_id": "xxxxxxxxxxx",
    "title": "Video title",
    "duration_sec": 842.5,
    "caption": {
      "kind": "manual | auto",
      "format": "vtt | json3"
    },
    "tool": "yt-decoder",
    "tool_version": "0.1.0",
    "imported_at": "2026-08-27T00:00:00+12:00"
  }
}
```

### 4.3 檔案布局（寫入英聽君 data 目錄）

```text
{data}/
├── workdir/{stem}.m4a          # 必須；英聽君下拉選單來源
├── uploads/{stem}.m4a          # 備份；原始音訊
├── output/{stem}.json          # 必須
├── output/{stem}.caption.vtt   # 可選；debug／重解析
├── output/{stem}.source.json   # 可選；完整 probe
└── uploads/{stem}.mp4          # M3 可選
```

**stem 命名**：`{sanitized_title}-{video_id}`，長度上限建議 80 字元。

### 4.4 英聽君載入方式

1. 本工具 `--outdir ~/Documents/Yingtingjun/data`（或平台等價路徑）
2. 使用者開啟英聽君 → 下拉選單選 `{stem}.m4a` → 載入  
3. 若英聽君已有同 stem 的 `output/{stem}.json`，應自動配對（現有 `find_transcript_for_stem` 行為）

**M1 不必改英聽君**；若配對失敗再評估 PR。

---

## 5. CLI / API 設計（第一版 CLI 為主）

### 5.1 `yt-decoder probe <url>`

輸出 JSON（stdout）：

```json
{
  "ok": true,
  "video_id": "abc123",
  "title": "...",
  "duration_sec": 600,
  "caption_tracks": [
    { "lang": "en", "kind": "manual", "name": "English" },
    { "lang": "en", "kind": "auto", "name": "English (auto-generated)" }
  ],
  "recommended": "manual_en",
  "within_limit": true,
  "max_duration_sec": 2700
}
```

錯誤：`invalid_url` | `unavailable` | `geo_blocked` | `login_required` | `live_stream` | `playlist_not_supported` | `too_long`

### 5.2 `yt-decoder import <url> [options]`

| 選項 | 預設 | 說明 |
|------|------|------|
| `--outdir` | 英聽君 data 或 `./out` | 輸出根目錄 |
| `--mode` | `auto` | `auto` \| `caption` \| `whisper` |
| `--caption` | `manual_first` | `manual_first` \| `auto_ok` \| `manual_only` |
| `--skip-translate` | false | M1 調試 |
| `--download-video` | false | M3 |
| `--max-duration` | 2700 | 秒 |

進度：stderr 階段 log（`probe` → `caption` → `audio` → `translate` → `write`）。

### 5.3 未來可選：極簡 Web UI

非 M1 必要；若做，localhost 單頁 + 上述 CLI 邏輯，**仍不** 複製英聽君播放器。

---

## 6. Caption 解析細節

### 6.1 VTT 清理

- 移除 `<c>`, `<00:00:00.000>`, `&nbsp;` 等
- 合併 &lt; 0.3s 的 cue
- 合併連續重複行（auto caption 常見）
- 標點：可 port 英聽君 `ensure_sentence_punctuation`

### 6.2 詞級光棒

| 方案 | 階段 | 說明 |
|------|------|------|
| A. 無 `words[]`，句級 | **M1** | 英聽君 `buildKaraoke` 已支援 |
| B. cue 內均分假詞級 | M2+ | 體感好但常偏移 |
| C. json3 詞級 | M2+ | 不穩定 |
| D. 局部 Whisper 對齊 | M2+ | 與重辨結合 |

**M1 採 A**；UI 上由英聽君顯示來源為字幕即可。

### 6.3 翻譯

- 复用邏輯：英聽君 `translate_en_to_zh()` / `translate_turns()`
- 實作選項：
  - **A**：subprocess 英聽君 venv 的 Python `-c "from transcribe import translate_turns"`
  - **B**：本 repo 輕量依賴 transformers + 同模型路徑 `YTJ_MODELS_DIR`
- 自動字幕髒 → 翻譯更差；M2 標警告，必要時英聽君內重辨後重翻

---

## 7. Whisper fallback

觸發：`--mode whisper` 或 `auto` 且無 en 字幕軌。

```bash
# 概念
yt-dlp -x --audio-format m4a -o uploads/{stem}.%(ext)s URL
python /path/to/yingtingjun/transcribe.py uploads/{stem}.m4a \
  --outdir output/ --workdir uploads/ ...
```

**環境**：文件說明需已安裝英聽君或開發 venv；`YT_DECODER_YINGTINGJUN=/path` 設定。

---

## 8. 里程碑與 Issue 清單

### M0 — 規劃與骨架

- [x] HANDOFF.md
- [x] docs/PLANNING.md
- [x] README.md（對外）
- [x] pyproject.toml + package 目錄
- [x] `.gitignore`（含 HANDOFF 可選）
- [x] git init + GitHub remote（待決）

### M1 — Caption 快徑（無影片）

- [x] `probe.py` + URL 單元測試
- [x] `captions.py` + VTT fixtures
- [x] `fetch.py` 音訊
- [x] `export.py` → 英聽君 JSON
- [x] `cli.py import` / `probe`
- [x] 整合測試：manual en 片（mock yt-dlp）
- [ ] 手動 smoke：寫入英聽君 data → 英聽君可載入播放

### M2 — 品質與 fallback

- [x] Whisper fallback（subprocess transcribe.py）
- [x] 自動字幕 heuristics + stderr 警告
- [x] 文件：合規、時長限制、失敗對照表（`docs/TROUBLESHOOTING.md`）
- [x] yt-dlp pin + 安裝說明（brew / pip /  bundled）
- [x] `--yingtingjun` 路徑設定

### M3 — 極簡 UI + 可選影片

#### M3a — 提案 A（極簡本機單頁）✅ 決策 2026-08-27

- [x] `yt-decoder serve`（預設 port **8766**，避開英聽君 8765）
- [x] 單頁：URL + mode + skip-translate；outdir 固定預設
- [x] SSE 匯入進度；同時僅一個 job
- [x] 完成後**文字提示**開英聽君（不自動開英聽君、不做頁內播放）
- [x] 依賴：`starlette` + `uvicorn`
- [x] **不做**：影片下載、頁內 preview、片庫、筆記／詞典／重辨

#### M3b+ — 可選影片（延後）

- [ ] `--download-video` 低清 mp4
- [ ] 簡易 preview（`<video>` + 文稿）
- [ ] 音畫同步策略（單一 master 媒體元素）

---

## 9. 錯誤處理對照表

| 情況 | 使用者訊息方向 |
|------|----------------|
| 地區限制 | 此影片在你所在地區無法取得 |
| 年齡／需登入 | 需登入或年齡驗證的影片不支援 |
| 播放清單 | 請貼單支影片連結，不支援播放清單 |
| 直播 | 直播結束後再試，或不支援 |
| 超過時長 | 超過 N 分鐘上限 |
| 無音軌 | 找不到可下載的音訊 |
| yt-dlp 過期 | 請更新 yt-dlp / yt-decoder |
| 非英文內容 | 未偵測到英文字幕／語音 |

---

## 10. 風險與緩解

| 風險 | 嚴重度 | 緩解 |
|------|--------|------|
| yt-dlp 突然失效 | 高 | pin 版本；快速發版；probe 先行 |
| 自動字幕差 → 用戶以為工具 bug | 高 | 標「自動字幕」；英聽君內重辨 |
| 無詞級光棒體感弱 | 中 | 句級 + 重辨賣點；M2+ json3 |
| 與 LR 功能差距 | 中 | 定位 companion + 英聽君深度學習 |
| YouTube ToS | 中 | 個人學習、本機、使用者責任文案 |
| 長片 Whisper 很慢 | 中 | 時長上限；caption 快徑優先 |
| 雙 repo 維護成本 | 中 | 嚴守 JSON 契約；Whisper 不重複打包 |

---

## 11. 合規文案（須進 README / docs）

- 僅供**個人學習**；使用者自行確保版權與平台 ToS
- 本機下載；資料存於使用者目錄；不上傳
- 不繞過會員、年齡、DRM
- 不提供下載後再分发、商業用途

---

## 12. 待決策（開工前拍板）

| # | 問題 | 建議默認 |
|---|------|----------|
| 1 | 產品／repo 名 | `yt-decoder` 工作名 |
| 2 | 時長上限 | 45 分鐘 |
| 3 | 播放清單 | 拒絕 |
| 4 | Cookie 登入 | 不做 |
| 5 | M1 界面 | CLI only |
| 6 | 翻譯 | 呼叫英聽君 transcribe 模組 |
| 7 | 預設 outdir | `~/Documents/Yingtingjun/data`（可偵測） |
| 8 | M3 預設下載影片 | false |
| 9 | 授權 | MIT（與英聽君一致） |
| 10 | 是否 commit HANDOFF | 否，僅本機 |

---

## 13. 測試策略

### 單元

- URL 解析：`watch` / `youtu.be` / `shorts` / playlist（拒絕）
- VTT parser fixtures（manual / auto / HTML 髒）
- stem sanitize、JSON schema

### 整合（mock yt-dlp）

- probe → import caption → JSON 形狀
- fallback 分支選擇

### 人工 smoke 片

| 片型 | 驗什么 |
|------|--------|
| TED（manual en） | 快徑 |
| vlog（auto en） | 警告 |
| 無字幕 | whisper fallback |
| &gt; 上限 | 拒絕 |

---

## 14. 歷史：三案簡表（為何選二且獨立）

| 規劃 | 摘要 | 結果 |
|------|------|------|
| 一 | 只抽音訊，最小改動 | 未選（併入英聽君已放棄） |
| **二** | 字幕優先 + 可選影片 | **技術方案** |
| 三 | 定位守門 + 文案 | 英聽君敘事保留；YouTube 拆 spin-off |

**2026-08-27 決策**：規劃二能力放在 **本 repo**；英聽君維持 real-life decoding，零 YouTube 依賴。

---

## 15. 參考

- 英聽君：`/Users/linshuwei/Downloads/yingtingjun`
- JSON 範例：`yingtingjun/output/school-conversation.json`
- 寫入邏輯：`yingtingjun/transcribe.py` → `write_outputs()`
- 播放器 fallback：`yingtingjun/player/index.html` → `splitTurnsMaxSentences`, `buildKaraoke`
