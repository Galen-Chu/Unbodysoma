# 參考文獻 References

本專案的理論基礎與可參考的既有模型。新增 L1 模組時，請把採用的文獻加到這裡。

## 身體、情緒與心智

- Damasio, A. R. (1994). *Descartes' Error: Emotion, Reason, and the Human Brain*. Putnam.
- Barrett, L. F. (2017). *How Emotions Are Made: The Secret Life of the Brain*. Houghton Mifflin Harcourt.
- Seth, A. K. (2013). Interoceptive inference, emotion, and the embodied self. *Trends in Cognitive Sciences*, 17(11), 565–573. https://doi.org/10.1016/j.tics.2013.09.007
- Sterling, P. (2012). Allostasis: A model of predictive regulation. *Physiology & Behavior*, 106(1), 5–15. https://doi.org/10.1016/j.physbeh.2011.06.004
- Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology*, 39(6), 1161–1178. https://doi.org/10.1037/h0077714
- Varela, F. J., Thompson, E., & Rosch, E. (1991). *The Embodied Mind: Cognitive Science and Human Experience*. MIT Press.

## 學習與制約（身心深化軌道的對照基礎，ADR-0013）

- Rescorla, R. A., & Wagner, A. R. (1972). A theory of Pavlovian conditioning: Variations in the effectiveness of reinforcement and nonreinforcement. In A. H. Black & W. F. Prokasy (Eds.), *Classical Conditioning II: Current Research and Theory* (pp. 64–99). Appleton-Century-Crofts. （制約獲得與消弱的增量學習規則——Phase 4 古典制約的模型形態）
- Rescorla, R. A. (1988). Behavioral studies of Pavlovian conditioning. *Annual Review of Neuroscience*, 11, 329–352. https://doi.org/10.1146/annurev.ne.11.030188.001553 （獲得、消弱、自發恢復、阻斷等現象的行為數據整理——驗收測試的對照來源）
- Kamin, L. J. (1969). Predictability, surprise, attention, and conditioning. In B. A. Campbell & R. M. Church (Eds.), *Punishment and Aversive Behavior* (pp. 279–296). Appleton-Century-Crofts. （阻斷效應：已建立的線索阻斷新線索的學習）
- Schultz, W., Dayan, P., & Montague, P. R. (1997). A neural substrate of prediction and reward. *Science*, 275(5306), 1593–1599. https://doi.org/10.1126/science.275.5306.1593 （多巴胺作為獎賞預測誤差——`neuro.*` 獎賞軸的模型基礎）
- Grossberg, S., & Schmajuk, N. A. (1989). Neural dynamics of adaptive timing and temporal discrimination during associative learning. *Neural Networks*, 2(2), 79–102. https://doi.org/10.1016/0893-6080(89)90026-9 （適應時序的頻譜痕跡級聯——獎賞軌道時譜時序狀態的模型形態，Phase 5）
- Ludvig, E. A., Sutton, R. S., & Kehoe, E. J. (2008). Stimulus representation and the timing of reward-prediction errors in models of the basal ganglia. *Neural Computation*, 20(8), 1946–1980. https://doi.org/10.1162/neco.2008.11-07-654 （微刺激（microstimulus）表徵下的 TD 時序學習——級聯上的 TD 誤差與衰減痕跡銀行的錨點，Phase 5）
- Seth, A. K., Suzuki, K., & Critchley, P. (2012). An interoceptive predictive coding model of conscious presence. *Frontiers in Psychology*, 3, 395. https://doi.org/10.3389/fpsyg.2011.00395 （內感受推論：對身體狀態的預測與預測誤差——內感受介面 value/precision 的模型基礎，Phase 5）
- Paulus, M. P., & Stein, M. B. (2006). An insular view of anxiety. *Biological Psychiatry*, 60(10), 1083–1087. https://doi.org/10.1016/j.biopsych.2006.03.042 （焦慮對內感受訊號的過度閱讀——精確度的正腎上腺素調變之錨點，Phase 5）
- Feldman, H., & Friston, K. J. (2010). Attention, uncertainty, and free-energy. *Frontiers in Human Neuroscience*, 4, 215. https://doi.org/10.3389/fnhum.2010.00215 （預測編碼中精確度＝注意力的權重——precision 參數的理論錨點，Phase 5）
- Seth, A. K., & Friston, K. J. (2016). Active interoceptive inference and the emotional brain. *Philosophical Transactions of the Royal Society B*, 371(1708), 20160007. https://doi.org/10.1098/rstb.2016.0007 （情緒訊號即內感受預測誤差——neuro.relief 整合為通道層預測誤差的錨點，Phase 5）
- Rhudy, J. L., & Meagher, M. W. (2000). Fear and anxiety: divergent effects on human pain thresholds. *Pain*, 84(1), 65–75. https://doi.org/10.1016/S0304-3959(99)00183-9 （焦慮對痛反應性的放大——痛覺通道精確度的正腎上腺素調變之錨點，Phase 5）
- Kandel, E. R. (2001). The molecular biology of memory storage: A dialogue between genes and synapses. *Science*, 294(5544), 1030–1038. https://doi.org/10.1126/science.1067020 （海兔習慣化、敏感化與制約的經典量化工作——非聯結學習的時間過程對照）
- Ardiel, E. L., & Rankin, C. H. (2010). An elegant mind: Learning and memory in *Caenorhabditis elegans*. *Learning & Memory*, 17(4), 191–201. https://doi.org/10.1101/lm.960510 （線蟲的非聯結與聯結學習範式總評——微生物級能力的行為數據入口）
- Berg, H. C., & Brown, D. A. (1972). Chemotaxis in *Escherichia coli* analysed by three-dimensional tracking. *Nature*, 239(5374), 500–504. https://doi.org/10.1038/239500a0 （趨化的偏置隨機漫步（run-and-tumble）——導航 wander 行為的文獻對照）

