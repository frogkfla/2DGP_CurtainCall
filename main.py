
from pico2d import *
import pico2d
import pico2d.pico2d as pico2d_backend
import os
import math
import random
import ctypes

from mouse import Mouse
from dialogue import Dialogue
from game_ui import GameUI
from tutorial import Tutorial, TUTORIAL_PERFORMANCE_NAME
from tutorial_prep import TutorialPrep
from dog import DogPerformance
from seal_performance import SealPerformance
from cat_performance import CatPerformance


SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
CHAPTER1_PERFORMANCE_NAME = '강아지의 후프 점프'
CHAPTER2_PERFORMANCE_NAME = '물개의 공 받기'
CHAPTER3_PERFORMANCE_NAME = '고양이의 접시 돌리기'
CHAPTER4_PERFORMANCE_NAME = '곰의 스포트라이트'
BEAR_SPRITE_SIZE = 180
BEAR_SPOTLIGHT_SIZE = 220
BEAR_SILHOUETTE_RADIUS_X = 58
BEAR_SILHOUETTE_RADIUS_Y = 75
BEAR_SPOTLIGHT_BRIGHT_RADIUS = 58
BEAR_STAGE_BASE_Y = 280
BEAR_STAGE_LEFT = 160
BEAR_STAGE_RIGHT = 1120
BEAR_PERFORMANCE_DURATION = 30.0
BEAR_JUMP_DISTANCE = 55
BEAR_UNLIT_PENALTY_INTERVAL = 2.0
BEAR_REPEAT_UNLIT_PENALTY_INTERVAL = 1.0
BEAR_UNLIT_PENALTY = 20.0
CONTROL_HINT_X = 290
CONTROL_HINT_Y = 96

# 게임 상태
TITLE = 0
READY = 1
OPENING = 2
TUTORIAL = 3
PLAY = 4
TUTORIAL_PREP = 5
TUTORIAL_PLAY = 6
CHAPTER1_INTRO = 7
CHAPTER1_PREP = 8
DOG_OPENING = 9
DOG_PLAY = 10
DOG_READY = 11
SEAL_PREP = 12
SEAL_OPENING = 13
SEAL_PLAY = 14
INTERMISSION = 15
SEAL_CLOSING = 16
CAT_PREP = 18
CAT_OPENING = 19
CAT_READY = 20
CAT_CLOSING = 21
BEAR_PREP = 22
BEAR_OPENING = 23
BEAR_PLAY = 24
BEAR_FINISH = 25
BEAR_RESULT = 26
BEAR_CLOSING = 27
GAME_OVER = 28
FINAL_SCORE = 29
CURTAIN_CALL = 30
CURTAIN_CALL_OPEN_DURATION = 1.8
FINAL_SCORE_FIRST_REVEAL_DELAY = 0.35
FINAL_SCORE_REVEAL_INTERVAL = 0.9
FINAL_SCORE_REVEAL_COUNT = 5
FINAL_SCORE_REVEAL_DURATION = (
    FINAL_SCORE_FIRST_REVEAL_DELAY
    + FINAL_SCORE_REVEAL_INTERVAL * (FINAL_SCORE_REVEAL_COUNT - 1)
)
FINAL_SCORE_TOTAL_STAR_COUNT = 12
FINAL_SCORE_TOTAL_STAR_INTERVAL = 0.12
FINAL_SCORE_COMMENT_DELAY = 0.3
TUTORIAL_MUSIC_START_SECONDS = 4.0
PERFORMANCE_MUSIC_START_SECONDS = 12.0
FINAL_SCORE_COMPLETE_DURATION = (
    FINAL_SCORE_REVEAL_DURATION
    + FINAL_SCORE_TOTAL_STAR_INTERVAL * (FINAL_SCORE_TOTAL_STAR_COUNT - 1)
    + FINAL_SCORE_COMMENT_DELAY
)
TUTORIAL_PLATFORM_SURFACE_OFFSET = 2
GREETING_DURATION = 0.9

game_state = TITLE
running = True
performance_order = []
performance_order_index = 0

# 이미지
title_image = None
ready_image = None
play_image = None
play_open_image = None
audience_image = None
AUDIENCE_ORDER = (8, 3, 13, 0, 10, 5, 15, 2, 11, 6, 16, 4, 12, 1, 14, 7, 9)
AUDIENCE_SEAT_CENTERS = (55, 156, 254, 355, 447, 543, 643, 734, 838,
                         944, 1038, 1134, 1234, 1328, 1426, 1529, 1621)
audience_opacity = [1.0] * len(AUDIENCE_ORDER)
settings_open = False
settings_hover = False
settings_pressed = False
settings_close_hover = False
settings_close_pressed = False
settings_drag = None
music_volume = 0.7
effects_volume = 0.7
curtain_open_sound = None
curtain_close_sound = None
dog_jump_sound = None
seal_launch_sound = None
seal_catch_sound = None
seal_flight_sound = None
cat_plate_break_sound = None
cat_plate_spin_sound = None
seal_flight_channel = -1
bear_bicycle_sound = None
bear_jump_sound = None
bear_jump_half_duration_ms = 500
bear_bicycle_channel = -1
curtain_call_applause = None
final_star_sound = None
performance_result_sound = None
button_click_sound = None
prop_place_sound = None
prop_drag_sound = None
game_over_sound = None
performance_finish_sound = None
performance_failure_sound = None
dialogue_page_sound = None
dialogue_page_source = None
tutorial_ui_popup_sound = None
prop_drag_channel = -1
curtain_call_applause_channel = -1
curtain_sound_state = None
settings_panel = None
settings_bar = None
settings_close_image = None
settings_icon = None
settings_font = None
settings_heading_font = None

curtain_left = None
curtain_right = None

title_return_button_normal = None
title_return_button_hover = None
title_return_button_pressed = None
start_button_font = None
return_button_hover = False
return_button_pressed = False

# 게임 객체
mouse = None
dialogue = None
tutorial = None
tutorial_prep = None
game_ui = None
dog_performance = None
seal_performance = None
cat_performance = None
guide_font = None
control_dialogue_font = None
control_arrow_font = None
mouse_ui_image = None
control_dialogue_image = None
tutorial_end_dialogue = None
dog_prep_dialogue = None
seal_prep_dialogue = None
cat_prep_dialogue = None
bear_prep_dialogue = None
bear_image = None
bear_light_image = None
bear_preview_elapsed = 0.0
bear_spotlight_x = SCREEN_WIDTH / 2
bear_spotlight_y = SCREEN_HEIGHT / 2
bear_x = SCREEN_WIDTH / 2
bear_y = BEAR_STAGE_BASE_Y
bear_jump_start_x = bear_x
bear_jump_target_x = bear_x
bear_jump_elapsed = 0.0
bear_jump_duration = 1.0
bear_jump_height = 110.0
bear_landing_pause = 0.0
bear_play_elapsed = 0.0
bear_animation_elapsed = 0.0
bear_finish_elapsed = 0.0
bear_closing_elapsed = 0.0
bear_spotlight_covered_elapsed = 0.0
bear_spotlight_unlit_elapsed = 0.0
bear_star_rating = 0
curtain_call_elapsed = 0.0
curtain_call_flowers = []
curtain_call_flower_timer = 0.0
flower_image = None
confetti_image = None
curtain_call_confetti = []
# 원본 이미지에서 다른 조각과 겹치지 않는 색종이 영역 (왼쪽, 위, 너비, 높이).
CONFETTI_FRAMES = ((50, 70, 50, 55), (289, 15, 80, 70),
                   (1008, 42, 65, 72), (1290, 15, 43, 50),
                   (1480, 25, 45, 50), (1300, 500, 40, 40))
final_score_elapsed = 0.0
final_result_font = None
final_result_detail_font = None
final_result_total_font = None
result_star_fill = None
result_star_empty = None
title_music = None
tutorial_music = None
preparation_music = None
performance_music = None
result_music = None
curtain_call_music = None
active_music = None
bear_is_jumping = False
bear_is_running = False
greeting_active = False
greeting_time = 0.0
greeting_completed = False

# 시작 버튼
BUTTON_X = 640
BUTTON_Y = 140
BUTTON_WIDTH = 255
BUTTON_HEIGHT = 72
START_BUTTON_DRAW_SIZE = 270
RETURN_BUTTON_X = 1050
RETURN_BUTTON_Y = 75
RETURN_BUTTON_DRAW_SIZE = 240
RETURN_BUTTON_HIT_WIDTH = 225
RETURN_BUTTON_HIT_HEIGHT = 66

is_hover = False
is_pressed = False

# 커튼 애니메이션
opening_time = 0.0
OPENING_DURATION = 2.0
intermission_time = 0.0
INTERMISSION_DURATION = 2.0
SEAL_CLOSING_DURATION = 2.0
seal_closing_time = 0.0
cat_closing_time = 0.0
CURTAIN_MOVE_DISTANCE = SCREEN_WIDTH / 2
RIGHT_CURTAIN_Y_OFFSET = 20


def asset_path(*parts):
    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        'assets',
        *parts
    )


def reset_dialogue(dialogue_object):
    dialogue_object.line_index = 0
    dialogue_object.visible_count = 0
    dialogue_object.finished = False
    dialogue_object.char_timer = 0.0


def performance_chapter(performance):
    if performance in performance_order:
        return f'{performance_order.index(performance) + 1}장'
    fallback = {'dog': 1, 'seal': 2, 'cat': 3, 'bear': 4}
    return f"{fallback[performance]}장"


def start_next_performance_prep():
    global game_state, performance_order, performance_order_index
    global bear_preview_elapsed, curtain_call_elapsed, final_score_elapsed
    global dog_performance, seal_performance, cat_performance

    if performance_order_index >= len(performance_order):
        curtain_call_elapsed = 0.0
        final_score_elapsed = 0.0
        game_state = FINAL_SCORE
        return

    performance = performance_order[performance_order_index]
    performance_order_index += 1

    if performance == 'dog':
        dog_performance = DogPerformance()
        reset_dialogue(dog_prep_dialogue)
        game_state = CHAPTER1_PREP
    elif performance == 'seal':
        seal_performance = SealPerformance()
        reset_dialogue(seal_prep_dialogue)
        game_state = SEAL_PREP
    elif performance == 'cat':
        cat_performance = CatPerformance()
        reset_dialogue(cat_prep_dialogue)
        game_state = CAT_PREP
    else:
        reset_dialogue(bear_prep_dialogue)
        bear_preview_elapsed = 0.0
        game_state = BEAR_PREP


def restart_campaign():
    global game_state, mouse, dialogue, tutorial, tutorial_prep
    global dog_performance, seal_performance, cat_performance
    global is_hover, is_pressed, opening_time, intermission_time
    global return_button_hover, return_button_pressed
    global greeting_active, greeting_time, greeting_completed
    global performance_order, performance_order_index
    global final_score_elapsed

    game_ui.reset()
    performance_order = ['dog', 'seal', 'cat', 'bear']
    random.shuffle(performance_order)
    performance_order_index = 0
    mouse = Mouse()
    dialogue = Dialogue()
    dialogue.finished_hint = 'ENTER : 튜토리얼 시작'
    tutorial = Tutorial()
    tutorial_prep = TutorialPrep()
    dog_performance = DogPerformance()
    seal_performance = SealPerformance()
    cat_performance = CatPerformance()
    tutorial_end_dialogue.lines = [
        '멋진 인사였어!',
        '오! 관객이 별을 줬어!',
        '튜토리얼 공연은 여기서 끝이야.',
        '다시 무대 뒤로 돌아가자!'
    ]
    tutorial_end_dialogue.finished_hint = 'ENTER : 튜토리얼 완료'
    for dialogue_object in (
        tutorial_end_dialogue,
        dog_prep_dialogue,
        seal_prep_dialogue,
        cat_prep_dialogue,
        bear_prep_dialogue,
    ):
        reset_dialogue(dialogue_object)
    is_hover = False
    is_pressed = False
    return_button_hover = False
    return_button_pressed = False
    opening_time = 0.0
    intermission_time = 0.0
    greeting_active = False
    greeting_time = 0.0
    greeting_completed = False
    final_score_elapsed = 0.0
    game_state = TITLE


