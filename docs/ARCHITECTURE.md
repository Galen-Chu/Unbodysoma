# 架構 Architecture

本文件描述 Unbodysoma 的整體架構。重大決策的理由記錄在 [adr/](adr/)。

## 1. 分層

```mermaid
flowchart TB
    subgraph L5["Observe 觀測層"]
        REC["Recorder · RunWriter · HealthMonitor · metrics · behavior · Rerun"]
        VIS["儀表板 / 重播（規劃中）"]
    end
    subgraph L4["Psyche 心智層"]
        P["drives · affect · appraisal · action · navigation<br/>（規劃中：attention · memory · learning · self-model · language）"]
    end
    subgraph L3["Interface 介面層"]
        I["exteroception · interoception<br/>（規劃中：proprioception · motor · neuromodulation）"]
    end
    subgraph L2["Soma 身體層"]
        S["cardio · endocrine · metabolism · circadian · sleep · fluid · thermo<br/>（規劃中：respiratory · immune · musculoskeletal）"]
    end
    subgraph L1["World 環境層"]
        W["scripted scenarios · food · water · grid world（水源 · 庇護所 · 晝夜溫差）<br/>（規劃中：物理世界 · 其他代理人）"]
    end
    subgraph L0["Core 引擎核心"]
        C["Engine（多速率排程 · 快照 · 干預） · SignalBus（雙緩衝） · Module 契約 · Param / Signal 規格"]
    end
    L1 & L2 & L3 & L4 --- L0
    L5 -. 只讀 .- L0
```

| 層 | 套件 | 職責 | 關鍵規則 |
|---|---|---|---|
| Core | `core/` | 時間推進、訊號傳遞、契約檢查 | 不包含任何生理或心理知識 |
| World | `world/` | 產生環境刺激、接收身體對環境的作用（例如把進食行為轉成能量攝取） | 只寫 `world.*`；可讀 `motor.*`（身體對世界的作用） |
| Soma | `soma/` | 生理狀態的動態 | 只讀身體、內分泌、運動指令；**不讀 `psyche.*`**，唯一例外是內分泌系統讀取評估結果（壓力反應的入口） |
| Interface | `interface/` | 世界 ↔ 身體 ↔ 心智的邊界：感覺與效應器 | 心智看到的是 `extero.*` / `intero.*`，**不能直接讀 `soma.*`** |
| Psyche | `psyche/` | 驅力、情感、評估、決策 | 對身體的影響只能經由 `motor.*` 或內分泌入口 |
| Observe | `observe/` | 記錄、健康監控、視覺化（見 [OBSERVABILITY.md](OBSERVABILITY.md)） | 只拿到唯讀的 `BusReader`，無法寫入匯流排；唯一允許的副作用是要求停止 |

