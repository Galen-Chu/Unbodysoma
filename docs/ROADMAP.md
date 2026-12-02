# 路線圖 Roadmap

每個階段都以**可執行、可測試的情境**作為完成標準，而不是以「做完了哪些模組」。

## Phase 0 — 架構雛形（目前）

- [x] 引擎核心：多速率排程、雙緩衝訊號匯流排、模組契約檢查
- [x] 最小閉環生物體：威脅 → 評估 → 內分泌 → 心血管 → 內感受 → 情感 → 評估
- [x] Recorder 與 CSV 匯出
- [x] 行為回歸測試（恐懼反應、決定性）
- [x] 設計文件與 ADR
- [x] CI（lint + test + example）

**完成情境：** `examples/fear_response.py` —— 威脅出現時心率上升、逃跑、情感轉負，威脅消失後恢復。

## Phase 1 — 最小可行生物體（完成，2026-10-25）

- [x] 晝夜節律與睡眠（Borbély 雙歷程模型）：睡眠壓力、晝夜節律、睡意、被叫醒後再入睡、睡眠剝奪
- [x] 體溫調節（產熱、散熱、顫抖、流汗）與行為性調節（冷熱時回庇護所）
- [x] 口渴與水分平衡（流汗耗水，與體溫調節互相牽制）
- [x] 閉合飢餓迴路：感覺到食物 → 進食 → 能量攝取 → 飽足（逃跑優先於進食）
- [x] 多行動競爭：閒置 / 逃跑 / 進食 / 探索 / 飲水 / 找水 / 回庇護所 / 睡眠，以驅力與評估作為效用（ADR-0007）
- [x] 2D 網格世界：會耗盡與再生的食物點、固定與定時（含每日重複）的危險區、移動與導航
- [x] 網格世界中的水源、庇護所（隔熱、擋住危險、記得回家的路）與晝夜溫差
- [x] 參數與訊號的宣告式規格：範圍驗證、寫入執行紀錄、衍生健康規則（ADR-0006）
- [x] 預設生物體的參數覆寫：`build_minimal_human(overrides=…)`
- [x] 情境設定檔（TOML）與命令列 `python -m unbodysoma run / validate`（ADR-0008）
- [x] 模組狀態宣告與快照 / 倒帶（ADR-0004）
- [x] 執行紀錄：`meta.json` · `signals.csv` · `events.jsonl`
- [x] 健康監控：範圍、持續時間、數值有限性規則；critical 時自動停止
- [x] 干預 API：`clamp` / `lesion` / `cancel`，並記錄進事件紀錄（ADR-0005）
- [x] 條件中斷：`run(until=…)`
- [x] 快照寫入磁碟、從執行紀錄重播並逐位元驗證（ADR-0009）
- [x] Rerun 即時檢視轉接器（選用相依 `unbodysoma[viz]`）
- [ ] 專屬的身心狀態儀表板（人體狀態圖、情感平面；見 [OBSERVABILITY.md](OBSERVABILITY.md) §7）→ 移至 Phase 2
- [x] 由規格自動產生訊號表與參數表（`python -m unbodysoma.catalog`，CI 檢查是否過時）
- [x] 由模組宣告自動產生訊號依賴圖（[SIGNAL_GRAPH.md](SIGNAL_GRAPH.md)）
- [x] 工程品質：觀察者唯讀、mypy strict、版本號單一來源、換行符號正規化
- [x] 機率式行動選擇：以速率表示的 softmax 切換，溫度為可調特質（ADR-0007）
- [x] 結構化雜訊工具（Ornstein–Uhlenbeck），心率變異（HRV）與情緒的自發波動
- [x] 分析工具：HRV 指標、熵比、眾數放大比、行為事件與每日統計
- [x] 效能：多日模擬的引擎最佳化（結果逐位元不變）

**完成情境：** 一個生物體在網格世界中自主生活 72 小時（模擬時間），表現出合理的睡眠、進食、飲水與避險週期。

**達成（2026-10-25）：** `scenarios/grid_72h.toml` 與 `tests/test_phase1.py` 驗收：每晚一次 7–8 小時、全部在庇護所內的睡眠；每天 3–6 餐且使用多個食物點；每天至少一次飲水；夜間約 8 °C、午後約 23 °C 的氣候下核心體溫維持在 36.4–37.1 °C；掠食者出現時逃跑、處於嚴重危險的時間 < 0.5 %；沒有任何生理警報。

