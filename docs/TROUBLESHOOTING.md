# 疑難排解

## 合規

- 僅供**個人學習**；使用者自行確保版權與 YouTube ToS
- 本機下載；資料存於使用者目錄；不上傳
- 不繞過會員、年齡驗證、DRM
- 不提供下載後再分發或商業用途

## 時長限制

- 預設上限 **45 分鐘**（2700 秒）
- 調整：`yt-decoder import URL --max-duration 3600`

## 英聽君找不到匯入的音檔？

英聽君下拉選單掃描 **`workdir/`**，不是 `uploads/`。

yt-decoder 會寫入：

```text
{outdir}/workdir/{stem}.m4a    ← 英聽君選這個
{outdir}/output/{stem}.json
{outdir}/uploads/{stem}.m4a    ← 備份
```

## 錯誤對照表

| 錯誤 code | 原因 | 處理方式 |
|-----------|------|----------|
| `invalid_url` | 不是有效 YouTube 單片 URL | 貼 watch / youtu.be / Shorts 連結 |
| `playlist_not_supported` | 播放清單 URL | 改貼單支影片 |
| `live_stream` | 直播中 | 直播結束後再試 |
| `too_long` | 超過 `--max-duration` | 換較短影片或調高上限 |
| `no_caption` | `--mode caption` 但無英文字幕 | 改用 `--mode auto` 或 `whisper` |
| `geo_blocked` | 地區限制 | 無法處理 |
| `login_required` | 需登入／年齡驗證 | 不支援 Cookie 繞過 |
| `unavailable` | 影片下架或 yt-dlp 失效 | 更新 yt-dlp；見下方 |
| `ytdlp_missing` | 未安裝 yt-dlp | `pip install "yt-dlp>=2025.10.14"` 或 `brew install yt-dlp` |
| `no_audio` | 找不到可下載音訊 | 確認 ffmpeg 可用 |

## yt-dlp / YouTube 常見問題

### `The page needs to be reloaded`

YouTube 預設 web client 常失效。yt-decoder 已內建 `player_client=android`。

若仍失敗：

```bash
pip install -U "yt-dlp>=2025.10.14"
```

### ffmpeg not found

音訊抽取需要 ffmpeg。可：

- `brew install ffmpeg`
- 或讓 yt-decoder 自動使用英聽君 bundled：`~/Downloads/yingtingjun/bin/ffmpeg`
- 或設定 `YTJ_FFMPEG=/path/to/ffmpeg`

## Whisper fallback（M2）

無英文字幕時，`--mode auto` 會呼叫英聽君 `transcribe.py`（較慢，需已安裝英聽君 venv 與模型）。

```bash
export YT_DECODER_YINGTINGJUN=~/Downloads/yingtingjun
yt-decoder import "URL" --mode whisper
```

或：

```bash
yt-decoder import "URL" --yingtingjun ~/Downloads/yingtingjun
```

## 自動字幕品質

自動字幕（`kind: auto`）匯入時 stderr 會顯示 `[warn]`。可在英聽君內用**局部重辨**修正錯句。

## 環境變數

| 變數 | 說明 |
|------|------|
| `YT_DECODER_YINGTINGJUN` | 英聽君 repo 路徑 |
| `YTJ_MODELS_DIR` | Whisper / NLLB 模型快取 |
| `YTJ_FFMPEG` / `YT_DECODER_FFMPEG` | ffmpeg 目錄或執行檔 |