「心智不能直接讀身體」這條規則是刻意的：真實的大腦也只能透過有雜訊、有延遲的內感受訊號認識身體。內感受的**精確度與偏誤**因此成為可實驗的參數——而且已經落地（ADR-0014 滲透路線，2026-11-30）：**心跳與痛覺兩個通道已遷移到預測編碼**。介面為每個遷移通道同時發布三個訊號——`prediction`（以分鐘級 τ 學習的水準）、`precision`（誤差被感受的權重＝基礎值＋正腎上腺素警覺增益）、`error`（精確度加權的預測誤差），而感受到的水準＝`prediction + precision·(sensed − prediction)`。**心跳**：預測自 2026-12-02 起攜帶運動**離中複本**（再傳入原則，von Holst & Mittelstaedt 1950）——身體預測自己動作引起的心跳上升（建模心臟植物：0.7·exertion，快 25%＋慢 75% τ=40 s），自生上升從第一拍就被吸收、無運動原因的上升全額登記（自我/非我區分的最小形式，Phase 6）；被預測的心率不再成為新聞（運動適應），警覺放大同一誤差（焦慮過讀，Paulus & Stein 2006）；消費者：情感喚起加入 `0.4·|cardiac_error|`。**痛覺**：持續的悶痛在顯著性上適應（第十分鐘的誤差只剩開端的零頭）但強度仍被完整感受，警覺放大同一傷害輸入（焦慮誘發的痛覺過敏，Rhudy & Meagher 2000）；周邊敏感化（wind-up）留在下層的痛覺模組，本層是中樞精確度；消費者：注意力的痛域顯著性加入 `0.4·|pain_error|`——新奇的痛比被預期的更抓住廣播。**渴覺／能量／冷熱／睡意**：同一機制——需求的起始是新聞、持續的需求不再是，而匱乏本身（與它餵養的驅力、防禦）每刻都被完整感受；突然的暢飲或一餐把誤差翻成負號（緩解＝負的預測誤差——Seth 的核心語義）；冷熱是帶號通道（變冷是負新聞）；睡意以小時級 τ 追蹤兩過程累積——正常的累積被良好預測、被迫的清醒（剝奪）在爬升期全程超越預測。**晝夜通道刻意不遷移**：它是變時程的訊號而非待預測的恆定狀態（其輪廓由預期模組學習）。消費者：注意力的渴／飢／冷熱／睡意域顯著性各加 `0.3·|error|`。錨點：Seth, Suzuki & Critchley (2012)、Feldman & Friston (2010)。其餘通道逐一遷移（PSYCHE.md §3）。驗收：`tests/test_interoception.py`。

## 2. 模組契約

每個子系統都是一個 `Module`：

```python
class Module(ABC):
    name: str  # 唯一名稱，例："soma.cardio"
    rate_hz: float  # 執行頻率
    reads: tuple[str, ...]  # 宣告讀取的訊號
    writes: tuple[str, ...]  # 宣告寫入的訊號
    state_fields: tuple[str, ...]  # 宣告會改變的內部狀態（供快照使用）
    params: tuple[ParamSpec, ...]  # 宣告可調參數：預設值、單位、有效範圍、來源
    signal_specs: tuple[SignalSpec, ...]  # 描述寫入的訊號：單位、有效範圍、說明

    def setup(self, port): ...  # 發布初始值
    def step(self, dt, port): ...  # 推進 dt 秒並發布輸出
```

- 模組的內部狀態是私有的，**對外只透過訊號**；但必須在 `state_fields` 中宣告，讓引擎能存檔與還原（[ADR-0004](adr/0004-explicit-module-state.md)）。
- `port` 是模組對匯流排的受限視窗：寫入未宣告的訊號會丟出 `PermissionError`。
- 引擎在加入模組時檢查**每個訊號只有一個寫入者**、**參數都在有效範圍內**，在啟動時檢查**每個被讀取的訊號都有人寫**。
- 參數與訊號規格是單一事實來源：執行紀錄、健康監控規則、[SIGNALS.md](SIGNALS.md) 與 [PARAMETERS.md](PARAMETERS.md) 都由它們產生（[ADR-0006](adr/0006-declarative-parameter-and-signal-specs.md)）。

這讓「替換一個模組」變成一件安全的事：只要新模組讀寫同一組訊號，其他模組不需要知道。

## 3. 訊號匯流排

訊號是帶命名空間的純量（`float`），命名規則見 [SIGNALS.md](SIGNALS.md)。

匯流排是**雙緩衝**的（[ADR-0002](adr/0002-double-buffered-signal-bus.md)）：

- 模組在一個 tick 中讀到的，一律是**上一個 tick 結束時**提交的值；
- 寫入先進入暫存區，所有模組跑完後才一次 `commit()`；
- 因此模組的執行順序**不影響結果**，並且每條訊號都自然帶有一個 tick 的傳導延遲——這和生物系統中的神經傳導延遲是同一回事。

## 4. 時間與排程

身體同時運作在差距極大的時間尺度上：