**測試調整（2026-11-18）：** 痛覺模組（Phase 3）加入後，`grid_72h` 這顆種子的 72 小時軌跡重新洗牌（更戀家、不再與掠食者時窗近距離相遇）。「掠食者出現時逃跑」改以專屬的確定性測試驗收（進食中掠食者抵達 → 逃跑並離開危險區）；72 小時情境繼續把關睡眠、進食、飲水、體溫、危險時間與健康警報——全部通過。

**留意：** 在部分種子中，清晨又餓、又渴、又冷地出門吃早餐時，會出現數分鐘的強烈負面情緒（`prolonged_negative_valence`）。這是情感模型以線性加總合成多個需求所致，已列為待討論問題（[PSYCHE.md](PSYCHE.md) §5），驗收時限制其時間比例 < 2 %。

## Phase 2 — 生理保真度

- [x] 代謝升級：血糖-胰島素核心採 Bergman（1979）最小模型＋Dalla Man（2006）雙區間腸道；ADA（2021）曲線驗收（`tests/test_metabolism_l1.py`）— 2026-11-16；能量池仍 L0，其完整整合待後續
- [x] 內分泌升級：皮質醇路徑採 HPA 延遲＋甦醒反應（CAR）＋負回饋（Dickerson & Kemeny 2004、Clow 等 2010 曲線驗收，`tests/test_endocrine_l1.py`）— 2026-11-16；腎上腺素仍 L0（秒級動力學）
- [x] 心血管升級：雙路徑速率動力學（神經快路徑＋代謝慢路徑）＋年齡天花板（Whipp & Wasserman 1972、Tanaka 2001、Cole 1999 曲線驗收，`tests/test_cardio_l1.py`）— 2026-11-16；血壓／心輸出量仍無
- [x] 專屬的身心狀態儀表板：`python -m unbodysoma dashboard <run>` 產生自足式 HTML（統計表、全訊號火花線、情感平面軌跡；決定論輸出）— 2026-11-16，`observe/dashboard.py`
- [x] 情感的多需求合成方式：以 `grid_72h` 對照實驗決定採**飽和聯集**（多需求負面情緒 0.37 %→0.17 %，單一威脅反應不變）— 2026-11-16，`Affect.need_saturation`、`tests/test_affect_saturation.py`（見 [PSYCHE.md](PSYCHE.md) §5）

- [x] 核心子系統升級到 L1（附引用與參數表）— 心血管／內分泌／代謝／呼吸四個子系統，見 §2 各節
- [x] 對照文獻反應曲線的驗證測試（例：葡萄糖耐受試驗、運動心率反應、急性壓力的皮質醇曲線）— `tests/test_{metabolism,endocrine,cardio,pulmonary}_l1.py` 共 23 項
- [x] 呼吸系統與血氧 — `soma/pulmonary.py`（Cretikos 2008、O'Driscoll 2008 驗收）
- [x] 外部生理引擎轉接器的可行性評估（Pulse / BioGears / FMI）— 評估完成，暫不整合、保留 oracle 路線（[ADR-0011](adr/0011-external-physiology-engines-deferred.md)）
- [x] 效能分析，決定是否需要原生核心 — 量測 1741× 實時，暫不需要（[ADR-0012](adr/0012-native-core-not-needed-yet.md)）
- [x] 參數規格與族群定義檔：從族群分布抽樣個體（見 [VARIABILITY.md](VARIABILITY.md)）— `population.py` 的 `POPULATION_SPEC`＋`sample_individual`（截斷常態、範圍取自參數規格）
- [x] 族群執行器與分布層級的驗收指標（眾數放大比、熵比、HRV 指標）— `run_population`＋`population_action_metrics`（動作分布的熵比與眾數放大比、每人 RMSSD）、`examples/population.py`
- [x] 心率變異（HRV）的頻譜結構 — `metrics.band_powers`／`lf_hf_ratio`（Task Force 1996 的 LF/HF 帶，Goertzel），靜止時 HF 主導、交感活化時 HF 崩落（`tests/test_hrv_spectral.py`）

**完成情境：** 至少三個子系統的典型反應曲線落在文獻容許範圍內，並有自動化測試把關。

**達成（2026-11-16）：** 心血管／內分泌／代謝／呼吸四個子系統的典型反應曲線均落入文獻容許範圍並有自動化測試把關；族群執行器與分布級驗收指標就位。Phase 2 完成情境與全部清單項目收尾——遺留的深化項目（能量池整合、RSA-呼吸耦合、血壓／心輸出量、L2 保真度等）已歸檔至 [BACKLOG.md](BACKLOG.md) §1。

## Phase 3 — 身心深化 I：微生物級——非聯結學習與獎賞基礎