## 痛覺（Nociception）

- Julius, D., & Basbaum, A. I. (2001). Molecular mechanisms of nociception. *Nature*, 413(6852), 203–210. https://doi.org/10.1038/35093019 （傷害感受器的纖維類別（Aδ 快／C 慢）與痛覺過敏——雙相痛模型的錨點）
- Mendell, L. M. (1966). Physiological properties of unmyelinated fiber projection to the spinal cord. *Experimental Neurology*, 16(3), 316–332. https://doi.org/10.1016/0014-4886(66)90068-9 （C 纖維重複刺激的 wind-up——敏感化動力學的錨點）

## 神經調節與非聯結學習（Neuromodulation & Habituation）

- Aston-Jones, G., & Cohen, J. D. (2005). An integrative theory of locus coeruleus-norepinephrine function: Adaptive gain and optimal performance. *Annual Review of Neuroscience*, 28, 403–450. https://doi.org/10.1146/annurev.neuro.28.061604.135709 （藍斑-正腎上腺素系統的警覺／適應增益理論——NE 軸的錨點）
- Dayan, P., & Huys, Q. J. M. (2009). Serotonin in affective control. *Annual Review of Neuroscience*, 32, 95–126. https://doi.org/10.1146/annurev.neuro.051508.135607 （血清素在情緒調控中的角色——5-HT 軸的錨點）
- Rankin, C. H., Abrams, T., Barry, R. J., Bhatnagar, S., et al. (2009). Habituation revisited: An updated and revised description of the behavioral characteristics of habituation. *Neurobiology of Learning and Memory*, 92(2), 135–138. https://doi.org/10.1016/j.nlm.2008.09.012 （習慣化的行為判定準則——反應遞減、自發恢復、頻率依存）
- Thorndike, E. L. (1911). *Animal Intelligence: Experimental Studies*. Macmillan. （效果律——滿足增強行為、厭惡削弱行為；操作制約的錨點）
- McGaugh, J. L. (2004). The amygdala modulates the consolidation of memories of emotionally arousing experiences. *Annual Review of Neuroscience*, 27, 1–28. https://doi.org/10.1146/annurev.neuro.27.070203.144157 （情緒激發對記憶固化的調制——情節記憶強度的錨點）
- O'Keefe, J., & Nadel, L. (1978). *The Hippocampus as a Cognitive Map*. Oxford University Press. （認知地圖——場所記憶的譜系錨點）
- Tolman, E. C. (1948). Cognitive maps in rats and men. *Psychological Review*, 55(4), 189–208. https://doi.org/10.1037/h0061626 （認知地圖的原型主張——動物在行動前即以地圖評估路線，Phase 5 規劃半邊）
- von Holst, E., & Mittelstaedt, H. (1950). Das Reafferenzprinzip. *Naturwissenschaften*, 37(20), 464–476. https://doi.org/10.1007/BF00622503 （再傳入原則——自生感覺與外源感覺的區分自離中複本起；Phase 6 自我模型的第一塊磚）
- Blakemore, S.-J., Wolpert, D. M., & Frith, C. D. (1998). Central cancellation of self-produced tickle sensation. *Nature Neuroscience*, 1(11), 635–640. https://doi.org/10.1038/2870 （自生感覺的前向模型衰減——「無法搔自己癢」；離中複本的行为錨點）
- Seyfarth, R. M., Cheney, D. L., & Marler, P. (1980). Vervet monkey alarm calls: Semantic communication in a free-ranging primate. *Animal Behaviour*, 28(4), 1070–1094. https://doi.org/10.1016/S0003-3472(80)80097-2 （警報叫聲的語義指向性——表達層的動物錨點，Phase 6）
- Jürgens, U. (2002). Neural pathways underlying vocalization. *Neuroscience & Biobehavioral Reviews*, 26(2), 235–258. https://doi.org/10.1016/S0149-7634(01)00068-9 （哺乳類發聲的神經通路——情感驅動的叫聲，Phase 6）
- Seyfarth, R. M., & Cheney, D. L. (2003). Signalers and receivers in animal communication. *Annual Review of Psychology*, 54, 145–173. https://doi.org/10.1146/annurev.psych.54.101601.145121 （動物溝通的發聲者—接收者框架——社會認知與族群橋接的錨點，Phase 6）
- Darwin, C. (1872). *The Expression of the Emotions in Man and Animals*. John Murray. https://doi.org/10.1037/10001-000 （表達＝身體的直接讀值——表達層的譜系錨點）
- Botvinick, M., & Cohen, J. (1998). Rubber hands 'feel' touch that eyes see. *Nature*, 391(6669), 756. https://doi.org/10.1038/35784 （橡皮手錯覺——同步多感覺輸入建立身體擁有感；Phase 6 擁有感的操作定義）
- Armel, K. C., & Ramachandran, V. S. (2003). Projecting sensations to external objects: Evidence from skin conductance response. *Proceedings of the Royal Society B*, 270(1523), 1499–1506. https://doi.org/10.1098/rspb.2003.2364 （對所擁有的橡皮手的威脅引發生理反應——擁有感的後果面，Phase 6）
- Fleming, S. M., & Lau, H. C. (2014). How to measure metacognition. *Frontiers in Human Neuroscience*, 8, 443. https://doi.org/10.3389/fnhum.2014.00443 （後設認知的量測框架——信心讀取的操作化，Phase 6）
- Garfinkel, S. N., Critchley, H. D., & Garfinkel, P. A. (2013). Interoception, emotion and brain: New insights link internal physiology to high-level function. *Social Cognitive and Affective Neuroscience*, 8(3), 283–285. https://doi.org/10.1093/scan/nss140 （內感受與高階功能的連結——信心讀取的內感受基礎，Phase 6）
- Blakemore, S.-J., Wolpert, D. M., & Frith, C. D. (2000). Why can't you tickle yourself? *NeuroReport*, 11(11), R11–R16. https://doi.org/10.1097/00001756-200008030-00002 （前向模型與自我產生感覺衰減的综述）
- Pfeiffer, B. E., & Foster, D. J. (2013). Hippocampal place-cell sequences depict future paths to remembered goals. *Nature*, 497(7447), 74–79. https://doi.org/10.1038/nature12112 （海馬迴位置細胞的前向序列描繪通往目標的未來路徑——前瞻路線規劃的錨點，Phase 5）

