# 主題故事影片生成器（本機出片 · 多用途）

**你打主題 → AI 寫廣東話劇本＋自由設計場景 → 本機一鍵生成 MP4。**

呢個係一個**多用途嘅本機動畫生成器**，唔係單一產品工具：任何題材（飛出太空、海底尋寶、城市天台、恐龍島…）都可以出片。
`SCOUT 3D` 只係**其中一個可選角色繪製器**（用嚟準確重現童軍制服／徽章），
**唔用 SCOUT 3D 一樣出到片**；故事、世界觀、場景、道具、服裝全部由 AI 自由創作。

## 目录
- AGENTS.md - 俾 AI 睇嘅工作守则
- specs/ - 99 份风格说明书
- prompts/ - 可直接贴去 ARENA.AI 嘅 prompt
- src/ - 2D 雙風格引擎 + **SCOUT 3D 立體角色／場景元件庫**
- assets/scout3d/ - 由 `playerkousas-rgb/SCOUT3D` 官方程式規則直接編譯之精確 3D 人仔比例、徽章座標（`scout3d_rig_data.json`）與 48 張官方透明底徽章 PNG
- presets/ - **可無限重用嘅 3D 角色設定卡（`.json`）**，一次設定演員即可跨集數直接調用
- episodes/ - SCOUT 3D 各集獨立劇本檔（頂頭第 1 行即改粵語字幕）
- tools/ - **3D 主題故事影片生成器 HTML 工具（v3.0，支援 AI 自由場景）**
- output/ - 渲染輸出嘅 MP4 與 Contact Sheet（本機生成）

---

## SCOUT 3D 立體動畫元件庫 ＆ Windows CMD 使用方法

### 1. 核心 3D 元件清單（`src/` ＆ `assets/scout3d/`）
- `src/engine3d.py`：純 Python + NumPy 向量化 3D Ray-Primitive Z-Buffer 攝影棚渲染引擎（支援圓滑膠囊、橢球、圓角方塊、柔和陰影與 `add_textured_patch_3d` 高清 RGBA 透明裁切徽章貼片）。
- `src/scout3d_characters.py`：100% 讀取 `SCOUT3D` 官方 `body.js` + `badgeLayout.js` + `*_rules_v1.0.json` 編譯數據（`assets/scout3d/scout3d_rig_data.json`），精確還原七大制服組別（`grasshopper` 小童軍、`cub` 幼童軍、`scout` 童軍、`sea_scout` 海童軍、`air_scout` 空童軍、`venture` 深資童軍、`leader` 成年領袖）、綠底紅邊左肩斜落右腰專章帶（壓於領巾之下）、2×2 菱形專科章、右袖旅章＋地域／區章並排＋小隊章、以及 `CHARACTER_PRESETS` 可重用 3D 演員庫。
- `scripts/compile_scout3d_rig.mjs`：如需同步最新 `SCOUT3D` 規則，可一鍵由 `SCOUT3D` 源碼重新編譯 `assets/scout3d/`（一般本機 `CMD` 出片完全唔需要裝 Node.js）。
- `src/scout3d_whatif.py`：《如果系列 EP.01：如果你有 SCOUT 3D》完整渲染管線。
- `src/scout3d_runner.py`：通用劇本＋香港廣東話配音執行引擎（支援 `--b64 z_...` 短碼免開檔直接貼落 Windows `CMD` 一鍵出片；內置 `edge-tts` 香港廣東話自然語音合成、**按 `edge-tts` 實測語音長度精準鎖定每鏡秒數（零死空氣）**、以及 BGM 自動壓聲 Ducking；
  另支援 **右下角超小「© SCOUT SYSTEM」水印**（預設只喺片中中間出現 3 秒、有淡入淡出、唔會遮字幕；可用 `watermark: {"enabled": false}` 關閉或自訂文字／`show_sec`）、`story_section`（`grasshopper`／`cub`／`scout`／`sea_scout`／`air_scout`／`venture`／`leader`，貼咗 `S3D1_...` 穿搭碼時以穿搭碼為準）、`actor_skin`（`human`／`ai_robot`）、**`characters` 多角色陣容（1–5 人，每人可獨立支部／真人或 AI／自己嘅制服碼）**，以及 **`camera` 運鏡（可全片固定，亦可逐鏡指定；共 11 種）**）。
- `tools/3D主題故事影片生成器_v3.1.html`：純前端單檔工具（對齊 `© SCOUT SYSTEM` 介面；支援 **15s / 30s / 45s / 60s / 90s 彈性片長**、**主角支部**、**真人／AI 機械人**、`S3D1_...` 制服碼，簡化成 **「一鍵複製 CMD 出片指令」**）。
  - **🎯 主題自由**：打咩主題就寫咩故事（太空、海底、城市、魔法…），唔會夾硬拉返童軍營地；`SCOUT 3D` 只負責角色畫風。
  - **🏞️ AI 自由場景（v3.1 重點）**：AI 用 6 種基本形狀砌 `scene.objects`（位置／大小／顏色／發光／動畫／散佈），可以發明土星環、冰洞、糖果屋；冇場景名單。人手打一句描述，AI 翻譯成 objects。
  - **🎨 逐鏡 AI 重畫場景**：每鏡自由文字框，打「土星環上面有條冰跑道」→ AI 即場砌；亦可揀「AI 自動導演／我揀運鏡／我全權話事」。
  - **👥 多角色陣容**：最多 5 位，每位可獨立支部、真人／AI、自己嘅 `S3D1_...` 制服碼、自己嘅進度性獎章級別（v3.7）。
  - **水印**：右下角超小「© SCOUT SYSTEM」，只喺片中中間出現 3 秒（可關）。

### 2. 本機更新與安裝（Windows CMD）
```bat
cd /d D:\makemovie
git pull
pip install -r requirements.txt
```
> 💡 即使忘記手動安裝新套件，`scout3d_runner.py` 首次啟用廣東話配音時亦會自動幫你安裝 `edge-tts`。