> 2026-11-18 起軌道調整（[ADR-0013](adr/0013-subsystem-focus-track.md)）：階段沿生物能力帶組織，每一階段都以**可對照文獻行為數據的驗收測試**為完成標準（與 Phase 2 的生理曲線驗收同一模式）。載體維持人體級 soma，不降級；身體子系統依心智實驗需求從 [BACKLOG.md](BACKLOG.md) §1 拉入深化。

- [x] 痛覺 Nociception：組織損傷 → 疼痛訊號＋迴避（制約實驗的非制約刺激）— 2026-11-18，`soma/nociception.py`（雙相痛＋敏感化，Julius & Basbaum 2001、Mendell 1966 驗收，`tests/test_nociception.py`）
- [x] 神經調節訊號（`neuro.*`）最小模型：多巴胺／血清素／正腎上腺素三軸——獎賞、情緒色調、警覺——對映到現有迴路 — 2026-11-18，`soma/neuro.py`（Schultz 1997、Dayan & Huys 2009、Aston-Jones & Cohen 2005 錨點，`tests/test_neuro.py`）；RPE 版本隨 Phase 4 學習模組
- [x] 非聯結學習：**習慣化與敏感化**（含自發恢復的時間過程）— 敏感化在痛覺模組（2026-11-18）；習慣化 2026-11-18，`psyche/habituation.py`（Rankin 2009 準則驗收，`tests/test_habituation.py`）；刺激特異性與去習慣化隨 Phase 4 線索身分
- [x] 獎賞規格：以「恆定誤差減少」為獎賞 — 2026-11-18，`neuro.dopamine`（誤差項權重與慢基線規格見 PSYCHE §5、SOMA §2.10）
- [x] 能量池與血糖-胰島素整合 — 2026-11-18，儲備＝淨葡萄糖平衡（正平衡儲存、腸促胰素相飽足、葡萄糖下潛的急性飢餓，SOMA §2.3、`tests/test_energy_integration.py`）
- [x] 驗收儀器：族群平行執行（學習曲線的個體間分布）— 2026-11-18，`run_population(parallel=True)` 程序池，結果與序列逐位元相同（`tests/test_population.py`）

**達成（2026-11-18）：** 全部清單項目完成——痛覺（雙相＋敏感化）、`neuro.*` 三軸、非聯結學習（習慣化＋敏感化）、恆定誤差獎賞、能量池整合、族群平行儀器。微生物級的閉環就位：傷害→痛→迴避與過度警覺、復原→多巴胺→情感、重複無害刺激→習慣化，全部有文獻錨點與自動驗收。Phase 4 的制約學習可直接以 `world.stimulus`（CS）、`world.damage`（US）與 `neuro.dopamine`（教學訊號）組裝。

**完成情境：** 重複中性刺激下，朝向／驚嚇反應隨重複次數衰減並在休息後自發恢復，衰減與恢復的時間過程落在文獻容許範圍；反覆傷害性刺激造成敏感化。對照標的：線蟲與海兔的習慣化曲線（[REFERENCES.md](REFERENCES.md) 學習與制約節）、大腸桿菌趨化的偏置隨機漫步（現有導航 wander 的文獻對照）。

## Phase 4 — 身心深化 II：無脊椎動物級——聯結學習與記憶

- [x] 古典制約：Rescorla–Wagner 動力學——獲得、消弱、自發恢復、阻斷（Kamin）— 2026-11-26，`psyche/conditioning.py`（雙線索雙軌道：防禦 US＝damage 進入評估、獎賞 US＝relief 餵多巴胺 RPE；Rescorla & Wagner 1972、Rescorla 1988、Kamin 1969、Rankin 2009 驗收，`tests/test_conditioning.py`）
- [x] 操作制約：行為 → 結果的聯結 — 2026-11-26，`psyche/instrumental.py`（資格痕跊×relief/痛 的效果律；Thorndike 1911 譜系，`tests/test_instrumental.py`）
- [x] 情節式記憶表徵：情緒強度調節記憶強度 — 2026-11-26，`psyche/memory.py`（最小符號—混合：情感快照＋強度固化＋情境一致提取；McGaugh 2004 錨點，`tests/test_memory.py`）；向量嵌入待有消費者再引入
- [x] 制約情境檔格式 — 2026-11-26，`[[stimuli]]` 事件類型（cue＝a/b、start、duration、value；SCENARIOS.md）
- [x] 場所趨避：學會避開曾造成疼痛的地點 — 2026-11-26，`psyche/place_memory.py`（痛沉積的危險場＋導航排斥；O'Keefe & Nadel 1978 譜系，兩食物點選擇實驗驗收，`tests/test_place_memory.py`）