## 預測處理與主動推論

- Friston, K. (2010). The free-energy principle: A unified brain theory? *Nature Reviews Neuroscience*, 11(2), 127–138. https://doi.org/10.1038/nrn2787
- Parr, T., Pezzulo, G., & Friston, K. J. (2022). *Active Inference: The Free Energy Principle in Mind, Brain, and Behavior*. MIT Press.

## 認知架構與意識理論

- Baars, B. J. (1988). *A Cognitive Theory of Consciousness*. Cambridge University Press.
- Anderson, J. R. (2007). *How Can the Human Mind Occur in the Physical Universe?* Oxford University Press.（ACT-R）
- Laird, J. E. (2012). *The Soar Cognitive Architecture*. MIT Press.

## 生理模型

- Guyton, A. C., Coleman, T. G., & Granger, H. J. (1972). Circulation: Overall regulation. *Annual Review of Physiology*, 34, 13–44. https://doi.org/10.1146/annurev.ph.34.030172.000305
- Bergman, R. N., Ider, Y. Z., Bowden, C. R., & Cobelli, C. (1979). Quantitative estimation of insulin sensitivity. *American Journal of Physiology*, 236(6), E667–E677. https://doi.org/10.1152/ajpendo.1979.236.6.E667 （血糖-胰島素最小模型）
- Dalla Man, C., Rizza, R. A., & Cobelli, C. (2006). Mixed meal simulation model of glucose-insulin system. *2006 International Conference of the IEEE Engineering in Medicine and Biology Society*, 307–310. https://doi.org/10.1109/iembs.2006.260810 （口服輸入的雙區間腸道吸收）
- American Diabetes Association. (2021). 2. Classification and diagnosis of diabetes: *Standards of Medical Care in Diabetes—2021*. *Diabetes Care*, 44(Suppl. 1), S15–S33. https://doi.org/10.2337/dc21-s002 （血糖曲線驗收範圍：空腹 < 100、2 小時 < 140 mg/dL）
- Dickerson, S. S., & Kemeny, M. E. (2004). Acute stressors and cortisol responses: A theoretical integration and synthesis of laboratory research. *Psychological Bulletin*, 130(3), 355–391. https://doi.org/10.1037/0033-2909.130.3.355 （急性壓力的皮質醇反應：峰值 20–40 分、幅度 +50–90%）
- Clow, A., Hucklebridge, F., Stalder, T., Evans, P., & Thorn, L. (2010). The cortisol awakening response: More than a measure of HPA axis function. *Neuroscience & Biobehavioral Reviews*, 35(1), 97–103. https://doi.org/10.1016/j.neubiorev.2009.12.011 （甦醒反應：醒後 30–45 分內 +50–75%）
- Whipp, B. J., & Wasserman, K. (1972). Oxygen uptake kinetics for various intensities of constant-load work. *Journal of Applied Physiology*, 33(3), 351–356. https://doi.org/10.1152/jappl.1972.33.3.351 （運動起始的指數動力學：基本分量 τ ≈ 20–45 s）
- Cole, C. R., Blackstone, E. H., Pashkow, F. J., Snader, C. E., & Lauer, M. S. (1999). Heart-rate recovery immediately after exercise as a predictor of mortality. *New England Journal of Medicine*, 341(18), 1351–1357. https://doi.org/10.1056/nejm199910283411804 （心率恢復：健康者運動後第一分鐘下降 ≥ 12 bpm）
- Cretikos, M. A., Bellomo, R., Hillman, K., Chen, J., Finfer, S., & Flabouris, A. (2008). Respiratory rate: the neglected vital sign. *Medical Journal of Australia*, 188(11), 657–659. https://doi.org/10.5694/j.1326-5377.2008.tb01825.x （靜止呼吸率正常帶 12–20/min）
- O'Driscoll, B. R., Howard, L. S., & Davison, A. G. (2008). BTS guideline for emergency oxygen use in adult patients. *Thorax*, 63(Suppl. 6), vi1–vi68. https://doi.org/10.1136/thx.2008.102947 （多數成人目標血氧飽和度 94–98 %）
- Borbély, A. A. (1982). A two process model of sleep regulation. *Human Neurobiology*, 1(3), 195–204.
- Daan, S., Beersma, D. G., & Borbély, A. A. (1984). Timing of human sleep: Recovery process gated by a circadian pacemaker. *American Journal of Physiology*, 246(2), R161–R183. https://doi.org/10.1152/ajpregu.1984.246.2.R161 （睡眠壓力的時間常數 18.2 h / 4.2 h）
- Czeisler, C. A., Duffy, J. F., Shanahan, T. L., Brown, E. N., Mitchell, J. F., Rimmer, D. W., et al. (1999). Stability, precision, and near-24-hour period of the human circadian pacemaker. *Science*, 284(5423), 2177–2181. https://doi.org/10.1126/science.284.5423.2177
- Stolwijk, J. A. J. (1971). *A Mathematical Model of Physiological Temperature Regulation in Man*. NASA Contractor Report CR-1855.
- Hester, R. L., Brown, A. J., Husband, L., Iliescu, R., Pruett, D., Summers, R., & Coleman, T. G. (2011). HumMod: A modeling environment for the simulation of integrative human physiology. *Frontiers in Physiology*, 2, 12. https://doi.org/10.3389/fphys.2011.00012

