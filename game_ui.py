
from pico2d import *
import os
import math


class GameUI:
    PREPARATION_DRAIN_PER_SECOND = 1.0
    BOREDOM_PER_STAR = 15.0
    FAILURE_PENALTY = 20.0
    GAUGE_SHAKE_THRESHOLD = 8.0
    GAUGE_SHAKE_DURATION = 0.45
    GAUGE_SHAKE_AMPLITUDE = 7.0

    def __init__(self):
        base = os.path.dirname(os.path.abspath(__file__))
        ui_dir = os.path.join(base, 'assets', 'ui')
        font_dir = os.path.join(base, 'assets', 'fonts')

        self.title_image = load_image(
            os.path.join(ui_dir, 'performance_title.png')
        )
        self.gauge_frame = load_image(
            os.path.join(ui_dir, 'boredom_gauge_frame.png')
        )
        self.gauge_fill = load_image(
            os.path.join(ui_dir, 'boredom_gauge_fill.png')
        )
        self.star_empty = load_image(
            os.path.join(ui_dir, 'star2_empty.png')
        )
        self.star_fill = load_image(
            os.path.join(ui_dir, 'star2_fill.png')
        )

        self.font = load_font(
            os.path.join(font_dir, '[KIM]WILDgag-BOLD.ttf'),
            15
        )
        self.gauge_font = load_font(
            os.path.join(font_dir, 'Hakgyoansim Dunggeunmiso TTF B.ttf'),
            15
        )
        self.caption_font = load_font(
            os.path.join(font_dir, '[KIM]WILDgag-BOLD.ttf'),
            11
        )

        # 공연명: 기존에 줄인 크기 유지
        self.title_x = 160
        self.title_y = 670
        self.title_width = 240
        self.title_height = 80

        # 지루함 게이지
        self.gauge_x = 1055
        self.gauge_y = 653
        self.gauge_width = 390
        self.gauge_height = 130

        # 게이지 프레임 내부의 실제 막대 영역
        self.fill_left = 0.105
        self.fill_right = 0.93
        self.fill_height = 70

        # 만족도 별
        self.star_center_x = (
            self.gauge_x
            - self.gauge_width / 2
            + self.gauge_width * 0.25
            + 8
        )
        self.star_y = self.gauge_y + self.gauge_height / 2 - 30
        self.star_size = 40
        self.star_gap = 33

        self.performance_name = '강아지의 링 통과'
        self.boredom = 100.0
        self.stars = 0
        self.total_stars = 0
        self.game_over = False
        self.gauge_shake_elapsed = 0.0

    def reset(self):
        self.boredom = 100.0
        self.stars = 0
        self.total_stars = 0
        self.game_over = False
        self.gauge_shake_elapsed = 0.0

    def begin_performance(self):
        self.stars = 0

    def add_boredom(self, amount):
        if self.game_over and amount > 0:
            return
        if amount <= -self.GAUGE_SHAKE_THRESHOLD:
            self.gauge_shake_elapsed = self.GAUGE_SHAKE_DURATION
        self.boredom = min(100.0, max(0.0, self.boredom + amount))
        if amount < 0 and self.boredom <= 0.0:
            self.game_over = True

    def apply_failure_penalty(self):
        self.add_boredom(-self.FAILURE_PENALTY)

    def drain_continuously(self, dt):
        self.add_boredom(-self.PREPARATION_DRAIN_PER_SECOND * dt)

    def update(self, dt):
        self.gauge_shake_elapsed = max(0.0, self.gauge_shake_elapsed - dt)

    def _gauge_shake_offset(self):
        if self.gauge_shake_elapsed <= 0.0:
            return 0.0
        fade = self.gauge_shake_elapsed / self.GAUGE_SHAKE_DURATION
        oscillation = math.sin(
            (self.GAUGE_SHAKE_DURATION - self.gauge_shake_elapsed) * 55.0
        )
        return oscillation * self.GAUGE_SHAKE_AMPLITUDE * fade

    def drain_during_preparation(self, dt):
        # 기존 상태별 호출부와의 호환성을 유지한다.
        self.drain_continuously(dt)

    def record_performance_stars(self, count):
        count = max(0, min(3, int(count)))
        self.stars = count
        self.total_stars += count
        self.add_boredom(count * self.BOREDOM_PER_STAR)

    def reward_success(self):
        if self.stars < 3:
            self.stars += 1
            self.total_stars += 1
            self.add_boredom(self.BOREDOM_PER_STAR)

    def is_failed(self):
        return self.game_over

    def draw_title(self, name=None, chapter=None, subtitle=None):
        is_tutorial = name is not None and chapter is None

        if name is None:
            name = self.performance_name

        self.title_image.draw(
            self.title_x,
            self.title_y,
            self.title_width,
            self.title_height
        )

        text_x = self.title_x - 68
        text_y = self.title_y - 5

        self.font.draw(
            text_x, text_y, name, (104, 58, 39)
        )

        if is_tutorial or chapter is not None:
            chapter_x = (
                self.title_x
                - self.title_width / 2
                + self.title_width * 0.09
            )

            self.caption_font.draw(
                chapter_x,
                text_y,
                chapter or '0장',
                (104, 58, 39)
            )
            caption_text = '튜토리얼' if is_tutorial else subtitle
            if caption_text:
                self.caption_font.draw(
                    text_x,
                    text_y + 18,
                    caption_text,
                    (104, 58, 39)
                )

    def draw_gauge(self, value=None):
        if value is None:
            value = self.boredom

        value = max(0.0, min(100.0, value))
        shake_x = self._gauge_shake_offset()
        gauge_x = self.gauge_x + shake_x

        # 1. 프레임을 먼저 그리기
        self.gauge_frame.draw(
            gauge_x,
            self.gauge_y,
            self.gauge_width,
            self.gauge_height
        )

        frame_left = gauge_x - self.gauge_width / 2

        bar_left = frame_left + self.gauge_width * self.fill_left
        bar_max_width = self.gauge_width * (
            self.fill_right - self.fill_left
        )
        bar_width = bar_max_width * value / 100.0

        # 2. 빨간 막대를 프레임 위에 그리기
        if value > 0:
            bar_x = bar_left + bar_width / 2

            # 원본 이미지 전체를 사용해 가로로 늘려 그리기
            self.gauge_fill.draw(
                bar_x,
                self.gauge_y,
                bar_width,
                self.fill_height
            )

        label_x = bar_left + bar_max_width * 0.72

        # 3. 퍼센트 글자는 가장 위에 표시
        self.gauge_font.draw(
            label_x,
            self.gauge_y,
            f'지루함 {int(value)}%',
            (104, 58, 39)
        )

    def draw_stars(self, count=None):
        if count is None:
            count = self.stars

        count = max(0, min(3, count))

        for i in range(3):
            x = self.star_center_x + (i - 1) * self.star_gap

            image = self.star_fill if i < count else self.star_empty
            image_width = self.star_size * image.w / image.h

            image.draw(
                x,
                self.star_y,
                image_width,
                self.star_size
            )

    def draw(self, name=None, boredom=None, chapter=None, subtitle=None):
        self.draw_title(name, chapter, subtitle)
        self.draw_gauge(boredom)
        self.draw_stars()