**完成情境：** 中性刺激與威脅配對後引發防禦反應（獲得），單獨呈現時反應隨次數衰減（消弱），隔段時間後部分恢復（自發恢復）；已建立的線索會阻斷新線索的學習（阻斷）。獲得／消弱曲線落在 Rescorla（1988）等文獻容許範圍，有自動化測試把關。

**達成（2026-11-26）：** 全部清單項目完成——古典制約（RW 雙軌道＋多巴胺 RPE）、操作制約（效果律）、情節記憶（情緒調制的符號—混合表徵）、`[[stimuli]]` 情境格式、場所趨避（危險場＋導航排斥）。無脊椎動物級的學習全景就位：線索→預期（Pavlov）、行動→結果（Thorndike）、地點→危險（認知地圖）、情緒→記憶強度（McGaugh），且有情境一致的情感回憫閉環。Phase 5 的注意力、allostasis 與主動推論可直接以這些學習地基組裝。

## Phase 5 — 身心深化 III：脊椎動物級——注意、預測與規劃

- [x] 注意力分配（M3 補完）— 2026-11-26，`psyche/attention.py`（六域顯著性競爭＋遲滯＋廣播增益：注意放大威脅知覺、專注銳化選擇；Baars 1988 錨點，`tests/test_attention.py`）
- [x] 預測性調節（allostasis）— 2026-11-26，`psyche/anticipation.py`（晝夜小時輪廓學習＋下一小時預測：餐前飢餓閉環；Sterling 2012 錨點，`tests/test_anticipation.py`。網格層級的「危險時刻前回家」展示於 2026-11-27 經九探針量測後撤回——對照臂位置為結構吸引子、A/B 與同體對比皆不可隔離，見 PSYCHE §4.11）
- [x] 主動推論的重新檢視與 ADR — 2026-11-26，[ADR-0014](adr/0014-modular-primary-through-phase5.md)：模組化維持主架構至 Phase 5 結束，預測編碼（value/precision）由內感受介面滲透；整體生成模型延至 Phase 6 前再評估
- [x] 時譜時序狀態（線索爆發多巴胺）— 2026-11-27，獎賞制約軌道時譜化（12 條衰減痕跡級聯上的 TD 學習＋分解式多巴胺誤差：onset 承諾爆發、預期落空 dip；Grossberg & Schmajuk 1989／Ludvig 等 2008 錨點，`tests/test_conditioning.py` bench 驗收）
- [x] 前瞻路線規劃（認知地圖的規劃半邊）— 2026-12-01，場所記憶擴增候選路線評估（對目標方向的五條候選射線積分危險場，發布最安全方向；直線乾淨時規劃器透明），導航以 `w_route_planning` 混合（0＝純反應式，A/B 控制）（Pfeiffer & Foster 2013／Tolman 1948 錨點，`tests/test_place_memory.py` bench 驗收）。**行為優勢經三種幾何量測後記錄為負結果，且開啟時為淨負值**：鉗制排斥＋torus 滑行已足以繞過；射線規劃的固定角偏折反而破壞滑行、使 grid_72h 餓死（量測 2026-12-01）——`w_route_planning` 預設 0（反應式為準），機制保留為實驗參數；結構性需要規劃的世界（死路、非環面）為後續工作
- [x] 內感受 value/precision 介面（ADR-0014 滲透路線）— 2026-11-30，**全部六個恆定通道**（心跳、痛覺、渴、能量、冷熱、睡意）發布 `prediction／precision／error` 三訊號（felt＝prediction＋precision·error，介面重構為單一 helper）：被預測的心率不再成為新聞（運動適應）、持續悶痛／渴／餓在顯著性上適應但匱乏每刻完整感受、警覺放大同一輸入（心跳過讀／痛覺過敏）、暢飲與一餐把誤差翻負（緩解＝負預測誤差）、睡眠剝奪在爬升期超越小時級預測；消費者——情感喚起＋注意力五個域改讀誤差；晝夜通道為時程訊號、刻意不遷移（Seth 等 2012／Paulus & Stein 2006／Feldman & Friston 2010／Rhudy & Meagher 2000 錨點，`tests/test_interoception.py` 14 項）

**完成情境：** 生物體在飢餓發生前預先覓食、在慣常的掠食者時段前離開開闊地；對照覓食理論（Charnov 1976，邊際值定理）與情景式記憶的行為數據。

## Phase 6 — 人類級：自我與他人（2026-12-02 完成）