| 過程 | 典型時間尺度 | 目前頻率 |
|---|---|---|
| 感覺、評估、情感 | 10–100 ms | 10–20 Hz |
| 心跳、心率變化 | 1–10 s | 10 Hz |
| 腎上腺素 | 秒到分鐘 | 2 Hz |
| 皮質醇（HPA 軸） | 數十分鐘 | 2 Hz（時間常數 300–1800 s） |
| 能量儲備 | 小時 | 1 Hz |
| 睡眠壓力 | 小時（τ = 18.2 h / 4.2 h） | 1 Hz |
| 晝夜節律 | 24 h | 1 Hz |
| 行動選擇 | 秒到小時（以速率表示，與決策頻率無關） | 2 Hz |

引擎採用**固定步長、多速率**排程（[ADR-0003](adr/0003-multi-rate-fixed-step-scheduling.md)）：

```mermaid
sequenceDiagram
    participant E as Engine
    participant M as 本 tick 到期的模組
    participant B as SignalBus
    participant O as Observers
    loop 每個 base tick（預設 10 ms）
        E->>M: step(該模組的週期, port)
        M->>B: read（上一個 tick 已提交的值）
        M->>B: write（進入暫存區）
        E->>B: commit()
        E->>O: notify(t, bus)
    end
```

- base tick 預設 `dt = 0.01 s`（網格世界預設 0.05 s，以便模擬數天）；每個模組每 `round(1 / (rate_hz · dt))` 個 tick 執行一次。
- 引擎在啟動時把模組依執行間隔分組，每個 tick 每組只檢查一次是否到期；沒有干預時跳過所有干預相關的工作。目前 72 小時的網格世界模擬約需 100 秒。
- 模組在**自己週期的結尾**被執行，傳入的 `dt` 是整個週期長度，所以它發布的值對齊它所代表的時間點。
- 模組內部推薦用**解析解**（如 `relax()` 一階指數逼近）或穩定的積分法，避免慢模組大步長造成數值不穩定。

## 5. 模型分級：組織尺度與保真度兩軸

描述一個模型需要兩個正交的軸（[ADR-0013](adr/0013-subsystem-focus-track.md)）。

**組織尺度軸**——模型描述的生物層級。專案沿此軸**逐步扎根**：目前主戰場在器官系統與生物體尺度，往細胞／分子尺度的擴展是長期方向，**進場條件是該尺度存在可對照的文獻或數據**（能以 L1 起步），避免不可驗證的細節：

| 尺度 | 描述的層級 | 現況 |
|---|---|---|
| 分子 | 受體動力學、訊號傳遞 | 長期（受對照條件約束） |
| 細胞 | 神經元／細胞層動力學 | 長期（受對照條件約束） |
| 組織／器官 | 器官內部的分區模型 | 部分（如多區間體溫的規劃） |
| 器官系統 | **目前主戰場**：心血管、代謝、內分泌、呼吸的 L1 模型 | ✅ |
| 生物體 | 整合的身心迴路與行為 | ✅（心智能力見 PSYCHE.md 的 M 階梯） |
| 群體 | 個體差異與分布 | ✅（族群執行器，VARIABILITY.md） |

**保真度軸**——任一尺度內，模型的可信度等級。每個模組都要標註：

| 等級 | 定義 | 例子 |
|---|---|---|
| **L0 玩具** | 定性正確、參數示意，用來驗證架構與迴路 | 能量儲備、情感 |
| **L1 文獻** | 方程式與參數來自已發表模型，並引用來源 | Bergman 最小模型（血糖-胰島素）、Borbély 雙歷程睡眠模型 |
| **L2 驗證** | 能在容許誤差內重現文獻或資料集的反應曲線，並有自動化回歸測試；或轉接經驗證的外部引擎 | 透過轉接器包裝 Pulse / BioGears，或 FMI 共模擬 |

同一個訊號介面可以有多個不同等級的實作，情境設定可以挑選要用哪一個。

## 6. 決定性與可重現性

