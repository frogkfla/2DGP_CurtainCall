
from dialogue import Dialogue


TUTORIAL_PERFORMANCE_NAME = '생쥐 단장의 첫인사'


class Tutorial:
    def __init__(self):
        self.dialogue = Dialogue()

        self.dialogue.lines = [
            "먼저 공연 화면에 어떤 정보가 있는지 살펴보자!",
            "왼쪽 위에는 지금 진행하는 공연 이름이 표시될 거야!",
            "오른쪽 위에는 관객의 지루함 게이지가 있어!",
            "게이지가 차오를수록 관객이 지루해하고, 가득 차면 공연을 망칠 수 있어!",
            "공연을 잘 마쳐 별을 받으면 지루함 게이지가 줄어들어!",
            "이제 직접 공연을 준비해 보자! 먼저 발판을 무대 중앙에 놓아 줄래?"
        ]
        self.dialogue.finished_hint = '준비 화면으로 이동 중'

        self.dialogue.line_index = 0
        self.dialogue.visible_count = 0
        self.dialogue.finished = False
        self.dialogue.char_timer = 0.0


    @property
    def finished(self):
        return self.dialogue.finished

    @property
    def step(self):
        return self.dialogue.line_index

    def next(self):
        self.dialogue.next()

    def update(self, dt):
        self.dialogue.update(dt)

    def draw(self, game_ui):
        if self.step == 0:
            pass

        elif self.step == 1:
            game_ui.draw_title(TUTORIAL_PERFORMANCE_NAME)

        else:
            game_ui.draw(TUTORIAL_PERFORMANCE_NAME)

        self.dialogue.draw()
