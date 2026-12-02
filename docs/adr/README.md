# 架構決策紀錄 ADR

每一個難以反悔、或會影響多個模組的決策，都用一份簡短的 ADR 記錄「當時的背景、決定了什麼、為什麼、代價是什麼」。

| # | 標題 | 狀態 |
|---|---|---|
| [0001](0001-python-first-prototype.md) | 以 Python 撰寫原型，核心零外部相依 | 已採用 |
| [0002](0002-double-buffered-signal-bus.md) | 模組只透過雙緩衝訊號匯流排溝通 | 已採用 |
| [0003](0003-multi-rate-fixed-step-scheduling.md) | 固定步長、多速率排程 | 已採用 |
| [0004](0004-explicit-module-state.md) | 模組必須明確宣告可變狀態 | 已採用 |
| [0005](0005-read-only-observation-logged-intervention.md) | 觀察只讀，干預經由引擎並被記錄 | 已採用 |
| [0006](0006-declarative-parameter-and-signal-specs.md) | 參數與訊號的宣告式規格 | 已採用 |
| [0007](0007-probabilistic-action-selection.md) | 機率式行動選擇：效用、softmax 與以速率表示的切換 | 已採用 |
| [0008](0008-toml-scenario-files.md) | 以 TOML 情境檔描述實驗 | 已採用 |
| [0009](0009-persisted-snapshots-and-replay.md) | 快照存檔、重播驗證與選用的視覺化相依 | 已採用 |
| [0010](0010-world-sources-external-generators.md) | 世界來源：手工情境，或外部產生器的 TOML | 已採用 |
| [0011](0011-external-physiology-engines-deferred.md) | 外部生理引擎：評估完成，暫不整合（保留 oracle 路線） | 已採用 |
| [0012](0012-native-core-not-needed-yet.md) | 原生核心：量測後決定暫不需要（1741× 實時） | 已採用 |
| [0013](0013-subsystem-focus-track.md) | 軌道調整：身心子系統深化為主軸，沿生物組織尺度逐步扎根 | 已採用 |
| [0014](0014-modular-primary-through-phase5.md) | 模組化維持主架構至 Phase 5；預測編碼由內感受介面滲透 | 已採用 |
| [0015](0015-phase6-gate-review.md) | Phase 6 閘門檢視：滲透續行，自我模型以內感受推論為基材 | 已採用 |

## 格式

新增 ADR 時複製以下結構，檔名為 `NNNN-kebab-case-title.md`：

```markdown
# NNNN. 標題

- 狀態：提議中 / 已採用 / 已取代（被 NNNN 取代）
- 日期：YYYY-MM-DD

## 背景
## 決定
## 後果
```

ADR 一經採用就不修改內容；若決定改變，新增一份 ADR 並把舊的標為「已取代」。