- 所有隨機性都來自模組自己持有、以種子初始化的 `random.Random`。同一模組的不同感覺通道使用**各自獨立的亂數串流**，新增一個通道不會改變既有通道的雜訊與結果。
- 不使用牆鐘時間；不依賴 `set` 的迭代順序（字串雜湊每次執行都不同），需要時先排序。
- 測試 `test_same_seed_is_deterministic` 保證同種子逐位元相同。
- `Engine.snapshot()` / `restore()` 可以取出與還原完整狀態，倒帶後的結果與第一次逐位元相同。
- 掛上觀察者不會改變結果；干預只能透過引擎 API 進行並會被記錄（[ADR-0005](adr/0005-read-only-observation-logged-intervention.md)）。
- 執行紀錄保存所有模組的參數值與情境事件，足以重建同一次模擬。

## 7. 擴充點（規劃中）

| 擴充點 | 說明 |
|---|---|
| 情境設定檔 | ✔️ 已完成：以 TOML 描述預設生物體、參數、事件 / 世界配置、干預與觀測（[SCENARIOS.md](SCENARIOS.md)、[ADR-0008](adr/0008-toml-scenario-files.md)）；尚不能組裝全新的模組組合 |
| 族群執行器 | 同一情境 × N 個個體的批次執行（可平行），輸出分布統計（[VARIABILITY.md](VARIABILITY.md)） |
| 外部生理引擎轉接器 | 把 Pulse、BioGears 或 FMI（Functional Mock-up Interface）模型包成 `Module` |
| 神經調節訊號 | `neuro.*`：多巴胺、血清素、正腎上腺素、乙醯膽鹼作為全域調節參數，影響學習率、注意力與探索 |
| 語言 / 敘事層 | 可選的語言模型轉接器，**只能讀取**心智狀態並產生自述，不能直接改寫身體或情感 |
| 物理世界 | 接入物理引擎（如 MuJoCo），讓運動真的有能量成本與感覺回饋 |
| 高效能核心 | 當 Python 成為瓶頸時，以 Rust 重寫 Core，Python 保留為模組撰寫與實驗介面（[ADR-0001](adr/0001-python-first-prototype.md)） |

## 8. 目前的程式碼對應

```text
src/unbodysoma/
├── core/bus.py          SignalBus、BusPort（模組用）、BusReader（觀察者用，唯讀）
├── core/module.py       Module 抽象類別
├── core/specs.py        ParamSpec、SignalSpec
├── core/engine.py       Engine：多速率排程、契約檢查、觀察者、快照、干預
├── core/interventions.py Clamp、Lesion
├── core/dynamics.py     relax()、clamp()、ou_step()（Ornstein–Uhlenbeck）
├── core/persist.py      save_snapshot()、load_snapshot()（快照檔）
├── soma/                Cardio（含 HRV）、Endocrine、Metabolism、Circadian、SleepHomeostat、FluidBalance、Thermoregulation
├── interface/           Exteroception（可設定的感覺通道）、Interoception
├── psyche/              Appraisal、Affect、Drives（飢餓 / 睡意）、ActionSelection、Navigation
├── psyche/policy.py     softmax()、sample()、switch()（以速率表示的行動切換）
├── world/scenario.py    Event、ScriptedWorld
├── world/food.py        FoodSource（進食 → 能量攝取）
├── world/water.py       WaterIntake（飲水 → 水分攝取）
├── world/grid.py        GridWorld、FoodPatch、WaterSource、Shelter、Hazard（環面網格世界）
├── observe/recorder.py  Recorder（記憶體內取樣）
├── observe/run.py       RunWriter、load_run（執行紀錄）
├── observe/health.py    HealthMonitor、規則
├── observe/metrics.py   HRV 指標、熵比、眾數放大比
├── observe/behavior.py  行為事件（episodes）、每日統計、時間比例
├── observe/rerun.py     RerunSink（選用：Rerun 即時檢視）
├── config.py            TOML 情境檔的解析、驗證與執行
├── __main__.py          命令列：python -m unbodysoma run / validate / replay
├── catalog.py           由規格產生 SIGNALS.md、PARAMETERS.md 與 SIGNAL_GRAPH.md
└── presets.py           build_minimal_human(…)、build_grid_human(…)
```
