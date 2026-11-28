from pico2d import *
import os


class CatPerformance:
    SCREEN_WIDTH = 1280
    CAT_COLUMNS = 8
    CAT_BACKSTAGE_X = 640
    CAT_FOOT_Y = 260
    CAT_WIDTH = 130
    CAT_SOURCE_TOP = 40
    CAT_SOURCE_BOTTOM = 321
    CAT_FRAME_INTERVAL = 0.16

    # 무대 뒤에서 고양이의 손/머리 위에 얹혀 보이도록 소품 비율을 축소.
    PLATE_WIDTH = 92
    PLATE_SOURCE_TOP = 272
    PLATE_SOURCE_BOTTOM = 461
    PLATE_PALETTE_X = 120
    PLATE_PALETTE_Y = 112
    PLATE_PALETTE_WIDTH = 82

    STICK_HEIGHT = 142
    STICK_SOURCE_TOP = 126
    STICK_SOURCE_BOTTOM = 591
    STICK_SOURCE_LEFT_IN_FRAME = 112
    STICK_SOURCE_WIDTH = 72
    STICK_PALETTE_X = 270
    STICK_PALETTE_Y = 135
    STICK_PALETTE_HEIGHT = 165

    STAGE_LEFT = 180
    STAGE_RIGHT = 1100
    STAGE_BOTTOM = 80
    STAGE_TOP = 680
    CAT_STICK_SNAP_X = 72
    CAT_STICK_SNAP_Y = 76
    PLATE_SNAP_X = 70
    PLATE_SNAP_Y = 72

    def __init__(self):
        asset_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 'assets'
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

        self.cat_frame_width = self.cat_image.w / self.CAT_COLUMNS
        self.cat_source_height = self.CAT_SOURCE_BOTTOM - self.CAT_SOURCE_TOP
        self.cat_source_y = self.cat_image.h - self.CAT_SOURCE_BOTTOM
        self.cat_height = (
            self.CAT_WIDTH * self.cat_source_height / self.cat_frame_width
        )

        self.plate_frame_width = self.plate_image.w / self.CAT_COLUMNS
        self.plate_source_height = (
            self.PLATE_SOURCE_BOTTOM - self.PLATE_SOURCE_TOP
        )
        self.plate_source_y = self.plate_image.h - self.PLATE_SOURCE_BOTTOM
        self.plate_height = (
            self.PLATE_WIDTH
            * self.plate_source_height
            / self.plate_frame_width
        )
        self.plate_palette_height = (
            self.PLATE_PALETTE_WIDTH
            * self.plate_source_height
            / self.plate_frame_width
        )

        self.stick_frame_width = self.stick_image.w / self.CAT_COLUMNS
        self.stick_source_height = (
            self.STICK_SOURCE_BOTTOM - self.STICK_SOURCE_TOP
        )
        self.stick_source_y = self.stick_image.h - self.STICK_SOURCE_BOTTOM
        self.stick_width = (
            self.STICK_SOURCE_WIDTH
            * self.STICK_HEIGHT
            / self.stick_source_height
        )
        self.stick_palette_width = (
            self.STICK_SOURCE_WIDTH
            * self.STICK_PALETTE_HEIGHT
            / self.stick_source_height
        )

        self.phase = 'placing'
        self.items = {'plate': None, 'stick': None}
        self.stick_slot = None
        self.stage_items = None
        self.drag_kind = None
        self.drag_from_palette = False
        self.drag_origin = None
        self.drag_offset_x = 0.0
        self.drag_offset_y = 0.0
        self.candidate_x = 0.0
        self.candidate_y = 0.0
        self.cat_frame = 0
        self.cat_frame_timer = 0.0

    @property
    def ready_to_open(self):
        return all(self.items[name] is not None for name in ('plate', 'stick'))

    def _dimensions(self, kind, palette=False):
        if kind == 'plate':
            if palette:
                return self.PLATE_PALETTE_WIDTH, self.plate_palette_height
            return self.PLATE_WIDTH, self.plate_height
        if palette:
            return self.stick_palette_width, self.STICK_PALETTE_HEIGHT
        return self.stick_width, self.STICK_HEIGHT

    def _palette_position(self, kind):
        if kind == 'plate':
            return self.PLATE_PALETTE_X, self.PLATE_PALETTE_Y
        return self.STICK_PALETTE_X, self.STICK_PALETTE_Y

    def _draw_cat(self, x, backstage=False):
        source_x0 = round(self.cat_frame * self.cat_frame_width)
        source_x1 = round((self.cat_frame + 1) * self.cat_frame_width)
        self.cat_image.clip_composite_draw(
            source_x0,
            self.cat_source_y,
            source_x1 - source_x0,
            self.cat_source_height,
            0,
            'h' if backstage else '',
            x,
            self.CAT_FOOT_Y + self.cat_height / 2,
            self.CAT_WIDTH,
            self.cat_height
        )

    def _draw_plate(self, x, y, palette=False):
        width, height = self._dimensions('plate', palette)
        frame_width = self.plate_frame_width
        self.plate_image.clip_draw(
            0,
            self.plate_source_y,
            round(frame_width),
            self.plate_source_height,
            x,
            y,
            width,
            height
        )

    def _draw_stick(self, x, y, palette=False):
        width, height = self._dimensions('stick', palette)
        self.stick_image.clip_draw(
            self.STICK_SOURCE_LEFT_IN_FRAME,
            self.stick_source_y,
            self.STICK_SOURCE_WIDTH,
            self.stick_source_height,
            x,
            y,
            width,
            height
        )

    def _draw_item(self, kind, x, y, palette=False):
        if kind == 'plate':
            self._draw_plate(x, y, palette)
        else:
            self._draw_stick(x, y, palette)

    def _inside_stage(self, kind, x, y):
        width, height = self._dimensions(kind)
        max_y = self.STAGE_TOP - height / 2
        if kind == 'stick':
            max_y = min(
                max_y,
                self.STAGE_TOP
                - self.STICK_HEIGHT / 2
                - self.plate_height
            )
        return (
            self.STAGE_LEFT + width / 2 <= x <= self.STAGE_RIGHT - width / 2
            and self.STAGE_BOTTOM + height / 2 <= y
            <= max_y
        )

    def _stick_target(self):
        # 좌표는 고양이 발 위치 기준. 고양이 스프라이트 프레임에 맞춘
        # 왼손, 오른손, 머리의 세 배치 지점.
        return {
            'left_hand': (
                self.CAT_BACKSTAGE_X - self.CAT_WIDTH * 0.27,
                self.CAT_FOOT_Y + self.cat_height * 0.70,
            ),
            'right_hand': (
                self.CAT_BACKSTAGE_X + self.CAT_WIDTH * 0.27,
                self.CAT_FOOT_Y + self.cat_height * 0.70,
            ),
            'head': (
                self.CAT_BACKSTAGE_X,
                self.CAT_FOOT_Y + self.cat_height * 0.98,
            ),
        }

    def _plate_target(self):
        stick = self.items['stick']
        if stick is None:
            return None
        return (
            stick['x'],
            stick['y'] + self.STICK_HEIGHT * 0.43 + self.plate_height * 0.28
        )

    def _resolve_stick_drop(self, x, y):
        for slot, (target_x, target_y) in self._stick_target().items():
            if (
                abs(x - target_x) <= self.CAT_STICK_SNAP_X
                and abs(y - target_y) <= self.CAT_STICK_SNAP_Y
            ):
                return slot, target_x, target_y
        if self._inside_stage('stick', x, y):
            return None, x, y
        return None

    def _resolve_plate_drop(self, x, y):
        target = self._plate_target()
        if target is None:
            return None
        if (
            abs(x - target[0]) <= self.PLATE_SNAP_X
            and abs(y - target[1]) <= self.PLATE_SNAP_Y
        ):
            return target
        return None

    def _inside_palette(self, kind, x, y):
        palette_x, palette_y = self._palette_position(kind)
        width, height = self._dimensions(kind, palette=True)
        return (
            abs(x - palette_x) <= width / 2 + 10
            and abs(y - palette_y) <= height / 2 + 10
        )

    def handle_preparation_event(self, event):
        if self.phase != 'placing':
            return False

        if event.type == SDL_KEYDOWN:
            if event.key in (SDLK_RETURN, SDLK_KP_ENTER) and self.ready_to_open:
                # 무대 뒤에서 정한 X 위치를 관객석 시점에 맞게 반전한다.
                self.stage_items = {
                    name: {
                        'x': self.SCREEN_WIDTH - item['x'],
                        'y': item['y'],
                    }
                    for name, item in self.items.items()
                }
                self.phase = 'opening'
                return True
            return False

        if event.type == SDL_MOUSEBUTTONDOWN:
            if event.button != SDL_BUTTON_LEFT:
                return False
            x = event.x
            y = 720 - event.y

            for kind in ('plate', 'stick'):
                item = self.items[kind]
                if item is None:
                    continue
                width, height = self._dimensions(kind)
                if (
                    abs(x - item['x']) <= width / 2 + 8
                    and abs(y - item['y']) <= height / 2 + 8
                ):
                    self.drag_kind = kind
                    self.drag_from_palette = False
                    self.drag_origin = (item['x'], item['y'])
                    self.candidate_x = item['x']
                    self.candidate_y = item['y']
                    self.drag_offset_x = item['x'] - x
                    self.drag_offset_y = item['y'] - y
                    return False

            for kind in ('plate', 'stick'):
                if (
                    self.items[kind] is None
                    and (kind != 'plate' or self.items['stick'] is not None)
                    and self._inside_palette(kind, x, y)
                ):
                    self.drag_kind = kind
                    self.drag_from_palette = True
                    self.drag_origin = None
                    palette_x, palette_y = self._palette_position(kind)
                    self.drag_offset_x = palette_x - x
                    self.drag_offset_y = palette_y - y
                    self.candidate_x = palette_x
                    self.candidate_y = palette_y
                    return False

        elif event.type == SDL_MOUSEMOTION and self.drag_kind:
            self.candidate_x = event.x + self.drag_offset_x
            self.candidate_y = 720 - event.y + self.drag_offset_y
            if self.drag_kind == 'plate':
                snapped = self._resolve_plate_drop(
                    self.candidate_x,
                    self.candidate_y
                )
                if snapped is not None:
                    self.candidate_x, self.candidate_y = snapped

        elif event.type == SDL_MOUSEBUTTONUP and self.drag_kind:
            if event.button != SDL_BUTTON_LEFT:
                return False
            x = event.x + self.drag_offset_x
            y = 720 - event.y + self.drag_offset_y
            kind = self.drag_kind

            if self._inside_palette(kind, x, y) and not self.drag_from_palette:
                self.items[kind] = None
                if kind == 'stick':
                    self.items['plate'] = None
                    self.stick_slot = None
            elif kind == 'stick':
                position = self._resolve_stick_drop(x, y)
                if position is not None:
                    self.stick_slot = position[0]
                    self.items[kind] = {
                        'x': position[1], 'y': position[2]
                    }
                    if self.items['plate'] is not None:
                        plate_target = self._plate_target()
                        self.items['plate'] = {
                            'x': plate_target[0],
                            'y': plate_target[1],
                        }
                elif not self.drag_from_palette:
                    self.stick_slot = self.drag_origin[2] if len(self.drag_origin) > 2 else None
                    self.items[kind] = {
                        'x': self.drag_origin[0],
                        'y': self.drag_origin[1],
                    }
            elif kind == 'plate':
                position = self._resolve_plate_drop(x, y)
                if position is not None:
                    self.items[kind] = {'x': position[0], 'y': position[1]}
                elif not self.drag_from_palette:
                    self.items[kind] = {
                        'x': self.drag_origin[0],
                        'y': self.drag_origin[1],
                    }
            elif not self.drag_from_palette:
                self.items[kind] = {
                    'x': self.drag_origin[0],
                    'y': self.drag_origin[1],
                }

            self.drag_kind = None
            self.drag_from_palette = False
            self.drag_origin = None
            self.drag_offset_x = 0.0
            self.drag_offset_y = 0.0

        return False

    def update_preparation(self, dt):
        self._update_cat_animation(dt)

    def begin_stage(self):
        if self.phase == 'opening':
            self.phase = 'ready'

    def update_stage(self, dt):
        if self.phase in ('opening', 'ready'):
            self._update_cat_animation(dt)

    def _update_cat_animation(self, dt):
        self.cat_frame_timer += dt
        while self.cat_frame_timer >= self.CAT_FRAME_INTERVAL:
            self.cat_frame_timer -= self.CAT_FRAME_INTERVAL
            self.cat_frame = (self.cat_frame + 1) % self.CAT_COLUMNS

    def draw_preparation(self):
        self._draw_cat(self.CAT_BACKSTAGE_X, backstage=True)

        for kind in ('stick', 'plate'):
            item = self.items[kind]
            if item is not None and not (
                self.drag_kind == kind and not self.drag_from_palette
            ):
                self._draw_item(kind, item['x'], item['y'])

        for kind in ('plate', 'stick'):
            item = self.items[kind]
            if item is not None and self.drag_kind == kind:
                continue
            if (
                item is None
                and (kind != 'plate' or self.items['stick'] is not None)
                and not (
                    self.drag_kind == kind and self.drag_from_palette
                )
            ):
                x, y = self._palette_position(kind)
                self._draw_item(kind, x, y, palette=True)

        if self.drag_kind:
            self._draw_item(
                self.drag_kind,
                self.candidate_x,
                self.candidate_y
            )

    def draw_stage(self):
        cat_x = self.SCREEN_WIDTH - self.CAT_BACKSTAGE_X
        self._draw_cat(cat_x)
        if self.stage_items is None:
            return
        for kind in ('stick', 'plate'):
            item = self.stage_items[kind]
            self._draw_item(kind, item['x'], item['y'])
