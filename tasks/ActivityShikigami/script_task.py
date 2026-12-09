# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
from enum import Enum, auto
from time import sleep
from datetime import datetime, timedelta
import cv2
import numpy as np
import random
from typing import Any
from cached_property import cached_property

from module.atom.image import RuleImage
from module.atom.click import RuleClick
from module.atom.ocr import RuleOcr
from module.base.protect import random_sleep
from module.base.timer import Timer
from module.exception import TaskEnd, ScriptError
from module.logger import logger

from tasks.base_task import BaseTask
from tasks.Component.GeneralBattle.battle_wait import battle_wait_strategy, battle_wait_options
from tasks.Component.GeneralBattle.battle import Battle
from tasks.ActivityShikigami.assets import ActivityShikigamiAssets
from tasks.ActivityShikigami.config import SwitchSoulConfig, GeneralBattleConfig, ActivityShikigami
from tasks.Component.BaseActivity.base_activity import BaseActivity
from tasks.Component.BaseActivity.config_activity import GeneralClimb
from tasks.Component.SwitchSoul.switch_soul import SwitchSoul
from tasks.GameUi.game_ui import GameUi
import tasks.Component.GeneralBattle.config_general_battle
import tasks.ActivityShikigami.page as game
from tasks.ActivityShikigami.battle_activity import ActivityBattle


