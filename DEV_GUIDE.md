# OAS 二次开发指南（开发要点与踩坑记录）

> 本文档沉淀实际开发中踩过的坑和验证过的做法。**开发新任务 / 改动现有任务前，先通读本文和
> [I18N_GUIDE.md](./I18N_GUIDE.md)，再看目标任务的 README.md**，避免重复踩坑。
> 每次开发结束后，把新的坑和结论补回本文对应章节。

## 目录

1. [新增一个任务的完整清单](#1-新增一个任务的完整清单)
2. [国际化：翻译必须写进两张表](#2-国际化翻译必须写进两张表)
3. [图片素材规范与验证](#3-图片素材规范与验证)
4. [页面注册与导航](#4-页面注册与导航)
5. [退出界面：粉色叉的检测和运用](#5-退出界面粉色叉的检测和运用)
6. [弹窗与原界面 UI 同时出现](#6-弹窗与原界面-ui-同时出现)
7. [长等待与设备卡死检测](#7-长等待与设备卡死检测)
8. [点击无响应的检测与重试](#8-点击无响应的检测与重试)
9. [战斗流程复用 GeneralBattle](#9-战斗流程复用-generalbattle)
10. [切换御魂](#10-切换御魂)
11. [调试技巧](#11-调试技巧)
12. [Git 工作流注意事项](#12-git-工作流注意事项)
14. [对弈竞猜：活动改版模板失效与防重启时间驱动设计](#14-对弈竞猜活动改版模板失效与防重启时间驱动设计2026-10-01)
15. [首领退治：未开启等待界面的无限空转与退避重进](#15-首领退治未开启等待界面的无限空转与退避重进2026-10-03)
16. [组队战后"继续邀请"弹窗：淡出动画二次匹配 + 无出口循环卡死](#16-组队战后继续邀请弹窗淡出动画二次匹配--无出口循环卡死2026-10-07)
17. [dev 基线迁移：重放自研修复到新版页面导航体系](#17-dev-基线迁移重放自研修复到新版页面导航体系2026-10-07)
18. [通用战斗：点准备可能落空，必须验证点击生效再认定进入战斗](#18-通用战斗点准备可能落空必须验证点击生效再认定进入战斗2026-10-09)
19. [结界蹭卡：经验酒壶满额格式带溢出加成，识别框裁掉开头会反复点提取](#19-结界蹭卡经验酒壶满额格式带溢出加成识别框裁掉开头会反复点提取2026-10-09)
20. [磐长故地爬塔：改素材必须重启进程，模块缓存在 sys.modules](#20-磐长故地爬塔改素材必须重启进程模块缓存在-sysmodules2026-10-10)
21. [转场与点击的等待约定：点完要等，认层要留轮数](#21-转场与点击的等待约定点完要等认层要留轮数2026-10-10)
25. [八岐大蛇队长邀请全灭：改版第二波与失败外传约定](#25-八岐大蛇队长邀请全灭改版第二波与失败外传约定2026-10-16)
26. [狭间暗域：集结正向等待、封印跳过与"当前区域扫完才算全封印"](#26-狭间暗域集结正向等待封印跳过与当前区域扫完才算全封印2026-10-16)
27. [悬赏封印 2026-10 大改版：卡片化主界面、圆圈大世界与新详情页](#27-悬赏封印-2026-10-大改版卡片化主界面圆圈大世界与新详情页2026-10-28)
28. [加成开关界面改版：旋转的圆形按钮没法用模板判"开"](#28-加成开关界面改版旋转的圆形按钮没法用模板判开2026-10-29)
32. [超鬼王协助：守候+让位范式、视觉模型坐标不可信、动画图标裁稳定区](#32-超鬼王协助守候让位范式视觉模型坐标不可信动画图标裁稳定区2026-11-11)
33. [EvoZone 队员收尾死角：判到结束≠能结束，退出后的"陌生页面"要有出口](#33-evozone-队员收尾死角判到结束能结束退出后的陌生页面要有出口2026-11-12)
34. [超鬼王提供者首跑三连卡死：标注重裁裁到空隙 + 裸数字喂 DigitCounter](#34-超鬼王提供者首跑三连卡死标注重裁裁到空隙--裸数字喂-digitcounter2026-11-12)
39. [主线剧情 MainStory：按钮交替的连点保护放行、“退不出”不抛卡死、纯图形小模板太泛](#39-主线剧情-mainstory按钮交替的连点保护放行退不出不抛卡死纯图形小模板太泛2026-11-24未实机)
40. [当期爬塔 2026-12 改版（牌中幻境）：全局素材复用优先、OCR 裁边、入场动画绕开 page 导航](#40-当期爬塔-2026-12-改版牌中幻境全局素材复用优先ocr-裁边入场动画绕开-page-导航2026-12-09未实机)

---

## 1. 新增一个任务的完整清单

以 `tasks/XianShiYaoYue/` 为例，**缺一步就可能不生效**：

| 步骤 | 文件 | 说明 |
|---|---|---|
| 1 | `tasks/<TaskName>/config.py` | ConfigBase 子类，含 `scheduler: Scheduler` |
| 2 | `tasks/<TaskName>/script_task.py` | 必须含 `ScriptTask` 类，`script.py` 按 `tasks/<TaskName>/script_task.py` 动态加载 |
| 3 | `tasks/<TaskName>/assets.py` | 图片/OCR/点击资产（见第 3 节） |
| 4 | `tasks/<TaskName>/page.py` | 页面注册（可选，GameUi 会自动加载所有 page.py） |
| 5 | `module/config/config_model.py` | import + `Field(default_factory=...)` 注册 |
| 6 | `module/config/config_menu.py` | 加进 UI 分组（如 `Activity Task`） |
| 7 | **`module/config/config_manual.py` `SCHEDULER_PRIORITY`** | **最易漏！** 调度器按此表过滤待办队列，不在表里的任务 enable 后也会被直接丢弃（不进队列、不报错、不拉起） |
| 8 | `assets/i18n/zh-CN.json` + `module/config/i18n/zh-CN.json` | 两张翻译表（见第 2 节） |
| 9 | `tasks/<TaskName>/README.md` | 记录流程与特殊处理 |

验证调度是否生效（本地即可复现）：

```bash
./toolkit/python.exe -c "
from module.config.config import Config
c = Config('oas1')
c.update_scheduler()
print([f.command for f in c.pending_task])"
```

## 2. 国际化：翻译必须写进两张表

详见 [I18N_GUIDE.md](./I18N_GUIDE.md)。要点：

- `assets/i18n/zh-CN.json`：**附加翻译表**，oasx 界面显示中文的关键，不会被 GUI 回写覆盖
- `module/config/i18n/zh-CN.json`：全量主表，服务 QML 界面 / 通知标题 / 翻译编辑器回写
- **只加一张表是不够的**（百鬼夜行和现世妖约都踩过）
- 主表会被运行中的 GUI 回写覆盖（手工加的键会消失），这是正常现象，别在主表里找补——
  以附加表为准；后端 `_translate_text` 已改为按 mtime 热加载，改完无需重启后端
- 字段 label 由前端用「字段名 + 自己的翻译表」渲染，**后端下发的 title 前端不一定采用**；
  `config_model.py` 的 `merge_value` 里已加 pydantic 自动 title 的兜底翻译

## 3. 图片素材规范与验证

- 截图分辨率必须 1280x720；从用户提供的截图裁模板时，**必须避开截图上的标注框**
  （红圈/蓝框/绿框/白框），宁可裁小一点
- 模板匹配对缩放敏感：参考截图和实际截图的元素比例不同就不能用（如现世祝福卡片
  特写图与商店内尺寸不同，改用 OCR keyword）
- **同一元素在不同状态/账号下外观不同时，一个模板不够**，实测过的例子：
  - 左侧"活动"灯笼：活动页金色 / 商店页灰暗 → 两个模板都挂（page link 支持传 list）
  - 庭院"线下庆典"入口：动态立绘 + 位置随账号右栏图标数浮动 → 多个猫样式模板 +
    整个右栏做 roiBack（复用 FloatParade `fp_access` 的 `(1051,101,210,472)` 模式）
- **新模板必须验证**：对来源截图匹配得分应为 1.0；同时找一张"不该匹配"的截图测误报。
  注意测试时图片要转成 RGB（运行时设备截图是 RGB，`cv2.imread` 是 BGR，直接测会假阴性）
- OCR（RuleOcr）比模板更适合文字类检测，但**注意文案位置会随内容变化**
  （如排队横幅数字居中排版，固定 ROI 会读空），存在性检测优先用固定位置的元素
- **固定 roi（roi_back=roi_front）的文字横幅模板一碰就碎**：横幅是居中排版，
  随计时文字宽度/界面状态有 2~4px 漂移，固定 roi 下 matchTemplate 得分直接从 0.9+ 掉到 0.3x，
  运行时表现为"永远识别不到"。
  对策：roi_back 放宽为覆盖横幅整个区域的搜索区，让匹配自己定位；
  离线验证时先用宽区 matchTemplate 打印真实坐标与得分再定 roi。
  注意用户聊天转存的截图常被裁掉几个像素（1280x720 → 1276x718），对这类截图测"固定 roi 模板"必然假阴性，
  结论要以宽区得分为准；右栏按钮等静态元素不会漂移，可以继续用固定 roi

## 4. 页面注册与导航

- 页面定义在任务的 `page.py`，`Page(check)` + `page.link(button, destination)` 双向挂链接；
  `GameUi` 初始化时自动 import 所有 `tasks/**/page.py`
- `link` 的 button 支持传 list（同一跳转有多个外观时全部挂上）
- 从任意界面恢复到目标页：`self.ui_goto(page_xxx)`；页面未注册/识别不了时框架的
  `try_close_unknown_page` 会自动尝试关闭按钮（`ui_close` 列表）

## 5. 退出界面：粉色叉的检测和运用

- 十周年现世妖约的活动页/商店页**必须先点右上角粉色叉再点左上角黄色返回**，
  叉不点则返回按钮无效
- **粉叉可直接复用通用资产 `I_UI_BACK_RED`**（GlobalGame），无需新裁模板——
  遇到"疑似新按钮"先在现有资产里找（红色关闭、确认框、刷新键等通用样式大概率已有），
  找不到再裁新图
- 退出逻辑用循环直到 `I_CHECK_MAIN`：先叉后返回，参见 `XianShiYaoYue/script_task.py` 的 `_exit_to_main()`

## 6. 弹窗与原界面 UI 同时出现

**踩坑实例**：点"组队挑战"后弹出居中的"队伍公开权限"弹窗，弹窗**不遮挡**右下角的
组队挑战按钮。原写法"点组队挑战 → 等按钮消失 → 再处理弹窗"形成死循环：
按钮永远可见，弹窗处理代码永远执行不到，15 秒后误判卡死。

正确做法：**等待条件不能建立在"会被弹窗遮挡关系欺骗"的目标上**，改用状态机同时检测
多个目标，弹窗优先处理：

```python
while 1:
    self.screenshot()
    popup = self.appear(I_CREATE)          # 弹窗元素
    button = self.appear(I_TEAM_CHALLENGE) # 原界面元素
    if not popup and not button:
        break                              # 两者都消失才算完成
    if popup:
        ...                                # 弹窗优先
    elif button:
        ...                                # 无弹窗才点原按钮
```

同类问题：排队横幅出现在屏幕上方且带 X 按钮——**那个 X 是取消排队，绝不能点**；
把横幅 X 模板当作"排队中"的存在检测（位置固定，比 OCR 数字稳）。

**别假设"确认弹窗"一定有确定/取消**（2026-09-27 现世妖约买祝福踩坑）：点商品弹的
详情弹窗，购买交互是底部**金色价格按钮本身**（勾玉图标+价格），没有确定/取消对——
用 I_UI_CONFIRM 系列等确认会 6 秒零点击落空，随后二次 OCR 还会把"被弹窗挡住的
卡片"读空，误判成"已购买"。对策：拿到真实弹窗截图再裁模板；等不到预期按钮就
显式关闭弹窗重试，别让"读空"顺延成误判。

## 7. 长等待与设备卡死检测

- 设备层卡死检测：60 秒无点击动作 → `GameStuckError('Wait too long')` → 任务重启；
  `stuck_record_add('BATTLE_STATUS_S')` 可豁免短计时，但 300 秒长计时仍会触发
- **匹配/排队等长等待场景，循环每轮调用 `self.device.stuck_record_clear()`**，
  超时改由循环自己的 Timer 管理（参考 `_match_and_battle`）：
  - 检测到排队横幅 → 重置等待计时，继续等（人数 10 分钟无变化只告警不重启）
  - 横幅消失后才启用有限等待窗（180 秒）
- 战斗内长等待参考 `GeneralBattle.battle_wait`（stuck_record_add + 定期随机点击）
- **坑：任何点击/滑动都会经 `handle_control_check` 清空卡死白名单**（2026-10-07
  契灵之境长战斗反复 GameStuckError 的根因）：`random_click_swipt` 防封随机动作
  触发一次后，`BATTLE_STATUS_S` 豁免被 `stuck_record_clear()` 抹掉，只剩 60 秒
  普通计时器；只要战斗剩余时长 > 60 秒且期间没再触发下一次随机动作（约 0.8%/轮，
  期望间隔一两分钟），就必死——日志特征是 `Waiting for set()`（空集合）+ 随机点击
  后**正好 60 秒**报错，而错误截图里战斗正常进行。已修：恢复上游 62533827 注释掉的
  `random_click_swipt` 尾部重新 `stuck_record_add('BATTLE_STATUS_S')`（原注释为
  "重新设置为长战斗"）。自己写战斗循环时同理：凡循环内有点击动作，每轮点击后都要
  重新登记长等待豁免

## 8. 点击无响应的检测与重试

每个关键点击步骤都要回答三个问题：怎么确认点成功了？没成功多久重试？重试几次后怎么办？

- 跳转型点击：`ui_click(click, stop=目标页元素, interval=1.5, timeout=20)` 自带重试；
  返回 False 即失败
- 状态型点击（点了会消失的按钮）：循环 `appear(按钮)` + `click(interval=2)`，直到消失
- **坑：`appear(X, interval=…)` 命中后紧跟 `self.click(X, interval=…)` 会静默不点**
  （2026-10-04 oas3 手动模式切自动失效的根因）：`appear`/`click`/`ocr_appear` 按
  `target.name` **共用同一个 interval 计时器**，appear 命中就 reset，紧跟着的
  click 查同一计时器永远"没到时间"，直接 return False——日志特征是打了
  "click to switch auto" 却没有 `Click (x,y) @ X` 行。要用 `appear_then_click(X, interval=…)`
  （内部直接 `device.click`，不走 interval 拦截），或让 click 不传 interval。
  注意"状态型点击"那条的 appear+click 组合里两者间隔了截图/耗时操作，计时器
  自然到期才没踩坑；紧跟式调用必踩
- 重试耗尽的处置要区分场景：
  - **可能是正常业务结束**（如挑战次数用尽导致点击无响应）→ 先做业务检测
    （OCR 次数），用尽则抛业务异常（`BattleCountOut`）判定任务完成，正常收尾
  - 确实异常 → `raise GameStuckError`，由 script.py 统一走重启恢复
- 有次数限制的活动，**轮次开始前 + 点击无响应时**都要检查剩余次数
- **坑：判定"元素不存在"之前先等 UI 异步加载完**（2026-09-25 悬赏食梦貘被跳过的根因）：
  悬赏详情页的"追踪"按钮先渲染、"前往"目的地列表等服务器异步返回（同一次运行里
  有 1.4s+ 才就绪的实例），点开详情后立刻 `appear(I_GOTO_1)` 会误判成
  "未解锁的神秘任务"而跳过整个悬赏。已修：改用
  `wait_until_appear(I_GOTO_1, wait_time=3)`，超时才走跳过分支。
  任何"点开面板 → 立刻检查里面某个元素"的写法都要留 2~3 秒加载窗，
  尤其当"元素缺失"会触发跳过/放弃分支时
- **坑：清零 `click_record` 规避 `GameTooManyClickError` 时，计数必须按真实点击、且循环必须有 Timer 总上限**
  （2026-09-26 悬赏秘闻聊天循环的根因）：合法的连点场景（如秘闻长对话）确实需要绕开
  "同按钮 15 窗口内 ≥10 次即抛"的保护，但有两个前提——
  ① `self.click(btn, interval=x)` 被 interval 拦截时**返回 False 不实际点击**（不抛错），
  计数器必须用返回值判断，否则循环每 ~0.2s 迭代一次会把"6 次清零"变成"每 2 秒清零"，
  保护被整体废掉；② 连点会不断 `stuck_record_clear()` 重置 60 秒卡死计时，
  **点击无效目标时 GameStuckError 永远不会触发**，循环必须自带 Timer（参考
  `WantedQuests.secret()`：Timer(60) 超时 raise GameStuckError，6 次真实点击才清零一次）

## 9. 战斗流程复用 GeneralBattle

- 通用战斗一律 `self.run_general_battle(config=self.conf.general_battle)`：
  自动处理准备按钮、预设队伍、战斗等待、胜利/失败判定、结算点击（点一次确认跳转，
  不连点）
- 组队/协战战斗同样适用：进入战斗准备界面后与普通战斗一致
- `current_count` 由 run_general_battle 自增，第一场才会执行预设队伍切换
- 排队/邀请等组队前置流程需要自己写（参考 `_match_and_battle` 的状态机）
- **点准备后等正式开打的时长由 `_hook_battle_start_timeout()` 控制（默认 15s）**：
  组队本队友可能迟迟不点准备，齿轮不出现战斗就不开始（2026-10-16 现世妖约实测：
  点准备后 15s 就抛 `Battle is in manual mode and switch to auto failed` 重启）。
  需要更长等待的任务覆写该钩子（现世妖约 75s）；`ensure_auto_battle` 等待循环
  已每轮 `stuck_record_clear()`，长等待不会误触设备卡死重启
- **坑：切自动检测必须在"点准备"之后显式触发，不能指望 battle_before 循环自然走到**
  （2026-10-09 结界突破实测：切预设、点准备都正常，但点准备后一直没有切自动检测，
  卡在原地等游戏自己开打）：`battle_before` 只有 `is_in_real_battle`（战斗信息图标）
  命中才会调 `ensure_auto_battle`，而点完准备到正式开打的过渡期里
  `is_in_prepare` 和 `is_in_real_battle` 都不成立，循环只是空转 5 秒超时返回。
  注意 `switch_preset_team` 循环里的 `O_BATTLE_HAND`/`O_BATTLE_AUTO` 日志是"战斗是否
  已开打"的守卫检测（准备界面必然读空），不是切自动。
  已修：点到 `I_PREPARE_HIGHLIGHT` 后立即调 `ensure_auto_battle` 再返回；循环超时退出前
  再兜底调一次（锁定阵容由游戏自动点准备、或准备按钮没识别到时走这条）
- **切自动是一个模块，不要各写各的**（2026-10-09 全仓盘点后收拢）：
  `GeneralBattle.ensure_auto_battle()` = `wait_real_battle()`（等左下角齿轮出现，
  齿轮出现才算正式开打，返回 bool 不抛异常）+ 切换自动（识别"手动"后延迟 0.5s 复核再点，
  失败抛 `GameStuckError`）。全仓只有这一处实现。
  不走 `run_general_battle` 且自身没有切自动的自写战斗流程要显式调用，已接入的有：
  首领退治 `DemonRetreat`（点准备循环结束后调用）、
  道馆 `Dokan` 的 `dokan_battle_1` 与 `dokan_battle`（等准备按钮出现、点完准备后调用）。
  斗技 `Duel.wait_battle` 保持 dev 原生的 `ui_click(O_D_HAND, O_D_AUTO)` 不动，
  不接入本模块，避免和上游 dev rebase 时冲突。
  新写战斗流程时直接调 `self.ensure_auto_battle()`，不要再复制一套 OCR 点击
- **坑：调 `ensure_auto_battle` 前必须已有人点准备（自己点或锁定阵容游戏自动点）**
  （2026-10-13 道馆 oas1/oas2 双双卡死的根因，10-09 b6471ddc 引入）：齿轮只在正式开打后
  才渲染，`ensure_auto_battle` 内部 `wait_real_battle` 等 15 秒等不到齿轮就直接抛
  `GameStuckError`。道馆的 `dokan_battle` 在函数开头"等准备按钮出现"之后紧接
  `ensure_auto_battle`，但点准备动作在下方 while 循环的 `I_RYOU_DOKAN_IN_FIELD` 分支里——
  首场准备没人点，战斗永远不开始，日志表现为进 `In_Field` 后
  `BATTLE_AUTO/BATTLE_HAND: No text detected` 刷屏约 170 秒后卡死重启。
  已修：两处均在 `ensure_auto_battle` 前补
  `ui_click_until_disappear(self.I_PREPARE_HIGHLIGHT, interval=0.8)`（自带点击生效校验）。
  排查时注意：`wait_until_appear` 不传 `wait_time` 是无限等待，若准备按钮识别正常它会
  很快返回掩盖顺序问题，识别失效则换成另一种死法
- **坑：切自动必须等左下角齿轮出现（正式开打）再检测，且识别到"手动"后延迟复核再点**
  （2026-10-07 用户实机反馈"有时乱点反而切成手动"的根因）：开打瞬间界面仍在过渡，
  OCR 可能在一帧里读到"手动"，检测完立刻点击时游戏状态已变化（或点击落在过渡动画上），
  结果把本来就是"自动"的战斗反切成手动。已修 `ensure_auto_battle`：
  ① 循环里先等 `O_BATTLE_AUTO`/`O_BATTLE_HAND` 任一出现（齿轮出现=正式开始战斗），
  之前不做任何点击；② 识别到"手动"后 `time.sleep(0.5)` 重新截图，复核仍是"手动"
  才 `appear_then_click`，否则回循环重新判断
- **坑：挑战类战斗没有准备阶段，预设队伍流程必须能退出**（2026-09-26 悬赏卡死无限重启的根因）：
  式神挑战点"挑战"后直接开战，但战斗加载过渡期 `is_in_prepare` 会短暂命中，
  `switch_preset_team` 随之运行；战斗真正开始后左下角预设按钮的位置变成**手动/自动切换按钮**，
  OCR 循环点过去一下就把战斗切成手动（该状态账号级记忆，重启后依旧手动），
  而循环关键字是'预设'永远匹配不上、又没有超时 → 无点击死循环 60 秒 GameStuckError →
  重启 → 重跑同一悬赏 → 再卡死，无限循环。
  已修：循环加 15 秒 Timer 超时直接放弃预设；循环内检测 `O_BATTLE_HAND`/`O_BATTLE_AUTO`
  （战斗已开打）立即 return，让 `battle_before` 走到 `ensure_auto_battle` 切回自动。
  新写战斗前置流程时同样要回答"这个循环最坏情况怎么退出"

## 10. 切换御魂

- 复用 `SwitchSoul` 组件：`ui_goto(page_shikigami_records)` →
  `run_switch_soul('组,队')` 或 `run_switch_soul_by_name(组名, 队名)` → 回主界面
- 配置用 `tasks/Component/SwitchSoul/switch_soul_config.py` 的 `SwitchSoulConfig`
- 切换御魂后可能触发御魂不一致提示，`battle_before` 内已自动处理

## 11. 调试技巧

- **远端抓图**：`adb -s <serial> exec-out screencap -p > xxx.png`（MuMu 多开用
  adb connect 127.0.0.1:16xxx 对应端口），排查"卡在哪"先抓图再看日志
- **验证 i18n 下发**：`ConfigModel().script_task('TaskName')` 直接得到前端会收到的
  结构化数据，检查 title/description 是否已翻译
- **验证模板**：见第 3 节，注意 RGB/BGR
- **验证资产/导入**：`./toolkit/python.exe -m py_compile ...` +
  `import tasks.<TaskName>.script_task`
- 日志里的 `WARNING ui_click timeout` / `Failed recognize ...` 是定位卡点的重要线索，
  通常意味着模板在该页面失配（先怀疑状态差异，再怀疑坐标）
- dev_tools 下临时调试文件用完及时删除

## 12. Git 工作流注意事项

- 分支 `Tokisaki` 跟踪 `fork/Tokisaki`（origin 是作者的 gitcode，不要动）
- **`dev` 是上游作者的分支，绝不能往上面推任何东西**（2026-10-09 误推已强制撤回）：
  两个工作分支是 `fork/dev`（上游 dev 镜像，只 fetch 不 push）和
  `fork/Tokisaki-dev`（本地 `Tokisaki-dev` 的远程，跟踪关系已修正为
  `Tokisaki-dev -> fork/Tokisaki-dev`）。推送一律 `git push fork Tokisaki-dev`，
  写 `HEAD:dev` 是错的。本地已装 `.git/hooks/pre-push` 钩子：向任何远程的
  dev/master 推送都会被直接拒绝并提示正确命令，误推从机制上杜绝
  （注意：hooks 不随仓库同步，重装/换机后需按 `.git/hooks/pre-push` 重建）
- **改动必须先 commit**：`update_tokisaki.bat` 更新时要做 rebase，未提交的改动会挡住
- 用户手工改动过的文件（如 `tasks/Hyakkiyakou/*`）提交时注意区分，不要混入无关变更
- 推送报 `TLS connect error: unexpected eof`（schannel + 7890 代理）时加
  `-c http.sslBackend=openssl`；curl 正常而 git 报错即此症状

---

## 14. 对弈竞猜：活动改版模板失效与防重启时间驱动设计（2026-10-01）

- **活动 UI 改版后模板"集体失配"的特征**：任务进入页面后所有状态模板同时 miss、
  日志 `Waiting for set()` + 60 秒后 `GameStuckError` → 重启游戏 → next_run 已过又立刻
  重跑 → 反复重启。定位方法：拿报错截图对模板做**多尺度 matchTemplate**（0.7~1.4 步进 0.025），
  十周年对弈竞猜在 0.85 倍全中（0.99）→ 整套 UI 缩放了 15%，模板必须按新截图重裁。
  常见诱因：网易活动改版/换皮，旧 ROI 和旧阈值全部作废。
- **时间驱动型活动任务别依赖固定场次表**：用页面上的倒计时 OCR（注意 Duration 模式
  正则要求 H:MM:SS，"MM:SS" 会解析失败返回 None，改 Single 模式自己 parse）实推结算时刻，
  `set_next_run(task, target=绝对时刻)` 直接给调度器定目标；估错了下次到点会再校正，自愈。
- **休息/不可参与态要约到“下一个可操作窗口”而不是“下一场开场”**：2026-10-01 实测 8:33 休息
  被排到 10:03（下一场开场+3min），但下注窗口是 11:45（结算前 15 分钟），开场≠可操作；
  且场次表本身写错（首场实际 10:00 开）。改法：按结算时刻表推 `下一场结算 - before_end`，
  窗口已过就顺延到再下一场；开场+3min 只用于“进不了页面需要重试”的场景。
- **这类任务必须自带防重启**：主循环每轮 `stuck_record_clear()`（60 秒卡死保护交给任务自己的
  软超时 Timer 兜底，超时走 存截图+推送+改期 30 分钟，绝不 raise 卡死异常）；
  纯网络请求循环（如拉大神博主动态）同样要定期保活 + requests 全部带 timeout。
- **判"下注/购买类操作是否成功"要找不依赖新素材的判据**：如双鼓消失、页面离开原状态；
  弹窗内部按钮素材没到位时，宁可走失败路径推送通知，也不要盲点（涉及真实金币）。
- 相关文件：`tasks/FrogBoss/`（README 记录完整流程与待补素材清单）。

## 15. 首领退治：未开启等待界面的无限空转与退避重进（2026-10-03）

- **现场特征**：定时/寮活动监控拉起时退治还没开，进入后停在未开启的等待界面，
  日志每 ~23s 一条 `Enter demon_retreat false` 无限刷（10-03 现场 oas2/oas3 各空转
  350~440 轮、7 小时以上，整个调度器被这一个任务堵死，其他任务全部排不上）。
- **根因两个叠加**：① `goto_demon_retreat` 的 `I_RANK_LSIT`（"首领退治"标题）分支
  原实现只有 sleep 无计数无出口，循环唯一的退出条件 `goto_demon_retreat_num >= 5`
  只在点 `I_HUNT` 时递增，进了界面后就永远凑不够；② 该界面的返回箭头与
  `I_DEMON_BACK_CHECK` 模板不一致点不到，日志里 9 分钟一条返回点击都没有。
  设备 60s 卡死检测也不触发——没有 `stuck_record_add`，纯 sleep 循环不判卡死。
- **修法（退避重进，2026-10-03 已提交）**：等待界面不自动刷新开启状态，必须退回庭院
  重新进才会更新。`not_open_count` 计数，每轮回 `_exit_demon_retreat()`（依次尝试
  `I_DEMON_BACK_CHECK` → `I_UI_BACK_RED/YELLOW/BLUE` 通用返回链，60s 上限，识别到
  page_main/page_guild/page_town 任一已知页即设 `ui_current` 返回）→ `goto_main()`
  → 停 30s → 重进；第 2 次仍未开启（`NOT_OPEN_REENTER_COUNT`=2，用户指定）先退出再
  `return False`，交给 `run()` 既有失败路径 `set_next_run(success=False)` 推到第二天
  （failure_interval 配置 1 天），寮活动监控后续检测到开启通知仍可随时插队拉起。
- **等待界面截图（用户提供）离线验证**：`I_RANK_LSIT` 0.998 命中（就是它判定"未开启"
  等待态）；该界面左上是标准黄箭头，`I_UI_BACK_YELLOW` 0.985 命中 @(38,24)，通用返回链
  可退出。注意开启窗口为周六 10:00~23:00、由会长/副会长**手动开启**，定时 10:00 拉起时
  没开大概率是寮还没开，不是客户端状态过期——所以重进一次确认即放弃，别恋战。
  离线验证模板对截图时：RuleImage 按 RGB 加载，cv2 读图须先 BGR2RGB，命中判定要拿
  匹配坐标 (x+loc) 与 roi_front 求交，别只看分数。
- **通用教训**：任何"等某个状态出现"的 while 循环，计数器必须放在**循环内实际观察到的
  状态分支**里递增，不能只依赖某个点击动作；界面专属返回模板点不到时要有通用返回链
  （I_UI_BACK_RED/YELLOW/BLUE）兜底，超时宁可抛错走重启也不要无限空转。
- 相关文件：`tasks/DemonRetreat/script_task.py`（`goto_demon_retreat` / `_exit_demon_retreat`）。

## 16. 组队战后"继续邀请"弹窗：淡出动画二次匹配 + 无出口循环卡死（2026-10-07）

- **现场特征**：御魂/觉醒队长第一把正常打完、"是否继续邀请"弹窗正常点掉，队员接受
  邀请进了房间，但队长永远不点挑战；60 秒后 `GameStuckError: Wait too long` 重启游戏、
  房间解散。日志特征是相隔 ~1.7s 的两行 `Click default invite`（general_invite.py:0540），
  第二行之后零点击。错误截图画面是**无弹窗的组队房间**（队员已在位、挑战按钮可见）。
  10-03 起 oas3 每一次队长战斗收尾都中招（御魂+觉醒全灭），09-30 同代码还是单触发正常。
- **根因两个叠加**：① `check_and_invite` 开头只看单帧 `appear(I_GI_SURE)`，而点完确定后
  弹窗有淡出动画，过渡帧会让 I_GI_SURE（固定 roi 0.8）连同复选框模板再匹配上一次，
  函数被误触发第二次——09-30 单触发、10-03 起变双触发，代码与模板均未改过，是游戏端
  改了弹窗关闭表现；② 第二次进入后卡在勾选框循环：弹窗已消失，I_I_DEFAULT/I_I_NO_DEFAULT
  （固定小 roi）永不匹配，既不 break 也不点击，循环无超时无"弹窗消失"出口，只剩截图
  空转，60s 无点击被设备卡死检测击杀。`invite_again` 里有一模一样的循环（含无超时的
  外层等待），目前无调用点但同属一颗雷。
- **修法（最小改法，2026-10-07 已提交）**：勾选框循环每轮先判
  `if not self.appear(self.I_GI_SURE): return True`——弹窗没了就结束（误触发路径在此
  直接返回，顺带避免落进确认循环对着空画面补一枪确定）；成功路径照旧
  I_I_DEFAULT → break；再套 `Timer(10)` 兜底，超时告警后交给既有确认循环收尾。
  误触发本身无害（下一轮外层检查即 False），致命的只是无出口。
- **通用教训**：等弹窗内元素的 while 循环，出口必须包含"**弹窗整体已消失**"分支——
  弹窗动画（淡出/回弹）会让模板在关闭前后闪烁性命中，任何"单帧 appear 就认定弹窗在"
  的入口检查都可能被过渡帧骗进去；进去之后若只等弹窗内元素，就是必死循环。
  固定 roi + 阈值 0.8 的模板对动画中间帧尤其敏感。配套原则见第 6/7 节。
- 相关文件：`tasks/Component/GeneralInvite/general_invite.py`（`check_and_invite`，
  6 个调用点：御魂×2、觉醒、永生之海、朽木之海、羁绊）。

## 17. dev 基线迁移：重放自研修复到新版页面导航体系（2026-10-07）

背景：Tokisaki 分支整体切换到上游 dev（fork/dev `5bc3f6e2`）为新基线，重放本地保留项。
dev 自 09-18 起整替换了 `tasks/GameUi`（旧 `ui_goto/ui_goto_page/ui_get_current_page/
ui_page_appear` 已全部删除），本次按"dev 文件为底 + 三方应用本地补丁 / 整体搬文件 + 机械
换 API"两条路线完成 5 个提交（`1eb248a9..0f2c0739`，64 文件）。

- **新 API 速查**：`ui_goto/ui_goto_page(X)`→`goto_page(X)`；`ui_get_current_page()`→
  `get_current_page()`（失败返回 None 不抛错）；`ui_page_appear(p, skip_first_screenshot=False)`
  →`match_page_once(p)`（用当前帧，不再截图）；`self.ui_current = p` 直接删（goto_page 自带
  两帧识别+Dijkstra 寻路+未知页恢复，超时抛 `GamePageUnknownError`——旧 ui_goto 失败是静默
  返回，**语义差别要看调用点是否依赖"失败继续"**）。`ui_click/ui_click_until_disappear/
  ui_get_reward/ui_reward_appear_click` 仍在（移到 base_task.py），不用改。
- **任务本地页面**：`page.link(button=X, destination=Y)` → `page.connect(Y, X, key="a->b")`
  （连接方向=从本页出发；key 显式命名）。`Page.check`/`additional` 变为 recognizer 组合器
  （any_of/all_of）与 `add_enter_success_hooks`。registry 自动扫描 `tasks/*/page.py`，无需
  登记到门面（现世妖约 page.py 是现成范例）。
- **assets_extract 现已可安全重跑（2026-10-10，7e6ec531）**：全部任务（含 Component）的
  image/click/ocr/swipe/long_click JSON 已按 assets.py 真值反向重建补齐，dry-run 对比
  extractor 输出与现行 assets.py 完全一致（0 差异）。历史遗留的 OCR 字段混入 click、缺
  mode/threshold、同名重复副本、图像+OCR 字段混写等污染已清理。注意两点：① 以 assets.py
  为准手改时务必同步改 JSON（两边不一致时以 assets.py 为准，GUI 编辑则反向同步 assets.py）；
  ② 大规模改 JSON 后跑 extract 前，先用 extractor 的 dry-run 对比脚本验证一遍（临时把
  `AssetsExtractor.write_file` 置为 no-op 再对比解析结果）。
- **（历史）手写资产清单曾会被 assets_extract 洗掉**：`tasks/GameUi/assets.py` 尾部的
  `O_BATTLE_AUTO`/`O_BATTLE_HAND`（战斗自动/手动 OCR，9236651f 重写时曾丢失导致引用方
  AttributeError；ensure_auto_battle 与预设跳过依赖它们）——现已补入
  `tasks/GameUi/additional/ocr.json`，不再怕 extract；`tasks/Hyakkiyakou/slave/hya_slave.py:223-`
  的 5 条 `O_HYA_*` 是内联定义（跟文件走，不踩雷）。
- **三方应用补丁套路**：`git diff 37a884ef Tokisaki -- <file> | git apply --3way`，hunk 不
  重叠即干净通过（本次 general_battle/battle_wait/base_task 全干净）；冲突手工并集。本地
  fork/dev 引用名里的 `/dev:` 会被 MSYS 路径转换吃掉，需要时改用工作区文件或加引号。
- **验证清单（本次全过）**：迁移文件旧 API 残留 grep=0；资产引用 hasattr 静态核查；
  20 模块 import 冒烟（toolkit/python.exe，注意脚本要 `sys.path.insert(0, repo)`）；
  SCHEDULER_PRIORITY 无重复且新旧任务都在；PageRegistry 出边核对；31+10 项 pytest。
- **FrogBoss 决策**：本地重做版弃用，保留 dev 的 OAS 策略版（枚举 `Oas`，本地配置里的
  `frog_dashen_specific` 首跑回落默认，需在 GUI 重配）；本地 i18n 的 frog_* 键保留（dev
  策略枚举值 frog_majority/frog_dashen 正好复用）。
- 遗留实机验证项：ensure_auto_battle 的 roi 在当前 UI 表现；goto_page 超时抛异常的新语义
  在各任务的容错路径；对弈竞猜 dev 版全流程。

## 18. 通用战斗：点准备可能落空，必须验证点击生效再认定进入战斗（2026-10-09）

- **现象**：逢魔小怪（DemonEncounter `_battle` → `run_general_battle`）卡在准备界面，日志里
  BATTLE_AUTO/BATTLE_HAND OCR 空转 8 秒后报 "Battle is in manual mode and switch to auto failed"，
  卡死截图里右下角准备按钮（I_PREPARE_HIGHLIGHT 匹配 0.94）明明还在。
- **根因**：`battle_before` 里 `appear_then_click(I_PREPARE_HIGHLIGHT)` 命中后**不验证点击是否
  生效**，直接认为"已点过准备"并触发 `ensure_auto_battle`。点击被游戏吞掉（网络/动画落点偏移）
  时仍停在准备界面：左下角是预设按钮，OCR 读不到"手动/自动"，15 秒超时 → GameStuckError。
- **修复**：点准备后等最多 3 秒，`is_in_prepare` 持续为真且准备按钮重新可点则重试点击；
  离开准备界面（过渡动画/开打）才退出确认循环。c84da812。
- **通用教训**：任何 `appear_then_click` 之后如果后续状态机把"点过"当"生效"，都要补一次
  状态回读验证——准备按钮、确认弹窗、领奖按钮这类点击落空后无报错只留原界面的，尤其要验。

## 19. 结界蹭卡：经验酒壶满额格式带溢出加成，识别框裁掉开头会反复点提取（2026-10-09）

- **现象**：经验已领满（界面「今日已领取 48000/40000+8000」）时，`_check_exp_box` 仍连点
  `I_EXP_EXTRACT`，约 10 次后 `GameTooManyClickError` 触发重启。日志里 OCR 一直是
  `[BOX_EXP] [00/400008000]`。
- **根因两层**：
  1. `O_BOX_EXP` 的 roi `(654,538,179,39)` 是按「今日已领取xxxx/40000」标的，带溢出加成后
     整行变长且左移，框从 `48000` 中间才开始，只读到 `00/40000+8000`。
  2. `DigitCounter.after_process` 只保留数字和 `/`，加号被丢弃，`40000+8000` 粘成
     `400008000`。满额判断 `cur == total` 永远不成立（0 ≠ 4 亿），于是继续点提取。
- **修复**：roi 左移加宽到 `(600,538,260,39)`（`utilize/ocr.json` 与 `assets.py` 同步改）；
  满额判断改为直接对裁剪区域做 `model.ocr_single_line`，绕开 DigitCounter 后处理，
  用正则取 `/` 前的已领数与基础上限比较（溢出加成不计入上限）。已领满时先点
  `I_UI_BACK_RED` 关掉酒壶弹窗再 `_exit_to_realm`。
- **验证**：用 `log/error/1791558069766` 的报错截图实测，新 roi 原始识别为
  `48000/40000+8000`（得分 0.97），判定已领满。
- **注意**：`DigitCounter` 的后处理是所有计数 OCR 共用的，没有改它；以后再遇到
  `xxx/yyy+zzz` 这种带加成的计数，不要直接用 `O_xxx.ocr()` 的三元组，按原始文本解析。
- **复发追加（2026-11-06）**：不同账号酒壶上限不同，本号上限 `100000+20000`，满额时整行
  `今日已领取120000/100000+20000` 比当年修的 `48000/40000+8000` 更长，首数字左移到 x≈583，
  `(600,538,260,39)` 又裁掉开头的 `1`（读成 `20000/100000+20000`，20000<100000 误判未满，
  连点 `I_EXP_EXTRACT` 十几次触发 `GameTooManyClickError`，见 `log/error/1793965713882`）。
  roi 再左移加宽到 `(560,538,300,39)`（assets.py + utilize/ocr.json 同步）。灰色前缀「取」
  的残边会进框，PP-OCR 识别成汉字 `ȡ`，正则取 `/` 前数字不受影响，实测 `120000/100000+20000`
  （0.96）判定已领满。**教训：这一行的左边界由「最宽满额数字串」决定，上限越大越靠左；
  以后换号/上限改版先看满额截图的数字左沿，别按上次的框想当然。**

## 20. 磐长故地爬塔：改素材必须重启进程，模块缓存在 sys.modules（2026-10-10）

**现象**：I_LOCK 素材与 roi 更新并提交后，实机 `wait_until_appear(AS_LOCK)` 仍然次次
2 秒超时；同一张截图离线 `RuleImage.match` 却是 1.0 命中。

**根因**：OAS 是常驻进程，任务模块（含 assets.py 的 RuleImage 对象、模板 png 的内存
副本）在首次 import 后缓存在 `sys.modules` 里，之后每次调度复用缓存。进程 01:47 启动、
16:06 首跑缓存了旧素材，17 点提交的新 roi/新 png 对它永远不可见。

**规则**：改动 assets.py / 模板 png / 任务逻辑后，**必须重启对应的 OAS 实例进程**再实测；
"离线验证通过但实机不生效"时先查进程启动时间是否早于改动时间（`head -1 log/日期_实例.txt`）。

**附**：本次同场修复——阵容锁开关两个状态各建一个模板（锁定=紫角挂锁 I_LOCK，解锁=
黑底金锁 I_UNLOCK），同位不同形互斥验证，交叉验证得分 1.0 / 0.52，阈值 0.8 余量充足；
lock_team 点击后用另一态出现做确认，3 次未确认则带警告放行。

## 21. 为崽而战（寝肥合战）：mixin 顺序坑与通用返回/按钮素材地图（2026-10-10）

- **组件 mixin 含 RightActivity 时必须放基类列表第一位**：`RightActivity(GameUi, ...)` 自身继承
  GameUi，写成 `(GameUi, ..., RightActivity, ...)` 会直接 `TypeError: Cannot create a consistent
  method resolution order (MRO)`。通用规则：组件类按"继承层次深的放前面"，RightActivity 这类
  已自带 GameUi 的组件放最前（FrogBoss 的 `class ScriptTask(RightActivity, ...)` 是现成范例）。
- **通用返回/按钮素材实测地图**（裁新模板前先对这张表）：
  - 深色圆底橙色 ↩ 返回箭头（集结/战斗等大地图场景左上角）= `I_UI_BACK_CIRCLE`，实测 0.94；
  - 活动页左上角屋顶形黄返回 = `I_UI_BACK_YELLOW`（0.98）；
  - 活动页左上角猫形回庭院小按钮 = `WeeklyTrifles` 摸鱼任务的
    `touch_fish_wt_tf_goto_main.png`（0.99，`ActivityShikigami.I_HOME_EXIT` 同款 0.92），
    直接复制 png 到本任务 res 目录即可，不必跨任务 import 别人的 Assets 类（避免 mixin
    属性名冲突静默覆盖）；
  - 弹窗粉叉 = `I_UI_BACK_RED`（寝肥合战·晚弹窗实测 0.918）。
- **全屏搜索模板（roi_back=0,0,1280,720）上线前必须做全截图互检**：对仓库现有各界面截图
  逐张跑 matchTemplate 记录最高误报分，阈值至少留 0.3 余量。本次"手动切换"扇子图标
  （55x50 特写、出现位置未知）全屏搜索最高误报 0.42，阈值定 0.75；注意金色的"阴阳术"
  扇形按钮是形状相近的高危误报源。
- **assets.py 手写与 extractor 输出 raw 顺序不同没关系**：extractor 按 rglob 顺序
  （click.json 在前）拼接，而现行各任务 assets.py 都是 Image 段在前——对比时按
  "规则行集合相等"判 0 差异即可（现世妖约基线同样如此）；GUI/extractor 重跑会自动归一。
- 任务实现：`tasks/NeiFeiHeZhan/`（为崽而战→寝肥合战自动参战，11:30/20:00 两场，
  倒计时 OCR 改期防干等，流程见其 README.md）。

## 21. 转场与点击的等待约定：点完要等，认层要留轮数（2026-10-10）

**现象**（磐长故地退出链实测）：`exit_activity` 认层循环里点完"回退箭头"后立刻继续
截图认层，界面还在 1~2 秒的转场/加载中，什么都匹配不上，8 轮循环在 2.2 秒内被空转
烧光，提前告警退出，最后靠 goto_page 兜底才回家（4f915489 修复：每次点击后 sleep(1)）。

### 约定

1. **点击触发转场/弹窗/页面跳转后，sleep(0.8~1.5s) 再继续下一轮识别**。
   转场期间的截图是加载帧，任何模板/OCR 都不会命中——空转轮数会按每轮 ~0.3s 烧掉。
2. **认层循环的轮数按"最坏点击次数 × 2 + 余量"给**（如三层退出链给 8 轮），
   并且每轮必须"有进展才算一轮"：要么点了东西，要么到终点；否则就是转场没等够。
3. **状态切换类点击必须验证生效**：点完等"对侧状态出现"再走（如阵容锁：点解锁后
   等 I_UNLOCK 出现，见 lock_team 双态互斥）；点了不验证 = 可能落空（与第 18 节
   "点准备落空"同源）。
4. **appear_then_click(interval=N) 只保证同名按钮不连点**，不保证点击生效、也不等待
   页面响应——需要生效确认的场合自己加验证。
5. **ui_click(click, stop=X) 的 stop 判据必须是目标层稳定可见的元素**，且沿途每一层
   都要有分支可走。反例：退出链 stop=I_TO_BATTLE_MAIN 只在活动主页出现，地图页没有
   任何判据 → "迷路"；正例：认层循环给每一层都配判据（I_CHECK_BATTLE_MAP /
   I_CHECK_ACT_MAIN / I_CHECK_MAIN），到哪层点哪层的返回。
6. 相关联的既有约定：弹窗淡出动画会造成二次匹配（第 16 节）；长等待循环每轮
   `stuck_record_clear()`（第 7 节）；OCR/模板识别前先确认页面已稳定（等判据元素
   出现再识别，不要在转场帧上 OCR）。
7. **卡死白名单会被任意点击清空**（2026-10-10 oas3 实测）：`stuck_record_add('BATTLE_STATUS_S')`
   给的是 300 秒长窗口，但每次点击都经 `handle_control_check -> stuck_record_clear()`
   把整个白名单连同记录一起清掉——登记后只要还有点击（点预设/点准备/绿标/随机滑动），
   战斗中实际只剩"最后一次点击后 60 秒"的预算，长战斗（爬塔可达 5 分钟）必误判
   GameStuckError。修法：battle_wait 主循环每轮守卫式补登
   `if 'BATTLE_STATUS_S' not in self.device.detect_record: detect_record.add(...)`，
   点完被洗掉 0.3 秒内自动补回（54b11854）。其他任务自己写的长战斗循环同理，
   要么循环里补登，要么参考 SixRealms 在关键点击后手动 re-add。

## 22. 弹窗按钮全面改版（2026-10-10）：确认/取消/勾选框模板批量失效（2026-10-10）

**现象**：组队战后"是否邀请队友继续进行战斗?"弹窗按钮从圆角深红描边改成扁平等宽+
两侧菱形新样式（确定文字也从"邀请"语义变为"确定"），`I_GI_SURE` 对新弹窗实测仅
0.043，队长续邀请链路（check_and_invite/invite_again）完全失灵。同批失效的还有
`I_GI_CANCEL`(0.153)、`I_I_DEFAULT`/`I_I_NO_DEFAULT` 勾选框两态（0.08~0.17，新样式
为深色圆形底+米色对勾）。

**修法**（用户裁新图替换，双边同步 roi）：
- `gi_gi_sure.png`→(664,407,180,65)、`gi_cancel.png`→(436,407,180,65)（新按钮统一
  180x65 规格，确定按钮与已更新的 `I_UI_CONFIRM` 同图源）；
- `gi_i_default.png`→(546,345,31,32)、`gi_i_no_default.png`→(545,345,32,32)；
- 验证口径：新图对全屏截图正向 ≥0.97，勾选两态互判 ≤0.63（0.8 阈值余量充足），
  对无关旧截图全屏搜误报 ≤0.67。

**教训**：
- 按钮样式改版是全局性的，"点按钮→等弹窗→点确定"链路里任何一环模板失效都会空转
  到 TooManyClick/GameStuck。再遇"点了按钮但确定没点到"先取最新报错截图离线跑
  匹配分定位，别急着改流程逻辑。
- 勾选框两态外形相近时裁剪尽量聚焦差异区（对勾本身），全圆裁剪互判 0.771 余量薄，
  内圈 31x32 裁剪互判降到 0.61。
- 尚未验证的同族嫌疑素材（改版全局扩散，实机报错再按同法换图）：~~`I_INVITE_ENSURE`~~
  （已于 2026-10-16 确认实锤并换图，见第 25 节）、队员端 `gi_i_accept*/gi_i_reject`（接受/拒绝弹窗）、以及
  各任务目录下残余的旧圆角式 *_confirm/*_ensure 模板（AbyssShadows/BondlingFairyland/
  DemonEncounter/Dokan×6/Exploration/FloatParade/Summon/HeroTest/RichMan/SixRealms/
  TalismanPass/TrueOrochi/WantedQuests/WeeklyTrifles/XianShiYaoYue 等均有）。

> **2026-10-14 合并后状态**：上游 10-11 起对同一批按钮做了"共享素材化"修复并已合并
> 进来——`I_UI_CONFIRM/I_UI_CANCEL/I_UI_CHECK/I_UI_UNCHECK` 换新图+加宽 roi_back、
> 新增 `*_OLD` 旧版保留；gi 专用 4 素材、`ss_sou_switch_sure`、12 套皮肤确定键、
> `gb_exit_ensure`、`res_fresh_ensure`、`res_get_reward`、Restart 登录/邮件弹窗素材
> 全部删除并改指共享素材。本地换图的 `I_INVITE_ENSURE`（上游漏改，旧 roi 实测 0.17）
> 与 `as_unlock.png`（上游未动）按"先他一步"原则保留本地新图新 roi。详见第 23 节。

## 23. fork/dev 合流：弹窗按钮收敛共享素材 + ActivityShikigami 归属拉锯（2026-10-14）

**背景**：fork/dev 5bc3f6e2→4c688865（45 提交，全部在 tasks/）合入 Tokisaki-dev，
合并基 ff594d1c，实测 49 个冲突。总策略：**弹窗按钮类与全部冲突整体取 dev**；
"本地先他一步更新且上游漏改"的素材保留本地；对本地更新的连带影响逐一同步修复。

**合流决策记录**：
- **ActivityShikigami：先取 dev 后回退，最终=本地重做版（ef9eadf7）**。dev 10-11 针对
  当期活动换了 8 张图+4 处 roi（remain_pass 791→1153 与本地 71341a03 同 bug 独立修复），
  也重做了 `_run_pass`，合并时按"有更新就取 dev"整体采用；同日用户决定**门票模式改回
  本地 Tokisaki-dev 版**（本地 15+ 提交重做：skip_story 剧情跳过链、确定性退出链、
  连战恢复、goto_page_safe 防准备页残留崩溃、双态阵容锁、网格结算 battle_activity.py），
  整任务目录从 backup/pre-merge-dev-20261014 恢复。恢复时顺带修两处：
  as/image.json 的 unlock 条目同步 assets.py 验证 roi（本地遗留未同步），以及
  battle_activity.py 补上缺失的 `import random`（2% 分支 NameError 隐患）。
  **dev 版后续若再更新此任务，需逐提交人工评估再合，不能整目录覆盖。**
- **GeneralBattle 结算兜底无需二选一**：本地网格结算改的是 success 钩子
  `_bw_success_activity`（后已搬去活动任务），上游 27241886 改的是 completion 钩子
  （本地零改动），时序互补（success"Get all reward"后才 enable completion）。
  自动合并后两边并存：上游 C_END_MASTER 大禁区、兜底 3s/最多 5 次强制 DONE 进来，
  本地 BATTLE_STATUS_S 守卫、切自动模块、battle_before 重试全部健在。
- **保留的本地资产（上游遗漏）**：`gi_invite_ensure.png`（好友列表邀请确定，上游仍是
  旧图旧 roi、实测 0.17 失效）与 `as_unlock.png`（黑底金锁解锁态）——保留本地新图，
  roi 补本地验证值并双边同步。`I_HOME_EXIT`/`I_BACK_ARROW`（navigator 未知页恢复用）
  定义随 dev 版 assets.py 被覆盖，**import 冒烟抓到 AttributeError 后补回**。

**同步修复清单**（合并后的连带影响）：
- 淡出误触发修复（原 0f2c0739）重移植到 dev 新版 `check_and_invite`：出口判据
  I_GI_SURE→I_UI_CONFIRM，保留 Timer(10) 超时。
- 删除孤儿文件 `battle_activity.py` + `as/as_grid_anchor_*.png`（dev 版 script_task
  不再引用；顺带消掉其缺 `import random` 的 NameError 隐患）。

**验证方法沉淀**（合并动素材后必做）：
1. `git grep` 被删素材名 → 无残留引用；
2. **全量悬空扫描**（比 grep 更强）：正则抽全部 assets.py 的 `^\t[IOCSL]_\w+ *=`
   定义集，再扫 tasks/、module/ 全部 .py 的 `self.X_…|xxxAssets.X_…` 引用求差——
   本次靠它+import 冒烟抓到 grep 抓不到的 I_HOME_EXIT；
3. `PYTHONPATH=. toolkit/python.exe -c "import …"` 对合并涉及模块做 import 冒烟；
4. 素材文件存在性扫描（引用的 file="./…" 逐个 os.path.exists）：本次 31 个缺失全部
   为上游历史遗留（fork/dev 同样缺），合并零引入。

**assets_extract 现状（重要）**：方向是 **JSON→assets.py**（不是反向）。上游自己的
assets.py↔JSON 存在漂移，合并后跑 extract 会删掉 4 个在用定义
（I_CONFIRM/I_CONFIRM_CLOSE_DIFF_SOUL/I_DISABLE_7DAYS_DIFF_SOUL/I_GREED_GHOST）、
复活死条目（C_GRID_* 等），**现阶段不要跑**；要恢复"extract 0 差异"需按 7e6ec531
的流程把全任务 JSON 重新按 assets.py 反向重建（独立 chore，待做）。

**实测回归清单**（合并后首跑观察点）：重启进程 → oas3 门票爬塔（本地重做版
`_run_pass`，即恢复后的原流程）→ 组队邀请链（淡出修复+共享勾选框）→ 探索
（UP 类型自适应滑屏）→ 斗技（ui_click 超时上限）→ 现世妖约（I_UI_CONFIRM 新
roi_back 回归）→ 获得奖励浮窗识别（dev 裁剪 y≈126 vs 本地旧裁剪 y≈239，理论可覆盖）。

## 24. 结界挂卡按序选卡：跨组坐标失配与低星窄条素材（2026-10-14）

**跨组坐标失配（已修）**：`_select_card_by_order` 按连续同类型分组搜索，命中最优卡后若
继续搜后面的组，卡类型下拉会把列表切走，点击却仍用命中时那套坐标 → 点到新列表同一
位置的其他卡。oas2 曾连续 4 天把"5星太鼓"挂成斗鱼列表同位置的低星卡（22:59→23:00→
14:59→06:59 四天 OCR 时长各不相同即为铁证），直到挂出 1 星斗鱼才被发现。修复：点击前
若类型被切走或列表滚动过（`last_type != best_type or best_swipes != swipes`），切回最优
卡类型并回顶重扫一次取新坐标；重扫不到按"整列无匹配"交回回退/严格提醒。

**素材全量重做（2026-10-14 完成）**：旧 8 个 `I_CARDS_*` 里 4 星是珠子窄条（TAIKO4
阈值 0.85 两周零命中，用户实锤列表里明明有 4 星太鼓；FISH4 阈值 0.7 靠 0.713 贴地飞），
3/5/6 星是含卡面大图。整卡面方案被数据否决：**美术区占面积太大导致相邻星级交叉得分
0.97+，模板原理上分不出星级**——旧 FISH5 对 4 星斗鱼打 0.966~0.981，"Found card FISH5"
点中的未必是 5 星。星级唯一可靠特征 = 珠子行（固定 6 槽，橙珠数=星级）。

新方案（窄条 + 双判据门）：
- 8 个模板全部重裁为**珠子行窄条**（89×18~21，x191-280，含珠行上下各 2px），
  `roi_back` 统一列表列 (150,145,170,520)，阈值统一 0.93。素材来源 = 用户提供的
  1280×720 整屏截图（log/template_review_20261014/ 有裁图脚本与验证脚本）。
- **注册必须两处手工同步**：`tasks/KekkaiActivation/assets.py` + `tasks/KekkaiActivation/cards/image.json`
  （assets_extract 现阶段不可跑，见第 23 节；漏改一边则未来重建 JSON 时回退）。
- 命中后走 `_match_gate_ok` 双判据门：框内**橙珠计数=目标星级**（cv2 连通域，
  面积≥40）+ 框上方 8px 卡面**暖色差 R-B 符号=目标类型**（太鼓 +77~+102，斗鱼
  -24~-35，间隙 120+，比任何模板分都稳）。门不过记 warning 丢弃，按未命中处理。
- 验证数据（4 截图 13 条目）：同星最低 0.9573（太鼓5跨屏，亚像素滚动），同类型相邻星
  最高 0.901，阈值 0.93 两侧各 ~0.03 余量；跨类型同星 0.950~0.953 靠类型判据拦
  （单阈值拉不开，间隙仅 0.004）。16 原始命中 → 门后 13 全对、0 误报。
- 教训：**整卡面模板在这个 UI 里根本分不出星级**，别再走"大图更稳"的直觉；窄条+
  程序化判据（颜色计数）比纯模板匹配抗老化得多。
- 实机生效需重启调度进程；上线后首周留意日志里的 `Gate mismatch`（素材老化前兆）
  与挂卡结果截图。

**首屏早退挂错星 + 阈值下调（2026-10-19）**：用户实锤"明明有 3/4 星却挂了 5 星"。
根因=卡列表按星级降序，高优先级的低星卡压在首屏折叠线以下（搜索列 roi_back 只盖前
3 行），而 `_search_cards_in_list` 逐屏"命中即返回"，首屏有 5 星就永不下滑 → 优先级
语义退化成"有几星挂几星"；此前几天 4星/3星"挂对"只是高星恰好耗尽，不是逻辑在工作。
修复（方案一全列扫描）：`_search_cards_in_list` 滑到列表底（I_AA_SWIPE_BLOCK）取整列
最优下标；组内最优卡命中即提前收工；前面组一旦有命中不再搜后面组（分组连续性保证
后面组下标必然更大）；点击前回顶对最优卡单独重扫一次取新坐标（扫完整列后停留位置
已变，旧坐标必点错卡——这是第 24 节开头跨组失配修复的一般化）。
阈值 0.93→0.90（TAIKO4 历史得分 0.939~0.956 贴线）：0.90 下 5 截图（10-14 四张 +
当晚实况一张）16/16 条目全命中、0 误报——0.90~0.93 区间新增的相邻星/跨类型/太阴
命中全部被双判据门拦下（橙珠数=星级、R-B 符号=类型，两判据都与阈值无关），同星
最低 0.9573、余量 0.027→0.057。教训：**肉眼数珠子不可靠**——实况截图里图标饰边
会被算进珠子行（裁图 band 起点混进 art blob），肉眼把 4星 数成 5星；星级以门判据
像素级命中的客观位置为准。离线回归 stub 三场景（多帧跨屏选 3星 / 实况单屏选 3星 /
纯斗鱼选 FISH5）全过，脚本在 `log/template_review_20261014/{validate_th.py,
regress_select.py}`，须 `toolkit\python.exe` 跑（系统 python 缺 ppocronnx）。


## 25. 八岐大蛇队长邀请全灭：改版第二波与失败外传约定（2026-10-16）

**现象**：oas2/oas3 清晨大蛇双卡死。oas3（队长）建房成功→好友列表 OCR 认出目标好友
并点击→`No appear invite ensure while invite friend`→确定没点上、列表没关→房间空位
被弹窗遮挡，开战判据 `not appear(I_ADD_1)` 误判"队友已进房"→对空房连点挑战 10 次
GameTooManyClickError→重启×3→人工接管。oas2（队员）等不到邀请，`BATTLE_STATUS_S`
卡死记录从未清除，恰好 5 分钟硬重启×3 同日陪葬。**oas3 用户肉眼看到的"卡在创建队伍"
实为建好的空房间**（两个"+"位+目标字样），创建步骤日志上每次都点到了。

**根因**：10-10 弹窗改版第二波，而且这次是**按钮文字换了**：好友列表确认按钮从
"确定"改成"**邀请**"（战后弹窗反过来从"邀请"改成"确定"，第 22 节正好记了反方向）。
旧图对新按钮仅 0.69（边框同款、文字不同），10-11 起全部账号日志再无一次
`GI_INVITE_ENSURE` 成功点击。第一版修复误判为"像素级换样式"，把素材换成
`ui_ui_confirm.png`（还是"确定"）——实机一轮即被 genre=invite_ensure_missing 诊断
截图证伪：弹窗里根本是个"邀请"按钮。**根因层面"文字换了"和"样式换了"从截图上一眼
分不出来，必须拿到真实弹窗截图看字，别拿互匹分数猜。**

**修法**：
- `gi_invite_ensure.png` 裁自实机邀请弹窗的"邀请"按钮 (704,544,136,62)；roi_back
  (630,495,290,155)→(520,400,520,310) 兜住弹窗布局漂移；assets.py 与 gi/image.json
  双边同步。验证：用户截图与两份 genre 诊断截图全 1.0000 命中，对"取消"0.66、对
  "确定(ui_ui_confirm)"0.18，297 张历史 error 截图零误报。
- 失败必须外传，不许静默假成功：`invite_friend` 确定按钮 8 秒不出现→存诊断截图
  （`log/screenshots`，genre=invite_ensure_missing，120s 节流）+`close_friend_list`
  兜底关列表（左上返回→确定，8 轮上限）→返回 False；`invite_friends` 返回"是否有
  邀请成功"；`run_invite` 首邀失败直接返回 False（原来忽略返回值照常点火）。
- `run_invite` 等待循环里见 `I_INVITE_ENSURE` 先点掉（列表残留遮挡空位判定的自愈）。
- `click_fire` 加 6 次上限并返回"是否真的开战"（以离开房间为准），空房连点不再
  冲到 10 次爆 TooManyClick。
- `Orochi.run_member` 等待循环每轮 `stuck_record_clear()`——等待邀请期间画面静止
  无点击，任何固定 stuck 记录都会在 wait_time 到点前先触发 5 分钟硬重启（第 7 节
  约定在本任务的具体化）。

**教训**：
- 改版嫌疑素材的"实机报错再换"不能拖：队长链路坏掉会以每天双账号 5+ 次硬重启的
  代价烧调度（10-11 至 10-16 共 6 天无人发现，因为重启链会自愈成人工接管退出，
  不看日志根本不知道）。
- "点了但没点上/没反应"的假成功（原 invite_friend 确定不出现仍返回 True）是比
  识别失效更危险的一层：它把素材问题放大成对空房开战→爆点击→连环重启。凡"点了
  确定"类操作，要么以弹窗消失为成功判据，要么失败必须外传。
- 弹窗开着会遮挡后续判据：开战判据依赖空位模板，好友列表弹窗一挡就误判。等待循
  环里对"可能残留的弹窗"先做自愈点击再评估状态。
- 验证素材时 error 目录的截图是"死亡现场"（弹窗已关），要找含目标按钮的活体截图
  得去其他任务的成功日志时段翻；新旧模板互匹分数（0.69）是判定"样式变了"的最快
  手段。

---

## 26. 狭间暗域：集结正向等待、封印跳过与"当前区域扫完才算全封印"（2026-10-16）

背景：当日按用户要求把狭间回退成 dev 原版（仅保留已封印检测），三台机器实机跑出一轮完整故障，
据此把两条经过验证的修复以最小形式加回，并顺带修掉阵容切换与点准备的冲突。

- **dev 原版的两个必崩场景（2026-10-16 三机实测）**：①集结期被寮活动监控拉起——
  `wait_until_disappear(集结中)` 的固定 roi 模板随倒计时文字漂移失配提前返回，集结期就开打，
  挑战连点 10 次全部无效（游戏弹"请勿频繁点击"）→ GameTooManyClickError 重启
  （error 截图里右上角横幅还挂着"集结"是最直接的证据）；②部分封印后切区域——
  `change_area`/`select_boss` 只认未封印样式的入口书，弹窗匹配不上就无限循环点"更换领域"
  或盲点封印书坐标，同款爆点击崩溃（即 2026-10-09 用户报过的 RES_CHANGE_AREA ×10）。
  结论：**回退到 dev 解决不了这两个场景，只会把崩溃加回来**；"dev 没问题"只在
  "进攻期中途手动去跑、场上怪还活着"的旧使用方式下成立。
- **集结等待必须用正向信号**（`wait_rally_finish`）：轮询顶部横幅出现"进攻中"（I_IS_ATTACK）
  才算集结结束，"集结中"（I_WAIT_TO_START）可见只作日志；两个横幅模板的 roi_back 都放宽为
  `(420,50,460,55)`（固定 roi 随倒计时文字 2~4px 漂移就失配，见第 3 节；双模板互匹 0.58/0.78
  均低于 0.8 阈值）。循环每轮 `stuck_record_clear()` 保活，15 分钟超时走失败排期——
  寮活动监控横幅还在时会再次拉起，无需自建重试。
- **"后续区域全封印"≠"任务结束"**：`switch_area` 改为返回 bool，False 只代表后三个区域封印，
  当前区域可能还有活目标——智能伤害分支靠 `find_enemy` 自然耗尽收尾（切区失败就留在当前区域
  继续清扫）；非智能分支在当前区域扫过一轮后才允许抛 `AbyssShadowsAllSealed`。当日实测：
  后三区封印+神龙首领存活，旧写法宣告"全封印"收工时次数是 1/2/0，一分钟后监控再次拉起
  照样能打进神龙首领——**提前宣告比崩溃更隐蔽，次数没打满就结束等于白丢奖励**。
- **阵容切换与点准备的冲突**：`switch_preset_team` 点完确认就返回，游戏穿魂还要几秒，
  `battle_before` 紧接着 0.35s 就点了准备（oas3 阴间门实测），没换完的阵容被带进战斗。
  对策：预设启用时确认后固定 `sleep(6)` 再进入点准备流程（每任务只发生一次，代价可接受）。
  `switch_soul_one` 3 次点击队伍全失败仍打 WARNING 后照常报成功——曾试改"报 ERROR+等穿魂"，
  用户裁决切换御魂实际没问题、保持原样（2026-10-16 回退）；第 25 节"失败外传"约定在此场景
  由实际使用经验让位，但"点了没点上还报成功"类改动在其他操作上仍应遵守该约定。
- **资产改动双表同步**：assets.py 与 `res/image.json` 必须同一提交内手工同步改
  （assets_extract 当前不可跑，JSON→assets 方向会洗掉活定义，见第 17 节与 memory）。
- **2026-10-17 首夜实测补丁（oas3 三连卡死）**：集结正向等待与扫尾语义本身正常
  （日志 `Rally finished, attack phase started`、`stay and sweep` 均出现），但扫尾后盲点
  (360,300) 关弹窗被书签飘动动画吃掉，弹窗残留挡住战报按钮 → `find_enemy` 无点击空转
  60 秒 → GameStuckError ×3 → **进程直接退出（三次失败保护）**。修法：①关弹窗改点底部
  空白 (640,680)；②`switch_area` 返回前以"战报按钮重新可见"确认弹窗真关了（书本模板在
  封印进度徽章/浮动动画下 0.37~0.74 不可靠，不能拿来做弹窗判据）；③`find_enemy` 加
  `stuck_record_clear()` 保活 + 战报按钮 30 秒不可见时点空白驱散的兜底自愈。
  附带发现：入口书模板对带进度徽章的书（孔雀 97%）只得 0.55，接近封印的区域会被误判
  已封印跳过——区域基本清空时损失可忽略，多状态模板待补。

## 27. 悬赏封印 2026-10 大改版：卡片化主界面、圆圈大世界与新详情页（2026-10-28）

> **【2026-11-03 状态更新】本节描述的本地重做版已在合并 41e08821 中整体弃用，改取上游
> 921a2b82 的适配版（仍是"4 行列表"流程模型）+ 回植 4 项独有修复（见第 30 节）。
> 重做版保留在分支 `backup/pre-merge-dev-20261103`，若实机证明上游列表模型跑不通可整体回退。
> 本节的经验（新 UI 形态观察、a12c26b8 协作详情判定思路）仍是实机验证时的对照材料。**

改版内容：悬赏封印主界面从竖排列表变 4 张横排卡片（协作任务带"协"角标+"邀请好友"
小按钮，最多 4 张）；探索大世界左侧任务从文字条目变圆形头像圈（N/M 在圈内、
"悬赏封印"标签在圈下）；详情页整体右移下移（类型徽章 x646、信息 x717、行距 76px、
前往 x1053），新增"式神碎片""妖气"两种目的地类型（当前跳过不打）。

踩坑与对策（均有截图实测支撑）：

- **旧版"蓝对勾"追踪标志（I_TRACE_TRUE）随改版消失**：详情页和大世界都没有了，
  `execute_mission` 原来靠"点击条目直到蓝对勾出现"判详情打开会死循环。改用 OCR
  "悬赏目标"行（O_WQ_TARGET，FULL+keyword）做详情打开判定，点击循环自带 20s 上限。
- **Single 窄框 OCR 会裁字丢数字**：类型框 76px 宽时"秘闻"读成"闻"、"式神碎片"读成
  "神码"；信息框偶发把"数量:4"读成"数量:"导致整条目的地被正则丢弃。必须整区
  `detect_and_ocr`（O_WQ_DEST 628,262,340,300）后按行中心 y 归组、按 x<715 分
  徽章/信息，三张详情图 12 条目的地全部读对。
- **OCR 丢尾括号会让正则丢目的地**："第十八章(数量：24"无闭合括号，原正则要求
  `[)）]` 结尾直接失配。先 `re.sub(r'[)）]+$','',s)` 剥尾括号，闭合改可选。
- **菱形角标用矩形模板=四角全是背景**：一键/取消追踪角标是 45° 菱形，背景一变
  （主界面卡片内容不同）得分从 1.0 掉到 0.4；且"取消追踪 vs 一键追踪"纯模板分离度
  只有 0.771，贴着 0.8 阈值。改用 `Masked template matching` + 同目录 `_mask.png`
  （fillPoly 菱形掩码，非零参与匹配），分离度拉开到 0.490，背景免疫。
  注意：**详情页的"取消追踪"是另一种描边样式**（主界面是实底大金字），与主界面
  模板只有 0.17——上下文分离验证时"跨页面不命中"不一定是素材坏，可能本来就是
  两套美术；按实际调用场景分别裁模板即可。
- **FULL+keyword 的 `ocr()` 返回命中坐标框，不是文字**：取文字用 `detect_text()`
  （单行）或 `detect_and_ocr()`（多条）。
- **OCR filter 有竖排逐字兜底**：keyword 匹配不上时会按单字跨条目拼配，详情页竖排
  故事文本被读成"悬赏"也能命中 keyword"悬赏封印"（is_wq_remained 只在探索大世界
  主循环调用，与详情页不共存，故无害；但复用这条 OCR 到其他场景时要小心）。
- **协作类型识别新逻辑**：先认卡内"邀请好友"按钮（新模板 wq_invite_btn，4 卡位
  roiBack），再读卡片奖励图标判类型；勾玉/狗粮/猫粮/寿司物品图标本身没换皮，旧模板
  直接复用只改 roiBack；金币图标普通任务卡也有，所以"协卡上没有其他类型图标"才
  推定为金币协。槽位从 3 扩到 4。
- **好友邀请弹窗（别人邀请你）走 GlobalGame 全局 `_burst()`**：挂在 base_task
  `screenshot()` 上每帧自动检测，按 `global_game.emergency.friend_invitation`
  开关接受/拒绝/仅勾协，接受后自动把 WantedQuests next_run 拉到立刻——机制现成，
  本次只更新了 6 个素材（新弹窗的接受/拒绝/关闭X重裁，勾玉/猫粮/狗粮只改 roiBack）。
  弹窗 X 不在 I_UI_BACK_RED 的 roiBack 内，IGNORE 必须用自己的 X 模板。
- **探索图目标小怪发光图标随悬赏改版换皮**（实机 oas3 发现 2026-10-28）：旧 I_LIGHT1~14
  是"白色细环"高亮帧，新图标是"金色圆环+交叉双剑"，旧帧对新图最高只有 0.419
  （阈值 0.6 全灭）→进图后永远找不到怪→空跑退出重进；叠加 ExploreWantedBoss 排除
  机制后形成"详情页↔大世界"死循环。修复：从实机截图裁两帧过 `highlight()` 滤波的
  新模板 I_LIGHT15/16（金环不同辉光相位各一帧），插到 TEMPLATE_GIF targets 最前
  （旧帧保留兜底）。要点：①HighlightGif 的模板和截图都要过 version.highlight() 滤波，
  裁完必须滤波再存；②模板是内容裁切、位置无关——金环在图上任意位置由共享搜索域
  (97,182,1130,409) 兜住，命中后 roi_front 更新为绝对位置供 fire() 点击；③探索任务
  (solo.py) 找怪走 search_up_fight（UP图标+剑图标），不用 TEMPLATE_GIF，本次改动
  只影响 WQExplore。
- **WQ 主循环死循环兜底加固**（同日）：`execute_mission` 返回 False（无可打目的地/
  怪名被排除）计入 error_count，连续多次结束任务而非永远重进同一任务；
  ExploreWantedBoss 分支返回前先 `close_wq_detail()`（原来详情页开着返回，
  主循环会在详情页上 OCR 任务列表）。
- **协作任务详情页标题没有"悬赏目标"字样**（实机卡死发现 2026-10-28）：接了好友邀请的
  协作悬赏，详情标题是"自己击败XX"（好友击败部分在对方客户端），只认"悬赏目标"会
  20s 超时返回→主循环重进同一圆圈→无点击死循环。修复：加 O_WQ_TARGET_COOP
  (keyword"自己击败")，`_wq_detail_open()` 双判定贯穿 execute_mission/close_wq_detail/
  trace_one；怪名提取正则兼容 `自己击败(.+)`。注意 OCR filter 的竖排逐字兜底会让
  coop 关键字在普通详情页也"命中"（故事文本含"击/败"等单字），因与 normal 取 OR 且
  非详情页实测全 False，无功能影响。
- **庭院"封"字入口**随当前庭院皮肤微调，对旧模板只有 0.81 压线，已从新截图重裁；
  I_UI_BACK_RED 对新版主界面/详情页 X 均命中（0.92/0.95），关闭流程无感。

遗留补充（2026-10-28 下午用户反馈，同日修复）：battle_priority（挑战>秘闻>探索）
不生效的根因 = 新 UI 把挑战页类目的徽章从"式神"改成了红色"式神碎片"，代码不认识。
修复：name_funcs 增加式神碎片→challenge，优先级映射 `式神/式神碎片 → 挑战`，
filtered 数量>=3 筛选同步加入式神碎片。**待实机验证**：式神碎片目的地的"前往"
落地页是否仍是挑战页（I_WQC_FIRE 所在页面）；若新 UI 在中间插了章节选择页，
challenge() 需要补中转处理。
遗留（无截图/未实测，动前先补截图）：① 邀请好友对话框保留旧素材（用户确认暂不改，
匹配不到会走"找不到好友→取消"安全路径）；② 勾玉协作卡片未见过实例，类型模板系
复用旧图标待实机验证；③ 大世界宝箱（I_WQ_BOX）位置沿用旧 roiBack 未实测；
④ cooperation_only 的 trace_one 改为"点卡片→详情→追踪角标→关闭X"，未实机验证；
⑤ 妖气目的地目前跳过（要支持需扩展 name_funcs）；式神碎片已按挑战处理（见上），落地页待实机验证。

- **battle_priority 被上游"批量筛选"架空**（2026-10-29 用户实机反馈）：优先级排序之后
  有段上游原生硬编码——只要详情页存在单次数量≥N 的挑战/秘闻目的地，就整体替换候选列表、
  无视用户优先级强选它（挑战/秘闻一场稳杀"数量"个，上游默认优先级"挑战>秘闻>探索"下
  勉强自洽）。实机证据：配置挑战>探索>秘闻，页面有探索二十五章(数量3)+安梦奇缘·伍(秘闻3)
  +雨女·柒(秘闻4)，仍选了安梦奇缘——雨女另被默认 layer_limit"柒层及以上不打"提前剔除。
  同优先级内部无数量排序，按页面顺序取第一个（稳定排序），"数量优先打雨女"的规则不存在。
  用户决策（2026-10-29）：阈值 3→4 即可，其余不动——≥4 才允许越过优先级强选，3 个的
  秘闻不再压过可用探索；战败排除（want_strategy_excluding 只覆盖探索路径，秘闻/挑战
  战败会死循环打必输战斗）明确不做，下次调度自动重试的粒度已够用。该名单生命周期=
  单次调度运行（load_module 每次 exec_module 重建类，类属性随之清空，条目里的绑定方法
  跨实例也不相等）。

- **神秘妖怪（未发现）详情页会卡死 execute_mission，识别跳过**（2026-11-14 用户截图实锤）：
  一键追踪后大世界左侧圆圈列里，未发现的悬赏是问号圈（文本与其他圈同构：N/M+悬赏封印，
  OCR 无法在大世界层面区分）。点开其详情页是"剪影+线索"页（悬赏目标：击败N个神秘妖怪），
  **没有"取消追踪"也没有"前往"**——对用户截图实测 `I_TRACE_TRUE`（模板就是"取消追踪"金字）
  最高 0.3037、`I_GOTO_1` 0.1045，`execute_mission` 开场"点圆圈直到取消追踪出现"的循环
  永远无出口，每秒落点一次喂着卡死检测，**永久空转连重启都不触发**。原有
  `if not self.appear(I_GOTO_1)` 分支（注释"神秘任务但是没有解锁"）在这循环之后，实际执行
  不到，只对已知妖怪详情页目的地异步渲染慢的窗口期有效。修复（零新素材，三判据全部用户
  截图实测）：① 正识=粉叉在场（`I_UI_BACK_RED` 对神秘页 X 命中 0.9469，大世界 0.51 无误报）
  + 目标行 OCR 含"神秘妖怪"（复用 `O_WQ_MONSTER_TYPE`，实测读出"悬赏目标：击败4个神秘妖怪"），
  命中则 `ui_click_until_disappear(I_UI_BACK_RED)` 关页并返回 `'mystery'`；② `run()` 收到
  'mystery' 不计 error_count，把该圈 area 记入 `mystery_skip_areas`（每次 run 清空，实例属性
  防类属性跨运行残留）；③ `find_wq` 按**进度框中心 y ±40px** 命中跳过区则 continue 选下一个
  圈（圈间距实测 ~126px，40px 容差不会误伤邻圈），全跳过时返回 -2 正常收工而非报错上滑。
  同步恢复 0af95959 回植时意外丢失的 `self.O_WQ_TEXT_ALL.area = area`（165e98f5 原修复有此行；
  find_wq 内部虽也会设 area，恢复该行与上游逐字一致减小合并冲突面）。注意：神秘页剪影图案
  与线索文字每期都不同，**都不能裁模板**；问号圈里的"?"是图标不是文本，别指望 find_wq 的
  reg_other 过滤能排除它。离线验证：图2 大世界 find_wq 基线选 0/4 圈→跳过选 0/2→再跳过选
  0/10→全跳过返回 -2，全过。**未实机**。

- **协作邀请模块在新 UI 全灭，"邀请特定好友"静默失效**（2026-11-14 用户截图实锤，同日修复）：
  上游 921a2b82 只适配了任务列表/详情页，协作识别沿用旧素材——`I_WQ_INVITE_1..3`（旧列表
  米色小人加号）对新一代卡片 UI 的红圆加号最高 0.37、类型图标 5 张旧"180x90 大紫框"对
  68x68 新图标 0.15-0.32，`pre_work` 的 `appear(I_WQ_INVITE_1)` 永假→邀请流程静默跳过且无
  任何日志。被合并删掉的卡片化重做版（backup/pre-merge-dev-20261103）当时是对的方向
  （wq_invite_btn 横幅模板×4卡位+金协兜底 for-else），但游戏后来又换皮（深蓝横幅→红色），
  其横幅模板对当前 UI 也只剩 0.54。修复（全部对用户截图实测）：① 勾协/金协=红圆加号，
  **36x36 严格内切圆框裁剪**（用户要求：截圆框内部不超圆，四角不出圆=直径54/√2≈38 取36；
  对卡4"领取"红盘负对照 0.36，阈值 0.8 安全余量 2.2 倍）；② 食协/体协横幅颜色未确认，
  挂重做版蓝横幅模板占位（`I_WQ_INVITE_BLUE_1..4`，对普通卡蓝条带 ≤0.27 无误报），
  见到实物截图后重裁；③ 类型图标勾玉/金币/狗粮按新 UI 重裁 68x68（图标方框到框，数字
  溢出框内无法避开，实测不影响），寿司/猫粮暂用重做版小图标占位待实机验证；④ 恢复
  4 卡位（上游只有 3）+ 金协兜底判定（卡上有邀请按钮但无其他类型图标→Gold）。经验：
  **"邀请不到"类问题先查第一道门有没有静默假**——门是 `appear` 布尔判断，假了连日志都
  没有；"领取"红盘长在按钮窗口内是最大误报源，红盘模板必须带白色"+"结构才分得开
  （不带+的纯红块必撞"领取"）。离线全链路仿真（真实 get_cooperation_info 代码路径）+
  14 项资产矩阵全过。**未实机**。

## 28. 加成开关界面改版：旋转的圆形按钮没法用模板判"开"（2026-10-29）
改版内容：`GeneralBuff` 的加成行开关从"黄色/红色小滑块"（x≈774）变成行尾**圆形巴纹
按钮**（x≈852-892，列中心 x≈872），按钮与文字之间隔着**剩余时间进度条**（时间短的
buff 只填一小段，条色红/黄与开关状态无关）。用户确认的语义：**按钮发光=开启（且
会旋转动画），暗色静止=关闭**；点时间条或圆形按钮都能切换，代码里选点按钮中心。

踩坑与对策（离线复现 + 两张实机截图验证）：

- **纯色小模板在阈值 0.6 下会误匹配进度条**：旧 `gb_open_yellow`/`gb_close_red`
  是两个 13x18 纯色块，对新 UI 进度条（白字+红/橙填充）得分 0.68-0.81，超过阈值。
  实际后果：开加成时 `ui_click(click=CLOSE_RED, stop=OPEN_YELLOW)` 的 stop 条件在
  第一帧就"满足"→ 从不点击 → "打开金币加成失败"（oas1 2026-10-29 06:44 实录）；
  关加成时对着进度条连点 9 次 → `GameTooManyClickError` → 重启游戏。**纯色块模板
  是误报大户，新 UI 排查时先全面板搜一遍看它最像哪里。**
- **判"开"不能靠模板：按钮会旋转**。开启态按钮 20° 旋转就掉到 0.6、40° 掉到 0.24，
  任何阈值都和关闭态（0.51）分不开；掩码匹配救不了（掩码随模板一起转）。改用
  **发光色像素占比**判定（`switch_is_on`，R≥225/G≥210/150≤B≤230，占比>0.06=开）：
  旋转不变，实测开启态任意角度 0.126-0.138、关闭态 ≤0.019，余量 3 倍以上。
  **判"关"用暗色按钮模板**（`gb_close_red` 已换新图，关闭态 0.92-1.0 / 开启态 0.51，
  阈值 0.75）。**遇到"会动的 UI 元素"先想颜色统计/消失判定，别硬上模板。**
- **开关列定位不再能"文字右缘+10"**：新版文字和按钮之间隔着进度条，`get_area`
  改为固定列 `SWITCH_AREA_X=848, W=48`（OCR 只提供行的 y）；`get_area_image`
  的 `+364` 偏移同步作废，awake/soul 同样用固定列。点击 `switch_set` 点按钮区
  中心 (872, 行y+20)，正中圆形按钮。
- **面板最末行（经验50%）被底部渐隐遮罩**：OFF 模板只得 0.615（<0.75）且发光
  占比 0 → 两种判定都"不可见"。这是**设计内场景**：`exp_50/exp_100` 的上滑循环
  （S_BUFF_UP）会把它滚进完整可见区再操作，勿把"末行判不出"当 bug 修。
- **验证资产**：`dev_tools/test_buff_switch_offline.py`（两张截图 12 行判定 +
  awake/soul 行定位全过）。素材来源：关闭态=用户截图 (855,340,33,30)，开启态=
  `log/error/1793227598573` 错误截图同区域。**待实机验证**：oas1 次日 GoldYoukai
  自动开/关金币加成；旧滑块 UI 时代截图（tests/ 等）已无对照价值。
- **2026-11-28 补：soul 找不到御魂行原本会静默放弃；八岐大蛇专属慢速滑动重找**：`soul()`
  原本只做一次模板匹配（`I_SOUL` 在左侧图标窄条 x361-432，御魂/觉醒走模板不走 OCR），失配即
  warning 后照跑。现加了 `scroll_find` 参数（**默认 False，仅 tasks/Orochi 两个调用点传 True**，
  通用战斗 `BuffClass.SOUL` 等其他模式保持一次性放弃不受影响）：失配后向下滑一段重找，
  **每滑完一次都重新检测，检到即停不再滑；滑 3 次（`SOUL_SCROLL_RETRY`）仍无加成图标则认定
  没有御魂加成 buff，warning 后返回继续任务**。距离=用户箭头示意 (580,430)→(530,170) 约
  260px（面板一屏）；**必须慢速匀速**——minitouch
  默认 swipe 是 speed=15(≈1500px/s) 且抬手无停顿，游戏判定甩动、列表惯性滚到底（用户实测）。
  故新增 `device.swipe(..., speed=3, end_hold=200)`：speed=每 10ms 移动像素数，end_hold=
  抬手前在终点停留的 ms 数（抬手速度归零防 fling）。**坑：`insert_swipe` 的 min_distance=10
  抽稀会把 <10 的慢速点距钳回 10px，慢速参数看似生效实则失效**，minitouch 侧已让
  min_distance 跟随 speed（实测 speed=3：69 点/0.71s/≈370px/s；speed=15 旧行为分毫不变，
  17 点/0.17s）。**这两个参数仅 minitouch 生效**（uiautomator2/adb 分支静默忽略），
  oas1/2/3 均为 minitouch 所以够用。x≤600 避开右侧"点时间条也能切换"的开关区防拖拽误切换。
  滚动后行 y 跟随靠 `RuleImage.match` 回写 roi_front（image.py:274），开关列仍固定
  SWITCH_AREA_X。exp_50/exp_100 的滑动循环是遗留怪逻辑未动（滑动在"找到但未开"分支且
  循环内从不点开关；area=None 分支 continue 空转不滑不点，理论上 60s 撞卡死检测）。

## 29. 地狱鬼王选层卡死：解锁挂锁吃掉文字模板 + 难度徽章语义（2026-11-03）

oas1 早 06:33 起连打 7 次同因失败：悬赏 5 位全打不开（按设计转名士分支）→ 帚神详情
页难度徽章是红"极1"（游戏记着昨天悬赏打的地狱一星）→ `switch_difficulty` 点徽章切
极成功 → `switch_to_floor_1` 的 `ui_click(C_AB_JI_FLOOR_SELECTED, I_AB_JI_FLOOR_LIST_CHECK)`
**永远等不到"列表已打开"标志** → 每 3 秒连点 (415,135) 十次 → `GameTooManyClickError`
→ 重启重试同死法 ×3 调度器放弃，当天地域鬼王挑战×1 没用出去。

- **列表条目未解锁时带挂锁图标**：`ab_ji_floor_list_check.png` 是 2024 年无锁时的
  裸文字"伍星"，现在贰星以下全被挂锁盖住，实测 0.665<0.8 永失配；壹星条目（首个，
  必解锁）实测 1.000。**判"列表开着"不能只押一个深层条目**——新增
  `ab_ji_floor_one_check.png`（来源 1793658889136 壹星行，roi 385,155,70,45）与伍星
  并列识别（`open_floor_list`，一/十层两处调用点共用），来源/同态截图 1.000、
  无关页面 ≤0.126 零误报。顺带：`ab_ji_floor_ten.png` 同年代也失配（0.619），十星
  配置要走通得另行换素材。
- **难度徽章显示的是"可切换到的难度"，不是当前难度**：在极模式下徽章显示蓝"普1"
  （点了回普通），在普通模式显示红"极1"。所以 `ab_difficulty_ji.png`（蓝普图）判
  "当前是极"、`ab_difficulty_normal.png`（红极图）判"当前是普通"——**文件内容和
  文件名看似相反，语义是对的，勿当"模板装反"修**（本次排查就误判过一次，用户纠正）。
  推论：详情页一打开就出现红"极1"徽章 = 上次打过极（跨天残留状态），这正是本次
  走进切难度分支的触发条件。
- **低声望账号贰星以上全锁是常态**：声望 1280 每天只有挑战×1，列表里只解锁壹星。
  配"一星"不受影响；配"十星"在进度不够的号上选层注定失败，属设计内。
- 修复随 merge 41e08821 入库（当时代码与另一窗口 merge 竞速，4 文件被卷进 merge
  暂存区、退暂存跑在提交之后变 no-op）。**实机待验证**：oas1 次日（11-04 06:33）
  AreaBoss 调度；**改 assets.py/image.json 的进程须重启才生效**。

## 30. merge origin/dev 10-28~11-03：悬赏封印弃重做取上游 + checkout 整目录覆盖坑（2026-11-03）

上游 31 提交（`62957654`→`de497a3f`）：悬赏封印新 UI 适配、协作邀请素材 10-30 二波、
桌面杀进程重启/空闲关游戏、商店双招牌、道馆开馆重构、六道选岛限连点、TalismanPass
页签判定、皮肤 sk13、FindJade 调度注册。合并 41e08821 + 回植 0af95959 + 纠偏 ea3a798e。

### 裁决记录（用户拍板）
- **WQ 整体取上游 921a2b82，弃本地重做版**（a8aeae4e 卡片化流程）。两边同日各自适配
  同一新 UI 且界面模型互斥（我们观察=卡片化、上游=仍是 4 行列表），离线无法裁决谁对，
  只有实机能验证。重做版保留在 `backup/pre-merge-dev-20261103` 可整体回退。
- **回植 4 项独有修复**：①挑战徽章"式神碎片"映射（上游 name_funcs 不认识，挑战类
  永远选不中）；②批量筛选阈值 3→4；③古董 bug `if not filtered and len(filtered)!=0`
  永假条件修复（上游优先级筛选从未生效过）；④execute_mission 返回 False 计 error_count
  死循环兜底。
- **a12c26b8 协作"自己击败XX"详情判定结构性丢弃**：上游 trace_one 不开详情页无落点；
  靠④兜底降级为"协作任务最多跳过 4 轮后退出"，不卡死。
- **GlobalGame 素材取上游 10-30 二波**（8d499033 比本地 10-28 裁图新），代码层两边零分歧。
- **GameUi/page/image_main.json 取上游满版**（+check_mall_purple），顺带消除 7e6ec531
  清空该文件造成的 assets.py↔JSON 漂移。上游对该文件仅新增零修改，取满版即正确。
- **Dokan 保持合并结果**：上游"主循环前尝试一次开馆"（creat_dokan 自带道馆已建立时
  5 秒超时守卫，每日重复运行安全）与本地 cb5a724e 战前点准备（347/1035 行）分属不同
  场景无交互。GeneralInvite 的 I_UI_UNCHECK interval 1→3 与本地 check_and_invite
  惯例一致，保持。

### ⚠️ checkout 整目录会覆盖上游未动的本地独有文件（本次实际踩坑）
`git checkout origin/dev -- tasks/WantedQuests tasks/GlobalGame` 解决冲突时把**上游
从未改过、仅本地改过的文件**也覆盖回上游版（==基线版）。本次被覆盖 6 个文件，晚一步
由 ea3a798e 从 parent 恢复：WQ config.py（946713ef）/ chanllenge+se_image+swipe 三
json（7e6ec531 重建）/ invite/ocr.json（a8aeae4e 好友列 OCR roi，实机 VIP 协作邀请在
用）/ GlobalGame ui/click.json。**教训：解冲突 checkout 必须逐文件点名，禁止整目录**；
合并后用 `comm` 对比"合并 diff vs 上游 diff"审计多余文件（本次靠它抓出来的）。

### 并发窗口竞速
另一窗口同时在改 AreaBoss（其暂存的 4 文件被卷进 merge commit——merge commit 提交
的是整个暂存区），随后它补提交 8229a1d1 文档说明；此刻其工作区还有未提交的
BondlingFairyland 改动。**多人/多窗口共用一个工作区时：merge 前确认 `git status` 无
他人暂存；提交后只 stage 自己点名的文件。**

### 漂移俱乐部新成员（assets.py 有定义+png 在盘、json 无条目，extract 会删）
- 继承自上游：WQ `I_WQSE_FIRE` / `I_WQ_D1111` / `I_WQ_NIAN`（wq/image.json 无条目，
  疑上游自身漂移）
- 既有：GeneralInvite `I_GI_EMOJI_1/2` / `I_GI_EXPLORE` / `I_GI_HOME`（4 个活定义）
- 误报澄清：GameUi `I_CHECK_MALL_PURPLE` 在 page/image_main.json 有条目（文件名是
  image_main.json 不是 image.json，审计脚本按 basename 过滤会漏）
- 恢复仍走 7e6ec531 流程（待做 chore），assets_extract 继续勿跑

### 上游祖传坑：invite_wq_friend_1-5.png 从未进过 git
WQ invite/image.json 和 assets.py 引用 `invite_wq_friend_1.png`~`5.png`，但**全历史
任何提交都没有这 5 张图**（上游 PR 作者本地有、忘了 add）。RuleImage 懒加载所以
import 不炸；只有非 VIP 路径 invite_five() 点好友槽位时才会读到缺图。三台实机都配了
invite_friend_name（VIP 路径），实际不可达，零影响；新号裸配悬赏注意。

### 实机验证清单（合并后首次运行悬赏前逐条过）
1. 上游"4 行列表"模型是否成立：找得到任务、追踪开关、前往按钮（核心裁决点，不成则
   回退 backup/pre-merge-dev-20261103）
2. 挑战类目能否被选中（式神碎片映射①生效与否，顺带验证 type roi 55px 宽读出什么）
3. 协作任务邀请→追踪→打完全链路（a12c26b8 丢弃后的表现；最坏=跳过不卡死）
4. GlobalGame 接受/拒绝弹窗上游 10-30 素材命中
5. **改 assets/image.json 后重启进程才生效**

### 同日复查：以重做版（实机跑通版）为基准逐素材走查上游版——发现并修复 1 个必现 bug
用户指出"重做版能正常运行"，据此以其为地面真值复查上游适配版。**素材逐张交叉匹配
（`log/wq_cmp/` 有全部对比图）证明两版是同一套新 UI 的不同裁剪**：
- `O_WQ_TEXT_ALL` roi 两版逐字节一致 (12,119,88,393)；goto 行距 76px/type x646/info
  x712/详情标题区全部吻合；trace_enable 0.993、trace_disable 0.995、goto_1 0.979、
  trace_false↔重做版 trace_detail 0.997。此前"模型互斥"担忧不成立：卡片主界面+圆圈
  世界列表（关键词"封印"标签+圈内 N/M）+详情页行解析，上游与重做版观察一致。
- 语义表：`trace_true`=取消追踪（已追踪态）、`trace_false`=追踪（未追踪态）、
  `trace_one_enable`=取消追踪、`trace_one_check_opened`="击败"标题字样（协作/普通
  标题都含）、上游 invite=图标裁剪(x103) 与重做版 invite_btn=文字裁剪(x152) 同元素。
- **入口图标 seal 余量问题（1747d9eb，用户纠错后重新定性）**：上游保留基线老"封"字
  20px 裁剪(174,184)。~~必现 bug~~ **实际能匹配**：对用户实机庭院截图（2026-11-03）跑
  运行时管线（RGB+roi_back+TM_CCOEFF_NORMED）得分 **0.812≥0.8 命中 (240,319)**——我最初
  "模板对模板"测出 0.740 判必现失配是**方法错误**（两版裁框不同，对齐差异压分；运行时
  是模板对整屏，要拿整屏截图验）。已回植重做版模板+roi(232,302,39,45)（对同一截图
  **1.000 像素级**），性质从"修复"降级为"余量硬化"。
  **【最终决策 27c5acbd：撤销回植、保持上游】**——用户指出重做版 39x45 裁剪**超出圆圈
  边界**（含周边背景），庭院皮肤一换背景即变、换庭院可能识别不出；上游"封"字小裁剪只
  含图标本体笔画、对背景不敏感，跨庭院更稳。当前=上游原版（roi 174,184,20,29），
  对用户实机截图 0.812 能命中。
  **验证教训入册：判素材是否失配必须拿真实整屏截图跑完整运行时管线，模板对模板分数
  只能当"是否同一元素"的证据，不能当"运行时能否命中"的证据。**验证图
  `log/wq_cmp/seal_verify.png`（绿框=重做版命中、红框=上游命中、中部=局部放大）。
  另一条裁剪经验：**模板裁剪宁可贴紧图标本体，不要把周边背景裁进来**——图标会换庭院
  背景，背景进模板等于把不稳定区域焊进判据。
- 无害确认：`num_challenge`/O_WQ_NUMBER 只存不用（读右上角帧率无害，重做版结论仍适用）；
  `O_WQ_TEXT_1/2`、`O_WQ_NUM_1/2`、`O_WQ_NUM_UNKNOWN` 是基线遗留死条目无代码引用；
  协作卡圆圈被 find_wq 的 `reg_other([?？协边])` 过滤属设计内（协作走邀请流）。
- 继承上游限制：协作邀请只有 3 个槽位模板（重做版曾支持 4 卡），第 4 张协作卡无人认领。
- 待实机确认（各有正向旁证，非阻塞）：①式神碎片"前往"落地页是否直达挑战页（老⑥，
  上游 challenge() 假设直达）；②新详情页右上角 X 是否标准粉叉 I_UI_BACK_RED（上游
  主动从 C_WQ_TRACE_ONE_CLOSE 换成粉叉=旁证）；③trace_one 的 y-40 魔法点击坐标落点；
  ④全部完成态金勾徽章 wq_done 仍是基线素材（仅收尾场景，seal 修好 后非关键路径）。

## 31. oas1 道馆之夜三连卡死：确认→确定改版漏网鱼 + 调度器 exit(1)（2026-11-03/04）

### 事故时间线（2026-11-03 晚，oas1）
19:32 道馆启动 → 19:37:25 GameStuckError(馆主战共斗等待超时) → 19:42:01 GameStuckError(同)
→ 19:46:21 击破馆主(第二阵容,目标已达成) → 19:46:55 **GameTooManyClickError:
dokan_battle_quit_area**(胜利界面收尾点到左上返回 → "战斗进行中,返回集结将损失挑战次数"
弹窗 → 旧素材不认 → 反复点返回) → 19:47:06 **`Task Dokan failed 3 or more times` →
exit(1) 杀进程** → GUI 黄灯,用户手动重启。重启后 19:47 寮突又撞上"组队/进攻"弹窗无处理
+1 次 GameStuck(与合并无关,上游结构性空缺,先不改)。

### 根因与处置
1. **I_RYOU_DOKAN_QUIT_BATTLE_ENSURE 素材失配（fcad0fa8 已修）**：10 月弹窗按钮改版
   "确认→确定"漏掉了道馆退出确认这个——旧"确认"字样 91x42 模板对新"确定"按钮仅
   0.719<0.8，`quit_battle` 里现成的确认分支永不命中，落到迭代点返回按钮分支。已从实机
   卡死截图重裁"确定"60x172 紧贴(668,408)，来源 1.000、无关截图最高 0.287 零误报，
   roi_back 收窄到弹窗按钮区(358,380,565,120)。**quit_battle 代码分支本就存在，无需改码。**
2. **调度器 exit(1) 改跳过+排期——已实现后按用户要求撤销（11-04）**：曾实现
   （failed>=3 改推送+failure_record 清零+task_delay(success=False) 按 failure_interval
   排期+continue），用户决定取消，已 reset 删除，**保持原行为：failed>=3 → 关模拟器+
   exit(1) 杀进程+黄灯人工接管**。若将来重做：推送 → 清零计数 → task_delay(success=False)
   → del_cached_property + continue 即可，思路已验证可行。
3. **馆主战 random swipt 等待循环 stuck 白名单不满足**（19:37/19:42 两次）——**先不改**
   （用户拍板），与共斗战斗时长相关。
4. **RyouToppa "组队/进攻"弹窗无处理分支**——上游结构性空缺，卡死截图在
   `log/error/1793706743089/`，素材裁图条件已备好，**先不改**（用户拍板）。

### 恢复规则澄清（GUI 黄灯语义）
- 单次 GameStuck/TooManyClick：自动保存错误日志+截图（`log/error/<时间戳>`）→ 手机推送
  → 10 秒后杀游戏重启 → 任务本轮放弃重跑。**自愈。**
- 同一任务连续失败 3 次：杀进程+黄灯（调度跳过+排期改造已撤销，维持原行为）。
- 黄灯/错误推送是每次出错都会亮的"标记"，不代表必须人工介入；真正需要人工的是
  RequestHumanTakeover 与启动初始化失败。

### 经验
- "确认→确定"改版扫描的漏网案例：改版扫图清单要覆盖**每个任务的确认类弹窗**，
  不能只扫主流程（Dokan quit_battle 是低频路径，漏了两个月）。
- 模板裁剪 1:1 落盘，**目检用放大图、资产用原图**（本次差点把 3x 放大目检图当资产拷进库，
  matchTemplate 直接报模板大于源区）。
- json 条目删除用文本替换会留悬挂逗号，删完必须 `json.load` 回验。
- **并发窗口下 reset --hard 血案（11-04 实际发生）**：撤销调度改造提交时只 stash 了
  script_task.py 一个文件，没注意另一窗口此时在 BondlingFairyland **battle.py** 上也有
  未提交改动，reset --hard 把它连同叠在上面的 docs 提交一并清掉；battle.py 未进过 git
  对象库，fsck 无 dangling blob，**不可恢复**。教训：多窗口共用工作区时**禁止
  reset --hard**，撤销已提交改动一律 `git revert`（反向提交，谁也不丢工作区）；
  必须 reset 前先 `git status` 并对**全部**未提交文件逐个保护。

### 2026-11-04 追加：退出确认弹窗新旧两版并存，quit_battle 改并列检测（低频路径二连击）

fcad0fa8 修完当晚，次日道馆又卡同一条退出流程——这次弹的是**旧版"确认"弹窗**。
实机三帧（`log/error/1793792618326` 19:43、`1793792893197` 19:48、`1793793336775` 19:55，
三连失败触发 failed>=3 黄灯）证明 quit 流程里新旧弹窗**并存**，按情境二选一弹出：

- "战斗进行中，返回将损失挑战次数？" → **"确定"**（新版式按钮 172x60 @(668,408)，fcad0fa8 已裁）
- "确认退出集结场景吗？"（今日已挑战成功后退出）→ **"确认"**（旧版式按钮 @(696,401) 91x42 文字区）
- "退出后将无法领取本次道馆突破奖励，确认退出？" → **"确认"**（同上，与上一条按钮完全同位同样式）

**修法**：不改版式判断，直接并列——旧"确认"模板从 fcad0fa8^ 恢复为
`res_ryou_dokan_quit_battle_ensure_old.png`（该弹窗从未改版，旧图对 11-04 实机帧仍 1.000），
新增 `I_RYOU_DOKAN_QUIT_BATTLE_ENSURE_OLD`（roi_back 与新规则同用弹窗按钮区 358,380,565,120），
`quit_battle` 里两个 if 并列，任一命中即 `ui_click_until_disappear` 后 break。
只动道馆任务，通用模块未碰。

**验证口径**（RGB、项目 RuleImage 运行时路径）：旧模板对用户截图+三张实机帧全部 1.000
命中于 (696,401)；对昨天"确定"弹窗 0.719<0.8 互斥；对战斗中/无关任务截图 0.31/0.26 零误报。
新"确定"模板对三张"确认"弹窗帧 0.361 不串扰，对昨天来源仍 1.000。

**教训**：
- 同一入口（点左上退出）按游戏状态弹**不同版式**的确认弹窗——"改版确认→确定"不是全局开关，
  是逐弹窗滚动改的，同一个流程里新旧混存完全可能。修复时对同一流程的确认类弹窗要
  **按弹出情境逐一清点**（战斗中/胜利后/有奖励未领），不能修一个就当全修了。
- 改版前旧模板先别删：留全历史旧图，复用零成本（`git show <rev>:<path>` 直接恢复），
  本次旧图对未改版弹窗仍 1.000，一分钱裁图功夫没花。

### 2026-12-01 追加：第三条路径——观战超时走通用 exit_battle，同一个旧"确认"弹窗再卡死

11-04 只并列了 `quit_battle`，当天记录写"只动道馆任务，通用模块未碰"。一个月后 oas1 又卡在
**同一个弹窗**上（`log/error/1796125076952` 19:37:56：道馆地图 + "退出后将无法领取本次道馆
突破奖励，确认退出？"），但走的是**第三条代码路径**：

```
19:35:44 战败 → quit_battle 点退出区一次即回地图(CD 场景)        ← quit_battle 本身正常
19:35:46 Fail CD → start_cheering(115s) → 前往观战寮友
19:37:42 助威超时 → start_cheering:827 self.exit_battle()        ← GeneralBattle 基类版
          首循环: appear_then_click(I_EXIT) 命中就 continue      ← 点了 9 次左上箭头
19:37:56 GameTooManyClickError: GB_EXIT → 重启
```

**根因（三件事叠加，离线对实机帧逐一验证）**：
1. `GeneralBattle.I_EXIT`(gb_exit 14,12,43,41) 是通用左上箭头，**观战退出按钮与道馆地图返回箭头
   同位同样式**：观战帧 0.955 / 地图帧 0.851 都命中。观战点一下直接回地图（无弹窗），基类下一轮
   把地图箭头也点掉 → 弹出地图的"确认退出"。
2. 该弹窗是旧版"确认"：`I_UI_CONFIRM`(通用, 新版"确定"样式) 0.407 不命中、Dokan 新版 `ENSURE`
   0.361 不命中，只有 `ENSURE_OLD` 0.9999 @(696,401) 命中——而基类根本不知道这两个道馆模板。
3. 弹窗居中不遮左上角，箭头一直在 → 基类"箭头命中就 continue、不命中才看确认"的顺序永远到不了
   确认分支，click_record 满 10 次抛错。

**修法（只动 tasks/Dokan/script_task.py，通用模块零改动）**：
- `ScriptTask` 覆写 `exit_battle`（MRO 经 ExtendGreenMark→GeneralBattle，覆写只影响道馆）：
  每轮**先判 `I_RYOU_DOKAN_CENTER_TOP`**（地图标题"道馆突破"，地图帧 0.996 / 观战帧 0.393，
  弹窗不遮挡）命中即停 → 再看三个确认弹窗（`I_UI_CONFIRM` / `ENSURE` / `ENSURE_OLD` 任一命中即点）
  → 都没有才点 `I_EXIT`。离线模拟实机序列：观战点 1 次 → 地图即停，总点击 1（旧循环 9 次后崩）。
- `goto_main` 补 `ENSURE_OLD` 并列（它点的是地图箭头 `I_RYOU_DOKAN_DOKAN_QUIT`，弹的就是这个
  旧"确认"，此前只认新版 `ENSURE`，会反复点箭头）。至此道馆三条退出路径全部并列。
- 未实机验证；oas 须重启进程生效。

**教训**：
- 11-04 的教训是"同一入口按**弹出情境**清点弹窗"，这次补上另一半：**同一个弹窗还要按代码路径
  清点**——`grep` 所有会点左上箭头/地图退出按钮的调用点（本次 `quit_battle` / `goto_main` /
  基类 `exit_battle` 三处），不能修了任务自己那处就当全修。
- 复用 `GeneralBattle.exit_battle` 的任务，若**战斗/观战的父页面左上角也是同款箭头**，基类没有
  "已回到父页面"的停止条件，退出落回父页面后会把父页面的返回也点掉。道馆用地图标题做停止条件；
  其他任务若出现"退出战斗后莫名退出到更外层/反复点返回"，先查这里。
- `I_UI_CONFIRM` 是新版"确定"样式，**对旧版"确认"弹窗结构性不命中**，别指望它兜底。
- 顺带发现：`I_RYOU_DOKAN_EXIT_ENSURE`(678,395,125,56) 是同一旧"确认"按钮的整按钮裁法，对今日帧
  0.9997，但**全仓库无人引用**（死资产）；与 `ENSURE_OLD`(文字区 91x42) 二选一即可，未动。

## 32. 超鬼王协助：守候+让位范式、视觉模型坐标不可信、动画图标裁稳定区（2026-11-11）

新任务 `tasks/MetaDemonAssist/`（庭院守候好友鬼王邀请横幅→协助挑战）。完整流程见其 README，
本节只记可复用的方法论。

- **"最低优先级+可打断+自动唤醒"的组合实现**：OAS 调度器无抢占，但三件事拼起来语义等价——
  ① 新任务放 `SCHEDULER_PRIORITY` 字符串**最末尾**（Filter 规则下队列按此序过滤，排最后=只在
  没有其他 pending 时被取出）；② 任务主循环里周期性"让位检查"：遍历 `self.config.model.dict()`
  （照抄 `update_scheduler` 的 `Function(key, value)` 访问方式），任一**其他**启用任务
  `next_run <= now` 就 `set_next_run(自己, success=None, finish=False, server=False, target=now)`
  + `raise TaskEnd`（GuildActivityMonitor.yield_to_time_critical_tasks 的泛化版）；
  ③ 对方任务跑完后自己 next_run 已过期，调度器自然再拉起（=唤醒，重走 run() 含切御魂）。
  让位粒度：守候循环每轮+每场战斗结束间隙；**战斗中不让位**（弃战损失大于晚几十秒跑别的任务）。
- **视觉大模型给的坐标不能直接用**（第 30 节"素材失配验证"教训的加强版）：本次视觉模型对同一张
  胜利/失败结算图给出的字样位置与像素真值偏差巨大（报"失败在顶部中央 (575,60)-(1003,274)"，
  实测通用 `I_FALSE` 在标准位 (410,95) **0.991 直接命中**；`I_WIN` 同样 0.995 开箱即用），
  还把截图4勾选行的"悬停金框"认成标注框、把庭院图标的白色光点认成绿色标注线（像素检查 0 个绿像素）。
  **结论：视觉模型只用来"看懂界面结构"，坐标/颜色/状态一律以像素级脚本输出为准。**
- **动画图标要裁"跨帧稳定区"**：庭院右侧栏祸至无日活动图标（暗红金爪环+冰蓝核心）核心区有光点动画，
  整图标裁剪对另一帧同图标只 0.797（1-2px 位移+光点变化），阈值 0.75 余量仅 0.047；
  两帧逐块 diff 找最稳 24x24 子窗重裁后跨帧 0.994、全库误报 ≤0.56，阈值回到 0.8。
  **只有一个样本的动态元素，先想办法拿第二帧（本例=另一张庭院截图）做 diff 再定裁剪。**
- **星级=亮珠计数的程序化判定**（第 24 节结界卡珠行的复用）：好友发现卡片底缘一排 6 珠、
  亮几颗=几星，亮珠 RGB(228,114,35)/8x12/间距 11px 三截图标定完全一致；颜色连通域计数
  （面积 25-120、宽 6-16、高 9-16）对 4星卡/3星结算卡/空面板/合成 5/6 星测试图全对。
  合成测试图的做法=把检测到的亮珠 bbox 原样平移贴到空槽（用户提议），比肉眼数珠可靠得多。
- **同位相似标题不能用 OCR keyword 判页**：「祸至无日」/「祸主降临」两页标题同位(x153起)同风格，
  OCR keyword 因 filter() 的**竖排逐字兜底**（base_ocr.py:244-261，keyword 逐字跨条目拼配）互相命中
  （两方向都误报）；模板交叉得分 0.62x 与阈值 0.8 拉得开，判页只用模板。
  keyword 判页前先拿两张对页截图双向测一遍。
- **守候循环的卡死白名单要在"每次交互后"重新登记**：点击经 `handle_control_check` 会清掉整个
  `detect_record`（含 PAUSE 豁免），守候循环里横幅→战斗→退出回来后若只等 280s 周期补登，
  中间 60s 无点击即 GameStuckError。修法：交互（含 goto_page 自愈）返回后立即
  `stuck_record_clear() + stuck_record_add('PAUSE')`（_keep_alive）。
- 相关文件：`tasks/MetaDemonAssist/`（README 有素材验证表与实机待验清单）、
  素材标定脚本 `log/mda_build_20261111/`（mda_inspect/pearls/probe/validate 系列）。
- **MetaDemonProvider 补记（2026-11-12）**：集结/邀请/召唤/空面具 4 个素材全部从 MetaDemon 与
  GeneralInvite 现有 png 拷贝复用（0.996/1.0/1.0/0.905）——**两种好友邀请弹窗（组队房间 vs 超鬼王集结）
  的"邀请"按钮是像素级同款（1.0000）**，再遇"邀请"类按钮先拿 gi_invite_ensure 试一把再裁新图。
  选中态金卡裁"纯金底区"（避开名字头像）才能跨好友通用；好友名 OCR 行距 95px 双列 roi 见
  MetaDemonProvider/assets.py。

## 33. EvoZone 队员收尾死角：判到结束≠能结束，退出后的"陌生页面"要有出口（2026-11-12）

大号拉小号打满 30 场，小号自己数到 30、自己退房（日志 `EvoZone count limit out`），**结束判定是生效的**——
挂掉的是退出之后的收尾：退房→确认→退组队页后落在**探索大地图**，`run_member` 收尾循环只认
庭院 `I_GI_HOME`/探索章节页 `I_GI_EXPLORE`/房间/战斗 4 张脸，大地图全不匹配 → 循环零点击 60 秒 →
GameStuckError 强制重启。重启后 `current_count`（内存变量）归零、异常路径不走 `set_next_run`/TaskEnd、
EvoZone 留在 pending 队列 → 从头再跑变回"等邀请"；等待循环无点击且 `stuck_record_add('BATTLE_STATUS_S')`
把卡死窗口放宽到 300 秒（device.py:34-36）→ **约 5 分钟一次的"重启→再等"死循环**，表象即"小号还在等邀请"。

- **判到结束 ≠ 能结束**：count-out 只保证 break 出战斗循环，任务收尾（退房/退出/回庭院）任一步卡死
  都会经异常重启把"已结束"的事实抹掉。收尾循环必须对未知画面有出口。
- **收尾循环兜底范式**（EvoZone run_member 已加）：逐轮记"无进展轮数"，不匹配任何已知画面时点
  `I_BACK_YELLOW` 往回走；连续 5 轮无进展或总 20 轮就 break，交给 `goto_page(page_main)` 导航兜底。
  交给导航前先离线验证页面识别与导航边在目标截图上成立（见下）。
- **队员侧"死等邀请"要有超时**：不在房间、无邀请弹窗、无战斗可接管的空闲时长超过
  `invite_config.wait_time` 就视为队长已结束/跑路 → 走正常收尾 + `set_next_run` 自行收工。
  没有它，任何"大号先结束"的场景（含异常重启后重新入队）都会变成 5 分钟一重启的死循环。
- **同名模板不一定通用，导航兜底必须逐张实测**：大地图左上角 "<" 对 `I_BACK_YELLOW`(GI 版) **不匹配**
  （0.8 阈值），但对全局 `I_UI_BACK_YELLOW` 1.0 命中——收尾兜底点击可能空转，真正兜底的是
  `goto_page`；而 `goto_page` 可行是因为事发截图上 `I_CHECK_EXPLORATION` 匹配（页面识别出
  `page_exploration`）且 `page_exploration.connect(page_main, I_UI_BACK_YELLOW)` 边存在
  （default_pages.py:220）。**三件事（识别、边、边上的按钮模板）都要拿真实事故截图离线验证。**
- **离线验证模板记得 BGR2RGB**（第 7 节老坑）：`cv2.imread` → `cvtColor(BGR2RGB)` 再 `rule.match(img)`，
  本次实测 `I_CHECK_EXPLORATION`/`I_UI_BACK_YELLOW` True、`I_BACK_YELLOW`/`I_GI_HOME`/`I_GI_EXPLORE` False。
- 同构隐患未动（待实机验证 EvoZone 后照搬）：Orochi/FallenSun/EternitySea 等任务的 run_member
  是同一套收尾+死等结构，同样的死角大概率同样存在。
- 相关文件：`tasks/EvoZone/script_task.py`（run_member 两处）、事发错误截图
  `log/error/1794471207146/`（探索大地图 + 60 秒卡死现场）。**两处修复未实机验证。**

## 34. 超鬼王提供者首跑三连卡死：标注重裁裁到空隙 + 裸数字喂 DigitCounter（2026-11-12）

MetaDemonProvider（召唤+集结邀请+等击杀）首次实机 17:12/17:15/17:16 三连卡死重启。表象是
`ui_click timeout`（点「全部队列」）→ 召唤弹窗不开 → 三轮后判"无法召唤"→ 60 秒 GameStuckError。
两个根因叠加，第三个是放大器：

- **标注工具重裁裁到按钮空隙**：16:16 用户用标注工具重裁 `mdp_queue.png`，框画在了「队伍1」行与
  「全部队列」按钮**之间的分隔条**上（roi_front y=458-505，按钮本体在 y≈488-536，高了约 35px）。
  实机得分 0.5506 < 0.8 → `ui_click` 干等 10 秒零点击。修法=拿事故截图重裁
  （roi_front=(1058,492,184,40)，roi_back 放宽到 (1030,465,240,100)），来源截图 1.000、
  54 张无关截图零误报。**标注工具换素材后必须对来源截图离线验证 1.0**（AGENTS.md 规则，
  本次是第 N 次实证——目检模板图是"分隔条"而非按钮本体能一眼看出）。
- **裸数字喂 DigitCounter**：顶栏票数是单独数字 `37`（无 `cur/total` 格式），`DigitCounter` 的
  `\d+/\d+` 正则不中 → WARNING `Unexpected ocr result: None` → 返回 (0,0,0)。票数在此任务只进
  日志不影响逻辑，但同类"读数即决策"的场景会直接翻车。修法=mode 改 `Digit`（直接返回 int）。
  **DigitCounter 只适用于 N/M 形式**；酒壶满额坑（第 13 节类）是它的左边界问题，这次是格式问题。
- **放大器：ui_click 干等不产生点击记录**：召唤重试每轮 ≈16s 无点击（模板不匹配时 ui_click/
  wait_until_appear 全程干等），3 轮 ≈48s 叠加进页导航后的空窗 → 60 秒卡死线必踩。`_summon`/
  `_exit_to_main` 每轮 `stuck_record_clear()` 已加（第 32 节守候循环的 keep-alive 同源）。
- **游戏语义（用户澄清 2026-11-12）**：顶栏右侧 `0/100` 是**疲劳**，满 100 不能继续打、需等恢复；
  **召唤鬼王不受疲劳影响**，Provider 全程不读疲劳（与 Assist 的疲劳收工逻辑区分开，见 f6a4d35f）。
- 弹窗素材 `mdp_summon_now`（立即召唤）/`mdp_selected`（蓝勾）同为 16:16 重裁，目检是正经元素
  裁剪；但仓库无弹窗截图样本，**离线验证不了，待实机首场召唤验证**。
- 相关文件：`tasks/MetaDemonProvider/`（assets.py、mdp/image.json、mdp/ocr.json、script_task.py
  三处）、事故截图 `log/error/1794474793456|1794474902469|1794475015504/`。**修复未实机复验。**

### 34.1 指定星级召唤改识别选卡：弹窗卡位漂移 + 星标点亮/未点亮两态（2026-11-12，用户驱动）

固定槽位（`xs=[393,493,...]` 按"排序默认高到低，槽位0=6星"推位置）被用户实测推翻：**弹窗按
"拥有的星级种类"压缩排列**，缺的星级不留空位、卡位整体漂移——排序下拉（高到低/低到高）只是
位置顺序之一，识别必须与它无关。改版要点：

- **锚点=卡上星标小橙星**（单颗宽 5-6px、间距 9.3px、星级行 y 370-380、卡间距 99px）：
  橙色列游程=单颗星（同 Assist 亮珠范式），按 x 聚类（阈值 40px）=卡，簇内颗数=星级。
  纯函数 `find_eye_cards(image)` 抽在模块级，**离线验证 import 同一份代码**，杜绝验证脚本与
  真代码两份逻辑漂移。无需新模板素材。
- **星标有"点亮(橙)/未点亮(灰)"两态**（部分卡截图人眼核对：5星眼显示 5橙+1灰）——橙色掩膜
  天然只数点亮的 = 当前有效星级，灰星被正确忽略。**教训：检测"失败"先人眼放大核对真值**
  ——本次判 [2,4,6] 失败实为截图真实持有 [2,3,5]（天数变了持有变了），不是检测错。
- 选卡规则（用户指定）：**精确星级优先 → 没有则点星级更高里最接近的（min）→ 再没有 =
  'depleted' 直接收工**（不往低星兜底、不再空重试——弹窗内容=库存真值，重试不会长出新卡）。
  弹窗打不开仍走原重试链路（那是链路失败不是库存空）。
- 验证样本经聊天缓存转存有压缩噪点（星标间隙列出现 colsum 1-3 的噪声列），阈值取
  `colsum>3 + 游程≥3px` 恰好滤掉毛边（金框 1px 列、噪点列）且不并星——**阈值要拿最差的
  一张样本调，不能只调干净样本**。
- 相关文件：`tasks/MetaDemonProvider/script_task.py`（find_eye_cards + _summon_by_queue 重写 +
  _close_summon_popup 新增，粉叉关弹窗）、验证样本 `log/mdp3_build/`。**未实机复验。**

### 34.2 战败结算修复翻车与重做：page.py 是全进程加载的，别在里面改共享资产（2026-11-12）

**事故**：d5c0b823 为修"超鬼王败局识别不到"，在 `MetaDemonAssist/page.py` 末尾运行时改共享资产
`_GBA.I_FALSE.roi_back = (380,78,180,130)`，自以为"删即回退、零上游改动"，结果全仓库流程崩一遍。

**两个致命误会**：
1. **page.py 不是任务私有代码**。`PageRegistry.load_all_pages()` 启动扫描**导入所有 `tasks/*/page.py`**
   （`tasks/GameUi/registry.py`），模块级代码在**每个进程**执行——不跑超鬼王的进程照样中招。
   实锤：绘卷专用（只跑 Exploration/RealmRaid，日志零 MetaDemon 记录）16:46 重启后 RealmRaid
   exit-four 四连卡死（00:06 同流程 3.4s 正常），进程内存判据被换的唯一途径就是页面扫描。
2. **扩 roi 是语义破坏不是语义扩展**。普通败局美术在 (413,124~224)，扩宽区纵向只到 y=208——
   模板在区内合法滑动位置错位 16px 以上，普通败局得分从 0.9889 掉到 **0.31~0.39**。
   "扩搜索区覆盖两种布局"必须验算**新区域能否完整容纳旧布局的美术框**（matchTemplate 要求
   模板整个落在裁剪区内，罩半截=两个都识别不了）。d5c0b823 只验证了超鬼王败局与庭院，
   没验证普通败局——**改共享判据必须把"旧判据的全部既有命中样本"重测一遍**。

**重做范式（d76e9cab，任务内闭环）**：
- 副本规则 `I_MDA_FALSE`（模板=gb_false.png 同美术拷贝，roi_back=(400,85,120,150) 同时罩住
  超鬼王 (410,95) 与普通 (413,124) 两布局）进本任务 image.json+assets.py（标注工具可维护）；
- `ScriptTask` 类体内 `I_FALSE = MetaDemonAssistAssets.I_MDA_FALSE`——**类属性 shadowing**，
  MRO 最派生优先，GeneralBattle 的 battle_wait/复确认/钩子全走 `self.I_FALSE`，故只影响本任务
  实例，其他任务零感知，删一行即回退。
- 与 TeamPagePatch 的 `GameUiAssets.I_CHECK_TEAM = 替换` 区别：那是**语义等价替换**（新旧规则
  判同一个事实"在组队页"），且 14 处引用逐点核对过；改 roi_back 是**语义修改**（命中集合变了），
  两者不能类推。
- 验证固定动作：共享资产原值断言 + `ScriptTask.I_FALSE is I_MDA_FALSE` 断言 + 败局全命中
  （0.8 主阈值与 0.6 复确认双口径）+ 无关语料搜索区内最高分。本次：0.9874~0.9907 全过、
  无关语料最高 0.2895、gb_false×gb_win 模板重叠 0.467（胜利互斥安全垫：battle_wait 主循环
  I_WIN 先判）。

**顺带发现（独立问题，未修，观察项）**：老夏 MetaDemon 19:25 `GameTooManyClickError:
MD_MD_BATTLE_FAILURE`——其模板（412,105）今天没被换过、进程无补丁、同代码 18:18 成功过，
是败局结算点击不推进的游戏侧瞬态，重跑自愈。若复发再按"败局结算多一层浮层"排查。

## 35. 上游切仓 nearaura + 51 提交合并 + 超鬼王两任务自包含重构（2026-11-12）

### 上游已切仓：runhey 被封，官方备份仓 nearaura

runhey 账号 2026-11-08 被 GitHub 封禁（无邮件通知），官方临时备份仓 =
**https://github.com/nearaura/OnmyojiAutoScript**（README 自述，历史与原仓连续）。
本仓库 origin remote 已 set-url 指向它，失效的 runhey `upstream` remote 已删。
gitcode 镜像(de497a3f, 11-03)当时已落后 GitHub dev 两三天，今后 fetch 一律走新 origin。

### 合并裁决记录（e602ff60，51 提交，冲突 29 文件）

- **MetaDemon 原版被上游大改**（公开共享鬼王识别 md_boos_public/battle_boss 迁 battle_wait
  策略钩子/胜利界面识别循环/auto_shared_boss 新配置）：代码+config+素材**整体取上游**；
  fire 系 4png+gift_box+Screenshots_a2~a5 上游已删随删；本地 0fc20ec7 的 11-11 换图批次被
  上游 11-10/11-11 批次取代（md_md_battle_failure 对真实败局截图复验 0.9972）。
  **上游把主体规则挪进 image_2025.json、image.json 只留战斗结算两张**——⚠️ GameUi 的
  act_list/town 系列条目（21 条）曾只活在本地已删的合并版 image.json 里：当晚标注工具保存
  GameUi（重标 check_mall_purple）即触发——工具按现存 json 重生成 assets.py，21 条因无
  json 源被丢 → default_pages 引用 I_CHECK_ACT_LIST 报 AttributeError。已修（2077bf5c）：
  image_act_list/image_town.json 取上游正式拆分版本归位 json 源，assets.py 补回 21 条。
  **此后标注工具保存 GameUi 安全**（所有条目都有 json 源）；教训：删合并版 json 前必须
  先把其中独有条目落回拆分文件。
- ActivityShikigami/assets.py **取本地**（磐长故地重做版；上游 2 行只是调其自家旧布局 roi）。
- 6 个 json(main16/cb1-3/gw/kekkai_a/realm/gate1) 取上游（本地侧仅 7e6ec531 重建格式）。
- i18n zh-CN.json 取本地（超集）。
- **module/atom/image.py：上游把搜索区外扩改为 RuleImage.__init__ 时统一 expand_roi(+2px)**，
  本地 ROI_MATCH_PAD 桌面开关机制被替换（全仓无残留引用）。所有模板 roi_back 初始化后即
  外扩 2px——**离线验证脚本里硬编码 roi_back 断言要按外扩后的值写**（如 I_FALSE 断言
  (411,122,104,104)）。
- 合并后审计固定动作全过：全任务 import 冒烟 + PageRegistry 全页扫描 + assets.py 重复定义
  grep=0 + 败局/选卡离线复验。

### 超鬼王协助/提供者自包含重构（b071a54e/0de62737）

- Provider 此前唯一跨任务依赖 = import 协助的 page_mda_huozhu（README 自认"复用页面图"）。
  重构后：**页判据素材 6 张字节拷贝为 mdp_ 副本 + 自有 page.py（key 用 page_mdp_*，
  PageRegistry 同 key 会覆盖，两任务并存必须 key 异名）**，零跨新任务依赖。
- **import 卫生检查**（log/mda_fix_20261112/check_imports.py，AST 级不看注释）：
  Provider 禁 import MetaDemonAssist/MetaDemon；两新任务外部依赖仅
  tasks.Component.*/tasks.GameUi/module.* 白名单（原版 MetaDemon 的 Restart/
  ActivityShikigami 引用是上游既有，白名单放行）。
- **邀请链路时序对齐百鬼夜行范式**（hya_slave.py `_invite_specific_friend`/
  `_scroll_friend_list`/`_find_friend_click`），修 Provider 实机"点完集结后 OCR 时间太短"：
  1) **列表就绪等待**：弹窗框出现≠列表渲染完成，沉降 1s 后 OCR 轮询到非空名单再选人；
  2) **滑动有效性校验**：滑动前后双列名单对比，吞滑=没翻页（游戏偶尔吞滑动，盲滑会空翻到底）；
  3) 点中好友后 sleep(1) 再查选中标记（0.4s 连点无间隔是实机事故第二根因）。
  该范式通用：**任何"点开弹窗→OCR 里面的列表"都该走 就绪等待+翻页校验+点击留间隔 三件套**。
- Assist 重写=结构整理（常量归拢/排期统一/去魔法数），行为零变化；I_FALSE shadowing 原样。

### 其他

- `module/config/i18n/*.json`（i18n 第二张表）在 .gitignore 里（运行时文件不入库），
  mda_/mdp_ 键已补入本地文件即刻生效，不会产生合并冲突。
- 验证脚本归档在 `log/mda_fix_20261112/`（measure_false/screen_corpus/validate_fix/
  check_imports/smoke_postmerge），复跑口径见各文件头注释。

### 35.1 补：Provider 等击杀 Wait too long——点击清空白名单 + 首拍前的空窗（2026-11-12 夜）

实机（小号7）：等击杀 ~125s 必炸 `GameStuckError: Wait too long`，与 `mdp_kill_timeout=30分钟`
无关。机制（device.py）：
- `stuck_timer=Timer(60, count=60)`——**count 按检查次数计**：慢轮询循环（截图+OCR+sleep2
  ≈2.1s/轮）下 60 次≈125s 才到点，别拿 60s 硬套时间线；`stuck_timer_long=300s` 是硬顶，
  到点白名单也没用（`stuck_record_check` 里 `reached_long` 直接跳过白名单）。
- **每次点击经 handle_control_check → stuck_record_clear：白名单清空 + 双计时器归零**。
- 日志 `Waiting for set()` 打印的就是 detect_record——**set() 空 = 白名单空**，一眼定位。
- Provider 等击杀循环的 280s 保活拍只负责"280s 之后"，邀请发送那次点击到首拍之间存在
  ~125s 空窗 → 必炸。修法（Provider 类内 `_keep_alive`）：**循环入口先打一拍预登记 'PAUSE'**，
  周期拍续命（每拍归零双计时器，280s<300s 可无限续），奖励结算点击后立即补拍
  （那次点击同样清白名单）。与 Assist `_wait_banner` 入口预登记同范式。
- 通用教训：**任何长安静循环，入口先 `stuck_record_clear + add(豁免)`，周期拍 < 300s；
  只写周期拍不写入口拍 = 首拍前必有空窗**。

### 35.2 补：GameUi 资产振荡窗口的三次崩——坏版本会被进程固化，修完必须统一重启（2026-11-12 夜）

今晚 21:00-22:18 GameUi/assets.py 经历三个状态：合并后 de497a3f 版（有 act_list、
**无 O_BATTLE_AUTO**——上游 10-03 就丢了）→ 用户 22:0x 标注保存重生成版（带回
O_BATTLE_AUTO、**丢 21 条**）→ 2077bf5c 修复版（全齐）。三个 oas 进程分别撞上三个状态：

| 进程 | 启动时刻 | 固化的版本 | 崩法 |
|---|---|---|---|
| oas2 | 22:10 前 | 重生成版（缺21条） | I_CHECK_ACT_LIST AttributeError |
| oas2(重启) | 22:16 | 同上（修复未落盘） | 同上（时间差，非新bug） |
| 小号6 | **21:48** | de497a3f 版（缺O_BATTLE_AUTO） | 23:30 GoldYoukai 战斗中 AttributeError |

小号6 的崩法最隐蔽：21:48:55 首个任务（MetaDemonProvider）load_module 就把当时磁盘的
GameUi.assets 固化进 sys.modules（**有 I_CHECK_ACT_LIST 所以页面全正常、任务能跑 5 小时**，
直到 23:30 第一场通用战斗才踩到缺的 O_BATTLE_AUTO）。load_module 每次重读的只有
script_task 本身，它 import 的共享模块走 sys.modules 缓存**进程级永不刷新**。

**教训**：
1. 修 assets/共享模块的中间态期间，任何启动的进程都会固化当时的坏版本——**磁盘修好
   不会自愈，必须重启进程**；修一半让用户"先重启试试"反而会把中间态固化得更深。
2. 一次资产手术（合并+清理+修复）结束后，**所有 oas 进程统一重启一次**，不要逐个试探。
3. 诊断"磁盘有但实例没有"：报错里 `type object 'Xxx' has no attr` = 类属性真缺（查磁盘）；
   `'ScriptTask' object has no attr` 而磁盘正常 = 进程缓存旧版（查进程启动时刻 vs 文件
   修改时刻）。21:48-22:18 窗口启动的进程撞的是 de497a3f 版，22:10-22:18 撞的是重生成版。

## 36. Restart 收获误点头像：事务页真箭头 × 低帧率旧帧 = 双击返回竞态（2026-11-13）

**现象**：小号4-9（11-12 新开的一批）重启任务在登录收获阶段必现卡死循环——日志同构：
`一键完成×3 → 间隔0.6s两次 Close yellow close → Harvest mail → 无点击静默60s →
GameStuckError → app重启×2 → Login failed more than 3 → RequestHumanTakeover`，
oasx 看门狗拉起后原样重演。实机截图现场 = 设置页 + 网易用户中心弹窗。

**根因链**（每环都有离线/日志实据）：
1. `harvest_courtyard_affairs()`（Restart/login.py）一键完成×3 后**不关页直接 return**，
   关页留给 harvest() 的通用 yellow-close 分支；
2. 庭院事务页**左上角有自己的真返回箭头**（用户实机确认），`I_LOGIN_YELLOW_CLOSE`
   （roi_back=(0,0,94,86)，阈值0.8）第一次点击是正常关页；
3. interval=0.6s 后下一帧截图，**15fps 模拟器仍是关闭前旧帧/渐隐帧**，箭头仍≥0.8 →
   第二次点击；minitouch 送达时页已关，落点（`coord()` 匹配框内随机偏移）砸中
   庭院左上角头像 → 头像页（设置）弹出；
4. 陌生页上 `harvest_mail()` 误匹配邮件模板点 (269,512) → 拉起网易用户中心；
5. `harvest_mail()` 第一段 while **无超时无出口**，三模板在陌生页永不命中 →
   无点击空转 60s → GameStuckError。

**离线实测判据**（复现/排除的套路）：庭院头像单独匹配 0.599（<0.8，**头像不是误匹
配源**）；真箭头页（式神录）0.971；全部点击坐标落在箭头标准框 (29,17,46,44) 内 =
真箭头 + `coord()` 框内随机偏移（位置散布 ≠ 匹配对象在动）。adb `exec-out screencap -p`
只读抓屏可拿各实例实时现场（MuMu 离线/重启中会出 0 字节空图，`cv2.imread` 判 None）。

**修法**（用户拍板，**只加在庭院事务这一处**，通用分支与 harvest_mail 无超时循环不动）：
事务流程末尾自关页——点一次箭头 → `time.sleep(1)` → 以 `I_PAGE`（事务页标题）判页，
最多重试3次。点与判之间隔 ≥1s，旧帧竞态窗口消除。

**35.2 的活案例——"修复无效"误判全过程（2026-11-13 09:08）**：首版修复 08:57 提交，
09:08 用户报"重启后又点头像"→ 当日 reset 撤销；细看日志发现三点铁证证明**跑的是旧
代码**：①无新代码专属日志行 `Close courtyard affairs page`；②两次点击间隔 0.59s/
0.67s，不符合新逻辑强制 ≥1s；③小号8 脚本进程 07:27 前启动（早于 08:57 提交），09:07
那行只是 `Config changed` 唤醒**老进程**而非重启，旧 login.py 被 sys.modules 固化。
当日重做（d6d5ee3d）。由此固化一条流程：**改共享代码让用户实机验证前，必须核对目标
实例日志里有无进程启动头（`Start scheduler loop` / `Script process exit`→重新 init），
`Config changed` ≠ 重启；拿不准就先让用户重启该实例，不能只嘴上提醒一句**。

**通用教训**：
1. "关页"与"开页"放同一个函数里，不要依赖下游通用分支顺手关——通用分支按 0.6s
   interval 连点，任何"点击送达 > 下一帧截图"的低帧率环境都会双击；
2. 点过一次的页面判据要用**页面自己的标识**（如标题模板）确认消失，而不是再匹配
   关闭按钮本身（按钮消失≠页面消失，头像误匹配就是这么漏进来的）；
3. 位置散布大 ≠ 匹配到动画/美术——先查 `coord()` 有没有框内随机偏移，再怀疑对象；
4. "修复后仍复现"先查**进程加载的是哪版代码**（日志行指纹 + 时间戳对比），再下
   "方案无效"的结论。

## 37. 通用战斗结算点击域收窄：全屏随机 → 屏幕四边（2026-11-13，未实机）

**症状**：组队副本结算界面，一个号被随机点击点到错误元素（好友/队友头像、顶部横幅、
同行图标）→ 进陌生界面迷路；另一个号死等邀请/集结后报错。

**机制定位**：路径A（`battle_wait.py` 的 `_bw_success_default`）领奖循环用
`RuleClickExclude` ——**全屏 1280×720 随机取点、只排除指定区块**。旧 excludes_2 只有
12 个小块（右上聊天、奖励第一排、记录/数据按钮、加成区、溢出按钮），头像区
(581,402,118,135)、顶部横幅、同行图标全在可点域内。`C_END_FRIENDS_1` 素材定义了但
零引用。Orochi 走自己的 battle_wait（C_REWARD_1/2/3 固定安全条，路径B）本就安全；
活动/超鬼王策略（activity/metademon）结算页不同，未动。

**用户红框审定**（用户在结算截图上画红框，颜色阈值+长线段检测反解出精确坐标）：

| 禁点 | ROI | 内容 |
|---|---|---|
| F1 | 43,33,68,70 | 左上统计图标 |
| F2 | 662,0,618,52 | 顶部右侧横幅含角标（超集 ⊇ 旧 C_END_MESSAGE_RIGHT_TOP） |
| F3 | 864,56,66,68 | 同行之契图标（用户裁定**不加宽**，右侧横幅文字条 931~1260 仍可点） |
| F4 | 137,130,994,562 | 中部整块：奖励排+宝箱立绘+加成计时+记录按钮（超集 ⊇ 旧奖励排/记录/数据/加成/溢出） |

收窄后可点域 = 左窄条 (0,130,137,562) + 右窄条 (1131,130,149,562) + 底条
(0,692,1280,28，含"点击屏幕继续") + 顶条左段 (0,0,662,33) + 细缝。

**改动**（最小冲突面，共3处）：`gb/click.json` 追加 4 条 `end_top_left_stat /
end_top_banner / end_contract_icon / end_center_all`；`assets.py` 双写对应 4 行
（不跑 extract）；`OptionSuccessDefault.excludes_2` 尾部追加 4 个名字，**旧 12 个名字
原样保留**（新框是旧框超集，旧条目在日后标注工具微调新框 roi 时仍兜底）。
默认策略使用者 EvoZone/FallenSun/RealmRaid/RyouToppa 及未来默认用户自动生效。

**离线验证**（tmp_roi_maps/verify_excludes.py，临时脚本不入库）：以
`OptionSuccessDefault().excludes_2` 构建 RuleClickExclude，2 万采样全部落在审定可点域；
8 个危险点（头像/图标/横幅/奖励排/溢出/加成/记录）全部被排除；四边探针仍可点；
旧 12 条目 roi 中心仍被排除（超集成立）；`coord_in_excluded(None)`（2% 拟人点奖励）
不受影响。**oas 进程须重启才生效**（第 35.2 节流程：核对日志进程启动头）。

**既有问题备忘**：`tests/.../test_battle_wait.py` 引用已不存在的
`_DEFAULT_PER_BATTLE`（HEAD 即 0 命中），收集期 ImportError，与本改动无关，属测试
欠账。

**可复用技巧**：用户在截图上画的标注框，不必目测抄坐标——纯红阈值
`(r>140)&(r-g>80)&(r-b>80)` + 行/列连续长线段（粗4px）即可反解出闭合矩形，误差 0。

**37.1 v2 加大框（2026-11-14，未实机）**：次日实锤——oas1 已带 37 节小框版（进程
2026-11-13 23:53 启动 > 提交 14:19），06:35 AreaBoss 结算随机点落 `(56,23)`，在小框
F1 上沿外 10px 处砸中统计按钮隐形命中区（该次靠 AreaBoss 自己的红叉自愈未卡死）。
用户在新效果图上加大两框：F1 `(43,33,68,70)→(28,16,100,105)`、F2
`(662,0,618,52)→(643,0,637,168)`（F2 下扩到 y=168 自动罩住 F3 同行图标+横幅文字条，
用户确认正是本意；右上可点窄条起点 y130→y168）。双写改值 + excludes_2 不动（超集仍
成立）+ 离线验证 v2 全过（2 万采样、含 (56,23) 危险点探针）。**oas1/oas2 等实例重启
进程后 v2 才生效**。

**适用模式清单**（excludes_2 收窄影响面）：路径A默认策略=**EvoZone(觉醒副本)**、
FallenSun、RealmRaid、RyouToppa、AreaBoss(Battle mixin, battle.py:64)；策略机自定义
策略不受影响=ActivityShikigami(success=activity)、MetaDemon(success=metademon)；其余
全部走 v1/v2 固定 C_REWARD_1/2/3 安全条（Orochi/ExperienceYoukai/GoldYoukai/HeroTest/
Hunt/Tako/DemonEncounter/DemonRetreat/Secret/BudokaiTournament 等）或根本不进战斗
（CollectiveMissions 的"觉醒一/二/三"只是寮集体任务条目 OCR，非战斗）。

## 38. SwitchSoul 按名切换卡死：OCR 闸门循环的点击锚点不能每帧现取（2026-11-19，未实机）

**症状**：按名字切换御魂（36 个任务共用的
`tasks/Component/SwitchSoul/switch_soul.py: switch_soul_by_name`）偶发卡死：日志
`OCR [SS_TEAM_NAME] detected in None` 每 0.3s 刷屏、循环内零点击，60s 后
GameStuckError 重启。用户三图实锤 + 脚本复现日志钉死全链路。

**机制定位**（两层叠加）：
1. 「选中队伍」步骤 `ocr_appear_click(O_SS_TEAM_NAME)` 无 action →
   `base_task.py` else 分支点 `target.coord()` = OCR 匹配的队名文字 bbox →
   **点在队名上** → 游戏进改名编辑态（输入框；后期第 2 次按钮列点击后名字被游戏侧
   清空，代码无此动作，确切机制未定案但不影响修法）。
2. 切换循环唯一点击通道 `ocr_appear_click_by_rule`（x 取 `I_SOU_CLICK_PRESENT`
   roiFront≈按钮列 x∈[978,1003]，y 取本帧 OCR bbox 顶 y1）被 `ocr_appear` 闸门关死：
   失配时 `sub_ocr.py: ocr_full` 返回 (0,0,0,0) → `appear=False` → **在读坐标之前
   return False 零点击**。行 y 每帧从 OCR 现取、从不记忆 → 名字一没就彻底失去点击
   能力 → cnt_click 永到不了 4 → 死循环。

**日志关键证据**（2026-11-19 20:54 小号9）：34.320 点名字 (590,168) 落在
bbox(577,154,44,25) 内 → 34.655/36.446 两次点按钮列期间 OCR 仍能读到「日常」
（**编辑态输入框文字初期 OCR 可读，"白底读不出"推测有误**）→ 38.230 名字消失只剩
['突破'] → None 刷屏零点击。另：`ocr_appear` 的 interval 计时器只在匹配成功时重置，
失配后 OCR 每帧都跑（闸门形同虚设）。

**改动**（不删上游结构，只改切换循环体，最小冲突面）：
- 匹配成功时记 `anchor_y = O_SS_TEAM_NAME.area[1]`（本帧行 y）
- 失配且 `anchor_y` 非零 → 兜底点 `(I_SOU_CLICK_PRESENT.coord()[0], anchor_y)`，
  同样计入 cnt_click，`sleep(1)` 节流（用户手动实测：编辑态下切换按钮仍在原位可点、
  点了能正常切）
- 新增 `cnt_miss >= 5` 连续失配退出（仓库 CONSEC_MISS 惯例）：含从未匹配(anchor=0,
  约 2s 干净放弃)与兜底无效(约 7-8s)两种情形，替代原 60s 卡死重启

**坑**：想给这类"OCR 定位点击"循环兜底时，锚点必须取自**上一次成功匹配的帧**
（`ocr_full` 匹配成功才更新 `self.area`，失配不清空也不更新），不能取自失配帧；
`RuleImage.__init__` 不收 name 参数，`name` 是 file 词干派生的 cached_property；
给兜底点击记 `control_name` 用它即可。

**验证**：py_compile 过 + 三路径边界推演（正常=原行为；消失=2实点+2兜底≈3s 完成；
从未匹配=2s 放弃）。**未实机**——oas 实例重启后任选一个按名切换任务开局验证；
重点看消失场景日志应出现 `anchor click present button at (99x, 15x)` 且随后正常。


## 39. 主线剧情 MainStory：按钮交替的连点保护放行、“退不出”不抛卡死、纯图形小模板太泛（2026-11-24，当日实机首跑）

新任务 `tasks/MainStory/`（庭院三点入口 → 剧情循环 → 回庭院 → 下一段，直到庭院不再出现入口图标）。
完整流程见其 README，本节只记可复用的经验。**2026-11-24 20:12~20:28 实机首跑（小号5，用户启用）：两段剧情
54 / 72 次点击完整走通；第三段撞到当时没模板的问号推进图标，空等退路 3 次按 `ms_escape_limit` 正确收尾——
退路 / 排期 / 通知链路实机验证通过。**

- **连点保护会误伤“两个按钮交替”的合法流程**：`device.click_record` 是最近 15 次点击的队列，
  同名 ≥10 或**两名各 ≥6** 即抛 `GameTooManyClickError`““点三点 → 出对话 → 点跳过 → 回场景 → 再点三点”
  这种流程第 13 次点击必中（第 8 节悬赏秘闻用的是“每 6 次真实点击硬清一次”，下面是更通用的放行办法）。
  放行：每次点击时记“当前可见按钮组合 + 坐标（8px 量化）”作为状态签名，相邻两次点击之间签名变了
  （= 点击生效）且记录已攒到 9 条就清一次；**签名没变的重复点击不清**，保护只对“点了没反应”生效。
  仿真口径：40 轮 121 次点击零误触；同一个按钮点了没反应，第 10 次照常被拦。
- **“退不出去”别抛 `GameStuckError`**：抛了会重启并**原地重试**，同一个未知画面连撞三次就是
  `failed >= 3` → `exit(1)` 杀掉整个实例。改成：先 `set_next_run(success=False)`，再 `goto_page(page_main)`
  兜底——导航成功就接着跑，导航也认不出会抛 `GamePageUnknownError` 走标准重启，但排期已设好不会原地重试。
  附：优先级表的过滤器是 `TaskScheduler.filter` **类属性、导入时加载**，事后改 `ConfigManual.SCHEDULER_PRIORITY`
  不生效（验证注册要做负对照得重新加载过滤器）；且这张表只在 `schedule_rule = FILTER` 下起作用。
- **纯图形的小模板太泛**：三点按钮只裁三颗点（36×10）正样本 ≥0.95，但历史语料里“挑战”按钮的字、
  “祸主”败局美术、超鬼王活动金币图标里的三点都打到 0.73~0.79，离 0.8 阈值最近只剩 0.012。
  把暗盘一起裁进来（40×20 / 36×20）后误报压到 0.73 以内，阈值提到 0.85，两侧余量 ≥0.10。
  **暗盘是半透明的**，庭院和剧情场景背景不同，同一个元素跨场景只有 0.88~0.95，不能共用一张模板。
  反过来，裁得越少越依赖余量：**新模板的正负两侧余量都要拿历史语料（`log/` 下的报错截图）扫一遍**，
  只看“来源截图 1.0”会漏掉误报侧贴线。
- **同一套美术不能互相当判据**：剧情战斗图标（交叉双刀）与探索地图的普通怪战斗图标是同一套图（语料 0.98 命中）。
  曾想用“任一剧情按钮可见”判断启动时是否身在剧情，会在探索章节页上误点、打进一场普通战斗。
  “身在剧情中”只能用剧情专属判据（跳过按钮、剧情对话三点）。
- **会动的 UI 只裁稳定内核**（与第 28 / 32 节同源）：庭院入口的金环、剧情对话按钮的亮弧都在转，只裁“暗盘 + 三点”；
  对话“跳过”按钮只裁文字——模拟按钮底色随庭院皮肤变化，只裁文字还有 0.83~0.99，裁整颗按钮掉到 0.49。
  标注框压在图上时按半径反解标注线位置再定裁剪框（`log/mainstory_build_20261124` 同批临时脚本的做法：
  以估计圆心统计各半径上的纯红像素数）。
- **判“画面是否还在变”的两个坑**：① 参考帧不能取“点击那一刻”——点击本身就是用来改变画面的，
  15 秒后去比必然判成“在播”，静止画面要多等一轮才开始计数；应取“进入空等状态那一刻”。
  ② 参考帧每轮都要换成当前画面，比的是“相邻两次空等之间变了多少”；一直拿旧帧当基准，缓慢漂移
  （飘云、计时节拍）的差值会逐轮累加，总有一轮被误判“在播”而清零轮数，永远判不出卡住。
  阈值 2.5（去掉顶部 120px 跑马灯后缩到 160×75 的灰度均值差）：同一剧情场景两个对话节拍之间 1.02，
  语料里同画面截图对的 75 分位 1.42，镜头 / 人物在动的画面 ≥4。**帧差分不开“静止”和“缓慢的对白过场”**，
  所以它只用来保护明显在动的长过场，不能当成“没卡住”的唯一依据。
- **没有设备时验证新任务状态机的办法**：`log/mainstory_build_20261124/sim_story.py`——真实 `ScriptTask` +
  真实规则类 + 用户截图 + 假设备（连点保护规则照抄 `device.py`），`time.time / time.sleep` 换成虚拟时钟，
  一轮约 20 次全屏模板匹配按“规则 + 画面版本”缓存。18 个场景 71 项检查（全流程 / 战败 / 退路 / 退不出 /
  导航失败 / 连点保护 / 入口无响应 / 启动续跑 / 探索页不误点 / 长过场 / 时长到顶 / 缓慢漂移 / 退出确认与跳过
  并存 / 问号推进）。
  坑：点击的控件名是**模板文件名词干大写**（`GB_PREPARE_HIGHLIGHT`、`UI_UI_BACK_CIRCLE`），场景转移表写错
  名字会静默空转——它当场抓出我自己的一个假死循环，所以仿真一定要带“截图次数看门狗”。
- **新任务的 `assets.py` 直接用 extractor 生成**：`AssetsExtractor('tasks/X').extract()` 只写该任务的
  `assets.py`，与标注工具保存时的输出逐字节一致（注释行取 JSON 的 `description`，手写容易对不上）。
- **共享素材先测再裁**（第 5 节原则的又一例）：剧情战斗的奖励界面对通用 `I_REWARD` 0.985，
  通用战斗的结算流程开箱即用；`I_UI_BACK_CIRCLE` 就是剧情场景左上角的返回；
  `ActivityShikigami.I_CONFIRM_SKIP` 对“确认跳过”弹窗 0.998 像素级同款。
- **【用户裁决，2026-11-25】主线空等不做随机滑动/走动**：当前已删除剧情 `_swipe_scene()`、`S_MS_SCENE_SWIPE` 和对应等待状态；静止且无图标时沿用 `ms_idle_timeout`、诊断截图、左上返回、失败排期与导航兜底。不要把 GeneralBattle 按配置启用的随机点击/滑动混为一谈，本次未修改通用战斗。识别不到时优先依赖图标匹配与现场诊断，不用剧情手势改变场景。
- **半透明问号 / 透明底板三点的识别限制（2026-11-25）**：普通模板会把截图当时的场景颜色一起学进去；模板 mask 只能排除模板里指定像素，不能动态移除新截图的底色。离线语料验证使用剧情上下文门：问号保留原有 mask RGB 模板、ROI 扩至 `(0,145,1280,270)`；剧情内三点仍用独立暗盘模板、ROI `(0,110,1280,344)`；二者都要求左上圆形返回模板 `>0.85` + 剧情对话气泡 `>0.83` 同时命中。9 张问号正样本最低 0.921、两张剧情三点 0.985/1.000；721 张历史负样本联合判定 0 误报。HUD 气泡自身 11 张剧情样本得分 0.836~1.000，722 张历史截图最高 0.598。问号裸匹配曾在派遣帮助弹窗的碎片卡问号得 0.896；全局三点会与庭院入口互相命中，因此保留两套规则和庭院入口 ROI，不得合并或只匹配三点极小内核。以上为离线样本结论，HUD 遮挡及其他章节剧情三点外观仍待实机确认；阈值保留用户统一 0.8 裁决。
- **【用户裁决】纯净界面的按钮阈值不必精调**：主线剧情画面纯净，用户裁决把全部按钮阈值统一降到 0.8
  （此前我按"正负样本余量"把掩膜问号定到 0.95，实机立刻抓到反例——悬停 NPC 景深不同、图标缩小到 0.88x
  时只剩 0.921 直接漏识）。教训：**游戏画面里尺寸/底色会随场景漂移的元素，余量法的"正样本"样本量根本
  不够，用户对误报风险的现场判断（"这个界面纯净"）比离线余量更可靠**。代价要如实记录：语料里一张月亮
  背景截图 0.896 会命中，知悉即可。另：掩膜全屏/宽带匹配在平坦背景上会刷
  `match result contains nan/inf (solid-color region)` ERROR（OpenCV 已知现象，框架按不匹配处理），
  且**一帧内含 nan 会整帧判不匹配**拖低检出率——把 roiBack 收窄到元素实际出现的横带既减日志又提检出。
- **【用户要求】点击容错 3 次 + 动作间延迟**：每个按钮点击后 sleep 0.5s 再下一轮识别；同一按钮在同一
  画面状态（按钮组合+位置签名）下连点 3 次仍无变化 → 拉黑该组合（当作没看见，让空等/返回退路接手，
  状态一变立即解禁）。注意两个坑：①拉黑后不能"遇到就 continue"，否则饿死其他分支只能等 30 分钟总超时，
  要把拉黑组合**从 visible 里过滤掉**让分支正常走；②拉黑组合叠在庭院上时不能按 done 返回（外层会无限
  重进剧情循环），按 stuck 交导航兜底。这比硬点到第 10 次触发 `GameTooManyClickError` 重启优雅得多。
- **【实机坑】剧情→战斗转场比 `battle_before` 的 5 秒窗口慢，兜底路径会被准备页骗到重启**：
  实测转场约 7 秒，`battle_before`（timeout=5）在准备页渲染前就超时，走到循环末尾的兜底
  `ensure_auto_battle`——它在**准备页**上跑，准备页左下角“预设”按钮恰好落在齿轮 OCR 区
  （`O_BATTLE_AUTO/HAND` roi (37,642) area (0,589)），“预设”被读成“颈”→ `wait_real_battle`
  误判“已开打”→ 永远等不到“自动/手动”→ 15 秒后 `GameStuckError` 重启游戏。
  修法（任务侧，共享组件未动）：`MainStory._battle` 先等准备页/战斗界面真正出现（20 秒窗）
  再调 `run_general_battle`。**这是框架级隐患**：任何转场 >5s 的战斗入口（剧情类尤其）都可能踩，
  其他任务照抄这个“先等界面落地”的前置。
- **【实机坑】旋转弧圆形按钮的掩膜要收到“弧光够不到的稳定核心”**（第 27 节掩膜匹配的进阶）：
  问号推进按钮掩膜含盘沿+尾巴时，弧转到该侧就掉分（实机三相位 0.653~0.974，阈值都接不住）；
  掩膜收紧到盘心椭圆（rx16 ry17，弧光半径 ≥28 够不到）后**实机三个相位全 1.0**。
  阈值按“正样本最低 − 负样本最高”的余量定：正 1.0、负最高 0.902（碎片卡上的同款“？”）→ 0.95。
  **免费的多相位校准数据**：`log/screenshots/<Task>/` 的诊断截图正好是按钮不同时刻的相位
  （本次三张 idle 帧横跨三个弧相位），补模板时先把现场截图当正样本库。
- **【用户要求，2026-11-25 → 12-09 两轮改口】顶部聊天播报区**：播报浮在剧情按钮上层。现行语义：进剧情后
  按钮命中框与 `(435,61,648,47)` 重叠时**只点框外露出的部分**（整颗被盖才当"没看见"）。坑：`RuleImage.coord()`
  返回命中框内的**随机点**，直接点可能落进播报；`match()` 只回写 roi_front 的 x/y，裁改 roi_front 会污染
  后续匹配——所以单独算安全矩形再点。
- **【实机坑】安全区条带必须先与按钮框求交 + 中心点击（2026-12-09）**：主线问号"点不精准、人物乱走"的根因。
  `_click_rect_outside_banner` 的四向条带若只从禁区边缘起算、不与按钮框求交，**没被播报压住的按钮会被扩张成
  大矩形**（问号在 y=200 会算出从 y=108 起的"下方条带"），随机点大半落在按钮外的地图上——离线自测只写
  "整颗被盖/半压"用例发现不了，必须加"框在禁区之外"的用例（期望=原框本身）。落点改为安全区**中心 ±2px**
  （`CLICK_JITTER`），且每次点击前先 sleep 0.5s（`CLICK_PRE_DELAY`，用户要求防连点）。
  **【用户裁决】"点击前等画面停稳"不做**：人物走动时镜头跟移确实会点空，但对话/动画播放中画面本来就在动，
  判稳会把跳过链一起拖住——曾实现过 `_wait_click_stable`，用户明确要求删掉，勿再提议。
- 相关文件：`tasks/MainStory/`（README 有素材验证表与实机待验清单）。oas 进程须重启才生效（第 20 / 35.2 节）。


## 40. 当期爬塔 2026-12 改版（牌中幻境）：全局素材复用优先、OCR 裁边、入场动画绕开 page 导航（2026-12-09，未实机）

**改版背景**：当期活动换皮为"牌中幻境"（门票塔）/罪狱试炼（体力塔）/偿还之夜（BOSS，6 天后开启），只做门票塔。
用户已换 8 个素材（shi/to_battle_main/to_battle_main_2/to_battle_boss/check_battle_main/lock/unlock/climb_mode_pass），
代码与剩余素材由离线验证适配（7 张实机截图交叉矩阵，`tmp_as_rework/verify_assets*.py` 可复跑）。

- **【方法论】改版适配先测全局素材复用，再考虑裁新模板**：本次"每日门票弹窗红叉"（用户蓝框）
  实测全局 `I_UI_BACK_RED` 命中 0.961、战斗事件页右上粉叉 0.957、两活动层左上黄返回
  `I_UI_BACK_YELLOW` 均 0.954——三个"新按钮"零新模板。反过来任务专用素材死了三个：
  `I_BACK_ARROW` 对新地图页 0.577、`I_RED_EXIT` 全页最高 0.45、`I_BATTLE_PLAQUE(_2)` 最高 0.49，
  退出链/进图链全部改用全局粉叉+黄返回认层。
- **【OCR 裁边】门票数 roi 右缘裁掉"0"，同一 roi 一页读对一页读错**：`O_REMAIN_PASS` 旧 roi
  (1155,18,55,40) 右缘 x=1210，数字"50"实际右沿 ~1218——战斗事件页读到 50、地图页却读"5"。
  加宽到 (1140,12,90,48) 后两页稳定 50。教训同第 14 节酒壶：**roi 边缘贴数字边沿就是赌博，
  两侧各留几个像素；"另一页读对了"不代表 roi 没问题**。另按契灵假 0 教训（第 31 节）读到 0 时隔 1s 复读一次再判定。
- **【导航】入场动画比 page 导航 4s 到达等待窗慢时，别改框架，任务内认层循环替代**：
  庭院入口点击后新增 ~3s 动画，`_execute_transition` 的 `_wait_for_destination(timeout=4)` 必超时，
  失败重试还会触发 `close_unknown_pages` 乱点关闭者（含 I_HOME_EXIT 直接退活动）。
  `Transition` 没有逐边等待字段，加字段要动上游；本次在任务内新增 `goto_climb_act()`
  （认层循环 + 点 I_SHI 后 sleep(3)），`run()` 里替换 `goto_page_safe(page_climb_act)`。
  庭院分支要放黄返回分支**前面**（庭院判据 I_CHECK_MAIN 先拦），否则庭院里误点黄返回会点头像。
- **【框架坑】battle_wait 的 prepare 钩子在 `lock_team=True` 时直接跳过准备阶段**：
  `OptionPrepareDefault(lock_team=True)` → `_bw_prepare_default` 第一分支直接 `state.done=True`，
  **永远不会点"准备"按钮**。旧活动点挑战直接进战斗所以没事；新活动点挑战后先进准备页（组队配置页），
  必须 `get_general_battle_conf` 对 pass 强制 `lock_team_enable=False`，否则战斗永不开始 60s 卡死。
  注意别顺手把 boss 改掉：boss 开预设时依赖 `lock_team_enable=False` 才会跑 preset 钩子
  （lock_team=True 会连 preset 事件一起 disable），保持 `not enable_preset` 原语义。
- **【残留债】assets_extract 漂移俱乐部实锤了一例**：`I_CHECK_ACT_MAIN`/`I_CHECK_BATTLE_MAP`
  两个 png 在目录里、script_task 在引用，但 image.json/assets.py 里**没有定义**（第 26 节"4 个活定义被删"的成员），
  旧 exit_activity 一跑就会 AttributeError。本次改版移除引用自然消解；同类悬空引用排查法：
  `grep self.I_ tasks/xxx/script_task.py` + 对 assets.py hasattr 批量断言（本次 39 个引用全过）。
- **【余量警报】用户换的新素材也要离线复验**：`I_TO_BATTLE_MAIN`（探索标签）用户按 0.8 标注，
  实测对提供截图只有 0.809（余量 0.009，火光动画下必闪烁），已降到 0.75（负例最高 0.377）。
  `I_LOCK` 锁定态无截图可验（页面默认解锁态，与 I_UNLOCK 互斥 0.381 属正常），实机首跑注意。
  `I_BATTLE_MAIN_TO_RECORDS`（式神录）对新战斗事件页 0.242 失配，开"御魂切换"前必须重裁。
- **新流程**（详见表内 README）：地图页右上读票 → 点"探索 牌中幻境"行 → 战斗事件页 → 锁阵容 →
  挑战 → 准备页（框架点准备）→ **不做战斗过程识别**直接等结算（I_GRID_ANCHOR_3 0.918）→
  自动回地图页再进，至票尽退出。每层判据互斥性已模拟验证（7 页零歧义）。

### 40.1 体力爬塔（罪狱试炼）补充（2026-12-09，未实机）

- **【结构】先问清"战后回到哪一页"，循环结构完全不同**：门票塔战后回地图页（每场要重新点行进战斗事件页），
  体力塔战后**回体力页本页**（单页循环直接再点挑战）。同一"爬塔"玩法，循环骨架一个三层认层一个单层，
  别想当然照抄。体力页挑战位置 (1127,602) 与门票页 (1116,548) 不同，OCR 另建 `O_FIRE_AP` (1115,595,120,60)。
- **【用户拍板】体力塔停止条件只看调度器**（次数 ap_limit + 时间 limit_time，put_status 兜底），
  体力一般用不完，**不做剩余次数 OCR 门控**（check_ap_remain 已删）；`O_REMAIN_AP` roi
  (305,588,50,26)（左下"剩余300次"数字段，读 300 验证过）留作备用。资源不足弹窗不做特殊处理，
  走通用确认链——资源弹窗点取消防跳购买页的方案做过又按用户要求撤销。
- **【素材】同语义按钮跨页面可能是不同款**：体力页"阵容"钻石 (792,648) 对门票页 `I_UNLOCK` 仅 0.487
  （外观暗化差异），不能挪 roi 复用，新裁 `I_AP_UNLOCK`（1.0/负例≤0.593）。给新页面适配素材时，
  "同位置同语义"的旧模板必须先跑分再决定复用还是重裁。
- **【单态模板】只有一态素材时，"图标消失"就是另一态的确认，且锁定后禁盲切**：体力页锁定态素材待补，
  `lock_team` ap 分支只带解锁态模板——点解锁→截图→解锁态消失=已锁定 return；**已锁定（解锁态不可见）
  时不能再走"盲切"兜底**，否则点一下切到解锁、下轮又见解锁态再点切回锁定、3 轮上限打完停在解锁态。
  单态下的盲切只用于"需要解锁但看不到解锁态"（盲点后解锁态出现即成功）。
- 离线验证：9 页判别模拟零歧义（`tmp_as_rework/verify_assets*.py`），`I_TO_BATTLE_AP` 1.0/负例≤0.379、
  `I_CHECK_BATTLE_AP` 1.0/负例≤0.341、O_FIRE_AP 读"挑战"、O_REMAIN_AP 读 300。

### 40.2 入口标签火焰动画相位卡死（2026-12-09 实机）

**现象**：oas1/oas2 跑体力塔（run_sequence='ap'），游戏停在活动页1 不动，日志在 `START RUN CLIMB TYPE AP`
后完全静默（无点击、无报错、也不触发 60s 卡死重启）。

**两个根因叠加**：
1. **入口标签是火焰呼吸动画，单帧模板跨不住相位**：活动页1 的"战斗"标签（体力入口）三张实机截图各是一个
   相位——同位 (246,490,20,53) 上用户原模板得分 **1.0 / 0.671 / 0.58**（暗相位 < 0.75 阈值），
   "探索"标签（门票入口）同样有火光（0.805/0.809/1.0，余量薄）。单帧离线验证 1.0 ≠ 实机能点。
   修法：**相位模板池**——每个入口按手头实机帧各裁一张（战斗三张/探索两张，同 roi 各自 0.75），
   `act_main_tag_click` / `ap_entry_tag_click` 统一"任一命中即点"，`goto_climb_act` 判停也用双模板
   （判停单模板时暗相位会误走黄返回分支把活动退掉）。以后遇到新相位继续从实机帧补。
2. **`while 1` + 全 appear 分支失配 = 无点击静默死循环，卡死检测不触发**：GameStuck 的 "Wait too long"
   走的是 `wait_until*` 的 Timer 路径；纯 `appear_then_click` 轮询循环全失配时既无点击也无 Timer，
   60 秒卡死重启根本不会触发（对比同日 oas2 旧代码循环因 wait_until 而正常报 Wait too long）。
   **进图类循环必须有轮数上限**（enter_ap_page / enter_climb_battle 已加 15 轮 + warning，
   goto_climb_act 本就 12 轮）。

**验证口径**：三帧活动页1 截图逐帧跑模板池，任一模板 ≥1.0 覆盖、全部负例页 ≤0.377（`tmp_as_rework/`）。

### 40.3 御魂切换入口素材失配卡死 switch_soul（2026-12-09 实机，当日第四修）

**现象**：门票模式到战斗事件页不点挑战，`START SWITCH SOUL` 后 60s `Wait too long` GameStuckError 重启
（两实例 `enable_switch_pass=True` 全踩）。

**根因**：`_run_pass` 主循环前先跑 `switch_soul(I_BATTLE_MAIN_TO_RECORDS, ...)`，而式神录入口素材
`I_BATTLE_MAIN_TO_RECORDS` 还是老活动的金色狐狸脸特写（roi (1014,565)），新版面换成暗紫菱形+粉边狐狸
且整排图标上移（y565→y520），实测 0.242——`ui_click(click, stop)` 永不点击、stop 永不出现。
**交付时离线验证已标记"0.242 失配，开御魂切换前须重裁"，实机果真踩中**：待办清单里的"默认关闭不受影响"
挡不住用户实际配置。

**修法**：从实机帧重裁 (1002,521,43,40)（狐狸脸本体），对两张战斗事件帧均 1.000（图标跨战斗稳定，一张够用），
体力页同图标 0.961 顺带兼容，负例 ≤0.475。教训同第 40.1 节：**换皮活动页面上"同语义按钮"要当新素材重裁，
交付清单里的失配待办要在用户开相关功能前主动提醒清掉**。

### 40.4 结算界面随机点击误入体力塔（2026-12-09 实机，当日第五修）

**现象**：门票塔打了几场后游戏跑进体力爬塔页。用户复盘：奖励结算界面的随机点击落点，在过场动画期间
"提前触发"——点击落点坐标正好是过场后地图页上"战斗 罪狱试炼"入口行（或右上门票计数区）。

**机制**：`_bw_success_activity` 的随机兜底走 `RuleClickExclude`（排除中央奖励网格 (223,56,867,599)），
落点在四周边缘条带——左侧条带 (0~223) 与地图页"罪狱试炼"行 (23,205) 同坐标。结算页消失瞬间发出的点击
被游戏在过场后处理，就按地图页坐标命中入口。**结算类界面的随机点击禁区不能只框"本页元素"，
要框"过场后下一页同坐标的危险元素"**（本例：下一页=地图页，危险元素=体力入口行、门票计数/购票 +）。

**修法**（两条叠加）：
1. **点击纪律**：点一次 → sleep(1) → 重新截图识别，还在结算界面才再点（三处点击点都加了，
   `self.click(...)` 返回 False=冷却跳过不加延迟）。单次点击仍可能赶上过场，但频率大降。
2. **禁区扩充**：用户蓝框标定两块加入 `RuleClickExclude`——`C_SETTLEMENT_BLOCK_TOPRIGHT` (735,8,540,100)
   （地图页门票计数/购票+）、`C_SETTLEMENT_BLOCK_LEFT` (3,145,405,170)（地图页体力入口行）。
   离线采样 2000 点零落入。
3. **兜底自愈**：`_run_pass` 主循环加体力页判据分支（`I_CHECK_BATTLE_AP` 出现即黄返回回地图页），
   即使误入也能自己走出来，不静默空转。

### 40.5 lock_team 单态模式主动解锁用户阵容（2026-12-09 实机，当日第六修）

**现象**：用户游戏内手动锁定阵容（未开预设），脚本每场战斗前主动把锁点成解锁态，反复多次。
日志每场 `Lock ap team (blind toggle) ×2-3` + `toggle state not confirmed after 3 tries`。

**根因**：体力页阵容钻石此前只有解锁态模板（`I_AP_LOCK` 缺失，lock_team ap 分支 `lock_asset=None`
单态模式）。用户锁定的阵容在脚本眼里=解锁态图标不可见+锁定态无模板 → "两态都未识别" → **盲切兜底**
按位置点击 → 主动解锁。且部分场次 `Lock ap team ×3`（点完解锁图标仍可见）= 点击后立即 re-check
撞上翻转动画旧帧 → 误判未锁上再点 → 观感反复拨弄。**盲切兜底的前提是"两态模板齐且只是被遮挡"，
缺态场景下盲切方向不可知，对已锁队伍就是解锁**——单态模式不能有盲切。

**修法**：用户提供锁定态截图（紫菱+金挂锁）裁 `I_AP_LOCK` (792,648,35,35)，与 `I_AP_UNLOCK`
（暗菱+金8字）互验 1.000/0.351、负例 ≤0.593，lock_team ap 恢复双态模式——识别到锁定
"already locked" 直接放行零点击。用户诉求"保持锁定状态"由此保证。

**通用教训**：⭐开关双态素材**缺任一态就绝不能开盲切兜底**（盲切方向未知）；给"识别不到就点一下"的
兜底写代码前，先枚举"识别不到"的所有成因（遮挡/动画旧帧/**缺模板**），缺模板时兜底方向是随机的。
换皮活动页面上同语义按钮的另一态素材，要在功能上线前主动向用户要图（本次从"待办"变"实机事故"）。

### 40.6 结算点击纪律最终形态：随机点击彻底移除（2026-12-09，用户第二次迭代）

40.4 的"点一次等1s + 排除区随机兜底"实机仍会点到别的地方（随机落点即使排除了三个禁区，
四周边缘条带在过场后仍是别的页面的功能元素）。用户最终拍板：**结算期禁止一切随机点击**——
`GB_WIN`/网格页/获得奖励小窗一律只点 `C_GRID_CONTINUE`（点击屏幕继续固定安全位 (560,670,160,40)），
一次一次点、每次间隔 0.5s、点完重新识别还在结算界面才再点。模板失配兜底（6s 窗口）同样只点固定位。
`_exclude_click_grid` 排除区属性保留但零调用。
教训：**过场敏感界面（点了会翻页的结算页）的兜底点击不能用随机分布**——"排除已知危险区"永远排不完
"未知下一页的危险元素"，只点与页面语义绑定的固定安全位才是闭环。