### 3. 本機極速出片流程（支援 `SCOUT 3D` 穿搭碼 · 免經 Git · 直接貼落 CMD 即刻整片）
1. 用瀏覽器或放入 Gemini Canvas 打開 `tools/3D主題故事影片生成器_v3.1.html`
2. 第 1 步先揀 **目標片長**（15 秒～90 秒，自動配對合理分鏡範圍）＋ **主角支部**（可留空由 AI 判斷）＋ **主角類型**（可留空由 AI 判斷，AI／機械人故事會出 3D 機械人角色），並可選填貼入由 `SCOUT 3D` 複製過嚟嘅 **`S3D1_...` 角色穿搭碼**；想成團有唔同支部，可撳 **「＋ 加一位角色」**（最多 5 人，每人可獨立制服碼），再揀 **AI 導演／我揀運鏡／我話事**
3. 第 2 步打 **主題**（例：`飛出太空`、`海底尋寶`、`如果有個 AI 加入小童軍`），再撳 **「🤖 AI 全自動」** 或 **「✍️ 我作大綱」**：AI 會寫廣東話旁白，**同時自己設計每鏡場景**（唔使你自己揀 preset）
4. 撳右邊 **「📋 一鍵複製 CMD 出片指令」** ➔ 貼落 Windows `CMD` 按 **Enter**，即喺 `output\<檔名>.mp4` 生成 3D 影片（廣東話配音＋字幕＋BGM＋你嘅角色制服）。

### 4. 內置 21 個 3D 鏡位（9 個真實童軍故事場景 ＋ 12 個制服／徽章示範）
**故事場景（純原創童軍故事預設只用呢批）**
`story_arrival_meet`（到達集會打招呼）· `story_group_chat`（小隊圍圈傾偈）· `story_leader_briefing`（領袖講解任務）· `story_challenge_oops`（遇到難題／蝦碌）· `story_camp_outdoors`（戶外營地帳篷松樹）· `story_team_task`（小隊合作）· `story_campfire_night`（營火晚會）· `story_hero_closeup`（主角近鏡）· `story_happy_salute_end`（齊齊敬三指禮）

**制服／徽章示範（有 GitHub 連結或重點講徽章先會用）**
`disaster_wrong_badges` · `scout3d_auto_snap` · `closeup_chest_badges` · `closeup_right_sleeve` · `closeup_left_sleeve` · `leader_guide_explain` · `turntable_360_closeup` · `mom_turntable_sew` · `camp_eve_ready` · `mom_and_kid_proud` · `section_parade` · `dual_salute_praise`

> 例：只打 `如果有個AI 加入小童軍`（GitHub 留空）→ AI 會寫 `story_section: grasshopper`＋`actor_skin: ai_robot`，3D 畫面就係一個著住小童軍橙色活動服＋棗紅領巾嘅 AI 機械人，喺集會、營地、營火會同隊員一齊活動，最後齊齊敬禮，完全唔會變 `SCOUT 3D` 廣告。

### 5. AI 自由場景（冇清單：AI 用基本形狀自己砌）

場景唔係由 preset／props 名單揀。每一鏡嘅 `scene.objects` 由 AI 用 6 種引擎基本形狀砌出嚟，
所以「土星環」、「冰洞」、「糖果屋」、「恐龍骨架」都可以即場發明。**冇 `scene` 就照舊用 `preset`**，舊劇本完全兼容。

```json
{
  "episode_id": "ai_scene_test",
  "shots": [{
    "duration": 3.4,
    "camera": "auto",
    "scene": {
      "objects": [
        {"shape": "ring", "pos": [0, 0.12, -5], "size": [2.5, 0.1], "tube": 0.05,
         "color": "#E8D5A8", "count": 64, "rot": [10, 0, -6]},
        {"shape": "sphere", "pos": [0, 0.12, -5], "size": [0.75], "color": "#D6A26A"},
        {"shape": "box", "pos": [0, 0.02, -1.7], "size": [1.5, 0.04, 0.45],
         "color": "#BFE9FF", "roughness": 0.15, "rot": [0, -12, 0]},
        {"shape": "ellipsoid", "pos": [-1.8, 2.4, -6.5], "size": [0.1, 0.1, 0.1],
         "color": "#FFFFFF", "glow": 0.9,
         "repeat": {"count": 40, "area": [[-4, 4], [0.5, 4.5], [-8, -4]]}}
      ],
      "sky": {"top": "#0A0E22", "bottom": "#2A2144"},
      "floor": false,
      "framing": "wide",
      "float": true
    },
    "narration": "土星環上面有條發光冰跑道。",
    "subtitle": "土星環上面\n有條發光冰跑道"
  }]
}
```

**6 種 shape**

| shape | size 意思 |
|---|---|
| `sphere` | `[半徑]` |
| `ellipsoid` | `[rx, ry, rz]`（拉長／壓扁） |
| `box` | `[半邊長 x, y, z]`，`bevel` 控制圓角 |
| `capsule` / `cylinder` | `[半徑, 長度]`，`axis: x/y/z` |
| `ring` | `[半徑, 粗幼]`，`tube`、`count` 控制每節粗細／密度 |

每個 object 亦可加：`rot`（度）、`color`、`glow` 0–1、`roughness`、`anim`（`bob` / `drift` / `spin` / `pulse`）、
`repeat`（`count` + `area` 散佈，適合星星／碎石／螢火蟲）。
scene 層可用：`sky`、`floor`（`{color,y}` 或 `false`）、`framing`、`float`、`cast:false`（純景物空鏡）。

> `kind`（space／city／snow…）同 `props` 只係可選捷徑，唔再係限制；AI 用 `objects` 就唔會加預設 props。

```bat
python src/scout3d_runner.py --list-shapes
python src/scout3d_runner.py --spec episodes/story_example.json
```

### 5b. 喺 Gemini Canvas 直接測試 AI（免本機 key）

HTML 第 2 步下面有 **「🧪 AI 場景測試（唔出片）」**：打一句場景描述，撳一下，
就會用 Canvas 自動注入嘅 Gemini Key 問 AI，即場顯示 **AI 原始回覆＋格式驗證**。
唔會出片、唔會改劇本，用嚟確認 AI 真係有砌 `objects`，定係偷懶用 preset。

生成故事之後，如果 AI 冇出場景，預覽會顯示 **「⚠️ preset（AI 未出場景）」**，
狀態欄亦會講有幾鏡缺場景，唔會再靜靜哋當成功。

### 5c. 真實 AI 測試 script（可選，本機用）