## 變異與統計真實性

見 [VARIABILITY.md](VARIABILITY.md)。

- Baddeley, A. D. (1966). The capacity for generating information by randomization. *Quarterly Journal of Experimental Psychology*, 18(2), 119–129. https://doi.org/10.1080/14640746608400019
- Wagenaar, W. A. (1972). Generation of random sequences by human subjects: A critical survey of literature. *Psychological Bulletin*, 77(1), 65–72. https://doi.org/10.1037/h0032060
- Daniels, G. S. (1952). *The "Average Man"?* Technical Note WCRD-53-7. Wright Air Development Center, U.S. Air Force.
- Lipsitz, L. A., & Goldberger, A. L. (1992). Loss of "complexity" and aging: Potential applications of fractals and chaos theory to senescence. *JAMA*, 267(13), 1806–1809. https://doi.org/10.1001/jama.1992.03480130122036
- Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996). Heart rate variability: Standards of measurement, physiological interpretation, and clinical use. *Circulation*, 93(5), 1043–1065. https://doi.org/10.1161/01.CIR.93.5.1043
- Tanaka, H., Monahan, K. D., & Seals, D. R. (2001). Age-predicted maximal heart rate revisited. *Journal of the American College of Cardiology*, 37(1), 153–156. https://doi.org/10.1016/S0735-1097(00)01054-8
- Garfinkel, S. N., Seth, A. K., Barrett, A. B., Suzuki, K., & Critchley, H. D. (2015). Knowing your own heart: Distinguishing interoceptive accuracy from interoceptive awareness. *Biological Psychology*, 104, 65–74. https://doi.org/10.1016/j.biopsycho.2014.11.004
- Ratcliff, R. (1979). Group reaction time distributions and an analysis of distribution statistics. *Psychological Bulletin*, 86(3), 446–461. https://doi.org/10.1037/0033-2909.86.3.446
- Vulkan, N. (2000). An economist's perspective on probability matching. *Journal of Economic Surveys*, 14(1), 101–118. https://doi.org/10.1111/1467-6419.00106
- Kirk, R., Mediratta, I., Nalmpantis, C., Luketina, J., Hambro, E., Grefenstette, E., & Raileanu, R. (2024). Understanding the effects of RLHF on LLM generalisation and diversity. *ICLR 2024*. https://arxiv.org/abs/2310.06452 （偏好微調對輸出多樣性的影響）

