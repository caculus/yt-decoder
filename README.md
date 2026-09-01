# yt-decoder（已併入英聽君）

> **2026-09 起**：YouTube 匯入已內建於 [英聽君 yingtingjun](https://github.com/caculus/yingtingjun)（[PR #10](https://github.com/caculus/yingtingjun/pull/10)）。  
> 本 repo **已封存、不再維護**；請安裝最新版英聽君，在播放器使用 **匯入 ▾ → YouTube…**。

## 歷史

本 repo 為英聽君 companion 原型（M0–M3a），產出英聽君相容的 `output/*.json` 與音檔。  
獨立 CLI / `yt-decoder serve`（port 8766）最後一版程式碼見 [v0.3.0-standalone](https://github.com/caculus/yt-decoder/releases/tag/v0.3.0-standalone)。

維護入口已移至 **`yingtingjun/yt_decoder/`**（單一 repo）。

---

<details>
<summary>舊版 README（獨立 companion 時期）</summary>

**把 YouTube 英文片變成可在英聽君裡反覆解碼的私人雙語聽力教材。**

本工具是英聽君的 **獨立 companion**：貼 YouTube URL → 本機拉字幕／音訊 → 產出英聽君相容的 `{stem}.json` + 音檔。

```
YouTube URL  →  [yt-decoder]  →  uploads/*.m4a + output/*.json
                                      ↓
                              [英聽君載入播放]
```

### 狀態（封存時）

| 階段 | 內容 | 狀態 |
|------|------|------|
| M0 | 規劃 + repo 骨架 | ✅ |
| M1 | probe + caption 快徑 + 音訊 + JSON | ✅ |
| M2 | Whisper fallback、自動字幕警告 | ✅ |
| M3a | 極簡本機匯入 UI（`serve`） | ✅ |
| M3b+ | 可選低清 mp4 + preview | 未開始 |

完整規格見 [`docs/PLANNING.md`](docs/PLANNING.md)。

### 獨立用法（僅 v0.3.0-standalone）

```bash
pip install -e ".[web,ytdlp]"
yt-decoder serve   # http://127.0.0.1:8766/
yt-decoder import "https://www.youtube.com/watch?v=..."
```

</details>

## 授權

MIT（與英聽君一致）

## 相關專案

- [yingtingjun](https://github.com/caculus/yingtingjun) — Personal Real-life English Decoding 播放器與學習層（**請使用此 repo**）