def is_mouse_on_button(x, y):
    left = BUTTON_X - BUTTON_WIDTH / 2
    right = BUTTON_X + BUTTON_WIDTH / 2
    bottom = BUTTON_Y - BUTTON_HEIGHT / 2
    top = BUTTON_Y + BUTTON_HEIGHT / 2

    return left <= x <= right and bottom <= y <= top


def is_mouse_on_title_return_button(x, y):
    return (
        RETURN_BUTTON_X - RETURN_BUTTON_HIT_WIDTH / 2 <= x
        <= RETURN_BUTTON_X + RETURN_BUTTON_HIT_WIDTH / 2
        and RETURN_BUTTON_Y - RETURN_BUTTON_HIT_HEIGHT / 2 <= y
        <= RETURN_BUTTON_Y + RETURN_BUTTON_HIT_HEIGHT / 2
    )


# --------------------------------------------------
# 이벤트 처리
# --------------------------------------------------

def advance_dialogue(dialogue_object):
    previous_line = dialogue_object.line_index
    dialogue_object.next()
    if dialogue_object.line_index != previous_line:
        dialogue_page_sound.play()


def handle_events():
    global running, game_state
    global is_hover, is_pressed, opening_time, intermission_time
    global seal_closing_time
    global cat_closing_time
    global greeting_active, greeting_time, greeting_completed
    global dog_performance, seal_performance, cat_performance
    global dog_prep_dialogue, seal_prep_dialogue, cat_prep_dialogue
    global bear_prep_dialogue, bear_preview_elapsed
    global bear_spotlight_x, bear_spotlight_y
    global bear_closing_elapsed
    global performance_order, performance_order_index
    global curtain_call_elapsed
    global final_score_elapsed
    global return_button_hover, return_button_pressed
    global seal_flight_channel
    global settings_open, settings_hover, settings_pressed
    global settings_close_hover, settings_close_pressed, settings_drag
    global music_volume, effects_volume

    for event in get_events():

        if (
            event.type == SDL_MOUSEMOTION
            and game_state in (
                BEAR_OPENING, BEAR_PLAY, BEAR_FINISH,
                BEAR_RESULT, BEAR_CLOSING
            )
        ):
            bear_spotlight_x = event.x
            bear_spotlight_y = SCREEN_HEIGHT - event.y

        if event.type == SDL_QUIT:
            running = False
            continue

        if settings_open:
            if event.type == SDL_KEYDOWN and event.key in (SDLK_ESCAPE, SDLK_s):
                settings_open = False
                settings_drag = None
            elif event.type in (SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN, SDL_MOUSEBUTTONUP):
                x, y = event.x, SCREEN_HEIGHT - event.y
                settings_close_hover = 560 <= x <= 720 and 228 <= y <= 276
                if event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT:
                    settings_close_pressed = settings_close_hover
                    if 586 <= x <= 818:
                        if 369 <= y <= 413:
                            settings_drag = 'music'
                        elif 305 <= y <= 349:
                            settings_drag = 'effects'
                if settings_drag and event.type in (SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN):
                    value = max(0.0, min(1.0, (x - 598) / 208))
                    if settings_drag == 'music':
                        music_volume = value
                        apply_music_volume()
                    else:
                        effects_volume = value
                        pico2d.Mix_Volume(-1, round(value * 128))
                if event.type == SDL_MOUSEBUTTONUP and event.button == SDL_BUTTON_LEFT:
                    if settings_close_pressed and settings_close_hover:
                        button_click_sound.play()
                        settings_open = False
                    settings_close_pressed = False
                    settings_drag = None
            continue

        if event.type == SDL_KEYDOWN and event.key == SDLK_s:
            settings_open = True
            continue

        if event.type in (SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN, SDL_MOUSEBUTTONUP):
            x, y = event.x, SCREEN_HEIGHT - event.y
            icon_x, icon_y = settings_icon_position()
            settings_hover = abs(x - icon_x) <= 32 and abs(y - icon_y) <= 32
            if event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT:
                settings_pressed = settings_hover
            elif event.type == SDL_MOUSEBUTTONUP and event.button == SDL_BUTTON_LEFT:
                if settings_pressed and settings_hover:
                    button_click_sound.play()
                    settings_open = True
                settings_pressed = False
            if settings_hover or settings_pressed or settings_open:
                continue

        if event.type == SDL_KEYDOWN:

            if event.key == SDLK_ESCAPE:
                running = False
                continue

            # 테스트 바로가기: 숫자키로 각 공연 준비 화면에 진입한다.
            if event.key in (SDLK_1, SDLK_KP_1):
                dog_performance = DogPerformance()
                reset_dialogue(dog_prep_dialogue)
                game_state = CHAPTER1_PREP
                continue
            elif event.key in (SDLK_2, SDLK_KP_2):
                seal_performance = SealPerformance()
                reset_dialogue(seal_prep_dialogue)
                game_state = SEAL_PREP
                continue
            elif event.key in (SDLK_3, SDLK_KP_3):
                cat_performance = CatPerformance()
                reset_dialogue(cat_prep_dialogue)
                game_state = CAT_PREP
                continue
            elif event.key in (SDLK_4, SDLK_KP_4):
                reset_dialogue(bear_prep_dialogue)
                bear_preview_elapsed = 0.0
                game_state = BEAR_PREP
                continue
            elif event.key in (SDLK_0, SDLK_KP_0):
                if len(performance_order) != 4:
                    performance_order = ['dog', 'seal', 'cat', 'bear']
                performance_order_index = len(performance_order)
                curtain_call_elapsed = 0.0
                final_score_elapsed = 0.0
                game_state = FINAL_SCORE
                continue

            # 무대 뒤 게임 설명
            if game_state == READY:

                if event.key == SDLK_SPACE:
                    advance_dialogue(dialogue)

                elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    if dialogue.finished:
                        game_state = TUTORIAL

            # 무대 뒤 UI 설명
            elif game_state == TUTORIAL:

                if event.key == SDLK_SPACE:
                    previous_step = tutorial.step
                    advance_dialogue(tutorial.dialogue)
                    if tutorial.step != previous_step and tutorial.step in (1, 2):
                        tutorial_ui_popup_sound.play()

            # 튜토리얼 공연 준비
            elif game_state == TUTORIAL_PREP:

                if event.key == SDLK_SPACE:
                    if not tutorial_prep.preparation_dialogue.finished:
                        advance_dialogue(tutorial_prep.preparation_dialogue)
                    elif tutorial_prep.completed:
                        advance_dialogue(tutorial_prep.complete_dialogue)
                elif (
                    tutorial_prep.completed
                    and tutorial_prep.preparation_dialogue.finished
                    and event.key in (SDLK_RETURN, SDLK_KP_ENTER)
                    and tutorial_prep.complete_dialogue.finished
                ):
                    opening_time = 0.0
                    game_state = OPENING

            # 튜토리얼 공연 조작
            elif game_state == TUTORIAL_PLAY:
                if greeting_completed:
                    if event.key == SDLK_SPACE:
                        advance_dialogue(tutorial_end_dialogue)
                    elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                        if tutorial_end_dialogue.finished:
                            tutorial_end_dialogue.lines = [
                                '튜토리얼은 끝났어. 본 게임은 지루함 게이지가 비어 있는 상태로 시작해.',
                                '공연 순서는 매번 달라져. 준비 안내를 잘 들어줘!',
                                '자, 무대 뒤에서 이번 공연을 준비하자!'
                            ]
                            tutorial_end_dialogue.line_index = 0
                            tutorial_end_dialogue.visible_count = 0
                            tutorial_end_dialogue.finished = False
                            tutorial_end_dialogue.char_timer = 0.0
                            tutorial_end_dialogue.finished_hint = 'ENTER : 1장 준비 시작'
                            game_state = CHAPTER1_INTRO
                elif not greeting_active and event.key == SDLK_SPACE:
                    greeting_active = True
                    greeting_time = 0.0

            elif game_state == CHAPTER1_INTRO:
                if event.key == SDLK_SPACE:
                    advance_dialogue(tutorial_end_dialogue)
                elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    if tutorial_end_dialogue.finished:
                        # 본 게임은 튜토리얼 보상과 분리해 게이지 0%로 시작한다.
                        game_ui.boredom = 0.0
                        game_ui.game_over = False
                        game_ui.total_stars = 0
                        performance_order = ['dog', 'seal', 'cat', 'bear']
                        random.shuffle(performance_order)
                        performance_order_index = 0
                        start_next_performance_prep()

            elif game_state == CHAPTER1_PREP:
                if event.key == SDLK_SPACE:
                    advance_dialogue(dog_prep_dialogue)
                elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    if dog_prep_dialogue.finished:
                        if dog_performance.handle_preparation_event(event):
                            game_ui.begin_performance()
                            opening_time = 0.0
                            game_state = DOG_OPENING

            elif game_state == DOG_READY:
                if event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    dog_performance.start_performance()
                    game_state = DOG_PLAY

            elif game_state == SEAL_PREP:
                if event.key == SDLK_SPACE:
                    advance_dialogue(seal_prep_dialogue)
                elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    if seal_prep_dialogue.finished:
                        if seal_performance.handle_preparation_event(event):
                            game_ui.begin_performance()
                            opening_time = 0.0
                            game_state = SEAL_OPENING

            elif game_state == CAT_PREP:
                if event.key == SDLK_SPACE:
                    advance_dialogue(cat_prep_dialogue)
                elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    if cat_prep_dialogue.finished:
                        if cat_performance.handle_preparation_event(event):
                            game_ui.begin_performance()
                            opening_time = 0.0
                            game_state = CAT_OPENING

            elif game_state == BEAR_PREP:
                if event.key == SDLK_SPACE:
                    advance_dialogue(bear_prep_dialogue)
                elif (
                    event.key in (SDLK_RETURN, SDLK_KP_ENTER)
                    and bear_prep_dialogue.finished
                ):
                    game_ui.begin_performance()
                    prepare_bear_performance()
                    opening_time = 0.0
                    game_state = BEAR_OPENING

            elif game_state == BEAR_RESULT:
                if event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    bear_closing_elapsed = 0.0
                    game_state = BEAR_CLOSING

            elif game_state == GAME_OVER:
                if event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    restart_campaign()

            elif game_state == FINAL_SCORE:
                if (
                    event.key in (SDLK_RETURN, SDLK_KP_ENTER)
                    and final_score_elapsed >= FINAL_SCORE_COMPLETE_DURATION
                ):
                    curtain_call_elapsed = 0.0
                    game_state = CURTAIN_CALL

            elif game_state == CAT_READY:
                if (
                    cat_performance.phase == 'result'
                    and event.key in (SDLK_RETURN, SDLK_KP_ENTER)
                ):
                    cat_closing_time = 0.0
                    game_state = CAT_CLOSING
                elif event.key in (SDLK_RETURN, SDLK_KP_ENTER):
                    cat_performance.begin_stage()
                else:
                    if cat_performance.handle_performance_event(event, game_ui):
                        pico2d.Mix_PlayChannelTimed(-1, cat_plate_spin_sound.wav, 0, 450)

        # 단상 드래그 처리
        if game_state == TUTORIAL_PREP:
            tutorial_prep.handle_event(event)
            continue

        if game_state == CHAPTER1_PREP and dog_performance is not None:
            if event.type != SDL_KEYDOWN:
                dog_performance.handle_preparation_event(event)
            continue

        if game_state == DOG_PLAY and dog_performance is not None:
            if (
                dog_performance.phase == 'result'
                and event.type == SDL_KEYDOWN
                and event.key in (SDLK_RETURN, SDLK_KP_ENTER)
            ):
                intermission_time = 0.0
                game_state = INTERMISSION
            else:
                if dog_performance.handle_performance_event(event, game_ui):
                    dog_jump_sound.play()
                play_dog_failure_sounds()
                if game_ui.is_failed():
                    game_state = GAME_OVER
            continue

        if game_state == SEAL_PREP and seal_performance is not None:
            if event.type != SDL_KEYDOWN:
                seal_performance.handle_preparation_event(event)
            continue

        if game_state == CAT_PREP and cat_performance is not None:
            if event.type != SDL_KEYDOWN:
                cat_performance.handle_preparation_event(event)
            continue

        if game_state == SEAL_PLAY and seal_performance is not None:
            terminal_result = (
                seal_performance.phase == 'caught'
                or (
                    seal_performance.phase == 'miss'
                    and seal_performance.launch_attempts
                    >= seal_performance.MAX_LAUNCH_ATTEMPTS
                )
            )
            if (
                terminal_result
                and event.type == SDL_KEYDOWN
                and event.key in (SDLK_RETURN, SDLK_KP_ENTER)
            ):
                seal_closing_time = 0.0
                game_state = SEAL_CLOSING
            else:
                if seal_performance.handle_performance_event(event):
                    seal_launch_sound.play()
                    seal_flight_channel = pico2d.Mix_PlayChannel(-1, seal_flight_sound.wav, -1)
            continue

        if game_state == CURTAIN_CALL:
            if event.type in (
                SDL_MOUSEMOTION,
                SDL_MOUSEBUTTONDOWN,
                SDL_MOUSEBUTTONUP
            ):
                mouse_x = event.x
                mouse_y = SCREEN_HEIGHT - event.y
                if event.type == SDL_MOUSEMOTION:
                    return_button_hover = is_mouse_on_title_return_button(
                        mouse_x, mouse_y
                    )
                elif event.type == SDL_MOUSEBUTTONDOWN:
                    if event.button == SDL_BUTTON_LEFT:
                        return_button_hover = is_mouse_on_title_return_button(
                            mouse_x, mouse_y
                        )
                        return_button_pressed = return_button_hover
                elif event.button == SDL_BUTTON_LEFT:
                    return_button_hover = is_mouse_on_title_return_button(
                        mouse_x, mouse_y
                    )
                    if return_button_pressed and return_button_hover:
                        button_click_sound.play()
                        restart_campaign()
                    return_button_pressed = False
            continue

        # 타이틀 화면 이외에는 시작 버튼 이벤트 무시
        if game_state != TITLE:
            continue

        if event.type == SDL_MOUSEMOTION:
            is_hover = is_mouse_on_button(
                event.x,
                SCREEN_HEIGHT - event.y
            )

        elif event.type == SDL_MOUSEBUTTONDOWN:

            if event.button == SDL_BUTTON_LEFT:
                is_hover = is_mouse_on_button(
                    event.x,
                    SCREEN_HEIGHT - event.y
                )
                is_pressed = is_hover

        elif event.type == SDL_MOUSEBUTTONUP:

            if event.button == SDL_BUTTON_LEFT:
                is_hover = is_mouse_on_button(
                    event.x,
                    SCREEN_HEIGHT - event.y
                )

                if is_pressed and is_hover:
                    button_click_sound.play()
                    game_state = READY

                is_pressed = False


