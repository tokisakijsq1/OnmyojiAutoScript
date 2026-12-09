## 这里是约定哪些是需要更新的     ./script_test.py 是对应的测试


## 2026-12 活动改版（牌中幻境 / 罪狱试炼）

本次只更新门票爬塔（牌中幻境），体力爬塔（罪狱试炼）与 BOSS（偿还之夜，6天后开启）不动（`_run_ap`/`_run_boss` 仍是旧活动逻辑，勿用）。

### 页面与流程

- **活动页1**（庭院入口进入）：红框"探索"标签=`I_TO_BATTLE_MAIN` 进门票塔；红框"战斗"标签=`I_TO_BATTLE_AP` 进体力塔。判据用 `I_TO_BATTLE_MAIN`（阈值已降到 **0.75**，火光动画下原 0.8 只剩 0.009 余量，实测单帧 0.809）
- **活动页2/地图页**（第一层…）：左上"探索 牌中幻境"行=`I_TO_BATTLE_MAIN_2` 进战斗事件页；右上角门票数=O_REMAIN_PASS（roi 改 **(1140,12,90,48)**，旧 roi 右缘裁掉"0"地图页误读成"5"）
- **战斗事件页**：判据 `I_CHECK_BATTLE_MAIN`（挑战文字区，1.0）；右上粉叉=全局 `I_UI_BACK_RED`（0.957）关闭回地图页；右下挑战=O_FIRE（OCR"挑战"）；阵容锁=新 `I_LOCK`/`I_UNLOCK`（(885,608) 菱形图标，解锁态实测 1.0）
- **进战**：挑战 → 准备页（组队配置页，框架 prepare 钩子点"准备"）→ 战斗 → 奖励结算（`I_GRID_ANCHOR_3`"点击屏幕继续" 0.918）→ 自动回地图页。**战斗过程不做任何识别**（`start_battle_pass` 点挑战到按钮消失后直接 battle_wait 等结算）
- **结算界面点击纪律（2026-12-09 两次实机迭代后定稿）**：**禁止一切随机点击**（随机落点过场后会命中别的页面元素，两次实机事故：误入体力塔/裸面准备页）。胜利条 `GB_WIN`、结算网格页与获得奖励小窗一律只点 **"点击屏幕继续"固定安全位 `C_GRID_CONTINUE` (560,670,160,40)**，一次一次点、每次间隔 0.5s、点完重新识别还在结算界面才再点；误点奖励详情弹窗走 `C_REWARD_2` 左侧空白恢复。旧版排除区随机兜底（`_exclude_click_grid`）已停用（属性保留但无调用）
- **每场打完回地图页**，须重新点"探索 牌中幻境"行进战斗事件页，循环至门票耗尽（地图页/战斗事件页右上同位读数，读到 0 时隔 1s 复读一次防假 0）；主循环有"误入体力页"自愈分支（见体力页判据即黄返回回地图页）

### 体力爬塔（罪狱试炼，2026-12-09 补充）

- 活动页1"战斗"标签（`I_TO_BATTLE_AP`，(246,490) 竖排红框，对源图 1.0/负例≤0.379）**直接进体力爬塔页**，无中间地图页
- 体力爬塔页判据=左上标题"罪狱试炼"（`I_CHECK_BATTLE_AP`，1.0/负例≤0.341）；右下挑战=`O_FIRE_AP`（roi (1115,595,120,60)，读"挑战"）
- **单页循环**：点挑战 → 战斗 → 结算（与门票塔同款网格素材）→ **回体力页本页**（不退活动页1）→ 直接再点挑战
- **停止条件只看调度器**：次数 `ap_limit` + 时间 `limit_time`（put_status 兜底，用户拍板）；体力一般用不完，不做剩余次数 OCR 门控（`check_ap_remain` 已删除；`O_REMAIN_AP` roi (305,588,50,26) 按当期页面校准留作备用）
- 阵容钻石在体力页 (792,648) 且**与门票页不同款**（复用旧模板仅 0.487），新裁 `I_AP_UNLOCK`（1.0/负例≤0.593）；**锁定态素材待用户截图补充**，`lock_team` 对 ap 只带解锁态模板：点解锁后以"解锁态图标消失"认定已锁定（锁定后不再盲切防切回去），需要解锁而看不到解锁态时盲点碰运气
- 体力不足等资源弹窗不做特殊处理（用户拍板体力一般用不完）：弹窗按通用确认链点掉；若真耗尽走通用兜底/卡死重启
- 退出走左上黄返回（体力页同款 0.95 级命中），exit_activity 通用分支已覆盖
- 同门票塔：`get_general_battle_conf` 对 ap 强制 `lock_team_enable=False`（兼容挑战直接开打/过准备页两种：前者 is_in_real_battle 判真跳过，后者框架点准备）

### 关键改动