def _prepare_image_for_ocr(image: np.ndarray, asset: RuleOcr) -> np.ndarray:
    image_copy = image.copy()
    x, y, w, h = asset.roi
    roi_to_process = image_copy[y:y + h, x:x + w]
    if len(roi_to_process.shape) == 3:
        gray_image = cv2.cvtColor(roi_to_process, cv2.COLOR_BGR2GRAY)
    else:
        gray_image = roi_to_process
    # 自适应二值化
    _, binary_norm = cv2.threshold(gray_image, 127, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)
    _, binary_inv = cv2.threshold(gray_image, 127, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    if cv2.countNonZero(binary_norm) < cv2.countNonZero(binary_inv):
        binary_correct = binary_norm
    else:
        binary_correct = binary_inv
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 1))
    dilated_image = cv2.dilate(binary_correct, kernel, iterations=1)
    # 找轮廓
    contours, _ = cv2.findContours(dilated_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    processed_roi_content = None
    if contours:
        all_points = np.concatenate(contours, axis=0)
        bx, by, bw, bh = cv2.boundingRect(all_points)
        processed_roi_content = binary_correct[by:by + bh, bx:bx + bw]
    centered_roi = np.full((h, w), 255, dtype=np.uint8)  # 255代表白色
    if processed_roi_content is not None:
        content_h, content_w = processed_roi_content.shape
        if content_h <= h and content_w <= w:
            # 计算居中粘贴的位置，放到中间
            start_y = (h - content_h) // 2
            start_x = (w - content_w) // 2
            paste_area = centered_roi[start_y:start_y + content_h, start_x:start_x + content_w]
            paste_area[processed_roi_content == 255] = 0
        else:
            logger.warning(f"Content for asset '{asset.name}' is larger than ROI. Skipping centering.")
            # 内容过大，直接使用原始二值图的反转作为结果
            centered_roi = cv2.bitwise_not(binary_correct)
    else:
        logger.warning(f"No content found in ROI for asset: {asset.name}. ROI will be blank.")
    processed_roi_bgr = cv2.cvtColor(centered_roi, cv2.COLOR_GRAY2BGR)
    image_copy[y:y + h, x:x + w] = processed_roi_bgr
    return image_copy


class LimitTimeOut(Exception):
    pass


class LimitCountOut(Exception):
    pass


class StateMachine(BaseTask):
    run_idx: int = 0  # 当前爬塔类型
    _count_map = None

    @cached_property
    def conf(self) -> GeneralClimb:
        return self.config.model.activity_shikigami

    @property
    def climb_type(self) -> str:
        if self.run_idx >= len(self.conf.general_climb.run_sequence_v):
            return self.conf.general_climb.run_sequence_v[-1]
        return self.conf.general_climb.run_sequence_v[self.run_idx]

    @property
    def count_map(self) -> dict[str, int]:
        """
        :return: key: climb type, value: run count
        """
        if not getattr(self, "_count_map", None):
            self._count_map = {climb_type: 0 for climb_type in self.conf.general_climb.run_sequence_v}
        return self._count_map

    # ----------------------------------------------------
    def put_status(self):
        """
        更新全局状态
        """

        def get_count(self) -> int:
            return self.count_map[self.climb_type]

        def get_limit(self) -> int:
            limit = getattr(self.conf.general_climb, f'{self.climb_type}_limit', 0)
            return 0 if not limit else limit

        # 超过运行时间
        if self.limit_time is not None and datetime.now() - self.start_time >= self.limit_time:
            logger.info(f"Climb type {self.climb_type} time out")
            raise LimitTimeOut
        # 次数达到限制
        if get_count(self) >= get_limit(self):
            logger.info(f"Climb type {self.climb_type} count limit reached")
            raise LimitCountOut

    def switch_next(self):
        """
        切换下一种爬塔类型
        :return: True 切换成功 or False
        """
        self.run_idx += 1
        if self.run_idx >= len(self.conf.general_climb.run_sequence_v):
            logger.info('All climbing activities have been completed')
            return False
        # 切换爬塔类型, count_map 按类型独立统计无需重置；但战斗框架状态需要清掉上一类型的残留
        self.battle_state_reset()
        logger.hr(f'Climb switch to {self.climb_type}', 2)
        return True


class ScriptTask(StateMachine, GameUi, ActivityBattle, Battle, BaseActivity, SwitchSoul, ActivityShikigamiAssets):
    """
    更新前请先看 ./README.md
    ActivityBattle 通过 MRO 覆盖共享 Battle 的 activity 结算钩子, 仅本任务生效
    """

    def run(self) -> None:
        self.limit_time: timedelta = self.conf.general_climb.limit_time_v
        #
        for climb_type in self.conf.general_climb.run_sequence_v:
            # 进入到活动的主页面，不是具体的战斗页面
            # 2026-12 改版: 庭院入口新增入场动画, page导航4s等待窗不够, 改任务内认层循环(点入口后等3s)
            self.goto_climb_act()
            try:
                method_func = getattr(self, f'_run_{climb_type}')
                method_func()
            except LimitCountOut as e:
                self.exit_activity()
            except LimitTimeOut as e:
                break
            finally:
                # 切换下一个爬塔类型
                self.switch_next()

        # 返回庭院
        logger.hr("Exit Shikigami", 2)
        self.goto_page_safe(game.page_main)
        if self.conf.general_climb.active_souls_clean:
            self.set_next_run(task='SoulsTidy', success=False, finish=False, target=datetime.now())
        self.set_next_run(task="ActivityShikigami", success=True)
        raise TaskEnd

    def goto_page_safe(self, page):
        """
        上次异常退出可能停在战斗准备/战斗中, 全局page_battle_prepare的接管钩子会构造GeneralBattle
        触发 Task name mismatch ScriptError; 这里先自己接管打完再导航, 导航中再遇到同样兜底
        """
        try:
            self.goto_page(page)
        except ScriptError:
            logger.warning('ScriptError during goto (leftover battle page), take over the battle')
            self.recover_leftover_battle()
            self.goto_page(page)

    def act_main_tag_appear(self) -> bool:
        """
        活动页1判据: "探索"标签(门票塔入口)火光动画亮暗两相位模板任一命中
        2026-12-09 实机: 暗相位主模板跌到 0.80x 以下(余量薄), 暗相位备用模板补位
        """
        return self.appear(self.I_TO_BATTLE_MAIN) or self.appear(self.I_TO_BATTLE_MAIN_ALT)

    def act_main_tag_click(self, interval: float) -> bool:
        """点活动页1"探索"标签(门票塔入口), 双相位模板"""
        if self.appear_then_click(self.I_TO_BATTLE_MAIN, interval=interval):
            return True
        return self.appear_then_click(self.I_TO_BATTLE_MAIN_ALT, interval=interval)

    def ap_entry_tag_click(self, interval: float) -> bool:
        """
        点活动页1"战斗"标签(体力塔入口), 火焰动画三相位模板
        2026-12-09 实机: 单模板在动画相位间跌到 0.671/0.58 以下, enter_ap_page 无点击静默空转
        (卡活动页1), 三相位模板任一命中即点
        """
        if self.appear_then_click(self.I_TO_BATTLE_AP, interval=interval):
            return True
        if self.appear_then_click(self.I_TO_BATTLE_AP_ALT, interval=interval):
            return True
        return self.appear_then_click(self.I_TO_BATTLE_AP_ALT2, interval=interval)

    def goto_climb_act(self):
        """
        2026-12 改版: 庭院入口点击后新增入场动画(~3s), page导航的4s到达等待窗不够,
        不走 goto_page, 任务内认层循环到活动页1(I_TO_BATTLE_MAIN"探索"标签判据);
        途中剧情动画/每日门票弹窗(获得奖励+归席补给粉叉)走跳过链
        已在活动内部页(战斗事件/BOSS/地图)时先退出到活动页1, 各爬塔类型共用
        """
        logger.hr('Goto climb activity main', 2)
        for _ in range(12):
            self.screenshot()
            if self.act_main_tag_appear():
                return
            # 上次异常退出可能停在战斗中, 先接管打完 (与 goto_page_safe 同职责)
            if self.recover_leftover_battle():
                continue
            if self.skip_story():
                sleep(1)
                continue
            if self.appear(self.I_CHECK_BATTLE_BOSS):
                self.appear_then_click(self.I_BOSS_BACK_ARROW, interval=1.5)
                sleep(1)
                continue
            # 庭院: 点入口后等3s再识别 (入场动画)
            if self.appear(self.I_CHECK_MAIN):
                self.appear_then_click(self.I_SHI, interval=2)
                sleep(3)
                continue
            # 地图页: 左上黄返回回活动页1 (战斗事件页无黄返回, 粉叉已在跳过链里点掉)
            if self.appear_then_click(self.I_UI_BACK_YELLOW, interval=1.5):
                sleep(1)
                continue
            sleep(1)
        logger.warning('goto_climb_act: act main not confirmed after 12 rounds')

    def recover_leftover_battle(self) -> bool:
        """
        残留的战斗准备(含节点连战自动进入的"准备"阶段)/战斗中界面: 用本任务的战斗流程接管打完
        :return: True 表示接管并打完了一场, False 表示当前不在战斗相关界面
        """
        self.screenshot()
        if not (self.appear(self.I_PREPARE_HIGHLIGHT) or self.appear(self.I_PREPARE_DARK)
                or self.appear(self.I_PRESET) or self.appear(self.I_PRESET_WIT_NUMBER)
                or self.is_in_battle(False) or self.boss_battle_appear()):
            return False
        logger.hr('Recover leftover battle', 1)
        self.run_battle_wait()
        return True

    def run_battle_wait(self):
        strategies, options = self.loadout_from_config(self.get_general_battle_conf())
        strategies['success'] = 'activity'
        self.loadout_show((strategies, options))
        self.state_show()
        with battle_wait_strategy(**strategies), battle_wait_options(**options):
            win = self.battle_wait()
        if win:
            self.count_map[self.climb_type] += 1
            logger.info(f'Count {self.climb_type}: {self.count_map[self.climb_type]}')
        return win

    def _run_pass(self):
        """
            更新前请先看 ./README.md
        2026-12 改版流程: 地图页右上读门票(O_REMAIN_PASS) -> 点"探索 牌中幻境"行(I_TO_BATTLE_MAIN_2)
        进战斗事件页 -> 锁阵容 -> 点挑战 -> 准备页(框架点准备) -> 等战斗结束奖励结算(不做战斗过程识别)
        -> 自动回地图页, 循环至门票耗尽; 战斗事件页不能切体力爬塔, 模式切换已停用
        """
        logger.hr(f'Start run climb type PASS', 1)
        self.enter_climb_battle()
        self.switch_soul(self.I_BATTLE_MAIN_TO_RECORDS, self.I_CHECK_BATTLE_MAIN)

        ocr_limit_timer = Timer(1).start()
        while 1:
            self.screenshot()
            self.put_status()
            # --------------------------------------------------------------
            if (self.appear_then_click(self.I_UI_CONFIRM, interval=0.5)
                    or self.appear_then_click(self.I_UI_CONFIRM_SAMLL, interval=0.5)):
                continue
            if self.ui_reward_appear_click():
                continue
            # 战后大奖励网格页保险 (battle_wait 结算钩子漏网时兜底翻页)
            if self.reward_grid_appear():
                self.click(self.C_GRID_CONTINUE, interval=2)
                continue
            if not ocr_limit_timer.reached():
                continue
            ocr_limit_timer.reset()
            # 战斗事件页: 先读门票(右上同位, 兜住enter_climb_battle直接进本页没经过地图页读票的场景),
            # 再锁阵容 -> 点挑战开打 (战斗过程不识别, battle_wait 直接等结算)
            if self.appear(self.I_CHECK_BATTLE_MAIN):
                if not self.check_tickets_enough():
                    logger.warning(f'No tickets left, wait for next time')
                    break
                self.lock_team(self.conf.general_battle)
                if self.conf.general_climb.random_sleep:
                    random_sleep(probability=0.2)
                self.start_battle_pass()
                continue
            # 地图页: 右上读门票, 耗尽退出; 否则进战斗事件页
            if self.appear(self.I_TO_BATTLE_MAIN_2):
                if not self.check_tickets_enough():
                    logger.warning(f'No tickets left, wait for next time')
                    break
                self.appear_then_click(self.I_TO_BATTLE_MAIN_2, interval=1.5)
                sleep(1)
                continue
            # 误入体力爬塔页(结算期误点等): 左上黄返回回地图页 (2026-12-09 实机)
            if self.appear(self.I_CHECK_BATTLE_AP):
                logger.warning('Accidentally entered AP tower in pass mode, back to map page')
                self.appear_then_click(self.I_UI_BACK_YELLOW, interval=1.5)
                sleep(1)
                continue
            # 转场/剧情/每日门票弹窗走跳过链; 不在两层时从活动页1/庭院重新进入
            if self.skip_story():
                continue
            if (self.act_main_tag_click(4)
                    or self.appear_then_click(self.I_SHI, interval=4)):
                continue
            continue

        self.exit_activity()

    def _run_ap(self):
        """
            更新前请先看 ./README.md
        2026-12 改版: 活动页1点"战斗"(罪狱试炼红框, I_TO_BATTLE_AP) -> 体力爬塔页(左上标题 I_CHECK_BATTLE_AP)
        单页循环: 锁阵容 -> 点挑战(O_FIRE_AP) -> 等结算(与门票塔同款网格) -> 回本页再点;
        结算后不退回活动页1; 停止条件只看调度器次数/时间(put_status), 体力一般用不完不做剩余次数OCR(用户拍板)
        """
        logger.hr('Start run climb type AP', 1)
        self.enter_ap_page()
        self.switch_soul(self.I_BATTLE_MAIN_TO_RECORDS, self.I_CHECK_BATTLE_AP)

        ocr_limit_timer = Timer(1).start()
        while 1:
            self.screenshot()
            self.put_status()
            # --------------------------------------------------------------
            if (self.appear_then_click(self.I_UI_CONFIRM, interval=0.5)
                    or self.appear_then_click(self.I_UI_CONFIRM_SAMLL, interval=0.5)):
                continue
            if self.ui_reward_appear_click():
                continue
            # 战后大奖励网格页保险 (battle_wait 结算钩子漏网时兜底翻页)
            if self.reward_grid_appear():
                self.click(self.C_GRID_CONTINUE, interval=2)
                continue
            if not ocr_limit_timer.reached():
                continue
            ocr_limit_timer.reset()
            # 不在体力页: 转场/剧情走跳过链, 从活动页1/庭院重新进入
            if not self.appear(self.I_CHECK_BATTLE_AP):
                if self.skip_story():
                    continue
                if (self.ap_entry_tag_click(4)
                        or self.appear_then_click(self.I_SHI, interval=4)):
                    continue
                continue
            # 体力页: 锁阵容 -> 开打 (停止只看调度器次数/时间)
            self.lock_team(self.conf.general_battle)
            if self.conf.general_climb.random_sleep:
                random_sleep(probability=0.2)
            self.start_battle_ap()

        self.exit_activity()

    def enter_ap_page(self):
        """
        2026-12 进体力塔路径: 活动页1点"战斗"(罪狱试炼红框) -> 体力爬塔页(左上标题判据)
        途中公告/剧情/每日门票弹窗走跳过链; 庭院兜底点入口等动画3s
        轮数上限防空转(标签动画相位全失配时无点击会静默循环)
        """
        for _ in range(15):
            self.screenshot()
            if self.appear(self.I_CHECK_BATTLE_AP):
                return
            if self.skip_story():
                sleep(1)
                continue
            if self.ap_entry_tag_click(1.5):
                sleep(1)
                continue
            # 庭院兜底: 入口动画等3s
            if self.appear_then_click(self.I_SHI, interval=2):
                sleep(3)
                continue
            sleep(1)
        logger.warning('enter_ap_page: ap page not confirmed after 15 rounds')

    # 2026-12 用户拍板: 体力爬塔停止条件只看调度器次数(ap_limit)/时间(limit_time, put_status 兜底),
    # 体力一般用不完, check_ap_remain 剩余次数OCR门控已删除;
    # O_REMAIN_AP roi (305,588,50,26) 已按当期页面校准留作备用

    def _run_boss(self):
        """
        更新前请先看 ./README.md
        2026-10 神眸垂世·首领: 活动主页点首领入口 -> BOSS页(判据=左上标题) -> 循环点挑战
        战斗(通用框架+双锚点判活) -> 大奖励网格结算 -> 回BOSS页;
        右下"额外奖励 x/100" 达 min(boss_limit,100) 停 (100为活动上限)
        """
        logger.hr(f'Start run climb type BOSS', 1)
        self.enter_boss_page()
        self.switch_soul(self.I_BATTLE_MAIN_TO_RECORDS, self.I_CHECK_BATTLE_BOSS)

        ocr_limit_timer = Timer(1).start()
        while 1:
            self.screenshot()
            self.put_status()
            # --------------------------------------------------------------
            if (self.appear_then_click(self.I_UI_CONFIRM, interval=0.5)
                    or self.appear_then_click(self.I_UI_CONFIRM_SAMLL, interval=0.5)):
                continue
            if self.ui_reward_appear_click():
                continue
            # 战后大奖励网格页保险 (battle_wait 结算钩子漏网时兜底翻页)
            if self.reward_grid_appear():
                self.click(self.C_GRID_CONTINUE, interval=2)
                continue
            if not ocr_limit_timer.reached():
                continue
            ocr_limit_timer.reset()
            if not self.ocr_appear(self.O_FIRE_BOSS):
                # 战斗中(含连战残留)让 battle_wait 接管; 其余走跳过链/重点首领入口
                if self.recover_leftover_battle():
                    continue
                if (self.skip_story()
                        or self.appear_then_click(self.I_TO_BATTLE_BOSS, interval=4)):
                    continue
                continue
            #  --------------------------------------------------------------
            if not self.check_boss_extra_reward():
                logger.info('Boss extra reward target reached, exit boss mode')
                break
            self.lock_team(self.conf.general_battle)
            if self.conf.general_climb.random_sleep:
                random_sleep(probability=0.2)
            if self.start_battle():
                continue

        self.exit_activity()

    def enter_boss_page(self):
        """
        2026-10 神眸垂世进图路径: 活动主页点"神眸垂世·首领" -> BOSS页(左上标题判据)
        途中可能弹公告/播剧情动画, 跳过链处理
        """
        while 1:
            self.screenshot()
            if self.appear(self.I_CHECK_BATTLE_BOSS):
                break
            if self.skip_story():
                continue
            if (self.appear_then_click(self.I_UI_CONFIRM, interval=1)
                    or self.appear_then_click(self.I_UI_CONFIRM_SAMLL, interval=1)):
                continue
            if self.appear_then_click(self.I_TO_BATTLE_BOSS, interval=1.2):
                continue

    def boss_battle_appear(self) -> bool:
        """
        神眸垂世BOSS战斗中判据 (2026-10): 顶部金圆图标内核 或 "特殊压制"狐狸图标
        标准is_in_battle素材对该战斗UI不匹配, 不加此判定 start_battle 会死循环点挑战
        """
        return (self.appear(self.I_BOSS_BATTLE_ICON)
                or self.appear(self.I_BOSS_BATTLE_ICON_2))

    def check_boss_extra_reward(self) -> bool:
        """
        OCR右下"额外奖励 x/100": 达到 min(boss_limit,100) 返回 False(该停)
        OCR失败(total=0)不误停只告警; put_status 的 boss_limit 仍作兜底
        """
        limit = min(self.conf.general_climb.boss_limit, 100)
        current, _, total = self.O_EXTRA_REWARD.ocr_digit_counter(self.device.image)
        if total == 0:
            logger.warning(f'OCR extra reward failed, skip check (limit {limit})')
            return True
        logger.info(f'Boss extra reward {current}/{total}, target limit {limit}')
        return current < limit

    def _run_ap100(self):
        """
        更新前请先看 ./README.md
        """
        logger.hr(f'Start run climb type AP100')

    def enter_climb_battle(self):
        """
        2026-12 改版进战路径: 活动页1点"探索"(牌中幻境红框) -> 地图页点"探索 牌中幻境"行 -> 战斗事件页
        活动页1->地图页可能播剧情动画(跳过链处理); 每日门票弹窗(获得奖励+归席补给粉叉)同链处理
        轮数上限防空转(标签动画相位全失配时无点击会静默循环)
        """
        for _ in range(15):
            self.screenshot()
            if self.appear(self.I_CHECK_BATTLE_MAIN):
                return
            if self.skip_story():
                sleep(1)
                continue
            if self.appear_then_click(self.I_TO_BATTLE_MAIN_2, interval=1.5):
                sleep(1)
                continue
            if self.act_main_tag_click(1.5):
                sleep(1)
                continue
            # 庭院兜底: 入口动画等3s
            if self.appear_then_click(self.I_SHI, interval=2):
                sleep(3)
                continue
            sleep(1)
        logger.warning('enter_climb_battle: battle event page not confirmed after 15 rounds')

    def skip_story(self) -> bool:
        """
        爬塔剧情动画跳过链 (2026-10): 右上"跳过" -> 确认跳过 -> 获得奖励弹窗点空白 -> 每日补给页粉叉
        在各等待循环里调用, 每轮处理一步; 动画放完会停在活动主页, 由进图链重新进入
        """
        if self.appear_then_click(self.I_SKIP_BUTTON, interval=1.5):
            return True
        if self.appear_then_click(self.I_CONFIRM_SKIP, interval=1.5):
            return True
        if self.ui_reward_appear_click():
            return True
        if self.appear_then_click(self.I_UI_BACK_RED, interval=1.5):
            return True
        return False

    def start_battle(self):
        # boss模式页面判据/挑战OCR与pass不同 (神眸垂世BOSS页 vs 磐长故地准备页)
        if self.climb_type == 'boss':
            check_img, fire_ocr = self.I_CHECK_BATTLE_BOSS, self.O_FIRE_BOSS
        else:
            check_img, fire_ocr = self.I_CHECK_BATTLE_MAIN, self.O_FIRE
        click_times, max_times = 0, random.randint(4, 8)
        while 1:
            self.screenshot()
            if self.is_in_battle(False) or self.boss_battle_appear():
                break
            if click_times >= max_times:
                logger.warning(f'Climb {self.climb_type} cannot enter, maybe already end, try next')
                return
            # 点挑战后可能播剧情动画(跳过->确认跳过->奖励弹窗->每日补给粉叉), 不处理会死等
            if self.skip_story():
                continue
            if (self.appear_then_click(self.I_UI_CONFIRM_SAMLL, interval=1) or
                    self.appear_then_click(self.I_UI_CONFIRM, interval=1) ):
                continue
            if self.appear(check_img, interval=1) and self.ocr_appear_click(fire_ocr, interval=2):
                click_times += 1
                logger.info(f'Try click fire, remain times[{max_times - click_times}]')
                continue
        # 运行战斗
        return self.run_battle_wait()

    def start_battle_pass(self):
        """
        2026-12 门票爬塔开战: 战斗事件页点"挑战"直到按钮消失(进准备页), 之后不做战斗过程识别,
        直接 run_battle_wait: 框架点"准备"(prepare options 已按 pass 关掉锁队跳过) -> 等战斗结束
        奖励结算(I_GRID_ANCHOR_3"点击屏幕继续") -> 自动回地图页
        """
        return self.start_battle_fire(self.O_FIRE)

    def start_battle_ap(self):
        """
        2026-12 体力爬塔开战: 体力页点"挑战"(O_FIRE_AP)到消失后直接等结算;
        兼容"挑战直接开打"与"先进准备页"两种(有准备页时 prepare 钩子点准备, 直接开打时
        is_in_real_battle 判真跳过), 结算后回体力页本页
        """
        return self.start_battle_fire(self.O_FIRE_AP)

    def start_battle_fire(self, fire_ocr: RuleOcr):
        """
        2026-12 爬塔开战通用: 点挑战直到按钮消失(进准备页/直接开打), 之后不做战斗过程识别,
        直接 run_battle_wait 等战斗结束奖励结算
        2026-12-09 实机: 游戏侧偶发吞点/延迟处理挑战点击(结算奖励飞出动画收尾吞输入,
        A卡GPU争用家族, 实测一次延迟48s才进准备页); 旧版5轮轮询耗尽后进 battle_wait,
        而 battle_wait 里没有钩子会再点挑战 → 彻底吞点时死等300s卡死重启。
        改为挑战按钮消失才收(40s总上限兜底), 被吞的点击按 interval 冷却自动补点
        """
        timer = Timer(40).start()
        while 1:
            self.screenshot()
            if not self.ocr_appear(fire_ocr):
                break
            if timer.reached():
                logger.warning(f'Start battle fire: button still visible after 40s, continue to battle_wait')
                break
            self.ocr_appear_click(fire_ocr, interval=2)
        return self.run_battle_wait()

    # @battle_wait_strategy(success='activity')
    # def battle_wait(self, *args, **kwargs):
    #     return self.battle_wait_with_strategy(*args, **kwargs)

    def switch_soul(self, enter_button: RuleImage, cur_img: RuleImage):
        conf = self.conf.switch_soul_config
        enable_switch = getattr(conf, f"enable_switch_{self.climb_type}", False)
        enable_by_name = getattr(conf, f"enable_switch_{self.climb_type}_by_name", False)
        if not enable_switch and not enable_by_name:
            return
        logger.hr('Start switch soul', 2)
        conf.validate_switch_soul()
        self.ui_click(enter_button, stop=self.I_CHECK_RECORDS, interval=1)
        if enable_by_name:
            group, team = getattr(conf, f"{self.climb_type}_group_team_name").split(",")
            self.run_switch_soul_by_name(group, team)
        elif enable_switch:
            group_team = getattr(conf, f"{self.climb_type}_group_team")
            self.run_switch_soul(group_team)
        self.ui_click(self.I_UI_BACK_YELLOW, stop=cur_img, interval=1)

    # 2026-12 改版: switch_climb_mode_in_game 已删除, 门票/体力爬塔不能在界面内直接切换
    # (climb_mode_switch/climb_mode_ap 素材随之废弃; climb_mode_pass 现为挑战按钮下的门票x1图标)
    def lock_team(self, battle_conf: GeneralBattleConfig):
        """
        点挑战前检查阵容锁定状态 (2026-10 准备页/BOSS页底部"阵容"钻石开关):
        锁定态/解锁态同位不同形, pass页/boss页/ap页素材各一对, 互斥验证, 点击后等对侧状态出现确认
        - 配置了使用预设 -> 需要解锁: 见锁就点
        - 未配置预设 -> 需要锁定: 见解锁态就点, 点完等锁定态出现再返回
        ⭐2026-12-09 实机教训: ap 曾缺锁定态模板走单态模式, 用户锁定的阵容"两态都未识别"
        落进盲切兜底被脚本主动点成解锁态(日志盲切×2-3/场); 双态模板补齐后此路径正常场次不再触达
        """
        if self.climb_type == 'boss':
            lock_asset, unlock_asset = self.I_BOSS_LOCK, self.I_BOSS_UNLOCK
        elif self.climb_type == 'ap':
            # 2026-12 体力页阵容钻石与门票页不同款: 锁定态=紫菱金挂锁 I_AP_LOCK / 解锁态=暗菱金8字 I_AP_UNLOCK
            # (用户 2026-12-09 双态截图裁剪互验 1.0/0.351; 此前缺锁定态模板时"两态未识别盲切"会主动解锁用户已锁的阵容)
            lock_asset, unlock_asset = self.I_AP_LOCK, self.I_AP_UNLOCK
        else:
            lock_asset, unlock_asset = self.I_LOCK, self.I_UNLOCK
        enable_preset = getattr(battle_conf, f"enable_{self.climb_type}_preset", False)
        for _ in range(3):
            self.screenshot()
            if self.appear(unlock_asset):
                if enable_preset:
                    logger.info(f'{self.climb_type} team already unlocked')
                    return
                logger.info(f'Lock {self.climb_type} team')
                self.appear_then_click(unlock_asset, interval=1)
                self.screenshot()
                if lock_asset is None:
                    # ap 无锁定态模板: 解锁态图标消失即认定已锁定
                    if not self.appear(unlock_asset):
                        return
                    continue
                if self.appear(lock_asset):
                    return
                continue
            if lock_asset is not None and self.appear(lock_asset):
                if enable_preset:
                    logger.info(f'Unlock {self.climb_type} team for preset')
                    self.appear_then_click(lock_asset, interval=1)
                    continue
                logger.info(f'{self.climb_type} team already locked')
                return
            # 两态都未识别(可能被遮挡/动画中/ap无锁定态模板):
            # 开预设按盲点碰运气(ap 盲点后解锁态出现即成功), 否则按位置盲切
            if lock_asset is None and enable_preset:
                logger.info(f'Unlock {self.climb_type} team (blind toggle)')
                self.click(unlock_asset, interval=1)
                self.screenshot()
                if self.appear(unlock_asset):
                    logger.info(f'{self.climb_type} team unlocked (blind)')
                    return
                continue
            if enable_preset:
                logger.warning(f'Lock icon not identified, assume {self.climb_type} team unlocked')
                return
            logger.info(f'Lock {self.climb_type} team (blind toggle)')
            self.click(lock_asset if lock_asset is not None else unlock_asset, interval=1)
        logger.warning('lock_team: toggle state not confirmed after 3 tries, continue anyway')

    def exit_activity(self):
        """
        2026-12 改版退出链 (认层循环, 每次点击后等转场再认层):
        战斗事件页 --右上粉叉(I_UI_BACK_RED, 新页命中0.957)--> 地图页 --左上黄返回--> 活动页1 --左上黄返回--> 庭院(I_CHECK_MAIN)
        BOSS页(神眸垂世)仍走左上回退箭头; 途中公告/剧情/每日门票弹窗走跳过链
        旧版 I_BACK_ARROW(新地图页0.577失配)/I_CHECK_ACT_MAIN/I_CHECK_BATTLE_MAP 分支随改版移除
        """
        logger.hr('Exit climb activity', 2)
        for _ in range(10):
            self.screenshot()
            if self.appear(self.I_CHECK_MAIN):
                logger.info('Arrived main page')
                return
            if self.skip_story():
                sleep(1)
                continue
            # 神眸垂世BOSS页: 左上回退箭头回活动主页 (2026-10)
            if self.appear(self.I_CHECK_BATTLE_BOSS):
                self.appear_then_click(self.I_BOSS_BACK_ARROW, interval=1.5)
                sleep(1)
                continue
            # 地图页/活动页1 同款左上黄返回 (两页均0.954)
            if self.appear_then_click(self.I_UI_BACK_YELLOW, interval=1.5):
                sleep(1)
                continue
            # 其余层兜底: 回退箭头
            self.appear_then_click(self.I_BACK_ARROW, interval=1.5)
            sleep(1)
        logger.warning('exit_activity: main page not confirmed after 10 rounds')

    def check_tickets_enough(self) -> bool:
        """
        判断当前爬塔门票是否足够
        2026-12 pass: 地图页/战斗事件页右上角读数(O_REMAIN_PASS, 两页同位), 读到0时隔1s复读
        一次再判定, 防弹窗/转场帧遮挡误读成假0提前收工 (契灵假0教训); 地图页没有挑战按钮,
        不再做旧版的 O_FIRE 在场门控
        ap/boss/ap100: 保持旧活动流程判据不动
        :return: True 可以运行 or False
        """
        if self.climb_type == 'pass':
            remain_times = self.O_REMAIN_PASS.ocr_digit(self.device.image)
            if remain_times > 0:
                return True
            sleep(1)
            self.screenshot()
            remain_times = self.O_REMAIN_PASS.ocr_digit(self.device.image)
            logger.info(f'Remain tickets: {remain_times}')
            return remain_times > 0
        logger.hr(f'Check {self.climb_type} tickets')
        if not self.wait_until_appear(self.O_FIRE, wait_time=3):
            logger.warning(f'Detect fire fail, try reidentify')
            return False
        self.screenshot()
        remain_times = 0
        if self.climb_type == 'ap':
            remain_times = self.O_REMAIN_AP.ocr_digit(self.device.image)
        if self.climb_type == 'boss':
            _, remain_times, _ = self.O_REMAIN_BOSS.ocr_digit_counter(self.device.image)
        if self.climb_type == 'ap100':
            remain_times = self.O_REMAIN_AP100.ocr_digit(self.device.image)
        return remain_times > 0

    def get_general_battle_conf(self) -> tasks.Component.GeneralBattle.config_general_battle.GeneralBattleConfig:
        from tasks.Component.GeneralBattle.config_general_battle import GeneralBattleConfig as gbc
        self.conf.validate_switch_preset()
        enable_preset = getattr(self.conf.general_battle, f'enable_{self.climb_type}_preset', False)
        group, team = getattr(self.conf.switch_soul_config, f'{self.climb_type}_group_team').split(',')
        # 2026-12 门票/体力爬塔点挑战后都可能先进准备页(需点"准备"开打): prepare 的 lock_team
        # 跳过会让框架不点准备而卡死, pass/ap 强制 False 让 prepare 钩子点准备
        # (体力塔挑战若直接开打, is_in_real_battle 判真同样跳过, 两种兼容);
        # boss 是点挑战直接进战斗, 保持原语义(未开预设时跳过准备阶段)
        if self.climb_type in ('pass', 'ap'):
            lock_team_enable = False
        else:
            lock_team_enable = not enable_preset
        return gbc(lock_team_enable=lock_team_enable,
                   preset_enable=enable_preset,
                   preset_group=group if enable_preset else 1,
                   preset_team=team if enable_preset else 1,
                   green_enable=getattr(self.conf.general_battle, f'enable_{self.climb_type}_green', False),
                   green_mark=getattr(self.conf.general_battle, f'{self.climb_type}_green_mark'),
                   random_click_swipt_enable=getattr(self.conf.general_battle, f'enable_{self.climb_type}_anti_detect',
                                                     False), )

    def random_reward_click(self, exclude_click: list = None, click_now: bool = True) -> RuleClick:
        """
        随机点击
        :param exclude_click: 排除的点击位置
        :param click_now: 是否立即点击
        :return: 随机的点击位置
        """
        options = [self.C_RANDOM_LEFT, self.C_RANDOM_RIGHT, self.C_RANDOM_TOP, self.C_RANDOM_BOTTOM]
        if exclude_click:
            options = [option for option in options if option not in exclude_click]
        target = random.choice(options)
        if click_now:
            self.click(target, interval=1.8)
        return target


if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device

    c = Config('oas1')
    d = Device(c)
    t = ScriptTask(c, d)

    t.run()