# --------------------------------------------------
# 게임 업데이트
# --------------------------------------------------

def play_dog_failure_sounds():
    for hoop in dog_performance.hoops:
        if hoop['state'] == 'failed' and not hoop.get('failure_sound_played'):
            performance_failure_sound.play()
            hoop['failure_sound_played'] = True


def apply_music_volume():
    if game_state in (OPENING, DOG_OPENING, SEAL_OPENING, CAT_OPENING, BEAR_OPENING):
        factor = opening_time / OPENING_DURATION
    elif game_state == CURTAIN_CALL:
        factor = curtain_call_elapsed / CURTAIN_CALL_OPEN_DURATION
    elif game_state == INTERMISSION:
        factor = 1.0 - intermission_time / INTERMISSION_DURATION
    elif game_state == SEAL_CLOSING:
        factor = 1.0 - seal_closing_time / SEAL_CLOSING_DURATION
    elif game_state == CAT_CLOSING:
        factor = 1.0 - cat_closing_time / SEAL_CLOSING_DURATION
    elif game_state == BEAR_CLOSING:
        factor = 1.0 - bear_closing_elapsed / SEAL_CLOSING_DURATION
    else:
        factor = 1.0
    pico2d.Mix_VolumeMusic(round(128 * music_volume * max(0.0, min(1.0, factor))))


