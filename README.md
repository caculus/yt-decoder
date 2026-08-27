# yt-decoder

**把 YouTube 英文片變成可在 [英聽君（Yingtingjun）](https://github.com/caculus/yingtingjun) 裡反複解碼的私人雙語聽力教材。**

本工具是英聽君的 **獨立 companion**：貼 YouTube URL → 本機拉字幕／音訊 → 產出英聽君相容的 `{stem}.json` + 音檔；光棒、筆記、詞典、局部重辨等進階學習仍由英聽君負責。

```
YouTube URL  →  [yt-decoder]  →  uploads/*.m4a + output/*.json
                                      ↓
                              [英聽君載入播放]
```

## 狀態

| 階段 | 內容 | 狀態 |
|------|------|------|
| M0 | 規劃 + repo 骨架 | ✅ 完成 |
| M1 | probe + caption 快徑 + 音訊 + JSON | ✅ 完成 |
| M2 | Whisper fallback、自動字幕警告 | ✅ 完成 |
| M3a | 極簡本機匯入 UI（`serve`） | ✅ 完成 |
| M3b+ | 可選低清 mp4 + preview | 未開始 |

完整規格見 [`docs/PLANNING.md`](docs/PLANNING.md)。

## 需求

- Python 3.9+
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)（M1 起必需；請自行安裝 `brew install yt-dlp` 或 `pip install yt-dlp`）
- [ffmpeg](https://ffmpeg.org/)（音訊轉檔；英聽君環境通常已有）
- 英聽君 venv（M2 起 Whisper fallback / 翻譯 subprocess 用；M1 可用 `--skip-translate`）

## 安裝（開發）

```bash
cd yt-decoder
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev,ytdlp,web]"
```

## 用法

### 極簡本機 UI（提案 A）

```bash
pip install -e ".[web,ytdlp]"
yt-decoder serve
# → http://127.0.0.1:8766/
```

單頁：貼 URL、選 mode、可略過翻譯 → 看進度 → 完成後依文字提示到英聽君載入。  
預設寫入 `~/Documents/Yingtingjun/data`；`--no-open` 可不要自動開瀏覽器。

### CLI

```bash
# 探測影片 metadata 與字幕軌
yt-decoder probe "https://www.youtube.com/watch?v=..."

# 匯入至英聽君 data 目錄
yt-decoder import "https://www.youtube.com/watch?v=..." \
  --outdir ~/Documents/Yingtingjun/data
```

匯入成功後，開啟英聽君 → 選擇對應音檔即可載入雙語文稿。

### 常用選項

| 選項 | 預設 | 說明 |
|------|------|------|
| `--outdir` | `~/Documents/Yingtingjun/data` | 輸出根目錄 |
| `--mode` | `auto` | `auto` \| `caption` \| `whisper` |
| `--caption` | `manual_first` | 字幕偏好 |
| `--skip-translate` | false | 略過繁中翻譯（調試用） |
| `--max-duration` | 2700 | 時長上限（秒，預設 45 分鐘） |
| `--yingtingjun` | （env） | 英聽君 repo 路徑（Whisper / 翻譯） |

### 模式说明

| `--mode` | 行为 |
|----------|------|
| `auto` | 有英文字幕 → caption 快径；无字幕 → Whisper fallback |
| `caption` | 仅字幕；无字幕则报错 |
| `whisper` | 强制 Whisper（忽略字幕） |

无字幕时 Whisper 需已安装英听君：`--yingtingjun ~/Downloads/yingtingjun`

疑难排解见 [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md)。

## 輸出布局

寫入 `{outdir}/`：

```text
workdir/{stem}.m4a           # caption 路徑；英聽君下拉選單掃描此目錄
workdir/{stem}.work.wav      # whisper 路徑（勿與同 stem 的 .m4a 並存）
uploads/{stem}.m4a           # 原始音訊備份
output/{stem}.json           # 必須；雙語 turns
output/{stem}.caption.vtt    # 可選；debug
output/{stem}.source.json    # 可選；完整 probe
```

`stem` 命名：`{sanitized_title}-{video_id}`（最長 80 字元）。

## 環境變數

| 變數 | 說明 |
|------|------|
| `YT_DECODER_YINGTINGJUN` | 英聽君 repo 路徑（Whisper fallback / 翻譯 subprocess） |
| `YTJ_MODELS_DIR` | 與英聽君共用模型快取（翻譯時） |

## 開發

```bash
pytest
```

## 合規

- 僅供**個人學習**；使用者自行確保版權與平台 ToS
- 本機下載；資料存於使用者目錄；不上傳
- 不繞過會員、年齡驗證、DRM
- 不提供下載後再分發或商業用途

## 授權

MIT（與英聽君一致）

## 相關專案

- [yingtingjun](https://github.com/caculus/yingtingjun) — Personal Real-life English Decoding 播放器與學習層