HTML 每一鏡都有 **「場景描述」自由文字框**：你打字，撳 **「🎨 叫 AI 用呢段描述重畫場景」**，
AI 會將你嘅描述翻譯成 `scene.objects`，再寫入 CMD payload。
第 2 步亦可以填「場景／世界觀描述」，生成故事時一次過交畀 AI。

想喺 terminal 直接測試 AI（唔經 UI）：

```bat
set GEMINI_API_KEY=你的key
python scripts/ai_scene_test.py --text "土星環上面有條發光冰跑道，遠處見到地球" --raw-out output/ai_raw.txt --render
```

- 你打嘅字直接送去 Gemini，AI 自己決定物件、顏色、位置、動畫
- Script 只做**格式驗證**（`normalize_episode_spec`），唔會幫 AI 改場景內容
- `--raw-out` 會保存 AI 原始回覆，方便 debug
- `--render` 會直接用 AI 回傳嘅 JSON 出 MP4（**冇人手寫嘅場景**）
- 如果 AI 亂作 shape，script 會報錯並印出可辨識嘅 6 種形狀
- 已經有 AI 原始回覆？`--raw-file output/ai_raw.txt` 可以離線驗證／渲染

### 5d. 語音引擎（edge-tts / Piper / Coqui / 自訂指令）

配音唔再焊死喺 edge-tts。spec 加三個欄位就得，留空即沿用 edge-tts：

```json
{
  "voice": "zh-HK-HiuMaanNeural",
  "voice_rate": "+6%",
  "voice_engine": "piper",
  "voice_model": "D:/tts/voices/zh_CN-huayan-medium.onnx",
  "tts_command": "mytts --in {text_file} --out {out}"
}
```

| `voice_engine` | 需要 | 粵語？ | 備註 |
|---|---|---|---|
| `edge`（預設） | 網絡 | ✅ HiuMaan / WanLung 等 | 免費微軟雲端，暫時係粵語最自然 |
| `piper` | `pip install piper-tts` ＋ ONNX 聲線 | ❌ 只有普通話 | 純 CPU、極快、完全離線；`PIPER_BIN` 可指定 exe |
| `coqui` | `pip install TTS` ＋ 模型名 | ✅ 有粵語社群模型 | 較慢，第一次會落模型；`voice_model` 填 Coqui 模型名 |
| `command` | 任何本機 TTS CLI | 睇你用邊個 | 支援 `{out}`（輸出檔）、`{text_file}`（逐句文字）、`{text}`、`{voice}` |

重點：**目前冇大型歐洲開源引擎出到粵語**（Kyutai Pocket TTS 只有 6 種歐洲語言；Piper 44 個 locale 得普通話，冇粵語）。
所以粵語預設仍然係 edge-tts，其他語言／完全離線就可以揀 Piper 或 Coqui。

本機亦可以直接用 CLI 指定（會覆寫 spec）：

```bat
python src/scout3d_runner.py --spec episodes/story_example.json --tts-engine piper --tts-model D:\tts\voices\zh_CN-huayan-medium.onnx
python src/scout3d_runner.py --b64 z_xxx --tts-engine command --tts-command "mytts --in {text_file} --out {out}"
```

HTML 第 3 步有 **「🔊 語音引擎（進階）」** 摺疊欄：填一次就會寫入 CMD payload，唔使改 Python。
合成失敗（模型未裝、指令錯）只會令該鏡轉純 BGM，唔會令成套片 crash。

### 6. 多角色 ＋ 運鏡 spec 寫法（`characters` / `camera`）

```json
{
  "episode_id": "scout_story_multi_section",
  "story_section": "grasshopper",
  "actor_skin": "ai_robot",
  "camera": "auto",
  "characters": [
    {"name": "AI", "section": "grasshopper", "actor_skin": "ai_robot"},
    {"name": "小明", "section": "cub"},
    {"name": "阿珍", "section": "scout", "uniform_code": "S3D1_..."}
  ],
  "shots": [
    {"preset": "story_arrival_meet", "camera": "push_in", "duration": 3.0, "narration": "…", "subtitle": "…"},
    {"preset": "story_group_chat", "camera": "orbit_left", "duration": 3.0, "narration": "…", "subtitle": "…"}
  ]
}
```

- `characters`：最多 5 位；第一位係主角。每項可加 `section`（7 個支部）、`actor_skin`（`human`／`ai_robot`）、`uniform_code`（`S3D1_...`，貼咗就以碼為準）、`species`（動物）同 `outfit`（AI 設計服裝）。舊 spec 冇 `characters` 會自動當單一主角。
- `camera`：`auto`（跟場景原有運鏡）／`push_in`／`pull_out`／`pan_left`／`pan_right`／`tilt_up`／`orbit_left`／`orbit_right`／`crane_up`／`low_angle`／`handheld`。可以寫喺 episode 做預設，亦可以每鏡覆蓋。

### 6b. 動物角色 ＋ AI 自訂服裝（`species` / `outfit`）

動物角色係**由零砌**（頭、吻、耳、尾、手腳都係自己嗰套），**唔係喺人類頭上貼耳仔**，所以任何角度都唔會有人頭穿崩。

```json
{
  "characters": [
    {"name": "阿貓", "species": "cat", "outfit": {"style": "hoodie", "top": "#E8553E", "bottom": "#31456B", "accent": "#FFD24A"}},
    {"name": "羊羊", "species": "sheep", "outfit": {"style": "dress", "top": "#7FB2E5", "accent": "#FFF2B8"}},
    {"name": "汪汪", "species": "dog", "outfit": {"style": "spacesuit", "top": "#EDEFF4", "accent": "#59E0FF"}}
  ]
}
```