def update(dt):
    global game_state, opening_time, intermission_time
    global seal_closing_time
    global cat_closing_time
    global bear_preview_elapsed
    global bear_play_elapsed, bear_animation_elapsed
    global bear_x, bear_y, bear_jump_start_x, bear_jump_target_x
    global bear_jump_elapsed, bear_landing_pause
    global bear_is_jumping, bear_is_running
    global bear_finish_elapsed, bear_closing_elapsed
    global bear_spotlight_covered_elapsed, bear_spotlight_unlit_elapsed
    global bear_star_rating
    global curtain_call_elapsed
    global curtain_call_flower_timer
    global final_score_elapsed
    global greeting_active, greeting_time, greeting_completed
    global active_music
    global curtain_sound_state
    global seal_flight_channel
    global bear_bicycle_channel
    global curtain_call_applause_channel
    global prop_drag_channel

    tutorial_music_states = (
        READY, TUTORIAL, TUTORIAL_PREP, OPENING,
        TUTORIAL_PLAY, CHAPTER1_INTRO
    )
    preparation_music_states = (
        CHAPTER1_PREP, SEAL_PREP, CAT_PREP, BEAR_PREP
    )
    performance_music_states = (
        DOG_OPENING, DOG_PLAY, DOG_READY, INTERMISSION,
        SEAL_OPENING, SEAL_PLAY, SEAL_CLOSING,
        CAT_OPENING, CAT_READY, CAT_CLOSING,
        BEAR_OPENING, BEAR_PLAY, BEAR_FINISH, BEAR_RESULT, BEAR_CLOSING
    )
    result_music_states = (FINAL_SCORE,)
    if game_state == TITLE:
        wanted_music = title_music
    elif game_state in tutorial_music_states:
        wanted_music = tutorial_music
    elif game_state in preparation_music_states:
        wanted_music = preparation_music
    elif game_state in performance_music_states:
        wanted_music = performance_music
    elif game_state in result_music_states:
        wanted_music = result_music
    elif game_state == CURTAIN_CALL:
        wanted_music = curtain_call_music
    else:
        wanted_music = None

    apply_music_volume()
    if wanted_music is not active_music:
        if active_music is not None:
            active_music.stop()
        active_music = wanted_music
        if active_music is not None:
            active_music.repeat_play()
            if active_music is tutorial_music:
                pico2d.Mix_SetMusicPosition(TUTORIAL_MUSIC_START_SECONDS)
            elif active_music is performance_music:
                pico2d.Mix_SetMusicPosition(PERFORMANCE_MUSIC_START_SECONDS)
    elif active_music is not None and not pico2d.Mix_PlayingMusic():
        active_music.repeat_play()
        if active_music is tutorial_music:
            pico2d.Mix_SetMusicPosition(TUTORIAL_MUSIC_START_SECONDS)
        elif active_music is performance_music:
            pico2d.Mix_SetMusicPosition(PERFORMANCE_MUSIC_START_SECONDS)

    game_ui.update(dt)
    prop_dragging = (
        (game_state == TUTORIAL_PREP and tutorial_prep.dragging)
        or (game_state == CHAPTER1_PREP and dog_performance.drag_kind is not None)
        or (game_state == SEAL_PREP and seal_performance.drag_kind is not None)
        or (game_state == CAT_PREP and cat_performance.drag_kind is not None)
    )
    if not prop_dragging and prop_drag_channel >= 0:
        pico2d.Mix_HaltChannel(prop_drag_channel)
        prop_drag_channel = -1
    elif prop_dragging and settings_open and prop_drag_channel >= 0:
        pico2d.Mix_Pause(prop_drag_channel)
    elif prop_dragging and not settings_open:
        if prop_drag_channel < 0:
            prop_drag_channel = pico2d.Mix_PlayChannel(-1, prop_drag_sound.wav, -1)
        else:
            pico2d.Mix_Resume(prop_drag_channel)
    if game_state != CURTAIN_CALL and curtain_call_applause_channel >= 0:
        pico2d.Mix_HaltChannel(curtain_call_applause_channel)
        curtain_call_applause_channel = -1
    elif game_state == CURTAIN_CALL and settings_open and curtain_call_applause_channel >= 0:
        pico2d.Mix_Pause(curtain_call_applause_channel)
    elif game_state == CURTAIN_CALL and not settings_open:
        if curtain_call_applause_channel < 0:
            curtain_call_applause_channel = pico2d.Mix_PlayChannel(-1, curtain_call_applause.wav, -1)
        else:
            pico2d.Mix_Resume(curtain_call_applause_channel)
    bear_moving = game_state == BEAR_PLAY and (bear_is_running or bear_is_jumping)
    if not bear_moving and bear_bicycle_channel >= 0:
        pico2d.Mix_HaltChannel(bear_bicycle_channel)
        bear_bicycle_channel = -1
    elif bear_moving and settings_open and bear_bicycle_channel >= 0:
        pico2d.Mix_Pause(bear_bicycle_channel)
    elif bear_moving and not settings_open:
        if bear_bicycle_channel < 0:
            bear_bicycle_channel = pico2d.Mix_PlayChannel(-1, bear_bicycle_sound.wav, -1)
        else:
            pico2d.Mix_Resume(bear_bicycle_channel)
    flying = game_state == SEAL_PLAY and seal_performance.phase == 'flying'
    if not flying and seal_flight_channel >= 0:
        pico2d.Mix_HaltChannel(seal_flight_channel)
        seal_flight_channel = -1
    elif flying and settings_open and seal_flight_channel >= 0:
        pico2d.Mix_Pause(seal_flight_channel)
    elif flying and not settings_open:
        if seal_flight_channel < 0:
            seal_flight_channel = pico2d.Mix_PlayChannel(-1, seal_flight_sound.wav, -1)
        else:
            pico2d.Mix_Resume(seal_flight_channel)
    if settings_open:
        return
    if game_state != curtain_sound_state:
        if game_state in (OPENING, DOG_OPENING, SEAL_OPENING, CAT_OPENING, BEAR_OPENING, CURTAIN_CALL):
            curtain_open_sound.play()
        elif game_state in (INTERMISSION, SEAL_CLOSING, CAT_CLOSING, BEAR_CLOSING):
            curtain_close_sound.play()
        elif game_state == GAME_OVER:
            game_over_sound.play()
        curtain_sound_state = game_state
    update_audience(dt)

    # 튜토리얼 준비부터 본 게임 종료까지 지루함 게이지가 계속 차오른다.
    bear_is_lit_during_play = (
        game_state == BEAR_PLAY and spotlight_overlaps_bear()
    )
    tutorial_drain_states = (TUTORIAL_PREP, OPENING, TUTORIAL_PLAY)
    if (
        (
            game_state in tutorial_drain_states
            or game_state >= CHAPTER1_INTRO
        )
        and game_state not in (GAME_OVER, FINAL_SCORE, CURTAIN_CALL)
        and not bear_is_lit_during_play
    ):
        game_ui.drain_continuously(dt)
        if game_ui.is_failed():
            game_state = GAME_OVER
            return

    if game_state == READY:
        mouse.update()
        dialogue.update(dt)

    elif game_state == TUTORIAL:
        mouse.update()
        tutorial.update(dt)
        if tutorial.finished:
            game_state = TUTORIAL_PREP

    elif game_state == TUTORIAL_PREP:
        mouse.update()
        tutorial_prep.update(dt)

    elif game_state == OPENING:
        mouse.update()
        opening_time += dt

        if opening_time >= OPENING_DURATION:
            opening_time = OPENING_DURATION
            tutorial_end_dialogue.lines = [
                'SPACE를 눌러 인사해 봐!'
            ]
            reset_dialogue(tutorial_end_dialogue)
            game_state = TUTORIAL_PLAY

    elif game_state == PLAY:
        pass

    elif game_state == TUTORIAL_PLAY:
        mouse.update()

        if greeting_active:
            greeting_time += dt
            if greeting_time >= GREETING_DURATION:
                greeting_time = GREETING_DURATION
                greeting_active = False
                greeting_completed = True
                game_ui.reward_success()
                tutorial_end_dialogue.lines = [
                    '멋진 인사야! 별 하나를 받았어!',
                    '별을 받아 지루함 게이지가 줄어들었어!',
                    '이제 무대 뒤로 돌아가자!'
                ]
                reset_dialogue(tutorial_end_dialogue)

        if not greeting_active:
            tutorial_end_dialogue.update(dt)

    elif game_state == CHAPTER1_INTRO:
        mouse.update()
        tutorial_end_dialogue.update(dt)

    elif game_state == CHAPTER1_PREP:
        dog_prep_dialogue.update(dt)
        dog_performance.update_waiting(dt)
        mouse.update()

    elif game_state == SEAL_PREP:
        seal_prep_dialogue.update(dt)
        seal_performance.update_preparation(dt)
        mouse.update()

    elif game_state == CAT_PREP:
        cat_prep_dialogue.update(dt)
        cat_performance.update_preparation(dt)
        mouse.update()

    elif game_state == BEAR_PREP:
        bear_prep_dialogue.update(dt)
        bear_preview_elapsed += dt
        mouse.update()

    elif game_state == BEAR_OPENING:
        opening_time += dt
        if opening_time >= OPENING_DURATION:
            opening_time = OPENING_DURATION
            start_bear_performance()
            game_state = BEAR_PLAY

    elif game_state == BEAR_PLAY:
        if spotlight_overlaps_bear():
            bear_spotlight_covered_elapsed += dt
            bear_spotlight_unlit_elapsed = 0.0
        else:
            bear_spotlight_unlit_elapsed += dt
            if bear_spotlight_unlit_elapsed >= BEAR_UNLIT_PENALTY_INTERVAL:
                game_ui.add_boredom(BEAR_UNLIT_PENALTY)
                performance_failure_sound.play()
                bear_spotlight_unlit_elapsed -= (
                    BEAR_UNLIT_PENALTY_INTERVAL
                )
                # 첫 2초 차감 이후에는 조명을 다시 비출 때까지
                # 1초마다 같은 패널티를 반복 적용한다.
                while (
                    bear_spotlight_unlit_elapsed
                    >= BEAR_REPEAT_UNLIT_PENALTY_INTERVAL
                ):
                    game_ui.add_boredom(BEAR_UNLIT_PENALTY)
                    performance_failure_sound.play()
                    bear_spotlight_unlit_elapsed -= (
                        BEAR_REPEAT_UNLIT_PENALTY_INTERVAL
                    )

        bear_play_elapsed += dt
        if bear_play_elapsed >= BEAR_PERFORMANCE_DURATION:
            bear_play_elapsed = BEAR_PERFORMANCE_DURATION
            coverage = (
                bear_spotlight_covered_elapsed / BEAR_PERFORMANCE_DURATION
            )
            bear_star_rating = (
                3 if coverage >= 0.85 else
                2 if coverage >= 0.65 else
                1 if coverage >= 0.35 else
                0
            )
            game_ui.record_performance_stars(bear_star_rating)
            bear_is_jumping = False
            bear_is_running = False
            bear_y = BEAR_STAGE_BASE_Y
            bear_finish_elapsed = 0.0
            game_state = BEAR_FINISH
            performance_finish_sound.play()
        else:
            bear_animation_elapsed += dt
            if bear_is_jumping or bear_is_running:
                bear_jump_elapsed += dt
                progress = min(1.0, bear_jump_elapsed / bear_jump_duration)
                eased = (
                    progress * progress * (3.0 - 2.0 * progress)
                    if bear_is_jumping else progress
                )
                bear_x = bear_jump_start_x + (
                    bear_jump_target_x - bear_jump_start_x
                ) * eased
                bear_y = BEAR_STAGE_BASE_Y + (
                    math.sin(progress * math.pi) * bear_jump_height
                    if bear_is_jumping else 0.0
                )
                if progress >= 1.0:
                    bear_x = bear_jump_target_x
                    bear_y = BEAR_STAGE_BASE_Y
                    bear_is_jumping = False
                    bear_is_running = False
                    bear_landing_pause = random.uniform(0.08, 0.28)
            else:
                bear_landing_pause -= dt
                if bear_landing_pause <= 0.0:
                    start_bear_action()

    elif game_state == BEAR_FINISH:
        bear_finish_elapsed += dt
        if bear_finish_elapsed >= 8 * 0.14:
            bear_finish_elapsed = 8 * 0.14
            game_state = BEAR_RESULT

    elif game_state == BEAR_CLOSING:
        bear_closing_elapsed += dt
        if bear_closing_elapsed >= SEAL_CLOSING_DURATION:
            bear_closing_elapsed = SEAL_CLOSING_DURATION
            start_next_performance_prep()

    elif game_state == CURTAIN_CALL:
        mouse.update()
        if curtain_call_elapsed == 0:
            curtain_call_flowers.clear()
            curtain_call_flower_timer = 0.0
            curtain_call_confetti.clear()
            for _ in range(45):
                curtain_call_confetti.append({
                    'x': random.uniform(20, SCREEN_WIDTH - 20),
                    'y': random.uniform(SCREEN_HEIGHT, SCREEN_HEIGHT + 700),
                    'speed': random.uniform(65, 125),
                    'phase': random.uniform(0, math.tau),
                    'angle': random.uniform(0, math.tau),
                    'spin': random.uniform(-2.5, 2.5),
                    'size': random.uniform(19, 31),
                    'frame': random.choice(CONFETTI_FRAMES),
                })
        for piece in curtain_call_confetti:
            piece['y'] -= piece['speed'] * dt
            piece['angle'] += piece['spin'] * dt
            if piece['y'] < -30:
                piece['y'] = SCREEN_HEIGHT + random.uniform(20, 160)
                piece['x'] = random.uniform(20, SCREEN_WIDTH - 20)
        update_curtain_call_flowers(dt)
        # 이 시계로 커튼 진행과 동물 애니메이션을 함께 계산하므로
        # 안내 문구가 나온 뒤에도 계속 흘러야 캐릭터가 멈추지 않는다.
        curtain_call_elapsed += dt

    elif game_state == FINAL_SCORE:
        previous_elapsed = final_score_elapsed
        final_score_elapsed += dt
        for index in range(len(performance_order)):
            reveal_time = FINAL_SCORE_FIRST_REVEAL_DELAY + index * FINAL_SCORE_REVEAL_INTERVAL
            if previous_elapsed < reveal_time <= final_score_elapsed:
                performance_result_sound.play()
        for index in range(FINAL_SCORE_TOTAL_STAR_COUNT):
            reveal_time = FINAL_SCORE_REVEAL_DURATION + index * FINAL_SCORE_TOTAL_STAR_INTERVAL
            if previous_elapsed < reveal_time <= final_score_elapsed:
                final_star_sound.play()

    elif game_state == INTERMISSION:
        intermission_time += dt
        mouse.update()
        if intermission_time >= INTERMISSION_DURATION:
            start_next_performance_prep()

    elif game_state == DOG_OPENING:
        opening_time += dt
        if opening_time >= OPENING_DURATION:
            opening_time = OPENING_DURATION
            dog_performance.wait_for_start()
            game_state = DOG_READY

    elif game_state == DOG_PLAY:
        was_arrived = dog_performance.arrived
        dog_performance.update_performance(dt, game_ui)
        play_dog_failure_sounds()
        if not was_arrived and dog_performance.arrived:
            performance_finish_sound.play()
        if game_ui.is_failed():
            game_state = GAME_OVER

    elif game_state == DOG_READY:
        dog_performance.update_waiting(dt)

    elif game_state == SEAL_OPENING:
        opening_time += dt
        if opening_time >= OPENING_DURATION:
            opening_time = OPENING_DURATION
            seal_performance.begin_aiming()
            game_state = SEAL_PLAY

    elif game_state == SEAL_PLAY:
        previous_phase = seal_performance.phase
        seal_performance.update(dt, game_ui)
        if previous_phase == 'flying' and seal_performance.phase == 'balancing':
            seal_catch_sound.play()
        if (previous_phase == 'flying' and seal_performance.phase == 'miss') or (previous_phase == 'balancing' and seal_performance.phase == 'falling'):
            performance_failure_sound.play()
        if previous_phase != 'caught' and seal_performance.phase == 'caught':
            performance_finish_sound.play()
        if game_ui.is_failed():
            game_state = GAME_OVER

    elif game_state == SEAL_CLOSING:
        seal_closing_time += dt
        if seal_closing_time >= SEAL_CLOSING_DURATION:
            seal_closing_time = SEAL_CLOSING_DURATION
            start_next_performance_prep()

    elif game_state == CAT_OPENING:
        opening_time += dt
        cat_performance.update_stage(dt)
        if opening_time >= OPENING_DURATION:
            opening_time = OPENING_DURATION
            cat_performance.begin_stage()
            game_state = CAT_READY

    elif game_state == CAT_READY:
        previous_phase = cat_performance.phase
        cat_performance.update_stage(dt, game_ui)
        if previous_phase != 'ending' and cat_performance.phase == 'ending':
            performance_finish_sound.play()
        for state in cat_performance.plate_states.values():
            if state['fallen'] and not state.get('failure_sound_played'):
                performance_failure_sound.play()
                state['failure_sound_played'] = True
            if state['fallen'] and state['fall_elapsed'] >= 0.7 and not state.get('break_sound_played'):
                cat_plate_break_sound.play()
                state['break_sound_played'] = True

    elif game_state == CAT_CLOSING:
        cat_closing_time += dt
        if cat_closing_time >= SEAL_CLOSING_DURATION:
            cat_closing_time = SEAL_CLOSING_DURATION
            start_next_performance_prep()


# --------------------------------------------------
# 화면 그리기
# --------------------------------------------------