- `goto_climb_act()`：庭院入口点击后新增入场动画（~3s），page 导航 4s 到达等待窗不够，改任务内认层循环，点 `I_SHI` 后 sleep(3) 再识别；不再走 `goto_page(page_climb_act)`
- `switch_climb_mode_in_game` 已删除：本次门票塔不能在界面内切体力塔；`climb_mode_switch`/`climb_mode_ap` 素材废弃，`climb_mode_pass` 现为挑战按钮下的门票x1小图标（不再用于切换判停）
- `get_general_battle_conf`：pass 强制 `lock_team_enable=False`——prepare 钩子在 lock_team=True 时直接跳过准备阶段不点"准备"，新流程会卡死；boss/ap 保持原语义
- 每日门票弹窗（进活动弹"获得奖励"覆盖"归席补给"页）：无需新素材，全局粉叉 0.961 命中，`skip_story` 链（奖励弹窗→粉叉）即可关完回活动页1
- 退出链重写：战斗事件页粉叉 → 地图页黄返回 → 活动页1黄返回 → 庭院；旧 `I_BACK_ARROW`（新地图页 0.577 失配）/`I_RED_EXIT`/`I_BATTLE_PLAQUE(_2)` 弃用
- 顺带修复：`I_CHECK_ACT_MAIN`/`I_CHECK_BATTLE_MAP` 两个素材定义早被 assets_extract 洗掉（png 还在、json/assets.py 无定义），旧 `exit_activity` 引用它们本会 AttributeError，本次改版移除引用自然消解

### 已知待办 / 实机注意

- **入口标签火焰动画相位（2026-12-09 实机卡活动页1）**：活动页1 两个入口标签（探索/战斗）都有火光/火焰呼吸动画，单帧模板在别的相位会跌破阈值（战斗标签实测 0.671/0.58/1.0 三档，探索标签 0.805/0.809/1.0）——`enter_ap_page` 全失配时无点击静默空转（不触发卡死重启）。已补相位模板池：战斗标签三张（`I_TO_BATTLE_AP/_ALT/_ALT2`）、探索标签两张（`I_TO_BATTLE_MAIN/_ALT`），经 `act_main_tag_click`/`ap_entry_tag_click` 统一点击，goto_climb_act 判停用 `act_main_tag_appear`；**再遇新相位按同法从实机帧补模板**。enter 循环加 15 轮上限防空转
- `I_LOCK`（门票塔锁定态模板）仍无截图可离线验证（战斗事件页默认解锁态），锁定态首次实机确认
- `I_AP_LOCK`/`I_AP_UNLOCK` 已补齐（2026-12-09 用户双态截图：锁定=紫菱金挂锁 / 解锁=暗菱金8字，互验 1.0/0.35，负例 ≤0.593）——**修实机 bug：此前缺锁定态模板，`lock_team` 对用户已锁的阵容走"两态未识别盲切"兜底被主动点成解锁态**（日志盲切×2-3/场），双态补齐后识别到锁定直接放行零点击
- ~~`I_BATTLE_MAIN_TO_RECORDS`（式神录按钮）失配~~ 已修（2026-12-09 实机踩坑：御魂切换开着时 `switch_soul` 卡死在点式神录，60s Wait too long 重启）——旧素材是老活动金色狐狸脸，新版面是暗紫菱形狐狸且位置 y565→y520，新裁 (1002,521,43,40) 对两张战斗事件帧均 1.0（跨战斗稳定），体力页同图标 0.961 兼容，负例 ≤0.475
- 改动须重启 OAS 实例进程（第 20 节）

## 2026-10 活动改版（拾此一瞬 / 磐长故地）【已被 2026-12 改版取代，boss 模块节仍有效】

当期仅更新门票爬塔（磐长故地），100体/6体收益低未更新（`_run_ap`/`_run_boss` 仍是旧活动逻辑，勿用）。
新流程：活动主页点"磐长故地"(`I_TO_BATTLE_MAIN`) → 地图页 ocr 识别"战斗"牌(`O_BATTLE_PLAQUE`，位置不固定，竖排两字) → 战斗准备页(判据 `I_CHECK_BATTLE_MAIN`=右下挑战钻石文字区)。

- 门票与6体**不能**在界面内直接切换：`_run_pass` 已删除模式切换调用；`climb_mode_*` 三个素材已废弃
- 准备页判据不能用右上门票图标：地图页同位置有同一图标（0.82 也会过 0.8 阈值），改用右下挑战按钮文字区
- 准备页没有锁定阵容图标：`lock_team` 已加 3s 超时跳过
- `O_FIRE` 挑战 roi 改为 (1110,560,120,75)；`O_REMAIN_PASS` 门票数 roi 改为 (1138,15,60,45)
- `as_shi` 入口图标已换成当期图标(51x36)，但**没有整屏截图可验证 roi**，首次实机跑时注意
- 竖排"战斗"两字 OCR 检出率待实机确认，不行再换方案（如固定几个候选点击位）

## 2026-10-20 BOSS 模块更新（神眸垂世·首领）

`_run_boss` 已对接当期首领玩法，素材全部由用户 2026-10-20 截图裁剪并离线验证（7 图交叉矩阵：来源 1.0 / 负例远低于阈值）。