- `species`：`cat`／`sheep`／`dog`／`rabbit`／`bear`／`fox`／`panda`（亦接受中文「貓」等）；留空或 `human` 就照舊出童軍制服人仔。可以寫喺 episode 頂層（主角用）或每個角色自己嗰項。
- `outfit.style`：`tee`／`hoodie`／`dress`／`spacesuit`／`armor`／`cape`／`raincoat`；`top`／`bottom`／`accent` 係 `#RRGGBB`，留空就用該物種嘅預設配色。
- `posture`：`biped`（預設，企喺度講嘢／著衫）或 `quadruped`（四足，識行路／跑步；會自動 3/4 鏡頭＋對角步態）。可以寫喺 episode 頂層或每個角色。
- 物種細節：貓有額頭虎斑＋鬚、狗有單邊眼罩斑＋垂耳、羊有羊毛冠／羊毛身、兔有長耳＋兔牙、狐狸有長吻＋白尾尖、熊貓有黑眼圈＋黑耳。全部識**定時眨眼**，表情支援 `happy`／`nervous`／`surprised`。
- 動物同真人可以同一鏡混合出場（最多 5 位），制服片完全唔受影響；四足角色會自動調低鏡頭，唔會影住天空。
- HTML 第 1 步有 **「🐾 主角物種」**、**「👕 主角服裝」**、**「🐾 動物姿勢」**；每位配角亦有自己嘅物種／服裝／姿勢 dropdown。留空＝由 AI 按故事決定。
- AI 編劇 prompt 已經加入劇本工藝規則：2 秒 hook、想要→阻礙→轉折→自己解決→回味、每鏡要有睇得到嘅動作、角色性格差異、廣東話語氣詞、禁止重複句式、字幕係金句（每行 ≤ 12 字）。

```bat
python src/scout3d_runner.py --spec episodes/story_example.json
python src/scout3d_runner.py --list-presets
python src/scout3d_runner.py --list-cameras
python src/scout3d_runner.py --list-scenes
python src/scout3d_runner.py --list-props
```

### 6c. 畫面質素（v3.2 視覺升級）

分工：**劇本、場景、運鏡全部由 AI（Gemini）寫**；本機引擎淨係負責「畫面靚」。v3.2 改咗嘅嘢：

| 項目 | 效果 |
| --- | --- |
| 無限地面 | AI 用一大塊 box 做地面（`shape:"box"`、`py ≤ 0.25`、`sx/ sz ≥ 1.2`）時，引擎自動延伸成同色無邊地面，塊 box 會自動收埋 → 冇浮空平台硬邊 |
| 電影調色 | 天空主光暈、太陽／月光輝、遠景大氣霧（只落前景，唔會洗白天空）、發光體泛光、輕微 S 曲線＋加暖＋暗角 |
| 角色接地 | 真人／動物／四足角色腳下都有柔和接觸陰影（世界座標跟腳位） |
| 環形平滑 | `shape:"ring"` 會按圓周自動加密珠數，土星環唔會變珠鏈 |
| 天空氛圍 | 天空底部夠暗（< 0.16）自動加星空；日間戶外自動加幾朵雲；AI 自己砌咗 `objects` 就唔會再塞舊 preset 道具 |
| 構圖規則 | HTML 嘅 AI prompt 有【構圖規則】：三層景深、地平線壓低、角色頭頂留白、主色 ≤ 3、大細對比 10:1、發光物 ≤ 3，並提示「畀一塊 ≥ 3×3 地面 box」 |

想驗一張定格（720p 一格約 0.7–1.2 秒；106 格約 42 秒）：

```bat
python -c "import sys,json; sys.path.insert(0,'src'); import scout3d_runner as r; n=r.normalize_episode_spec(json.load(open('episodes/story_example.json'))); r.render_shot_3d_frame(n,10).save('still.png')"
```

### 6d. 唔想角色著制服？場景又唔轉？（v3.3）

三個最常撞到嘅卡死位，v3.3 已經拆咗：

| 你想做 | 以前點解做唔到 | 而家點做 |
| --- | --- | --- |
| 主角唔著童軍制服 | 「支部」只有 7 個童軍支部，預設硬食小童軍 | 快速卡第一個係 **👕 便服**；「主角支部」dropdown 亦有 **便服（唔著制服）**。故事唔關童軍時預設就係便服，AI 用 `outfit` 配衫（tee／衛衣／裙／太空衣／盔甲／斗篷／雨衣） |
| 揀咗服裝但角色仲係制服 | 制服模式根本唔會用 `outfit` | 揀任何服裝會自動轉便服模式（制服模式唔會用自訂服裝） |
| 改咗場景但畫面冇變 | 該鏡有 AI 場景時，`scene` 永遠贏過 preset，dropdown 似壞咗 | 一改 preset 即刻清走該鏡 AI 場景；另有 **🧹 清走場景** 按鈕 |
| 切「我全權話事」再切返 AI | AI 場景／逐鏡運鏡被直接刪掉 | 會備份，切返 AI 導演會還原 |
| 開機就係「飛出太空」6 鏡 | 首頁載入咗示範劇本 | 首頁改成空白 3 鏡；想睇示範撳 **💡 載入示範劇本** |
| reload 之後劇本冇咗 | 完全冇存檔 | 自動存 localStorage（劇本／場景／角色／導演模式） |

便服 spec 寫法（AI 會自己填）：

```json
{
  "story_section": "casual",
  "outfit": {"style": "hoodie", "top": "#E8553E", "bottom": "#2E3A59", "accent": "#FFD24A"}
}
```

`section: "casual"` 嘅真人角色會用童軍 rig 嘅身形／表情，但無帽、無領巾、無徽章、無袋蓋，衫褲顏色由 `outfit` 決定；動物角色本身就唔著制服，`outfit` 照用。

### 6e. 「我揀咗，但出嚟唔係嗰樣」三連環（v3.4）

三個症狀各自有唔同根源，以前全部靜靜雞失敗，所以睇落好似「設定唔 work」：