def draw_background(image):
    image.draw(
        SCREEN_WIDTH // 2,
        SCREEN_HEIGHT // 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    if image is play_image or image is play_open_image:
        draw_audience()


def update_audience(dt):
    if game_state == CURTAIN_CALL:
        departed = len(AUDIENCE_ORDER) - curtain_call_audience_count()
    else:
        departed = min(len(AUDIENCE_ORDER), int(game_ui.boredom * len(AUDIENCE_ORDER) / 100))
    hidden = set(AUDIENCE_ORDER[:departed])
    for index, opacity in enumerate(audience_opacity):
        target = 0.0 if index in hidden else 1.0
        step = dt / 0.7
        audience_opacity[index] = max(target, opacity - step) if target < opacity else min(target, opacity + step)


def draw_audience():
    # 원본 무대의 의자 중심에 맞춰 관객을 배치한다.
    for index, opacity in enumerate(audience_opacity):
        if opacity <= 0:
            continue
        audience_image.opacify(opacity)
        x = AUDIENCE_SEAT_CENTERS[index] * SCREEN_WIDTH / 1672
        height = 70 if index % 3 == 0 else 62
        cheer_offset = 0
        if game_state == CURTAIN_CALL:
            # 관객마다 박자를 조금씩 달리해 환호하며 들썩이는 모습.
            cheer_offset = max(0, math.sin(curtain_call_elapsed * 7 + index * 1.4)) * 7
        audience_image.draw(x, 31 + cheer_offset, height * 1.15, height)
    audience_image.opacify(1.0)
    # 의자 등받이를 관객 앞에 다시 그려 앉아 있는 것처럼 보이게 한다.
    chair_height = 19
    source_height = round(play_image.h * chair_height / SCREEN_HEIGHT)
    play_image.clip_draw(
        0, 0, play_image.w, source_height,
        SCREEN_WIDTH / 2, chair_height / 2, SCREEN_WIDTH, chair_height
    )


def draw_start_button():
    if is_pressed and is_hover:
        image = title_return_button_pressed
    elif is_hover:
        image = title_return_button_hover
    else:
        image = title_return_button_normal

    image.draw(
        BUTTON_X,
        BUTTON_Y,
        START_BUTTON_DRAW_SIZE,
        START_BUTTON_DRAW_SIZE
    )
    start_button_font.draw(
        BUTTON_X - 54,
        BUTTON_Y,
        '공연 시작',
        (104, 58, 39)
    )


def draw_title():
    draw_background(title_image)
    draw_start_button()


def settings_icon_position():
    return (1210, 75)


def draw_settings_icon():
    size = 58 if settings_pressed and settings_hover else (70 if settings_hover else 64)
    x, y = settings_icon_position()
    settings_icon.draw(x, y, size, size)


def draw_settings_button(x, y, hover, pressed, label):
    frame = 2 if pressed and hover else (1 if hover else 0)
    settings_close_image.clip_draw(frame * 724, 240, 724, 220, x, y, 160, 48)
    settings_font.draw(x - (40 if label == '환경 설정' else 20), y, label, (104, 58, 39))


def draw_settings():
    settings_panel.draw(640, 360, 530, 324)
    settings_heading_font.draw(568, 457, '환경 설정', (104, 58, 39))
    for label, y, volume in (('배경음악', 391, music_volume), ('효과음', 327, effects_volume)):
        settings_font.draw(476, y, label, (104, 58, 39))
        settings_bar.clip_draw(100, 480, 1970, 170, 702, y, 224, 25)
        if volume > 0:
            width = max(1, round(1830 * volume))
            settings_bar.clip_draw(165, 302, width, 105, 598 + 104 * volume, y, 208 * volume, 16)
        settings_bar.clip_draw(985, 35, 200, 205, 598 + 208 * volume, y, 30, 30)
    draw_settings_button(640, 252, settings_close_hover, settings_close_pressed, '닫기')


def draw_ready():
    draw_background(ready_image)
    mouse.draw()
    dialogue.draw()


def draw_tutorial():
    draw_background(ready_image)
    mouse.draw()
    tutorial.draw(game_ui)


def draw_tutorial_prep():
    draw_background(ready_image)
    game_ui.draw(TUTORIAL_PERFORMANCE_NAME)
    tutorial_prep.draw()
    mouse.draw()
    tutorial_prep.draw_dialogue()


# --------------------------------------------------
# 커튼 애니메이션
# --------------------------------------------------

def smooth_step(progress):
    return progress * progress * (3.0 - 2.0 * progress)


def draw_opening():
    draw_background(play_image)
    game_ui.draw(TUTORIAL_PERFORMANCE_NAME)

    tutorial_prep.image.draw(
        tutorial_prep.target_x,
        tutorial_prep.target_y,
        tutorial_prep.prop_width,
        tutorial_prep.prop_height
    )

    mouse.draw(
        tutorial_prep.target_x,
        tutorial_prep.target_y + TUTORIAL_PLATFORM_SURFACE_OFFSET,
        row=1
    )

    progress = min(opening_time / OPENING_DURATION, 1.0)
    smooth = smooth_step(progress)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth

    left_x = SCREEN_WIDTH / 2 - move_distance
    right_x = SCREEN_WIDTH / 2 + move_distance

    curtain_left.draw(
        left_x,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )

    curtain_right.draw(
        right_x,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_dog_opening():
    draw_background(play_image)
    game_ui.draw(
        CHAPTER1_PERFORMANCE_NAME,
        chapter=performance_chapter('dog'),
        subtitle='실전'
    )
    dog_performance.draw_opening()

    progress = min(opening_time / OPENING_DURATION, 1.0)
    smooth = smooth_step(progress)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


# --------------------------------------------------
# 무대 앞 공연
# --------------------------------------------------

def draw_play():
    draw_background(play_image)

    tutorial_prep.image.draw(
        tutorial_prep.target_x,
        tutorial_prep.target_y,
        tutorial_prep.prop_width,
        tutorial_prep.prop_height
    )

    game_ui.draw()

    guide_font.draw(
        30,
        500,
        'TUTORIAL PERFORMANCE',
        (255, 245, 210)
    )


def draw_tutorial_play():
    draw_background(play_image)
    game_ui.draw(TUTORIAL_PERFORMANCE_NAME)

    tutorial_prep.image.draw(
        tutorial_prep.target_x,
        tutorial_prep.target_y,
        tutorial_prep.prop_width,
        tutorial_prep.prop_height
    )

    greeting_bob = 0
    if greeting_active:
        progress = greeting_time / GREETING_DURATION
        greeting_bob = math.sin(progress * math.pi) * 18

    mouse.draw(
        tutorial_prep.target_x,
        tutorial_prep.target_y + TUTORIAL_PLATFORM_SURFACE_OFFSET + greeting_bob,
        row=1
    )

    if greeting_completed:
        draw_tutorial_control_bubble(tutorial_end_dialogue)
    else:
        draw_tutorial_control_bubble(
            tutorial_end_dialogue,
            hint='SPACE : 인사하기'
        )


def wrap_control_prompt(text, max_width=170):
    wrapped = []
    for paragraph in text.split('\n'):
        line = ''
        line_width = 0
        for char in paragraph:
            if char == ' ':
                char_width = 5
            elif ord(char) > 127:
                char_width = 16
            else:
                char_width = 9

            if line and line_width + char_width > max_width:
                wrapped.append(line.rstrip())
                line = ''
                line_width = 0

            line += char
            line_width += char_width

        if line:
            wrapped.append(line.rstrip())

    if len(wrapped) > 2:
        wrapped = wrapped[:2]
        second_line = wrapped[1].rstrip()
        while second_line and sum(
            5 if char == ' ' else (16 if ord(char) > 127 else 9)
            for char in second_line
        ) > max_width - 16:
            second_line = second_line[:-1].rstrip()
        # Griun 폰트에서 말줄임표 글리프가 네모로 표시되어 ASCII 점으로 대체.
        wrapped[1] = second_line + '...'

    return wrapped


def draw_tutorial_control_bubble(dialogue_to_show=None, prompt=None, hint=None):
    # 왼쪽 아래 조작 안내 UI
    control_dialogue_image.draw(252, 115, 300, 123)
    mouse_ui_image.draw(75, 72, 120, 80)

    if dialogue_to_show is None:
        prompt_lines = wrap_control_prompt(
            prompt or 'SPACE를 눌러 인사해 봐!'
        )
        first_line_y = 123 + (len(prompt_lines) - 1) * 9
        for i, text_line in enumerate(prompt_lines):
            draw_control_prompt_line(
                135, first_line_y - i * 18, text_line
            )
        if hint:
            tutorial_end_dialogue.hint_font.draw(
                CONTROL_HINT_X,
                CONTROL_HINT_Y,
                hint,
                (125, 85, 60)
            )
        return

    visible_text = dialogue_to_show.get_wrapped_text()[:dialogue_to_show.visible_count]
    prompt_lines = wrap_control_prompt(visible_text, max_width=225)
    first_line_y = 123 + (len(prompt_lines) - 1) * 9
    for i, text_line in enumerate(prompt_lines):
        if text_line:
            control_dialogue_font.draw(
                135,
                first_line_y - i * 18,
                text_line,
                (104, 58, 39)
            )

    hint = hint or (
        'ENTER : 완료'
        if dialogue_to_show.finished
        else 'SPACE : 계속'
    )
    tutorial_end_dialogue.hint_font.draw(
        CONTROL_HINT_X,
        CONTROL_HINT_Y,
        hint,
        (125, 85, 60)
    )


def draw_control_prompt_line(x, y, text_line):
    """기본 안내 폰트와 별도 기호 폰트를 한 줄에 섞어 그린다."""
    special_symbols = '←↑→↓'
    run = ''
    cursor_x = x

    def draw_run(value):
        nonlocal cursor_x
        if not value:
            return
        control_dialogue_font.draw(
            cursor_x, y, value, (104, 58, 39)
        )
        cursor_x += sum(
            5 if char == ' ' else (16 if ord(char) > 127 else 9)
            for char in value
        )

    for char in text_line:
        if char in special_symbols:
            draw_run(run)
            run = ''
            control_arrow_font.draw(
                cursor_x, y, char, (104, 58, 39)
            )
            cursor_x += 16
        else:
            run += char
    draw_run(run)


def draw_chapter1_intro():
    draw_background(ready_image)
    game_ui.draw(TUTORIAL_PERFORMANCE_NAME)
    mouse.draw()
    tutorial_end_dialogue.draw()


def draw_chapter1_prep():
    draw_background(ready_image)
    game_ui.draw(
        CHAPTER1_PERFORMANCE_NAME,
        chapter=performance_chapter('dog'),
        subtitle='실전'
    )
    dog_performance.draw_preparation()
    mouse.draw()
    dog_prep_dialogue.draw()


def draw_dog_play():
    draw_background(play_image)
    game_ui.draw(
        CHAPTER1_PERFORMANCE_NAME,
        chapter=performance_chapter('dog'),
        subtitle='실전'
    )
    dog_performance.draw_performance()

    if dog_performance.phase == 'result':
        draw_tutorial_control_bubble(
            prompt=f'통과한 후프: {dog_performance.success_count}/{len(dog_performance.hoops)}',
            hint='ENTER : 다음 공연'
        )
    else:
        draw_tutorial_control_bubble(
            prompt='후프 가까이에서 SPACE로 점프!'
        )


def draw_intermission():
    draw_background(play_image)
    game_ui.draw(
        CHAPTER1_PERFORMANCE_NAME,
        chapter=performance_chapter('dog'),
        subtitle='실전'
    )
    dog_performance.draw_performance()

    progress = min(intermission_time / INTERMISSION_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(1.0 - progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_dog_ready():
    draw_background(play_image)
    game_ui.draw(
        CHAPTER1_PERFORMANCE_NAME,
        chapter=performance_chapter('dog'),
        subtitle='실전'
    )
    dog_performance.draw_performance()
    draw_tutorial_control_bubble(
        prompt='후프 가까이에서 SPACE로 점프!',
        hint='ENTER : 공연 시작'
    )


def draw_seal_prep():
    draw_background(ready_image)
    game_ui.draw(
        CHAPTER2_PERFORMANCE_NAME,
        chapter=performance_chapter('seal'),
        subtitle='실전'
    )
    seal_performance.draw_preparation()
    mouse.draw()
    seal_prep_dialogue.draw()


def draw_seal_opening():
    draw_background(play_open_image)
    game_ui.draw(
        CHAPTER2_PERFORMANCE_NAME,
        chapter=performance_chapter('seal'),
        subtitle='실전'
    )
    seal_performance.draw_opening()

    progress = min(opening_time / OPENING_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_seal_play():
    draw_background(play_open_image)
    game_ui.draw(
        CHAPTER2_PERFORMANCE_NAME,
        chapter=performance_chapter('seal'),
        subtitle='실전'
    )
    seal_performance.draw_performance()

    if seal_performance.phase == 'aiming':
        draw_tutorial_control_bubble(
            prompt='↑/↓ 각도 조절, SPACE 발사',
            hint=(
                f'{round(seal_performance.launcher_angle)}°  '
                f'{seal_performance.launch_attempts + 1}/'
                f'{seal_performance.MAX_LAUNCH_ATTEMPTS}회'
            )
        )
    elif seal_performance.phase == 'flying':
        draw_tutorial_control_bubble(
            prompt='공이 포물선을 따라 날아가고 있어!'
        )
    elif seal_performance.phase == 'balancing':
        remaining = max(
            0.0,
            seal_performance.BALANCE_DURATION
            - seal_performance.balance_elapsed
        )
        direction = seal_performance.balance_fall_direction()
        falling_side = '오른쪽' if direction > 0 else '왼쪽'
        counter_key = '←' if direction > 0 else '→'
        draw_tutorial_control_bubble(
            prompt=f'공이 {falling_side}으로 기울어! {counter_key}로 잡아!',
            hint=f'{remaining:.1f}초 버티기'
        )
    elif seal_performance.phase == 'caught':
        draw_tutorial_control_bubble(
            prompt='공을 떨어뜨리지 않고 균형을 잡았어!',
            hint='ENTER : 커튼 닫기'
        )
    elif seal_performance.phase == 'falling':
        draw_tutorial_control_bubble(
            prompt='앗, 공이 굴러 떨어지고 있어!'
        )
    elif seal_performance.phase == 'miss':
        prompt = (
            '공이 떨어졌어. 다시 균형을 잡아보자!'
            if seal_performance.miss_reason == 'balance'
            else '빗나갔어. 각도를 바꿔 다시 해보자!'
        )
        retry_hint = (
            'R : 마지막 기회'
            if seal_performance.launch_attempts
            < seal_performance.MAX_LAUNCH_ATTEMPTS
            else 'ENTER : 커튼 닫기'
        )
        draw_tutorial_control_bubble(prompt=prompt, hint=retry_hint)


def draw_seal_closing():
    draw_background(play_open_image)
    game_ui.draw(
        CHAPTER2_PERFORMANCE_NAME,
        chapter=performance_chapter('seal'),
        subtitle='실전'
    )
    seal_performance.draw_performance()
    progress = min(seal_closing_time / SEAL_CLOSING_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(1.0 - progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_cat_prep():
    draw_background(ready_image)
    game_ui.draw(
        CHAPTER3_PERFORMANCE_NAME,
        chapter=performance_chapter('cat'),
        subtitle='준비'
    )
    cat_prep_dialogue.draw()
    cat_performance.draw_preparation()
    mouse.draw()


def draw_cat_opening():
    draw_background(play_image)
    game_ui.draw(
        CHAPTER3_PERFORMANCE_NAME,
        chapter=performance_chapter('cat'),
        subtitle='실전'
    )
    cat_performance.draw_stage()
    progress = min(opening_time / OPENING_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_cat_ready():
    draw_background(play_open_image)
    game_ui.draw(
        CHAPTER3_PERFORMANCE_NAME,
        chapter=performance_chapter('cat'),
        subtitle='실전'
    )
    cat_performance.draw_stage()
    game_ui.draw_stars(cat_performance.star_rating)
    if cat_performance.phase == 'waiting':
        draw_tutorial_control_bubble(
            prompt='←/↑/→로 막대 선택!\nSPACE로 접시를 돌려!',
            hint='ENTER : 공연 시작'
        )
    elif cat_performance.phase == 'playing':
        prompt = cat_performance.recent_message or (
            '←/↑/→로 막대 선택!\nSPACE로 접시를 돌려!'
        )
        remaining = max(
            0,
            math.ceil(
                cat_performance.PERFORMANCE_DURATION
                - cat_performance.performance_elapsed
            ),
        )
        draw_tutorial_control_bubble(
            prompt=prompt,
            hint=f'남은 시간 {remaining}초'
        )
    elif cat_performance.phase == 'result':
        draw_tutorial_control_bubble(
            prompt=f'공연 종료! 접시 {cat_performance.survived_count}개를 지켰어!',
            hint='ENTER : 커튼 닫기'
        )


def draw_cat_closing():
    draw_background(play_open_image)
    game_ui.draw(
        CHAPTER3_PERFORMANCE_NAME,
        chapter=performance_chapter('cat'),
        subtitle='실전'
    )
    cat_performance.draw_stage()
    game_ui.draw_stars(cat_performance.star_rating)
    progress = min(cat_closing_time / SEAL_CLOSING_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(1.0 - progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_bear_prep():
    draw_background(ready_image)
    game_ui.draw(
        CHAPTER4_PERFORMANCE_NAME,
        chapter=performance_chapter('bear'),
        subtitle='준비'
    )
    frame = int(bear_preview_elapsed / 0.14) % 8
    draw_bear_sprite(
        frame, 2, 350, 280, BEAR_SPRITE_SIZE, BEAR_SPRITE_SIZE
    )
    mouse.draw()
    bear_prep_dialogue.draw()


def prepare_bear_performance():
    global bear_x, bear_y, bear_jump_start_x, bear_jump_target_x
    global bear_jump_elapsed, bear_jump_duration, bear_jump_height
    global bear_landing_pause, bear_play_elapsed, bear_animation_elapsed
    global bear_finish_elapsed, bear_closing_elapsed
    global bear_spotlight_covered_elapsed, bear_spotlight_unlit_elapsed
    global bear_star_rating
    global bear_is_jumping, bear_is_running

    bear_x = random.uniform(BEAR_STAGE_LEFT, BEAR_STAGE_RIGHT)
    bear_y = BEAR_STAGE_BASE_Y
    bear_jump_start_x = bear_x
    bear_jump_target_x = bear_x
    bear_jump_elapsed = 0.0
    bear_jump_duration = 1.0
    bear_jump_height = 110.0
    bear_landing_pause = 0.0
    bear_play_elapsed = 0.0
    bear_animation_elapsed = 0.0
    bear_finish_elapsed = 0.0
    bear_closing_elapsed = 0.0
    bear_spotlight_covered_elapsed = 0.0
    bear_spotlight_unlit_elapsed = 0.0
    bear_star_rating = 0
    bear_is_jumping = False
    bear_is_running = False


def start_bear_performance():
    global bear_play_elapsed, bear_landing_pause
    bear_play_elapsed = 0.0
    bear_landing_pause = random.uniform(0.1, 0.3)


def start_bear_action():
    global bear_jump_start_x, bear_jump_target_x
    global bear_jump_elapsed, bear_jump_duration, bear_jump_height
    global bear_is_jumping, bear_is_running

    bear_jump_start_x = bear_x
    bear_jump_elapsed = 0.0
    action = random.choice(('run_left', 'run_right', 'jump'))

    if action == 'jump':
        direction = random.choice((-1, 1))
        if (
            bear_x + direction * BEAR_JUMP_DISTANCE < BEAR_STAGE_LEFT
            or bear_x + direction * BEAR_JUMP_DISTANCE > BEAR_STAGE_RIGHT
        ):
            direction *= -1
        bear_jump_target_x = bear_x + direction * BEAR_JUMP_DISTANCE
        bear_jump_duration = random.uniform(0.65, 0.95)
        bear_jump_height = random.uniform(85.0, 145.0)
        bear_is_jumping = True
        bear_is_running = False
        pico2d.Mix_PlayChannelTimed(-1, bear_jump_sound.wav, 0, bear_jump_half_duration_ms)
        return

    direction = -1 if action == 'run_left' else 1
    available_distance = (
        bear_x - BEAR_STAGE_LEFT
        if direction < 0 else BEAR_STAGE_RIGHT - bear_x
    )
    if available_distance < 120:
        direction *= -1
        available_distance = (
            bear_x - BEAR_STAGE_LEFT
            if direction < 0 else BEAR_STAGE_RIGHT - bear_x
        )
    run_distance = min(random.uniform(180.0, 380.0), available_distance)
    bear_jump_target_x = bear_x + direction * run_distance
    run_speed = random.uniform(220.0, 340.0)
    bear_jump_duration = run_distance / run_speed
    bear_jump_height = 0.0
    bear_is_jumping = False
    bear_is_running = True


def draw_bear_sprite(frame, row, x, y, width, height, flip=False):
    source_x = round(frame * bear_image.w / 8)
    source_right = round((frame + 1) * bear_image.w / 8)
    source_y = round((2 - row) * bear_image.h / 3)
    source_top = round((3 - row) * bear_image.h / 3)
    bear_image.clip_composite_draw(
        source_x, source_y,
        source_right - source_x, source_top - source_y,
        0, 'h' if flip else '', x, y, width, height
    )


def draw_bear_opening():
    draw_background(play_open_image)
    draw_bear_sprite(
        0, 0, bear_x, bear_y, BEAR_SPRITE_SIZE, BEAR_SPRITE_SIZE,
        bear_jump_target_x < bear_jump_start_x
    )
    # 커튼이 열리는 동안은 암전 상태로 두고, 스포트라이트는 아직 비추지 않는다.
    draw_bear_stage_darkness()
    game_ui.draw(
        CHAPTER4_PERFORMANCE_NAME,
        chapter=performance_chapter('bear'),
        subtitle='실전'
    )
    progress = min(opening_time / OPENING_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_bear_play():
    draw_background(play_open_image)
    if game_state == BEAR_FINISH:
        frame = min(7, int(bear_finish_elapsed / 0.14))
        row = 2
    elif game_state in (BEAR_RESULT, BEAR_CLOSING):
        frame = 7
        row = 2
    else:
        frame = int(bear_animation_elapsed / 0.10) % 8
        row = 1 if bear_is_jumping else 0
    draw_bear_sprite(
        frame, row, bear_x, bear_y, BEAR_SPRITE_SIZE, BEAR_SPRITE_SIZE,
        bear_jump_target_x < bear_jump_start_x
    )
    draw_bear_stage_darkness()
    # light_3 원형 부분만 써서 포인터를 따라가는 빛으로 표시한다.
    light_source_width = round(bear_light_image.w / 2)
    bear_light_image.clip_draw(
        0, 0, light_source_width, bear_light_image.h,
        bear_spotlight_x, bear_spotlight_y,
        BEAR_SPOTLIGHT_SIZE, BEAR_SPOTLIGHT_SIZE
    )
    if spotlight_overlaps_bear():
        # 암전막과 조명 그림 위에 원본 스프라이트를 다시 그려 색을 살린다.
        draw_bear_sprite(
            frame, row, bear_x, bear_y, BEAR_SPRITE_SIZE, BEAR_SPRITE_SIZE,
            bear_jump_target_x < bear_jump_start_x
        )
    game_ui.draw(
        CHAPTER4_PERFORMANCE_NAME,
        chapter=performance_chapter('bear'),
        subtitle='실전'
    )
    if game_state == BEAR_RESULT:
        draw_tutorial_control_bubble(
            prompt=f'공연 종료! 별 {bear_star_rating}개를 받았어!',
            hint='ENTER : 커튼 닫기'
        )
    elif game_state == BEAR_FINISH:
        draw_tutorial_control_bubble(
            prompt='곰이 마지막 인사를 하고 있어!'
        )
    elif game_state == BEAR_PLAY:
        remaining = max(
            0, math.ceil(BEAR_PERFORMANCE_DURATION - bear_play_elapsed)
        )
        draw_tutorial_control_bubble(
            prompt='마우스로 곰을 따라가!\n스포트라이트 비춰줘!',
            hint=f'남은 시간 {remaining}초'
        )


def draw_bear_closing():
    draw_bear_play()
    progress = min(bear_closing_elapsed / SEAL_CLOSING_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(1.0 - progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


def draw_game_over():
    draw_background(play_image)
    curtain_left.draw(
        SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, SCREEN_WIDTH, SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH, SCREEN_HEIGHT
    )
    draw_bear_stage_darkness()
    final_result_total_font.draw(528, 485, '공연 종료', (255, 218, 150))
    final_result_font.draw(
        450, 420, '관객들이 지루해 공연장을 떠났어.', (255, 227, 185)
    )
    final_result_font.draw(
        548, 365, f'누적 별점  {game_ui.total_stars}개', (255, 218, 150)
    )
    final_result_detail_font.draw(
        515, 295, 'ENTER : 처음부터 다시 시작', (255, 227, 185)
    )
    game_ui.draw_gauge()
    draw_tutorial_control_bubble(
        prompt='괜찮아! 다시 공연을\n준비해 보자!',
        hint='ENTER : 처음부터'
    )


def performance_star_score(performance):
    scores = {
        'dog': dog_performance.star_rating,
        'seal': seal_performance.star_rating,
        'cat': cat_performance.star_rating,
        'bear': bear_star_rating,
    }
    return scores[performance]


def final_score_comment():
    total = game_ui.total_stars
    if total >= 10:
        return '최고야! 관객 모두\n기립박수 중이야!'
    if total >= 7:
        return '정말 멋졌어! 관객도\n신나게 즐겼어!'
    if total >= 4:
        return '잘 해냈어! 다음엔\n더 멋질 거야!'
    return '조금 아쉬웠어도\n끝까지 해낸 게 멋져!'


def draw_final_score_comment_bubble():
    bubble_x = 940
    bubble_y = 305
    control_dialogue_image.clip_composite_draw(
        0, 0,
        control_dialogue_image.w,
        control_dialogue_image.h,
        0, 'h',
        bubble_x, bubble_y, 300, 123
    )
    mouse_ui_image.clip_composite_draw(
        0, 0,
        mouse_ui_image.w,
        mouse_ui_image.h,
        0, 'h',
        1120, 227, 120, 80
    )

    lines = wrap_control_prompt(final_score_comment())
    first_line_y = bubble_y + 8 + (len(lines) - 1) * 9
    for line_index, text_line in enumerate(lines):
        control_dialogue_font.draw(
            bubble_x - 108,
            first_line_y - line_index * 18,
            text_line,
            (104, 58, 39)
        )
    tutorial_end_dialogue.hint_font.draw(
        bubble_x + 2, bubble_y - 19, 'ENTER : 커튼콜', (125, 85, 60)
    )


def draw_final_score():
    draw_background(play_open_image)
    curtain_left.draw(
        SCREEN_WIDTH / 2,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    draw_bear_stage_darkness()
    labels = {
        'dog': '강아지의 후프 점프',
        'seal': '물개의 공 받기',
        'cat': '고양이의 접시 돌리기',
        'bear': '곰의 스포트라이트',
    }

    elapsed_after_intro = final_score_elapsed - FINAL_SCORE_FIRST_REVEAL_DELAY
    if elapsed_after_intro >= 0:
        reveal_step = int(elapsed_after_intro / FINAL_SCORE_REVEAL_INTERVAL)
        current_spotlight = min(reveal_step, FINAL_SCORE_REVEAL_COUNT - 1)
        revealed_performances = min(reveal_step + 1, len(performance_order))
    else:
        current_spotlight = None
        revealed_performances = 0

    row_y_positions = (555, 455, 355, 255)
    final_result_font.draw(
        320, 652, '공연별 결과', (239, 205, 145)
    )

    for order_index, performance in enumerate(
        performance_order[:revealed_performances]
    ):
        y = row_y_positions[order_index]
        result = performance_star_score(performance)
        color = (
            (255, 218, 142)
            if current_spotlight == order_index
            else (235, 207, 163)
        )
        final_result_font.draw(
            72, y + 5,
            f'{order_index + 1}장',
            color
        )
        final_result_detail_font.draw(
            220, y + 5,
            labels[performance],
            color
        )
        for star_index in range(3):
            star_image = (
                result_star_fill if star_index < result
                else result_star_empty
            )
            star_image.draw(
                440 + star_index * 50, y + 12,
                42 * star_image.w / star_image.h, 42
            )

    if final_score_elapsed >= FINAL_SCORE_REVEAL_DURATION:
        final_result_font.draw(
            930, 652, '최종 스코어', (239, 205, 145)
        )
        final_result_total_font.draw(
            930, 560,
            f'{game_ui.total_stars} / 12',
            (255, 218, 142)
        )
        elapsed_after_total_reveal = (
            final_score_elapsed - FINAL_SCORE_REVEAL_DURATION
        )
        shown_total_stars = min(
            FINAL_SCORE_TOTAL_STAR_COUNT,
            int(elapsed_after_total_reveal / FINAL_SCORE_TOTAL_STAR_INTERVAL) + 1
        )
        for star_index in range(shown_total_stars):
            star_image = (
                result_star_fill
                if star_index < game_ui.total_stars
                else result_star_empty
            )
            arc_position = 1.0 - ((star_index - 5.5) / 5.5) ** 2
            star_image.draw(
                690 + star_index * 49,
                385 + 75 * arc_position,
                36 * star_image.w / star_image.h,
                36
            )
        if final_score_elapsed >= FINAL_SCORE_COMPLETE_DURATION:
            draw_final_score_comment_bubble()


def draw_curtain_call():
    draw_background(play_open_image)

    # 다섯 캐릭터가 타이틀 화면처럼 중앙을 향해 한 줄로 인사한다.
    frame = int(curtain_call_elapsed / 0.16) % 8

    seal_x = 350
    seal_floor_y = DogPerformance.DOG_FLOOR_Y
    seal_width = 185
    seal_performance.seal_frame = frame
    seal_performance._draw_seal(
        x=seal_x,
        row_name='caught',
        floor_y=seal_floor_y,
        width=seal_width
    )
    dog_performance.frame_index = frame
    dog_performance.arrived = True
    dog_performance._draw_dog(
        x=510, width=130, height=116, feet_y=DogPerformance.DOG_FLOOR_Y
    )

    mouse.width = 72
    mouse.height = 92
    mouse.draw(x=640, feet_y=DogPerformance.DOG_FLOOR_Y, row=1)
    mouse.width = 82
    mouse.height = 105

    cat_performance._draw_cat(
        x=770,
        frame=frame,
        row=1,
        width=130,
        feet_y=DogPerformance.DOG_FLOOR_Y,
        source_top=15
    )
    draw_bear_sprite(
        frame, 2, 930,
        DogPerformance.DOG_FLOOR_Y + 205 / 2 - 2,
        205, 205
    )

    draw_curtain_call_flowers()
    draw_curtain_call_confetti()

    progress = min(curtain_call_elapsed / CURTAIN_CALL_OPEN_DURATION, 1.0)
    move_distance = CURTAIN_MOVE_DISTANCE * smooth_step(progress)
    curtain_left.draw(
        SCREEN_WIDTH / 2 - move_distance,
        SCREEN_HEIGHT / 2,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )
    curtain_right.draw(
        SCREEN_WIDTH / 2 + move_distance,
        SCREEN_HEIGHT / 2 + RIGHT_CURTAIN_Y_OFFSET,
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )

    if return_button_pressed and return_button_hover:
        button_image = title_return_button_pressed
    elif return_button_hover:
        button_image = title_return_button_hover
    else:
        button_image = title_return_button_normal

    button_image.draw(
        RETURN_BUTTON_X,
        RETURN_BUTTON_Y,
        RETURN_BUTTON_DRAW_SIZE,
        RETURN_BUTTON_DRAW_SIZE
    )
    return_button_font.draw(
        RETURN_BUTTON_X - 65,
        RETURN_BUTTON_Y,
        '타이틀로 돌아가기',
        (104, 58, 39)
    )


def draw_curtain_call_confetti():
    for piece in curtain_call_confetti:
        left, top, width, height = piece['frame']
        sway = math.sin(curtain_call_elapsed * 2 + piece['phase']) * 18
        confetti_image.clip_composite_draw(
            left, confetti_image.h - top - height, width, height,
            piece['angle'], '', piece['x'] + sway, piece['y'],
            piece['size'] * width / height, piece['size']
        )


def curtain_call_audience_count():
    score = max(0, min(12, game_ui.total_stars))
    return 2 + round(score * (len(AUDIENCE_ORDER) - 2) / 12)


def update_curtain_call_flowers(dt):
    global curtain_call_flower_timer
    curtain_call_flower_timer -= dt
    audience_count = curtain_call_audience_count()
    flower_limit = round(90 * audience_count / len(AUDIENCE_ORDER))
    if curtain_call_flower_timer <= 0 and len(curtain_call_flowers) < flower_limit:
        visible_seats = AUDIENCE_ORDER[len(AUDIENCE_ORDER) - audience_count:]
        seat = random.choice(visible_seats)
        start_x = AUDIENCE_SEAT_CENTERS[seat] * SCREEN_WIDTH / 1672
        curtain_call_flowers.append({
            'start_x': start_x,
            'end_x': max(90, min(1190, start_x + random.uniform(-140, 140))),
            'end_y': random.uniform(140, 230),
            'duration': random.uniform(1.0, 1.6),
            'elapsed': 0.0,
            'kind': random.randrange(6),
            'angle': random.uniform(-math.pi, math.pi),
            'spin': random.uniform(-5, 5),
            'size': random.uniform(58, 74),
        })
        curtain_call_flower_timer = random.uniform(0.4, 0.8) * len(AUDIENCE_ORDER) / audience_count
    for flower in curtain_call_flowers:
        flower['elapsed'] = min(flower['duration'], flower['elapsed'] + dt)


def draw_curtain_call_flowers():
    frame_width = flower_image.w // 3
    frame_height = flower_image.h // 2
    for flower in sorted(curtain_call_flowers, key=lambda item: -item['end_y']):
        progress = flower['elapsed'] / flower['duration']
        x = flower['start_x'] + (flower['end_x'] - flower['start_x']) * progress
        y = 40 + (flower['end_y'] - 40) * progress + math.sin(math.pi * progress) * 190
        angle = flower['angle'] + flower['spin'] * flower['elapsed']
        kind = flower['kind']
        flower_image.clip_composite_draw(
            (kind % 3) * frame_width,
            (1 - kind // 3) * frame_height,
            frame_width, frame_height, angle, '', x, y,
            flower['size'], flower['size']
        )


def spotlight_overlaps_bear():
    # 투명 여백을 제외한 곰 실루엣을 타원으로 보고, 빛의 밝은 중심부만 겹침에 사용.
    bear_radius_x = BEAR_SILHOUETTE_RADIUS_X
    bear_radius_y = BEAR_SILHOUETTE_RADIUS_Y
    bright_spot_radius = BEAR_SPOTLIGHT_BRIGHT_RADIUS
    dx = abs(bear_spotlight_x - bear_x)
    dy = abs(bear_spotlight_y - bear_y)
    expanded_x = bear_radius_x + bright_spot_radius
    expanded_y = bear_radius_y + bright_spot_radius
    return (
        (dx / expanded_x) ** 2 + (dy / expanded_y) ** 2
        <= 1.0
    )


def draw_bear_stage_darkness():
    pico2d.SDL_SetRenderDrawBlendMode(
        pico2d_backend.renderer, pico2d.SDL_BLENDMODE_BLEND
    )
    draw_rectangle(
        0, 0, SCREEN_WIDTH, SCREEN_HEIGHT,
        r=0, g=0, b=0, a=185, filled=True
    )


# --------------------------------------------------
# 전체 화면 그리기
# --------------------------------------------------

def draw():
    clear_canvas()

    if game_state == TITLE:
        draw_title()

    elif game_state == READY:
        draw_ready()

    elif game_state == TUTORIAL:
        draw_tutorial()

    elif game_state == TUTORIAL_PREP:
        draw_tutorial_prep()

    elif game_state == OPENING:
        draw_opening()

    elif game_state == PLAY:
        draw_play()

    elif game_state == TUTORIAL_PLAY:
        draw_tutorial_play()

    elif game_state == CHAPTER1_INTRO:
        draw_chapter1_intro()

    elif game_state == CHAPTER1_PREP:
        draw_chapter1_prep()

    elif game_state == DOG_OPENING:
        draw_dog_opening()

    elif game_state == DOG_PLAY:
        draw_dog_play()

    elif game_state == INTERMISSION:
        draw_intermission()

    elif game_state == DOG_READY:
        draw_dog_ready()

    elif game_state == SEAL_PREP:
        draw_seal_prep()

    elif game_state == SEAL_OPENING:
        draw_seal_opening()

    elif game_state == SEAL_PLAY:
        draw_seal_play()

    elif game_state == SEAL_CLOSING:
        draw_seal_closing()

    elif game_state == CAT_PREP:
        draw_cat_prep()

    elif game_state == CAT_OPENING:
        draw_cat_opening()

    elif game_state == CAT_READY:
        draw_cat_ready()

    elif game_state == CAT_CLOSING:
        draw_cat_closing()

    elif game_state == BEAR_PREP:
        draw_bear_prep()

    elif game_state == BEAR_OPENING:
        draw_bear_opening()

    elif game_state == BEAR_PLAY:
        draw_bear_play()

    elif game_state == BEAR_FINISH:
        draw_bear_play()

    elif game_state == BEAR_RESULT:
        draw_bear_play()

    elif game_state == BEAR_CLOSING:
        draw_bear_closing()

    elif game_state == GAME_OVER:
        draw_game_over()

    elif game_state == FINAL_SCORE:
        draw_final_score()

    elif game_state == CURTAIN_CALL:
        draw_curtain_call()

    draw_settings_icon()
    if settings_open:
        draw_settings()
    update_canvas()


# --------------------------------------------------
# 메인 함수
# --------------------------------------------------

def main():
    global running, game_state
    global title_image, ready_image, play_image, play_open_image
    global audience_image
    global flower_image, confetti_image
    global settings_panel, settings_bar, settings_close_image, settings_icon
    global settings_font, settings_heading_font
    global curtain_open_sound, curtain_close_sound, dog_jump_sound, seal_launch_sound, seal_flight_sound, seal_catch_sound
    global cat_plate_break_sound, cat_plate_spin_sound
    global bear_bicycle_sound, bear_jump_sound, bear_jump_half_duration_ms
    global curtain_call_applause, final_star_sound, performance_result_sound, button_click_sound, prop_place_sound, prop_drag_sound
    global game_over_sound
    global performance_finish_sound, performance_failure_sound, dialogue_page_sound, dialogue_page_source
    global tutorial_ui_popup_sound
    global curtain_left, curtain_right
    global title_return_button_normal, title_return_button_hover
    global title_return_button_pressed
    global return_button_font
    global start_button_font
    global mouse, dialogue, tutorial, tutorial_prep, game_ui
    global dog_performance, seal_performance, cat_performance
    global guide_font
    global control_dialogue_font
    global control_arrow_font
    global final_result_font, final_result_detail_font, final_result_total_font
    global result_star_fill, result_star_empty
    global title_music, tutorial_music, preparation_music, performance_music
    global result_music, curtain_call_music, active_music
    global mouse_ui_image, control_dialogue_image
    global tutorial_end_dialogue, dog_prep_dialogue, seal_prep_dialogue
    global cat_prep_dialogue
    global bear_prep_dialogue, bear_image, bear_light_image
    global is_hover, is_pressed, opening_time

    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    curtain_open_sound = load_wav(asset_path('bgm', '30927557-002_showercurtain_open_medium-124277.mp3'))
    curtain_close_sound = load_wav(asset_path('bgm', '30927557-005_showercurtain_close_medium-124281.mp3'))
    dog_jump_sound = load_wav(asset_path('bgm', 'freesound_gamestudio-bar-increase-cartoon-funny-jump-384919.mp3'))
    seal_launch_sound = load_wav(asset_path('bgm', 'floraphonic-near-miss-swing-whoosh-7-233431.mp3'))
    seal_catch_sound = load_wav(asset_path('bgm', 'universfield-bubble-pop-02-293341.mp3'))
    seal_flight_sound = load_wav(asset_path('bgm', 'voicebosch-falling-whistle-cartoon-180579.mp3'))
    cat_plate_break_sound = load_wav(asset_path('bgm', 'dragon-studio-glass-breaking-386153.mp3'))
    cat_plate_spin_sound = load_wav(asset_path('bgm', 'universfield-cartoon-swirl-229171.mp3'))
    cat_plate_spin_sound.set_volume(32)
    bear_bicycle_sound = load_wav(asset_path('bgm', 'bfcmusic-bicycle-wheel-sfx-1-304068.mp3'))
    bear_jump_sound = load_wav(asset_path('bgm', 'digitalstore07-horn-430368.mp3'))
    curtain_call_applause = load_wav(asset_path('bgm', 'freesound_community-applause-small-audience-97257.mp3'))
    final_star_sound = load_wav(asset_path('bgm', 'benkirb-shine-5-268908.mp3'))
    final_star_sound.set_volume(48)
    performance_result_sound = load_wav(asset_path('bgm', 'benkirb-shine-1-268902.mp3'))
    button_click_sound = load_wav(asset_path('bgm', 'universfield-bubble-pop-05-323639.mp3'))
    prop_place_sound = load_wav(asset_path('bgm', 'freesound_community-sliding-chair-47711.mp3'))
    game_over_sound = load_wav(asset_path('bgm', 'universfield-marimba-game-over-250960.mp3'))
    performance_finish_sound = load_wav(asset_path('bgm', 'amazed-animal-crossing.mp3'))
    performance_failure_sound = load_wav(asset_path('bgm', 'chisper-8-bit-error-buzz-634755.mp3'))
    dialogue_page_source = load_wav(asset_path('bgm', 'makigai_maimai-paper-245786.mp3'))
    tutorial_ui_popup_sound = load_wav(asset_path('bgm', 'mikeaveloo-soft_pop-538611.mp3'))
    dialogue_page_sound = dialogue_page_source
    prop_drag_sound = prop_place_sound
    button_click_sound.set_volume(64)
    bear_jump_sound.set_volume(64)
    audio_frequency = ctypes.c_int()
    audio_format = ctypes.c_uint16()
    audio_channels = ctypes.c_int()
    if pico2d.Mix_QuerySpec(ctypes.byref(audio_frequency), ctypes.byref(audio_format), ctypes.byref(audio_channels)):
        bytes_per_second = audio_frequency.value * audio_channels.value * (audio_format.value & 0xff) // 8
        if bytes_per_second:
            bear_jump_half_duration_ms = max(1, round(bear_jump_sound.wav.contents.alen * 500 / bytes_per_second))
            page_chunk = dialogue_page_source.wav.contents
            frame_bytes = audio_channels.value * (audio_format.value & 0xff) // 8
            page_skip = round(audio_frequency.value * 0.38) * frame_bytes
            if page_chunk.alen > page_skip:
                page_start = ctypes.addressof(page_chunk.abuf.contents) + page_skip
                page_samples = ctypes.cast(page_start, ctypes.POINTER(ctypes.c_uint8))
                page_trimmed = pico2d.Mix_QuickLoad_RAW(page_samples, page_chunk.alen - page_skip)
                if page_trimmed:
                    dialogue_page_sound = pico2d.Wav(page_trimmed)
            chunk = prop_place_sound.wav.contents
            if chunk.alen > bytes_per_second:
                start = ctypes.addressof(chunk.abuf.contents) + bytes_per_second
                samples = ctypes.cast(start, ctypes.POINTER(ctypes.c_uint8))
                trimmed = pico2d.Mix_QuickLoad_RAW(samples, chunk.alen - bytes_per_second)
                if trimmed:
                    prop_drag_sound = pico2d.Wav(trimmed)
    prop_drag_sound.set_volume(64)
    dialogue_page_sound.set_volume(64)
    seal_flight_sound.set_volume(48)
    curtain_open_sound.set_volume(36)
    curtain_close_sound.set_volume(36)
    settings_panel = load_image(asset_path('ui', 'sound_ui.png'))
    settings_bar = load_image(asset_path('ui', 'sound_bar.png'))
    settings_close_image = load_image(asset_path('ui', 'close.png'))
    settings_icon = load_image(asset_path('ui', 'sound.png'))
    settings_font = load_font(asset_path('fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'), 20)
    settings_heading_font = load_font(asset_path('fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'), 30)
    pico2d.Mix_VolumeMusic(round(music_volume * 128))
    pico2d.Mix_Volume(-1, round(effects_volume * 128))

    # 배경 이미지
    title_image = load_image(
        asset_path('background', 'title.png')
    )

    ready_image = load_image(
        asset_path('background', 'circus_stage_back.png')
    )

    play_image = load_image(
        asset_path('background', 'stage_no_people.png')
    )

    play_open_image = load_image(
        asset_path('background', 'stage_no_people.png')
    )
    audience_image = load_image(asset_path('background', 'people.png'))
    flower_image = load_image(asset_path('props', 'flower.png'))
    confetti_image = load_image(asset_path('props', 'Confetti.png'))
    title_music = load_music(
        asset_path('bgm', '102 - New Year\'s Day.mp3')
    )
    tutorial_music = load_music(
        asset_path('bgm', '077 - 2 AM (Cherry).mp3')
    )
    preparation_music = load_music(
        asset_path('bgm', '107 - Foot Race.mp3')
    )
    performance_music = load_music(
        asset_path('bgm', '099 - Happy New Year!.mp3')
    )
    result_music = load_music(
        asset_path('bgm', '120 - New Year\'s Countdown (5 Minutes).mp3')
    )
    curtain_call_music = load_music(
        asset_path('bgm', '108 - Ball Toss.mp3')
    )

    # 커튼 이미지
    curtain_left = load_image(
        asset_path('curtains', 'curtain_left_closed.png')
    )

    curtain_right = load_image(
        asset_path('curtains', 'curtain_right_closed.png')
    )

    # 타이틀 시작 버튼과 커튼콜 복귀 버튼에서 함께 쓰는 상태별 티켓 이미지
    title_return_button_normal = load_image(
        asset_path('ui', 'title_return_button_normal.png')
    )
    title_return_button_hover = load_image(
        asset_path('ui', 'title_return_button_hover.png')
    )
    title_return_button_pressed = load_image(
        asset_path('ui', 'title_return_button_pressed.png')
    )
    result_star_fill = load_image(
        asset_path('ui', 'star2_fill.png')
    )
    result_star_empty = load_image(
        asset_path('ui', 'star2_empty.png')
    )

    mouse_ui_image = load_image(
        asset_path('ui', 'mouse_ui.png')
    )
    control_dialogue_image = load_image(
        asset_path('ui', 'dialogue_flipped.png')
    )

    # 안내 폰트
    guide_font = load_font(
        'C:/Windows/Fonts/arialbd.ttf',
        28
    )
    control_dialogue_font = load_font(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'assets', 'fonts', 'Griun_Fromsol-Rg.ttf'
        ),
        16
    )
    control_arrow_font = load_font(
        'C:/Windows/Fonts/seguisym.ttf',
        16
    )
    return_button_font = load_font(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'assets', 'fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'
        ),
        17
    )
    start_button_font = load_font(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'assets', 'fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'
        ),
        28
    )
    final_result_font = load_font(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'assets', 'fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'
        ),
        24
    )
    final_result_detail_font = load_font(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'assets', 'fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'
        ),
        17
    )
    final_result_total_font = load_font(
        os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            'assets', 'fonts', 'Hakgyoansim Dunggeunmiso TTF B.ttf'
        ),
        40
    )

    # 게임 객체 생성
    mouse = Mouse()
    dialogue = Dialogue()
    dialogue.finished_hint = 'ENTER : 튜토리얼 시작'
    tutorial = Tutorial()
    tutorial_prep = TutorialPrep()
    game_ui = GameUI()
    dog_performance = DogPerformance()
    seal_performance = SealPerformance()
    cat_performance = CatPerformance()
    tutorial_end_dialogue = Dialogue()
    tutorial_end_dialogue.lines = [
        '멋진 인사였어!',
        '오! 관객이 별을 줬어!',
        '튜토리얼 공연은 여기서 끝이야.',
        '다시 무대 뒤로 돌아가자!'
    ]
    tutorial_end_dialogue.finished_hint = 'ENTER : 튜토리얼 완료'

    dog_prep_dialogue = Dialogue()
    dog_prep_dialogue.lines = [
        '이번 공연은 강아지의 후프 점프야!',
        '강아지는 저쪽에서부터 달릴 거야.',
        '강아지가 뛰어넘을 후프를 드래그해 배치해줘.',
        '후프는 최대 5개까지 배치할 수 있어. ',
        '더 많이 성공할수록 좋은 점수를 받을 수 있어. 실패하지 않게 적당히 배치해봐!',
        '배치가 끝나면 ENTER를 눌러 공연을 시작하자!'
    ]
    dog_prep_dialogue.finished_hint = 'ENTER : 공연 시작'

    seal_prep_dialogue = Dialogue()
    seal_prep_dialogue.lines = [
        '이번 공연은 물개가 받기 쉽게 공을 던져주는 거야!',
        '왼쪽 아래 발사대를 무대 위에 놓고, 공을 발사대 입구에 끌어 장전해.',
        '준비가 끝나면 ENTER를 눌러 커튼을 열자!'
    ]
    seal_prep_dialogue.finished_hint = 'ENTER : 공연 준비 완료'

    cat_prep_dialogue = Dialogue()
    cat_prep_dialogue.lines = [
        '이번 공연은 고양이의 접시 돌리기야!',
        '먼저 막대기를 고양이 위에 드래그해 배치해줘.',
        '막대기를 놓으면 접시를 막대 꼭대기로 끌어 올려줘.',
        '준비가 끝나면 ENTER를 눌러 커튼을 열자!'
    ]
    cat_prep_dialogue.x = 960
    cat_prep_dialogue.width = 500
    cat_prep_dialogue.finished_hint = 'ENTER'

    bear_image = load_image(asset_path('characters', 'bear.png'))
    bear_light_image = load_image(asset_path('props', 'light_3.png'))
    bear_light_image.opacify(0.5)
    bear_prep_dialogue = Dialogue()
    bear_prep_dialogue.lines = [
        '이번 공연은 곰의 자전거 공연이야!',
        '곰은 자전거를 타고 무대 곳곳을 돌아다닐 거야.',
        '마우스를 움직여 스포트라이트를 곰에게 계속 비춰줘!',
        '곰을 오래 비출수록 더 좋은 점수를 받을 수 있어.',
        '곰이 움직여도 스포트라이트를 놓치지 말고 비춰줘!'
    ]
    bear_prep_dialogue.finished_hint = 'ENTER : 커튼 열기'

    # 초기 상태
    running = True
    game_state = TITLE

    is_hover = False
    is_pressed = False
    opening_time = 0.0

    # 메인 루프
    last_time = get_time()

    while running:
        current_time = get_time()
        dt = current_time - last_time
        last_time = current_time

        handle_events()
        update(dt)
        draw()

        delay(0.01)

    if active_music is not None:
        active_music.stop()
        active_music = None
    close_canvas()


if __name__ == '__main__':
    main()