流程：活动主页点"神眸垂世·首领"(`I_TO_BATTLE_BOSS`) → BOSS页(判据 `I_CHECK_BATTLE_BOSS`=左上标题) → 循环：额外奖励检查 → lock_team → start_battle（点挑战→锁定直接开打/未锁走准备阶段→通用战斗框架→网格结算）→ 回BOSS页；结束走 `exit_activity()`（新增 `I_CHECK_BATTLE_BOSS` 分支点 `I_BOSS_BACK_ARROW`）。

- **结束条件**：右下"额外奖励 x/100"（`O_EXTRA_REWARD` DigitCounter）达到 **min(boss_limit, 100)** 即停；OCR 失败不误停，`put_status` 的 boss_limit 保留兜底。挑战按钮下的 x12 不消耗，不检测（用户确认）
- **战斗判活**：`boss_battle_appear()` = 顶部金圆图标内核(`I_BOSS_BATTLE_ICON`) 或 "特殊压制"狐狸图标(`I_BOSS_BATTLE_ICON_2`)。标准 `is_in_battle` 素材对 BOSS 战 UI 不匹配；用户标的两侧空白背景跨帧漂移（0.21~0.68）已弃用。金圆有动画，**内核裁剪**(29x18)三帧全 1.0，负例 max 0.73 故阈值 0.85
- **阵容锁**：BOSS 页开关位置与 pass 页相同但素材有差异（旧 `I_LOCK` 对新页仅 0.76），新增 `I_BOSS_LOCK`/`I_BOSS_UNLOCK`（同位 (897,640,39,44)，互斥 0.47），`lock_team` 按 climb_type 选素材对
- **式神录按钮复用** `I_BATTLE_MAIN_TO_RECORDS`（对 BOSS 页 0.972）；回退箭头与地图页不同，新增 `I_BOSS_BACK_ARROW`（与活动主页同款，由标题判据先门控）
- **网格结算**：复用 `_bw_success_activity`；门票网格锚点 1/2 对 BOSS 网格失配，锚点 3（点击屏幕继续）0.906 可用，另加 `I_GRID_ANCHOR_BOSS` 冗余；主循环另有 `reward_grid_appear→C_GRID_CONTINUE` 保险
- `O_FIRE_BOSS`(1115,585,120,75) 与 pass 的 `O_FIRE` 位置不同；`O_REMAIN_BOSS` 为旧活动遗留已停用
- 实机注意：改素材后须重启 OAS 实例进程；BOSS 准备阶段（未锁阵容）的预设/准备按钮素材未实机验证；金圆若实机漏检按战斗牌经验补多模板



## 关于页面导航（`./as/page.json`文件）

#### 图片 `shi` 表示进入到活动的主页面，截图的时候往上截图一点，因为快结束的时候图片下方会显示还有多少小时结束

![image-20251220103009134](https://runhey-img-stg1.oss-cn-chengdu.aliyuncs.com/img3/202512201030265.png)

#### 图片`to_battle_main` 和 `to_battle_boss` 分别表示进入默认的挑战界面和boss挑战界面

![image-20251220103500219](https://runhey-img-stg1.oss-cn-chengdu.aliyuncs.com/img3/202512201035354.png)

#### 图片`check_battle_main` 表示到达了这个默认战斗界面       |  `battle_main_to_records`表示从这里进入式神录来切换御魂

#### 图片`check_battle_boss`  和 `battle_boss_to_records` 类似的

![image-20251220104003594](https://runhey-img-stg1.oss-cn-chengdu.aliyuncs.com/img3/202512201040758.png)

#### 可能需要更新的如 `back_green`、 `red_exit` 和 `skip_button`  这些表示退出的时候碰到的时候会出现的

#### OAS 内部有一个专门的类来存放通用的图片。  路径在`./tasks/GlobalGame/ui`  有需要直接使用

![image-20251220104718877](https://runhey-img-stg1.oss-cn-chengdu.aliyuncs.com/img3/202512201047907.png)

## 关于活动切换（`./as/image.json`文件）

#### 图片 `climb_mode_pass` 门票爬塔标志 | `climb_mode_ap` 体力爬塔标志 | `climb_mode_switch` 切换门票爬塔和体力爬塔按钮

![climb_mode_pass](https://raw.githubusercontent.com/AzurTian/ImgBed/master/blog/climb_mode_pass.png)

![climb_mode_ap](https://raw.githubusercontent.com/AzurTian/ImgBed/master/blog/1.png)

![climb_mode_switch](https://raw.githubusercontent.com/AzurTian/ImgBed/master/blog/2.png)


## 关于战斗更新 （`./fire/ocr.json`文件）

#### OCR `remain_ap`  表示体力模式下剩余多少次数  `fire` 表示点击挑战

![image-20251220111306772](https://runhey-img-stg1.oss-cn-chengdu.aliyuncs.com/img3/202512201113931.png)

活动币模式下 `remain_pass`  和 boss 模式下也是类似

![image-20251220111505769](https://runhey-img-stg1.oss-cn-chengdu.aliyuncs.com/img3/202512201115927.png)