| 症狀 | 真正原因 | v3.4 點修 |
| --- | --- | --- |
| 揀咗便服，出嚟仍然係童軍制服 | 網站 HTML（Vercel）已經係 v3.3，但你部機 `src` 仲係 v3.2。舊引擎唔識 `"casual"`，會行 `if default_section not in SECTION_STYLES: default_section = "scout"`，靜靜雞變回制服 | ① 未知支部唔再退童軍：有 `outfit`／`species` 線索就退 **便服**，而且一定印警告；② 一鍵 CMD **出片前自動驗版本**，舊版會印「請先 `git pull origin main`」再繼續 |
| 揀咗 30 秒，出片 54 秒 | 舊公式假設每字 0.135 秒（＝每分鐘 444 字，冇可能）；真實廣東話＋6% 約 **0.181 秒／字**。加上 AI 可以交 8 鏡 × 280 字，而全程冇任何地方限制鏡數／字數；runner 配音後又用實測語音長度覆寫每鏡秒數 | ① 介面改用真實語速估算，**顯示嘅秒數就係出片長度**（你嗰條 280 字 8 鏡，新公式算出 54.4 秒，同你實際見到嘅 54 秒對得上）；② 每個片長計劃嘅字數重新校準（30 秒＝126–147 字）；③ AI 交多過鏡數上限／超字數會**即場按目標剪短**（剪喺分句位，字幕保留），並喺預覽上方寫明「已按 30 秒目標剪短 N 句」；④ runner 出片前後都會印「目標 X 秒 / 實際 Y 秒」對帳 |
| 叫 AI 生成，故事又係同一條 | AI 唔知上一條片寫過乜；reload 又會載返舊 draft，於是次次都係「宣傳部最後一日」 | 生成時把**上一條片嘅旁白**列成「絕對唔可以重複」清單（連 EP 名、系列名），`episode_slug` 撞名會自動加後綴，唔會覆蓋舊片 |
| 每條片個景都好似一樣 | AI 唔寫 `scene.sky`，嗰 8 鏡就全部跌落同一個預設深藍底；每鏡又只得 2–3 件抽象物件 | ① prompt：每鏡 **最少 6 件物件**（背景／中景／前景三層）＋**必須寫 `scene.sky` 同地面色**，相鄰鏡唔可以同景；② 引擎：AI 冇寫天空色時，按該鏡物件主色自動配一對天空色（冷物件→藍調黃昏、暖物件→橙調黃昏），見 `preview/scene_palette_auto.png`；③ 場景太單薄會喺 console 提示第幾鏡 |

出片前想確認本機版本（有 `casual` 就代表 v3.3+）：

```bat
cd /d D:\makemovie
git pull origin main
findstr /C:"casual" src\scout3d_characters.py
```

`0.181 秒／字` 係用你嗰條片校準出嚟（280 字 → 54 秒）。如果你把語速調快，估算會自動跟住變，所以「預估秒數」同「實際片長」應該長期對得上。

### 6f. 徽章資產已內置（v3.5）—— clone 落嚟就有，唔會再「缺章炸片」

以前 `makemovie` 只帶 48 個章 PNG，其餘靠出片時即場去
`raw.githubusercontent.com/playerkousas-rgb/SCOUT3D/main/public/badges/…` 下載。
網絡唔通（或者被 proxy 回錯誤頁）就會寫入一版垃圾，之後每次 render 都：

```
PIL.UnidentifiedImageError: cannot identify image file '...\badges\awards\lanyard_model_scout.png'
```

v3.5 起，SCOUT 3D 官方**全部 553 個徽章**（`public/badges/`，3.9 MB）已經直接 commit 入
`assets/scout3d/badges/`，並且：

| 改動 | 效果 |
| --- | --- |
| 刪除 runtime 下載 | `src/scout3d_characters.py` 唔再上網；以前嗰段「下載失敗照寫檔」已移除 |
| 出片前 preflight | `run_episode_dict()` 一開機就驗 spec＋rig 用到嘅章：缺檔／壞檔即刻停（`exit 2`），並列明缺邊個、應該放喺邊 |
| 唔再用合成章頂替 | 缺章就唔出片（可以選擇 `git checkout -- assets/scout3d/badges` 即時修復） |
| `manifest.json` | `assets/scout3d/badges/manifest.json`：549 個章嘅路徑、大小、sha256、來源 commit（`8f255f9d`），防止靜靜雞改壞 |
| 檢查工具 | `python src/check_badge_assets.py`（可加 `--spec` / `--b64` 驗某條片用嘅章） |
| 同步工具 | `python scripts/sync_scout3d_badges.py`（由 SCOUT3D 拉最新；或用 `--from-dir D:\SCOUT3D\public\badges` 離線同步） |

出片前想確認章庫完整：

```bat
python src\check_badge_assets.py
:: ✓ 章庫完整，全部係正常 PNG，manifest 對得上。
```

缺章時會見到（並唔會出片）：

```
[scout3d-runner] ✗ 缺失 1 個徽章圖（唔會出片）
  awards/lanyard_model_scout.png   ← 期望位置 ...\assets\scout3d\badges\awards\lanyard_model_scout.png
  解決：git checkout -- assets/scout3d/badges（章庫已經內置，缺檔多數係誤刪或 clone 未完成）
```

想加新章（例如 SCOUT3D 更新咗）：

```bat
python scripts\sync_scout3d_badges.py
python src\check_badge_assets.py
```

### 6g. 童軍進度性獎章（v3.6）

之前童軍（scout／sea／air）制服缺咗**進度性獎章**（戴喺穿著者右胸袋中央）：

| 獎章 | 檔案 |
| --- | --- |
| 童軍探索獎章 | `extra/scout_progress_pathfinder.png` |
| 童軍標準獎章（預設） | `extra/scout_progress_standard.png` |
| 童軍高級獎章 | `extra/scout_progress_advanced.png` |
| 總領袖獎章 | `extra/scout_progress_chief.png` |

改動：

1. **章圖齊料**：4 個 PNG 由 SCOUT3D `public/badges/` 同步（章庫 549 → **553**，manifest commit 更新到 `6d7ff793`）。
2. **rig data 重編**：`scripts/compile_scout3d_rig.mjs` 之前完全冇開過 `progressAward`，所以就算有圖都唔會畫；而家 `scout`／`sea_scout`／`air_scout` 嘅 state 都加咗 `progressAward: 'standard'`（想換級別就改呢個值：`pathfinder`／`standard`／`advanced`／`chief`）。
3. **章帶唔會蓋住胸袋章**：專章帶闊 13 cm，斜過右胸會遮住袋中央，所以：
   - 編譯時檢查「章帶專章 vs 胸袋章」重疊，超過 35% 就唔擺上章帶（嗰幾個章留返喺袖）；
   - 繪圖時進度性獎章壓喺章帶布面之上（`z = tor_hd + 0.60`），確保一定睇得到。
4. **檢查工具加強**：`python src/check_badge_assets.py` 而家連 rig data 用到的章都會驗（缺／壞即刻報）。

效果見 `preview/scout_progress_award.png`（白色菱形 = 童軍標準獎章）。

#### v3.7：進度章可以逐個角色揀級別

v3.6 只係「全片一律標準獎章」；而家**你揀咩就戴咩**：