- 閘門檢視（ADR-0015，2026-12-02）：預測編碼滲透續行，自我模型以內感受推論為基材（六通道 prediction/precision/error 為其輸入）；整體生成模型再延後至 Phase 6 結束前檢視
**達成（2026-12-02）**：五項全數完成——自我模型的三塊磚（離中複本：自生/外源心跳的自我/非我區分；後設認知：信心軟化選擇；擁有感：視/感相干性歸己）、受身體約束的表達層（分級情感叫聲）、多生物體互動的最小縱切（警報叫聲的族群橋接）。量測的負結果一併入檔（規劃支柱預設關閉）。

- [x] 離中複本（自我模型第一塊磚）— 2026-12-02，心跳預測攜帶運動離中複本（建模心臟植物：0.7·exertion，快 25%＋慢 75% τ=40 s）——自生上升即刻吸收、外源上升全額登記（von Holst & Mittelstaedt 1950／Blakemore 等 1998 錨點，`tests/test_interoception.py` 15 項含自我/非我對比）
- [x] 擁有感（自我模型的相干性讀取）— 2026-12-02，`psyche/ownership.py`：所見（stimulus）與所感（pain）的時間相干性→ownership，消費者＝評估（對所擁有者的威脅讀作對自身的威脅；Botvinick & Cohen 1998／Armel & Ramachandran 2003 錨點，`tests/test_ownership.py`）——與離中複本（自我/非我的運動側）構成自我模型的兩半
- [ ] 自我模型：身體擁有感、自我 / 非我區分
- [x] 後設認知（信心的最小形式）— 2026-12-02，`psyche/metacognition.py`：對自身內感受模型追蹤優劣的二階讀取（六通道誤差均值→信心），消費者＝行動選擇溫度軟化（不確定的身體選擇變軟；Fleming & Lau 2014／Garfinkel 等 2013 錨點，`tests/test_metacognition.py`）
- [x] 受身體約束的語言表達層（最小形式：分級情感叫聲）— 2026-12-02，`psyche/expression.py`：哭喊／滿足／警報三通道＝情感狀態的平滑函數（秒級滯後、門檻下沉默），接收端留給多生物體批次（Seyfarth 等 1980／Jürgens 2002／Darwin 1872 錨點，`tests/test_expression.py`）
- [x] 多個生物體之間的互動（最小縱切：警報叫聲的社會橋接）— 2026-12-02，`psyche/social.py`（聽者：同伴警報叫→社會警報→評估加法項；單體在場但靜默）＋`population.Population`（N 引擎同步推進＋每 tick 橋接叫聲、距離衰減）——A 受威脅發聲、B 平靜，B 聽到且威脅評估上升，無橋接對照平靜（Seyfarth 等 1980／Seyfarth & Cheney 2003 錨點，`tests/test_social.py`）。界限：僅警報通道橋接；哭喊/滿足的接收端、共享世界資源競爭、torus 距離為後續

## 支撐軌道（不佔階段編號；依心智實驗需求拉入）

- **世界與具身**（原 Phase 4「具身於物理世界」）：物理引擎、豐富外感受、肌肉疲勞與本體感覺。程序化環境生成的設計輸入見 [WORLDGEN.md](WORLDGEN.md)。
- **身體子系統持續深化**：血壓／心輸出量（Guyton）、多區間體溫、光照節律、CO₂ 化學感受器等，依各階段實驗需求排入（[BACKLOG.md](BACKLOG.md) §1）。
- **生態整合**：M1「N 個體 × M 世界」自里程碑降級為驗證儀器（ADR-0013）；世界 provenance、標本適配等見 BACKLOG §4。

## 開放問題

這些問題會影響後續方向，歡迎在 Issues 中討論：

1. ~~**核心語言：** Python 原型能撐到哪一個階段？何時、是否需要 Rust 核心？~~ → **已回答（[ADR-0012](adr/0012-native-core-not-needed-yet.md)）**：暫不需要；重訪觸發條件明列於 ADR。
2. ~~**外部引擎 vs. 自建：** 生理層要深度整合 Pulse / BioGears，還是維持自建的輕量模型？~~ → **已回答（[ADR-0011](adr/0011-external-physiology-engines-deferred.md)）**：暫不整合，保留測試預言機路線。
3. **統一原理：** 主動推論應該是最終的統一架構，還是多種機制之一？
4. **驗證標準：** 心智層的「正確」要如何定義？對照人類行為實驗資料？
5. **時間尺度：** 要支援「快轉」到數天、數年（發展、老化）嗎？是否需要變步長或事件驅動排程？
6. **使用者：** 主要受眾是研究者、教育者、遊戲 / 虛擬人開發者，還是以上皆是？
7. **變異與族群：** 預設模擬哪一個族群？哪些參數要從常數改成分布，優先順序如何決定？（見 [VARIABILITY.md](VARIABILITY.md) §10）
