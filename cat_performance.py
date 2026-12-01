from pico2d import *
import math
import os


class CatPerformance:
    SCREEN_WIDTH = 1280
    CAT_COLUMNS = 8
    CAT_ROWS = 2
    CAT_BACKSTAGE_X = 640
    CAT_FOOT_Y = 260
    CAT_WIDTH = 130
    CAT_SOURCE_TOP = 40
    CAT_SOURCE_BOTTOM = 321
    # 첫째 줄 고양이 시트에서 화면 왼쪽 손(뒤쪽 화면 기준)의 중심 픽셀.
    CAT_LEFT_HAND_SOURCE_Y = 209
    CAT_FRAME_INTERVAL = 0.16
    # 첫째 줄 스프라이트의 손 위치를 화면 픽셀로 환산한 프레임별 높이 변화.
    LEFT_HAND_LIFT_BY_FRAME = (0, 1, 1, 1, 1, -1, -1, -1)
    RIGHT_HAND_LIFT_BY_FRAME = (-4, 0, 4, 8, 8, 0, -8, -12)
    RIGHT_HAND_EXTRA_HEIGHT = 2
    HAND_STICK_RAISE = 65
    HEAD_LIFT_BY_FRAME = (0, 1, 2, 1, 0, -1, -2, -1)

    # 소품은 고양이 손/머리에 얹혔을 때 고양이보다 작게 보이도록 설정.
    PLATE_WIDTH = 72
    PLATE_SOURCE_TOP = 268
    PLATE_SOURCE_BOTTOM = 463
    PLATE_PALETTE_X = 420
    PLATE_PALETTE_Y = 170
    PLATE_PALETTE_WIDTH = 66
    PALETTE_SPACING = 82

    STICK_HEIGHT = 104
    STICK_SOURCE_TOP = 126
    STICK_SOURCE_BOTTOM = 591
    STICK_VISIBLE_BOTTOM_SOURCE_Y = 338
    STICK_SOURCE_LEFT_BY_FRAME = (115, 111, 106, 101, 96, 92, 87, 85)
    STICK_SOURCE_WIDTH = 72
    STICK_PALETTE_X = 140
    STICK_PALETTE_Y = 170
    STICK_PALETTE_HEIGHT = 116

    STAGE_LEFT = 180
    STAGE_RIGHT = 1100
    STAGE_BOTTOM = 80
    STAGE_TOP = 680
    CAT_STICK_SNAP_X = 30
    CAT_STICK_SNAP_Y = 32
    PLATE_SNAP_X = 48
    PLATE_SNAP_Y = 46
    MAX_SETS = 3
    PERFORMANCE_DURATION = 30.0
    PLATE_FRAME_ADVANCE_RATE = 32.0
    PLATE_TILT_LEFT_FRAME = 1
    PLATE_TILT_RIGHT_FRAME = 3
    PLATE_SIDE_SWAY_RATE = 5.2
    PLATE_MAX_SIDE_SWAY = 22.0
    PLATE_DECAY_RATES = (0.085, 0.095, 0.105)
    PLATE_WARNING_SPEED = 0.68
    PLATE_RESCUE_SPEED = 0.28
    PLATE_EARLY_BOOST = 0.18
    PLATE_WARNING_BOOST = 0.30
    PLATE_RESCUE_BOOST = 0.42
    PLATE_SPIN_COOLDOWN = 1.05
    PLATE_WOBBLE_SPIN_BONUS = 1.0
    SUCCESS_ENDING_FRAME_INTERVAL = 0.18
    SUCCESS_ENDING_THROW_FRAME = 2
    SUCCESS_ENDING_CATCH_FRAME = 6
    SUCCESS_ENDING_JUMP_FRAME = 4
    SUCCESS_ENDING_SOURCE_TOP = 0
    SUCCESS_ENDING_SKY_Y = 570
    CAT_ENDING_TAIL_APEX_SOURCE_X = 230
    CAT_ENDING_TAIL_APEX_SOURCE_Y = 554
    ENDING_PLATE_CATCH_HEIGHT = 0.30

    def __init__(self):
        asset_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'assets'
        )
        font_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'assets', 'fonts'
        )
        self.cat_image = load_image(
            os.path.join(asset_dir, 'characters', 'cat.png')
        )
        self.plate_image = load_image(
            os.path.join(asset_dir, 'props', 'plate.png')
        )
        self.stick_image = load_image(
            os.path.join(asset_dir, 'props', 'stick.png')
        )
        self.selection_font = load_font(
            os.path.join(font_dir, 'Hakgyoansim Dunggeunmiso TTF R.ttf'),
            15
        )

        self.cat_frame_width = self.cat_image.w / self.CAT_COLUMNS
        self.cat_source_height = self.CAT_SOURCE_BOTTOM - self.CAT_SOURCE_TOP
        self.cat_row_height = self.cat_image.h / self.CAT_ROWS
        self.cat_height = (
            self.CAT_WIDTH * self.cat_source_height / self.cat_frame_width
        )
        self.plate_frame_width = self.plate_image.w / self.CAT_COLUMNS
        self.plate_source_height = self.PLATE_SOURCE_BOTTOM - self.PLATE_SOURCE_TOP
        self.plate_source_y = self.plate_image.h - self.PLATE_SOURCE_BOTTOM
        self.plate_height = (
            self.PLATE_WIDTH * self.plate_source_height / self.plate_frame_width
        )
        self.plate_palette_height = (
            self.PLATE_PALETTE_WIDTH
            * self.plate_source_height / self.plate_frame_width
        )
        self.stick_frame_width = self.stick_image.w / self.CAT_COLUMNS
        self.stick_source_height = self.STICK_SOURCE_BOTTOM - self.STICK_SOURCE_TOP
        self.stick_source_y = self.stick_image.h - self.STICK_SOURCE_BOTTOM
        self.stick_width = (
            self.STICK_SOURCE_WIDTH * self.STICK_HEIGHT / self.stick_source_height
        )
        self.stick_palette_width = (
            self.STICK_SOURCE_WIDTH
            * self.STICK_PALETTE_HEIGHT / self.stick_source_height
        )

        # 각 번호가 막대 하나와 그 위 접시 하나를 뜻한다.
        self.items = {
            'stick': [None] * self.MAX_SETS,
            'plate': [None] * self.MAX_SETS,
        }
        self.stick_slots = [None] * self.MAX_SETS
        self.stage_items = None
        self.phase = 'placing'
        self.drag_kind = None
        self.drag_index = None
        self.drag_from_palette = False
        self.drag_origin = None
        self.drag_offset_x = 0.0
        self.drag_offset_y = 0.0
        self.candidate_x = 0.0
        self.candidate_y = 0.0
        self.cat_frame = 0
        self.cat_frame_timer = 0.0
        self.waiting_elapsed = 0.0
        self.ending_elapsed = 0.0
        self.ending_frame = 0
        self.success_ending = False
        self.active_plate_indices = []
        self.plate_states = {}
        self.selected_index = None
        self.performance_elapsed = 0.0
        self.survived_count = 0
        self.star_rating = 0
        self.rewarded = False
        self.recent_message = ''
        self.recent_message_time = 0.0

    @property
    def ready_to_open(self):
        return any(
            stick is not None and plate is not None
            for stick, plate in zip(self.items['stick'], self.items['plate'])
        )

    def _dimensions(self, kind, palette=False):
        if kind == 'plate':
            if palette:
                return self.PLATE_PALETTE_WIDTH, self.plate_palette_height
            return self.PLATE_WIDTH, self.plate_height
        if palette:
            return self.stick_palette_width, self.STICK_PALETTE_HEIGHT
        return self.stick_width, self.STICK_HEIGHT

    def _palette_position(self, kind, index):
        x = self.PLATE_PALETTE_X if kind == 'plate' else self.STICK_PALETTE_X
        y = self.PLATE_PALETTE_Y if kind == 'plate' else self.STICK_PALETTE_Y
        return x + index * self.PALETTE_SPACING, y

    def _draw_cat(
        self, x, backstage=False, frame=None, row=0,
        width=None, feet_y=None, source_top=None
    ):
        if frame is None:
            frame = self.cat_frame
        if width is None:
            width = self.CAT_WIDTH
        if feet_y is None:
            feet_y = self.CAT_FOOT_Y
        if source_top is None:
            source_top = self.CAT_SOURCE_TOP
        frame %= self.CAT_COLUMNS
        source_x0 = round(frame * self.cat_frame_width)
        source_x1 = round((frame + 1) * self.cat_frame_width)
        source_height = self.CAT_SOURCE_BOTTOM - source_top
        source_y = round(
            self.cat_image.h
            - (row * self.cat_row_height + self.CAT_SOURCE_BOTTOM)
        )
        self.cat_image.clip_composite_draw(
            source_x0, source_y, source_x1 - source_x0,
            source_height, 0, 'h' if backstage else '', x,
            feet_y + width * source_height / self.cat_frame_width / 2,
            width,
            width * source_height / self.cat_frame_width
        )

    def _draw_item(self, kind, x, y, palette=False, frame_index=0):
        width, height = self._dimensions(kind, palette)
        if kind == 'plate':
            frame = int(frame_index) % self.CAT_COLUMNS
            source_x0 = round(frame * self.plate_frame_width)
            source_x1 = round((frame + 1) * self.plate_frame_width)
            self.plate_image.clip_draw(
                source_x0, self.plate_source_y, source_x1 - source_x0,
                self.plate_source_height, x, y, width, height
            )
        else:
            frame = int(frame_index) % self.CAT_COLUMNS
            self.stick_image.clip_draw(
                round(frame * self.stick_frame_width)
                + self.STICK_SOURCE_LEFT_BY_FRAME[frame],
                self.stick_source_y,
                self.STICK_SOURCE_WIDTH, self.stick_source_height,
                x, y, width, height
            )

    def _inside_stage(self, kind, x, y):
        width, height = self._dimensions(kind)
        return (
            self.STAGE_LEFT + width / 2 <= x <= self.STAGE_RIGHT - width / 2
            and self.STAGE_BOTTOM + height / 2 <= y
            <= self.STAGE_TOP - height / 2
        )

    def _stick_targets(self):
        # 화면의 세 영역에 별도로 판정 구간을 둬 손 사이 중앙을 머리로
        # 오인하지 않도록 X/Y 모두 좁은 스냅 범위를 사용한다.
        foot = self.CAT_FOOT_Y
        width = self.CAT_WIDTH
        cat_source_height = self.CAT_SOURCE_BOTTOM - self.CAT_SOURCE_TOP
        stick_visible_end_offset = (
            (self.STICK_SOURCE_TOP + self.STICK_SOURCE_BOTTOM) / 2
            - self.STICK_VISIBLE_BOTTOM_SOURCE_Y
        ) * self.STICK_HEIGHT / self.stick_source_height
        hand_y = (
            foot
            + (self.CAT_SOURCE_BOTTOM - self.CAT_LEFT_HAND_SOURCE_Y)
            * self.cat_height / cat_source_height
            - stick_visible_end_offset
            + self.HAND_STICK_RAISE
        )
        return {
            'left_hand': (
                self.CAT_BACKSTAGE_X - width * 0.31,
                hand_y + self._slot_lift('left_hand'),
            ),
            'right_hand': (
                self.CAT_BACKSTAGE_X + width * 0.31,
                hand_y + self._slot_lift('right_hand'),
            ),
            'head': (self.CAT_BACKSTAGE_X, foot + self.cat_height * 1.19),
        }

    def _slot_lift(self, slot):
        if slot == 'left_hand':
            return self.LEFT_HAND_LIFT_BY_FRAME[self.cat_frame]
        if slot == 'right_hand':
            return (
                self.RIGHT_HAND_LIFT_BY_FRAME[self.cat_frame]
                + self.RIGHT_HAND_EXTRA_HEIGHT
            )
        return 0

    def _plate_target(self, x, y):
        return x, y + self.STICK_HEIGHT * 0.43 + self.plate_height * 0.28

    def _animated_item_position(self, kind, index, item):
        slot = self.stick_slots[index]
        if slot == 'head':
            lift = self.HEAD_LIFT_BY_FRAME[self.cat_frame]
            return item['x'], item['y'] + lift
        if slot not in ('left_hand', 'right_hand'):
            return item['x'], item['y']
        lift = self._slot_lift(slot)
        return item['x'], item['y'] + lift

    def _resolve_stick_drop(self, x, y):
        for slot, (target_x, target_y) in self._stick_targets().items():
            if (abs(x - target_x) <= self.CAT_STICK_SNAP_X
                    and abs(y - target_y) <= self.CAT_STICK_SNAP_Y):
                # 저장 좌표는 기본 손 높이. 실제 손 높이 변화는 그릴 때 적용.
                return slot, target_x, target_y - self._slot_lift(slot)
        if self._inside_stage('stick', x, y):
            return None, x, y
        return None

    def _resolve_plate_drop(self, x, y):
        # 번호가 같은 막대에 종속시키지 않고, 접시 위치 주변의 아무 막대나 찾는다.
        candidates = [item for item in self.items['stick'] if item is not None]
        if not candidates:
            return None
        targets = []
        for index, item in enumerate(self.items['stick']):
            if item is None:
                continue
            slot = self.stick_slots[index]
            lift = (
                self._slot_lift(slot)
                if slot in ('left_hand', 'right_hand')
                else self.HEAD_LIFT_BY_FRAME[self.cat_frame]
                if slot == 'head'
                else 0
            )
            base_target = self._plate_target(item['x'], item['y'])
            targets.append((base_target[0], base_target[1] + lift))
        target = min(targets, key=lambda point: (x - point[0]) ** 2 + (y - point[1]) ** 2)
        if abs(x - target[0]) <= self.PLATE_SNAP_X and abs(y - target[1]) <= self.PLATE_SNAP_Y:
            return target
        return None

    def _palette_hit(self, kind, index, x, y):
        px, py = self._palette_position(kind, index)
        width, height = self._dimensions(kind, palette=True)
        return abs(x - px) <= width / 2 + 10 and abs(y - py) <= height / 2 + 10

    def handle_preparation_event(self, event):
        if self.phase != 'placing':
            return False
        if event.type == SDL_KEYDOWN:
            if event.key in (SDLK_RETURN, SDLK_KP_ENTER) and self.ready_to_open:
                self.stage_items = {
                    kind: [
                        None if item is None else {
                            'x': self.SCREEN_WIDTH - item['x'], 'y': item['y']
                        }
                        for item in items
                    ]
                    for kind, items in self.items.items()
                }
                self.phase = 'opening'
                return True
            return False

        if event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT:
            x, y = event.x, 720 - event.y
            # 놓인 접시/막대를 먼저 집어 다시 옮길 수 있게 한다.
            for kind in ('plate', 'stick'):
                for index in range(self.MAX_SETS):
                    item = self.items[kind][index]
                    if item is None:
                        continue
                    w, h = self._dimensions(kind)
                    draw_x, draw_y = self._animated_item_position(kind, index, item)
                    if abs(x - draw_x) <= w / 2 + 7 and abs(y - draw_y) <= h / 2 + 7:
                        self.drag_kind, self.drag_index = kind, index
                        self.drag_from_palette = False
                        self.drag_origin = (item['x'], item['y'], self.stick_slots[index])
                        self.drag_offset_x, self.drag_offset_y = draw_x - x, draw_y - y
                        return False
            for kind in ('plate', 'stick'):
                for index in range(self.MAX_SETS):
                    if self.items[kind][index] is not None:
                        continue
                    if self._palette_hit(kind, index, x, y):
                        self.drag_kind, self.drag_index = kind, index
                        self.drag_from_palette = True
                        self.drag_origin = None
                        px, py = self._palette_position(kind, index)
                        self.drag_offset_x, self.drag_offset_y = px - x, py - y
                        self.candidate_x, self.candidate_y = px, py
                        return False

        elif event.type == SDL_MOUSEMOTION and self.drag_kind is not None:
            self.candidate_x = event.x + self.drag_offset_x
            self.candidate_y = 720 - event.y + self.drag_offset_y
            if self.drag_kind == 'plate':
                pos = self._resolve_plate_drop(self.candidate_x, self.candidate_y)
                if pos:
                    self.candidate_x, self.candidate_y = pos

        elif event.type == SDL_MOUSEBUTTONUP and self.drag_kind is not None:
            if event.button != SDL_BUTTON_LEFT:
                return False
            placed = False
            x = event.x + self.drag_offset_x
            y = 720 - event.y + self.drag_offset_y
            kind, index = self.drag_kind, self.drag_index
            if self._palette_hit(kind, index, x, y) and not self.drag_from_palette:
                self.items[kind][index] = None
                if kind == 'stick':
                    self.items['plate'][index] = None
                    self.stick_slots[index] = None
            elif kind == 'stick':
                pos = self._resolve_stick_drop(x, y)
                if pos:
                    placed = True
                    self.stick_slots[index] = pos[0]
                    self.items[kind][index] = {'x': pos[1], 'y': pos[2]}
                    if self.items['plate'][index] is not None:
                        px, py = self._plate_target(
                            self.items['stick'][index]['x'],
                            self.items['stick'][index]['y'],
                        )
                        self.items['plate'][index] = {'x': px, 'y': py}
                elif not self.drag_from_palette:
                    self.items[kind][index] = {'x': self.drag_origin[0], 'y': self.drag_origin[1]}
                    self.stick_slots[index] = self.drag_origin[2]
            else:
                pos = self._resolve_plate_drop(x, y)
                if pos:
                    placed = True
                    # 막대 번호와 관계없이, 목표 위치에 해당하는 막대 칸에 접시를 저장.
                    stick_index = min(
                        (i for i, stick in enumerate(self.items['stick']) if stick is not None),
                        key=lambda i: (self.items['stick'][i]['x'] - pos[0]) ** 2
                                     + (self._plate_target(
                                         self.items['stick'][i]['x'],
                                         self.items['stick'][i]['y'],
                                     )[1] + self._slot_lift(self.stick_slots[i]) - pos[1]) ** 2,
                    )
                    self.items['plate'][stick_index] = {
                        'x': pos[0],
                        'y': pos[1] - self._slot_lift(self.stick_slots[stick_index]),
                    }
                    if stick_index != index:
                        self.items['plate'][index] = None
                elif not self.drag_from_palette:
                    self.items[kind][index] = {'x': self.drag_origin[0], 'y': self.drag_origin[1]}
            self.drag_kind = self.drag_index = None
            self.drag_from_palette = False
            self.drag_origin = None
            self.drag_offset_x = self.drag_offset_y = 0.0
            return placed
        return False

    def update_preparation(self, dt):
        self._update_cat_animation(dt)

    def begin_stage(self):
        if self.phase == 'opening':
            self.phase = 'waiting'
            self.waiting_elapsed = 0.0
        elif self.phase == 'waiting':
            self._start_performance()

    def _start_performance(self):
        self.phase = 'playing'
        self.performance_elapsed = 0.0
        self.recent_message = ''
        self.recent_message_time = 0.0
        self.survived_count = 0
        self.star_rating = 0
        self.rewarded = False
        self.active_plate_indices = [
            i for i, (stick, plate) in enumerate(
                zip(self.stage_items['stick'], self.stage_items['plate'])
            )
            if stick is not None and plate is not None
        ]
        self.active_plate_indices.sort(
            key=lambda i: self.stage_items['stick'][i]['x']
        )
        self.plate_states = {}
        for order, index in enumerate(self.active_plate_indices):
            self.plate_states[index] = {
                'speed': 1.0,
                'frame_progress': order * self.CAT_COLUMNS / self.MAX_SETS,
                'sprite_frame': int(
                    order * self.CAT_COLUMNS / self.MAX_SETS
                ) % self.CAT_COLUMNS,
                'decay': self.PLATE_DECAY_RATES[order],
                'cooldown': 0.0,
                'fallen': False,
                'fall_elapsed': 0.0,
                'fall_direction': 0,
            }
        self.selected_index = (
            self.active_plate_indices[0]
            if self.active_plate_indices else None
        )

    def handle_performance_event(self, event, game_ui=None):
        if self.phase != 'playing' or event.type != SDL_KEYDOWN:
            return
        if not self.active_plate_indices:
            return

        available = [
            index for index in self.active_plate_indices
            if not self.plate_states[index]['fallen']
        ]
        if not available:
            return

        selection = {
            SDLK_LEFT: 0,
            SDLK_UP: 1,
            SDLK_RIGHT: 2,
        }
        if event.key in selection:
            order = min(selection[event.key], len(available) - 1)
            self.selected_index = available[order]
            return
        if event.key != SDLK_SPACE or self.selected_index is None:
            return

        state = self.plate_states[self.selected_index]
        if state['fallen'] or state['cooldown'] > 0.0:
            return
        if state['speed'] <= self.PLATE_WARNING_SPEED and game_ui is not None:
            game_ui.add_boredom(-self.PLATE_WOBBLE_SPIN_BONUS)
        if state['speed'] <= self.PLATE_RESCUE_SPEED:
            state['speed'] = min(1.0, state['speed'] + self.PLATE_RESCUE_BOOST)
            self.recent_message = '좋아! 접시를 다시 살렸어!'
        elif state['speed'] <= self.PLATE_WARNING_SPEED:
            state['speed'] = min(1.0, state['speed'] + self.PLATE_WARNING_BOOST)
            self.recent_message = '아슬아슬했어! 회전을 보탰어!'
        else:
            state['speed'] = min(1.0, state['speed'] + self.PLATE_EARLY_BOOST)
            self.recent_message = '아직 괜찮아. 기울 때 돌려줘!'
        state['cooldown'] = self.PLATE_SPIN_COOLDOWN
        self.recent_message_time = 1.0
        return True

    def update_stage(self, dt, game_ui=None):
        if self.phase in ('opening', 'playing', 'waiting'):
            self._update_cat_animation(dt)
        if self.phase == 'waiting':
            self.waiting_elapsed += dt
        if self.phase == 'playing':
            self._update_performance(dt, game_ui)
        elif self.phase == 'ending':
            self._update_success_ending(dt)
        elif self.phase == 'result':
            for state in self.plate_states.values():
                if state['fallen']:
                    state['fall_elapsed'] = min(1.1, state['fall_elapsed'] + dt)

    def _update_performance(self, dt, game_ui):
        self.performance_elapsed += dt
        self.recent_message_time = max(0.0, self.recent_message_time - dt)
        if self.recent_message_time == 0.0:
            self.recent_message = ''

        for index in self.active_plate_indices:
            state = self.plate_states[index]
            if state['fallen']:
                state['fall_elapsed'] += dt
                continue
            state['cooldown'] = max(0.0, state['cooldown'] - dt)
            difficulty = 1.0 + 0.90 * (
                self.performance_elapsed / self.PERFORMANCE_DURATION
            )
            state['speed'] = max(
                0.0,
                state['speed'] - state['decay'] * difficulty * dt,
            )
            state['frame_progress'] += (
                self.PLATE_FRAME_ADVANCE_RATE * state['speed'] * dt
            )
            state['sprite_frame'] = (
                int(state['frame_progress'])
                % self.CAT_COLUMNS
            )
            if state['speed'] <= 0.0:
                state['fallen'] = True
                state['fall_elapsed'] = 0.0
                sway = math.sin(
                    self.performance_elapsed * self.PLATE_SIDE_SWAY_RATE
                    + index * 2.1
                )
                state['fall_direction'] = 1 if sway >= 0.0 else -1
                if game_ui is not None:
                    game_ui.apply_failure_penalty()

        alive_count = sum(
            not self.plate_states[index]['fallen']
            for index in self.active_plate_indices
        )
        if self.selected_index is not None and self.plate_states[
            self.selected_index
        ]['fallen'] and alive_count:
            self.selected_index = next(
                index for index in self.active_plate_indices
                if not self.plate_states[index]['fallen']
            )
        if self.performance_elapsed >= self.PERFORMANCE_DURATION or alive_count == 0:
            self._finish_performance(game_ui)

    def _finish_performance(self, game_ui):
        self.survived_count = sum(
            not self.plate_states[index]['fallen']
            for index in self.active_plate_indices
        )
        self.star_rating = self.survived_count
        if game_ui is not None and not self.rewarded:
            game_ui.record_performance_stars(self.star_rating)
            self.rewarded = True
        if self.survived_count:
            self.phase = 'ending'
            self.success_ending = True
            self.ending_elapsed = 0.0
            self.ending_frame = 0
        else:
            self.phase = 'result'

    def _update_success_ending(self, dt):
        self.ending_elapsed += dt
        self.ending_frame = min(
            self.CAT_COLUMNS - 1,
            int(self.ending_elapsed / self.SUCCESS_ENDING_FRAME_INTERVAL),
        )
        if self.ending_elapsed >= (
            self.SUCCESS_ENDING_FRAME_INTERVAL * self.CAT_COLUMNS
        ):
            self.ending_frame = self.CAT_COLUMNS - 1
            self.phase = 'result'

    def _success_ending_item_position(self, kind, index, item):
        start_x, start_y = self._animated_item_position(kind, index, item)
        throw_start = (
            self.SUCCESS_ENDING_THROW_FRAME
            * self.SUCCESS_ENDING_FRAME_INTERVAL
        )
        catch_start = (
            self.SUCCESS_ENDING_CATCH_FRAME
            * self.SUCCESS_ENDING_FRAME_INTERVAL
        )
        if self.ending_elapsed < throw_start:
            return start_x, start_y

        if kind == 'stick':
            catch_x = self.CAT_BACKSTAGE_X + (
                self.CAT_ENDING_TAIL_APEX_SOURCE_X
                - self.cat_frame_width / 2
            ) * self.CAT_WIDTH / self.cat_frame_width
            catch_x -= self.CAT_WIDTH * 0.025
            tail_y_in_row = (
                self.CAT_ENDING_TAIL_APEX_SOURCE_Y - self.cat_row_height
            )
            stick_bottom_offset = (
                (self.STICK_SOURCE_TOP + self.STICK_SOURCE_BOTTOM) / 2
                - self.STICK_SOURCE_BOTTOM
            ) * self.STICK_HEIGHT / self.stick_source_height
            catch_y = (
                self.CAT_FOOT_Y
                + (self.CAT_SOURCE_BOTTOM - tail_y_in_row)
                * self.cat_height
                / self.cat_source_height
                - stick_bottom_offset
                - self.cat_height * 0.10
            )
        else:
            catch_x = self.CAT_BACKSTAGE_X
            catch_y = (
                self.CAT_FOOT_Y
                + self.cat_height * self.ENDING_PLATE_CATCH_HEIGHT
            )
        if self.ending_elapsed < catch_start:
            progress = min(
                1.0,
                (self.ending_elapsed - throw_start)
                / (catch_start - throw_start),
            )
            eased = progress * progress * (3.0 - 2.0 * progress)
            x = start_x + (catch_x - start_x) * eased
            y = start_y + (self.SUCCESS_ENDING_SKY_Y - start_y) * eased
            y += math.sin(progress * math.pi) * 75.0
            return x, y

        catch_duration = (
            self.CAT_COLUMNS - self.SUCCESS_ENDING_CATCH_FRAME
        ) * self.SUCCESS_ENDING_FRAME_INTERVAL
        progress = min(
            1.0,
            (self.ending_elapsed - catch_start) / catch_duration,
        )
        eased = progress * progress * (3.0 - 2.0 * progress)
        x = catch_x
        y = self.SUCCESS_ENDING_SKY_Y + (catch_y - self.SUCCESS_ENDING_SKY_Y) * eased
        return x, y

    def _update_cat_animation(self, dt):
        self.cat_frame_timer += dt
        while self.cat_frame_timer >= self.CAT_FRAME_INTERVAL:
            self.cat_frame_timer -= self.CAT_FRAME_INTERVAL
            self.cat_frame = (self.cat_frame + 1) % self.CAT_COLUMNS

    def draw_preparation(self):
        self._draw_cat(self.CAT_BACKSTAGE_X, backstage=True)
        for kind in ('stick', 'plate'):
            for index, item in enumerate(self.items[kind]):
                if item is not None and not (self.drag_kind == kind and self.drag_index == index):
                    x, y = self._animated_item_position(kind, index, item)
                    self._draw_item(kind, x, y)
        for kind in ('plate', 'stick'):
            for index in range(self.MAX_SETS):
                if self.items[kind][index] is not None:
                    continue
                if self.drag_kind == kind and self.drag_index == index and self.drag_from_palette:
                    continue
                px, py = self._palette_position(kind, index)
                self._draw_item(kind, px, py, palette=True)
        if self.drag_kind is not None:
            self._draw_item(self.drag_kind, self.candidate_x, self.candidate_y)

    def draw_stage(self):
        cat_x = self.SCREEN_WIDTH - self.CAT_BACKSTAGE_X
        if self.phase == 'ending':
            self._draw_cat(
                cat_x, frame=self.ending_frame, row=1,
                source_top=(
                    self.SUCCESS_ENDING_SOURCE_TOP
                    if self.ending_frame == self.SUCCESS_ENDING_JUMP_FRAME
                    else self.CAT_SOURCE_TOP
                )
            )
        elif self.phase == 'result' and self.success_ending:
            self._draw_cat(
                cat_x, frame=self.CAT_COLUMNS - 1, row=1
            )
        else:
            self._draw_cat(cat_x, row=0)
        if self.stage_items is None:
            return
        for index, item in enumerate(self.stage_items['stick']):
            if item is not None:
                if self.phase == 'ending' or self.success_ending:
                    x, y = self._success_ending_item_position(
                        'stick', index, item
                    )
                else:
                    x, y = self._animated_item_position(
                        'stick', index, item
                    )
                frame = 0
                if self.phase == 'waiting':
                    frame = int(
                        self.waiting_elapsed * self.PLATE_FRAME_ADVANCE_RATE
                        + index * self.CAT_COLUMNS / self.MAX_SETS
                    ) % self.CAT_COLUMNS
                elif self.phase in ('playing', 'result', 'ending'):
                    state = self.plate_states.get(index)
                    if state is not None and not state['fallen']:
                        frame = state['sprite_frame']
                self._draw_item('stick', x, y, frame_index=frame)

        for index, item in enumerate(self.stage_items['plate']):
            if item is None:
                continue
            if self.phase == 'ending' or self.success_ending:
                x, y = self._success_ending_item_position(
                    'plate', index, item
                )
            else:
                x, y = self._animated_item_position('plate', index, item)
            frame = 0
            if self.phase == 'waiting':
                frame = int(
                    self.waiting_elapsed * self.PLATE_FRAME_ADVANCE_RATE
                    + index * self.CAT_COLUMNS / self.MAX_SETS
                ) % self.CAT_COLUMNS
                self._draw_item('plate', x, y, frame_index=frame)
                continue
            if self.phase == 'ending' or (
                self.phase == 'result' and self.success_ending
            ):
                state = self.plate_states.get(index)
                if state is not None:
                    frame = state['sprite_frame']
                self._draw_item('plate', x, y, frame_index=frame)
                continue
            if self.phase in ('playing', 'result') and index in self.plate_states:
                state = self.plate_states[index]
                speed = state['speed']
                danger = max(
                    0.0,
                    min(1.0, (self.PLATE_WARNING_SPEED - speed)
                        / self.PLATE_WARNING_SPEED),
                )
                frame = state['sprite_frame']
                sway = math.sin(
                    self.performance_elapsed * self.PLATE_SIDE_SWAY_RATE
                    + index * 2.1
                )
                x += sway * danger * self.PLATE_MAX_SIDE_SWAY
                y -= abs(sway) * danger * 3.0
                if danger > 0.12 and abs(sway) >= 1.0 - danger:
                    frame = (
                        self.PLATE_TILT_RIGHT_FRAME
                        if sway > 0
                        else self.PLATE_TILT_LEFT_FRAME
                    )
                if state['fallen']:
                    fall_time = state['fall_elapsed']
                    y -= min(180.0, 150.0 * fall_time + 180.0 * fall_time ** 2)
                    x += state['fall_direction'] * (
                        25.0 * fall_time + 90.0 * fall_time ** 2
                    )
                    if fall_time > 1.0:
                        continue

            self._draw_item('plate', x, y, frame_index=frame)
            if self.phase == 'playing' and index == self.selected_index:
                self.selection_font.draw(
                    x, y + self.plate_height * 0.7, '선택', (104, 58, 39)
                )