- **HTML 工具**：新增「🎖️ 進度性獎章」選單（探索／標準／高級／總領袖／唔戴），預設＝標準獎章。
- **每人唔同級**：角色陣容（角色 2–5）每位都有自己嘅「進度章」下拉選單，留空＝跟主角；
  同一個鏡頭可以一個探索獎章、一個總領袖獎章。
- **spec 寫法**：頂層 `progress_award` 係全片預設，`characters[].progress_award` 逐個覆蓋：
  ```json
  {"progress_award": "standard",
   "characters": [{"section": "scout", "progress_award": "chief"},
                  {"section": "scout", "progress_award": "pathfinder"}]}
  ```
  合法值：`pathfinder`／`standard`／`advanced`／`chief`／`none`（`none` = 唔戴進度章），
  亦接受中文（探索／標準／高級／總領袖／唔戴）；唔填＝`standard`。
- **CMD 防呆**：生成 CMD 指令時會順手驗你部機嘅 `src` 識唔識 `progress_award`，
  太舊會印「請先 git pull origin main」，唔會靜靜雞戴返標準獎章。

級別對照（真實出片截圖）：`preview/scout_progress_levels.png`。

### 6h. SCOUT 3D 角色參考 → 本機出片（v3.8）

出片流程固定係：**SCOUT 3D 出角色參考（`S3D1_…` 穿搭碼）→ AI 寫劇本 → 本機 MAKEMOVIE 讀 spec 出片**。
所以「碼寫嘅嘢，本機一定畫得出」係硬要求。v3.8 補咗三條斷鏈：

1. **章圖名自動對返本機章庫**（`resolve_badge_art()`）：
   次序＝原樣 → 換 `.png`（新版 SCOUT 3D 用 `.webp`）→ 已知別名 → 同名檔唯一命中。
   - `scout_pathfinder.png` → `extra/scout_progress_pathfinder.png`
   - `extra/scout_progress_chief.webp` → `extra/scout_progress_chief.png`
   - `regions/hkir.png` → `districts/region_hkir.png`
   - `scout/prof_service_first_aider.png` → `scout_prof/service_first_aider.png`
   解析唔到照舊 **fail loud**（唔會靜靜雞出錯片）；`python src\check_badge_assets.py` 會印
   「角色參考章圖名解析：13/13 個 OK」。
2. **進度章唔再靠碼入面嗰張圖**：碼寫邊一級就跟邊一級，但圖同位置一律用本機 rig
   （4×4、右胸袋、壓喺章帶上），所以舊碼（例如示範碼寫 `scout_pathfinder.png`）一樣畫得到。
   級別來源優先次序：**spec 明確指定 > 穿搭碼 > 引擎預設（標準獎章）**。
   HTML 個選單預設係「跟 SCOUT 3D 穿搭碼」，所以你喺 SCOUT 3D 揀總領袖，貼碼落嚟就係總領袖。
3. **多角色唔會跌咗主角嘅碼**：以前加咗角色 2–5 之後，`characters` 一出現，主角嘅
   `s3d_custom` 就會被忽略（變返預設制服）；而家主角冇自己嗰條碼時會承接 spec 帶落嚟嘅角色參考。

驗證（真實出片截圖）：`preview/scout_reference_chain.png` —— 碼寫總領袖 / 碼寫探索 /
碼總領袖但 spec 揀「唔戴」/ 碼探索但 spec 揀高級，四格都跟得住。

### 6i. 幾位角色 ＝ 幾套 SCOUT 3D 制服（v3.9）

原則：**角色參考（`S3D1_…` 碼）就係真相，本機唔准估**。所以 spec 而家係逐位角色各自帶碼：

```json
"characters": [
  {"section": "scout",      "uniform_code": "S3D1_…"},   // 主角都有碼
  {"section": "sea_scout",  "uniform_code": "S3D1_…"}
]
```

- **HTML**：角色陣容第一行係「⭐ 主角」，之後每位角色一行，每行一條自己嘅制服碼；
  上面寫住「👥 5 位角色 · 🎽 5 套 SCOUT 3D 制服 · 0 位用快速制服卡」，邊個未貼一眼睇到。
- **貼碼即刻 decode**：出「✅ 海童軍 · 12 粒章 · 總領袖獎章」晶片，該行支部自動跟碼。
- **解碼失敗即鎖**：晶片紅字＋複製 CMD 掣停用（唔會出咗片先發現）。
- **runner 以碼為準**：`characters[i].uniform_code` 解到就用碼嘅支部／性別／帽／每粒章／
  進度章級別；如果 spec 寫嘅支部同碼唔同，會印
  「ℹ 角色 2（角色2）支部跟穿搭碼：sea_scout（spec 寫 scout）」再照碼畫。
- **壞碼唔會靜靜雞**：寫咗 `S3D1_…` 但解唔到（base64／zlib／JSON 壞）→ 出片前停，列出邊位角色出事；
  `uniform_code` 只寫支部字串（`"scout"`）嘅舊 spec 照舊當支部，唔會誤判。

驗證（真實出片截圖）：`preview/scout_multi_uniform_codes.png` —— 同一個鏡頭，
`characters[0]` 跟 A 碼（童軍 · 米色衫）、`characters[1]` 跟 B 碼（海童軍 · 深藍衫），兩套制服各自上身。

要更新章庫／重編 rig：

```bat
python scripts\sync_scout3d_badges.py
node scripts\compile_scout3d_rig.mjs D:\SCOUT3D assets\scout3d
python src\check_badge_assets.py
```

### 6j. 指令唔會再「輸入資料太長」（v3.10）

Windows **CMD 一句最多 8,191 字元**（連 `python … --b64 ` 前綴一齊計）。v3.9 叫每位角色貼一條碼，
5 位角色＝7,450 字元，加多兩句長旁白就爆；連 1 主角＋1 配角都可能爆（如果條碼偏大／瀏覽器冇壓縮 API）。

v3.10 四招：

1. **制服以「解碼後物件」入 spec**，唔再塞 `S3D1_` base64 字串：

   | 情況 | v3.9（塞 base64 字串） | v3.10（解碼物件） |
   |---|---|---|
   | 5 位角色各一條碼 | 7,450 字元 ⚠️ | **2,146 字元**（連前綴 2,636）✅ |

   spec 寫法（runner 舊嘅 `uniform_code` 字串照樣接受）：
   ```json
   "characters": [{ "section": "scout", "uniform": { "v": 1, "badges": [ … ] } }]
   ```