## 行為與動力學

- Charnov, E. L. (1976). Optimal foraging, the marginal value theorem. *Theoretical Population Biology*, 9(2), 129–136. https://doi.org/10.1016/0040-5809(76)90040-X （網格世界中「食物點長回一定程度才值得前往」的依據）
- Uhlenbeck, G. E., & Ornstein, L. S. (1930). On the theory of the Brownian motion. *Physical Review*, 36(5), 823–841. https://doi.org/10.1103/PhysRev.36.823 （HRV 與情緒波動所用的 Ornstein–Uhlenbeck 過程）

## 開源生理引擎與標準

- **Pulse Physiology Engine** — Kitware, Inc. 開源全身生理引擎。<https://pulse.kitware.com>
- **BioGears** — Applied Research Associates. 開源人體生理引擎。<https://www.biogearsengine.com>
- **FMI (Functional Mock-up Interface)** — Modelica Association 的模型交換與共模擬標準。<https://fmi-standard.org>

## 程序化生成參考實作

- **abyssal-garden** — Noniv. 單檔 WebGPU 程序化海底世界（MIT）：密度場地形、Surface Nets、生態規則撒點、決定論種子。管線分析與採用評估見 [WORLDGEN.md](WORLDGEN.md)。<https://github.com/Noniv/abyssal-garden>