2. **長度計**：CMD 預覽下面即時顯示「✅ 指令 2,106 / 8,191 字元」；> 7,100 轉黃、> 8,000 轉紅。
3. **檔案模式**（紅色時自動啟用，唔限長度）：HTML 一鍵下載 `spec_<id>.json`（放入 `episodes\`），指令變成
   ```bat
   python src\scout3d_runner.py --spec specs\spec_scout_story_ep01.json
   ```
4. **冇壓縮 API 都照用得**：Safari／舊 Edge 冇 `CompressionStream` 時，以前會扮 `z_` 前綴但其實冇壓縮
   （大 33% 又解唔到）。而家老實出 `u_`，runner 兩種都食；真係太長就轉檔案模式。

順手加咗嘅 CMD 逃生門（唔受 8,191 限制，長指令放檔案）：

```bat
python src\scout3d_runner.py --b64 @run_cmd.txt      :: 檔案入面成條 CMD 都得（會自動搵 --b64 後面嗰段）
python src\scout3d_runner.py --b64file run_cmd.txt   :: 同上，另一種寫法
python src\scout3d_runner.py --spec spec_x.json      :: JSON 檔；檔入面放 z_／u_ payload 都食
```

驗證：HTML 自檢 **27/27**（`5 位角色指令貼得入 CMD`、`制服以物件傳`、`檔案模式指令`、
`冇壓縮 API 唔會扮 z_`、`長度計會轉檔案模式`）。真實出片：由 HTML 產生嘅 5 角色 payload
（2,146 字元）直接 `--b64 @cmd.txt` 出 144 幀 720×1280，5 位角色各自著自己嗰套制服 ——
`preview/v310_five_uniforms_cmd_len.png`。

### 6k. 對齊 SCOUT 3D v1.0 定稿（v3.11）—— 帽、章庫、rig

SCOUT 3D 1.0 最後一輪更新主要係修帽（帽冠、帽章、頭髮穿出）。本 repo 一次過對齊：

| 項目 | 之前 | 而家（v3.11） |
|---|---|---|
| 帽冠 | 一片扁橢球／一疊方塊（「帽扁扁」「帽分兩層」） | `Scene3D.add_crown()` 放樣曲面，剖面跟 1.0 `hatShape.js`（beret／cap／bucket／hard／sea） |
| 帽章 | 用最大半深估算 → 浮空或者被帽身遮住變黑圈 | 貼帽冠**實際**深度 + 0.12 cm，按高度比例擺 |
| 頭髮 | 帽冠太細，髮腳由帽下面穿出 | 帽冠加闊加高、坐落黑色膠邊上面 |
| 帽款 | 只有 cap／cubCap／beret／seaCap | 另加 `hardHat`（金邊硬帽） |
| 章庫 | 只認 `.png` | sync／compile 都支援 1.0 嘅 `.webp`（自動轉 `.png`），549 個章 0 缺圖，27 個已更新 |
| rig | — | 由 1.0 重新編譯，**5270 個數值 0 差異**（只係副檔名） |

重新同步（SCOUT3D 有新版本時）：

```bat
git clone --depth 1 https://github.com/playerkousas-rgb/SCOUT3D.git D:\SCOUT3D
python scripts\sync_scout3d_badges.py --from-dir D:\SCOUT3D\public\badges
node scripts\compile_scout3d_rig.mjs D:\SCOUT3D assets\scout3d
python src\check_badge_assets.py
```

`check_badge_assets.py` 而家會多印一行帽款覆蓋：
`帽款（SCOUT 3D 1.0）：4 款（beret, cap, cubCap, seaCap）· 帽冠剖面 5 套`。

前後對照：`preview/v311_hats_scout3d_1_0.png`（上：v3.10 扁帽；下：v3.11 真帽冠＋膠邊＋帽章貼帽面）。

### 6l. 帽 100% 跟 SCOUT 3D v1.0 模板（v3.12）

用戶要求：**全跟 SCOUT 3D，否則對唔上模板**。所以 v3.12 唔再靠人手調數，
改為「由 1.0 直接抽真相 + 逐點驗證」：

| 部分 | 來源（1.0） | 本機 |
|---|---|---|
| 帽冠曲面 | `src/three/hatShape.js` `crownGeometry()` | `src/scout3d_hats.py`（逐行直譯）+ `Scene3D.add_crown_loft()`（解析隱函數 ray-marching） |
| 帽簷／帽舌 | `brimGeometry()` | `brim_geometry()` + `Scene3D.add_superellipse_slab()` |
| 膠邊貼頭 | `sculpt.js` `skullAt()` | `skull_at()` |
| 帽章深度 | `crownFrontAt()` / 帽冠實際 max z | `crown_front_at()` |
| 帽頂鈕 | `crownTopAt()` | `crown_top_at()` |
| 尺寸／位置／角度 | `src/three/Blocky.jsx`（`Hat`／`CubHat`／`ScoutBeret`／`HardHat`／`SeaCap`／`SeaLeaderCap`） | `HAT_V10_CONSTANTS` + `_draw_headwear()` 逐句對應 |

驗證（兩個都要綠燈，否則唔准出片）：

```bat
python scripts\check_scout3d_hat_parity.py --verbose
python src\check_badge_assets.py
```

`check_scout3d_hat_parity.py` 會檢查 5 件事：
1. **帽冠曲面**：7 個真實尺寸（幼童軍男／女、貝雷帽、膠邊、小童軍帽、海童軍帽帶、硬帽）
   逐點對 1.0 網格，誤差 < 0.001 cm；
2. **帽簷**：3 個尺寸同上；
3. **頭骨剖面**：35 個取樣點（膠邊貼頭用）；
4. **擺位常數**：由 1.0 `Blocky.jsx` 原句抽數字比對（`h.w + 4.2`、`bandH 3.6`、`browY − 7.5`…）；
5. **渲染曲面**：引擎用嘅解析曲面要穿過 1.0 每一個頂點（|F| ≤ 0.02）。

SCOUT3D 有新版本時重新同步（會一併更新 `hat_parity.json`）：

```bat
git clone --depth 1 https://github.com/playerkousas-rgb/SCOUT3D.git D:\SCOUT3D
cd /d D:\SCOUT3D && npm install
cd /d D:\makemovie
node scripts\compile_scout3d_hats.mjs D:\SCOUT3D
python scripts\check_scout3d_hat_parity.py --verbose
```

本機兩個「防夾」小餘量（唔影響 1.0 公式，只係本機個頭係橢球、1.0 係方圓盒）：

- `HAT_ANTICLIP_CM = 0.35`：貝雷帽膠邊加 0.35 cm，避免同頭皮喺剪影位打交（閃斑）；
- 戴帽時頭髮收窄到 0.97 倍，唔會由帽邊穿出。

前後對照：`preview/v312_hats_parity_scout3d.png`（上：v3.11 手調；下：v3.12 跟 1.0）。

### 6m. 運鏡真係轉得到（v3.13）

舊版 `orbit_left`／`orbit_right` 最多 **14°**、`pan` 只移 0.55，所以「向左／右轉」永遠只係閃一閃，
袖章同背面完全睇唔到。v3.13 把運鏡變成**有度數嘅語言**，AI 可以自己作，唔再被 11 個 ID 綁死。

**兩種寫法（舊 spec 一字不改照用）**

```json
"camera": "orbit_360"
```

```json
"camera": {"move":"orbit","deg":270,"dir":"left","ease":"linear",
           "dist":6.0,"height":1.7,"target_y":1.45,"fov":35}
```

| 欄位 | 意思 | 範圍 |
|---|---|---|
| `move` | `orbit`（鏡頭繞住人行）／`turntable`（角色自己轉、鏡頭定住）／`dolly`／`pan`／`tilt`／`crane`／`low_angle`／`handheld` | — |
| `deg` | 轉幾多度（180＝轉到背面，360＝轉一圈零死角） | 0–360（最多 1080） |
| `dir` | `left`／`right`（順／逆時針） | — |
| `ease` | `linear`（均速，最似轉盤）／`ease`（起停有加速） | — |
| `dist` / `height` / `target_y` / `fov` | 順手改構圖 | 2–12 / 0.6–3.5 / 0.8–2.2 / 25–55 |

**逐鏡叫角色自己轉**（唔改鏡頭，只轉人）

```json
{"duration": 3.0, "turn": 360, "scene": { }}
```

`turn` 360 ＝ 由正面轉一圈返正面；`turn` 180 ＝ 全程停在背面（睇旅章）。
逐個角色寫 `characters[].turn` 就只轉嗰一位。

**新 ID**（下拉選單都有）
`orbit_180` · `orbit_360` · `turntable_180` · `turntable_360`；`orbit_left/right` 由 14° 加大到 60°。
Preset 場景用 `turntable` 會自動改用 orbit（因為 preset 嘅人仔角度寫死），一樣轉到背面。

**驗證**

```bat
python scripts\check_camera_language.py
```

7 組檢查：orbit 360 行足一圈、turntable 鏡頭唔動、舊 ID 相容（而且唔再係 14°）、
亂寫數值會夾返安全範圍、逐鏡 `turn`、片長鎖定、`fit_length: warn` 可以關。
前後對照：`preview/v313_cam360_angles.png`（上：v3.12 舊版 14°；下：v3.13 轉足 360°）。

### 6n. 劇本／場景／運鏡三樣獨立（v3.13）

HTML 第 1 步而家有三個開關，每樣「AI 全權」或者「我話事」：

| 開關 | 我話事（self） | 交 AI |
|---|---|---|
| 📝 劇本 | 貼旁白草稿（一行＝一鏡），AI 只潤飾，**唔准改劇情、唔准少鏡** | AI 由主題寫晒 |
| 🏞️ 場景 | 固定 preset（逐鏡仍然可以自己打字改） | AI 每鏡自己砌 `scene.objects` |
| 🎥 運鏡 | 全片一個運鏡（逐鏡可以個別覆蓋） | AI 自己寫 ID 或者物件（例如 `{"move":"turntable","deg":360}`） |

鎖咗邊樣，AI 回傳嗰樣就會被覆蓋返，唔會偷偷改你嘅決定。

### 6o. 片長真係鎖得住（v3.13）

舊版 `target_sec` 只係「事後對帳」：你揀 30 秒、旁白 41 秒，佢照出一條 41 秒片，只係印句警告。
而家 runner 喺**配音之前**就按目標剪：

```
[scout3d-runner] ✂️ 片長鎖定：目標 30s → 已剪 6 句，預計 30.9s
    · 第 4 鏡尾句「真係好期待呢一次嘅旅程」
```

- 先剪最長嗰句嘅尾段，唔夠就併走中間最空洞嘅一鏡（保留頭兩鏡同尾鏡）
- 想保留原文：spec 寫 `"fit_length": "warn"`
- 配音之後仍然會用**真實語音長度**鎖每鏡秒數（所以唔會剪完又變長）

### 6p. 新用戶一撳就裝好（v3.14）

以前新用戶要自己揾 clone 網址、自己知要 `pip install` 咩、裝完又唔知部機啱唔啱。
而家 HTML 右欄最上面有個 **「🆕 第一次用？先喺部機裝一次」** 面板，兩粒掣：

| 掣 | 複製咗啲乜 |
|---|---|
| 📋 複製安裝指令 | `git clone … "D:\makemovie"` → `cd /d` → `pip install -r requirements.txt` → 三句驗身 → `start "" "…\tools"` 開工具資料夾 |
| 🔄 複製更新指令 | `cd /d` → `git pull origin main` → `pip install` → 驗身 → 提醒你喺 HTML 按 **Ctrl+F5** |

- 路徑跟你填嘅 **「📁 本機 makemovie 資料夾」** 走（預設 `D:\makemovie`），改咗即刻跟住變
- 三句驗身全部**離線**跑，唔使上網：`check_camera_language.py`（運鏡／360／片長鎖定）、
  `check_badge_assets.py`（553 張章）、`check_scout3d_hat_parity.py`（帽對 SCOUT 3D 1.0 模板）
- 冇裝 Git → 畫面教你 `Code ▸ Download ZIP` 解壓到同一個資料夾
- 冇裝 Python → 畫面教你裝 3.10+ 並勾「Add python.exe to PATH」
- 貼落 **CMD**（唔好 PowerShell），一次過貼晒，按 Enter 就得