> 書目已於 2026-10-20 逐筆核對（2026-10-24 新增的 Daan、Czeisler、Charnov、Uhlenbeck & Ornstein 亦已對照 Crossref 與 doi.org 核對）：期刊論文對照 Crossref 與 PubMed，技術報告對照 DTIC / NASA NTRS 原始文件，書籍對照出版社與圖書館目錄。2026-11-16 新增的 Dalla Man、ADA、Dickerson & Kemeny、Clow、Whipp & Wasserman、Cole、Cretikos、O'Driscoll 等八筆已對照 Crossref（DOI、卷頁、作者、年份一致）。2026-11-18 新增的 Rescorla（1988）、Schultz、Kandel（2001）、Ardiel & Rankin、Berg & Brown 五筆已對照 doi.org／Crossref 核對（DOI、卷期頁、作者、年份一致）；Rescorla & Wagner（1972）與 Kamin（1969）為書籍章節，無 DOI，對照原著書目。同日新增的 Julius & Basbaum（2001）與 Mendell（1966）已對照 Crossref 核對（DOI、卷期頁、作者、年份一致）。同批新增的 Aston-Jones & Cohen（2005）、Dayan & Huys（2009）、Rankin 等（2009）三筆亦已對照 Crossref 核對（DOI、卷期頁、作者、年份一致；Rankin 等作者僅列前四位，全文共十位）。2026-11-26 新增的 McGaugh（2004）已對照 Crossref 核對；Thorndike（1911）與 O'Keefe & Nadel（1978）為書籍，無 DOI，對照原著書目。2026-11-27 新增的 Grossberg & Schmajuk（1989）與 Ludvig、Sutton & Kehoe（2008）已對照 Crossref 核對（DOI、卷期、作者、年份一致）。2026-11-30 新增的 Seth, Suzuki & Critchley（2012）、Paulus & Stein（2006）、Feldman & Friston（2010）、Rhudy & Meagher（2000）與 Seth & Friston（2016）、Tolman（1948）、Pfeiffer & Foster（2013）與 von Holst & Mittelstaedt（1950）、Blakemore 等（1998、2000）、Fleming & Lau（2014）、Garfinkel 等（2013）、Botvinick & Cohen（1998）、Armel & Ramachandran（2003）、Seyfarth 等（1980）、Jürgens（2002）、Darwin（1872，DOI 為 1998 重印版）與 Seyfarth & Cheney（2003）已對照 Crossref 核對（DOI 一致；Seth 等 2012 的 DOI 年份為 Frontiers 的卷期編號慣例，論文發表於 2012 年）。
> 新增引用時請附上 DOI 或原始出處連結；如發現錯誤歡迎發 PR 修正。
