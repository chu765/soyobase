# -*- coding: utf-8 -*-
"""
优雅五子棋 —— 最终美化版
- 柔和木色调棋盘 + 坐标标签 + 悬浮高亮
- 径向渐变棋子 + 阴影 + 高光，立体感强
- 胜利动画：粒子特效 + 呼吸缩放文字
- 统一暖色系面板 + 按钮阴影 + 图标化提示
"""

import pygame
import sys
import math
import random
import os

# ===================== 基础配置 =====================
WINDOW_TITLE = "优雅五子棋"

# 棋盘配置（动态，由 apply_board_config 设置）
BOARD_ROWS = 15
BOARD_COLS = 15
CELL_SIZE = 34
BOARD_PADDING = 38
BOARD_MARGIN_LEFT = 28
WINDOW_WIDTH = 810
WINDOW_HEIGHT = 620

# 计算尺寸（由 compute_board_layout 更新）
BOARD_GRID_W = 0
BOARD_GRID_H = 0
BOARD_TOTAL_W = 0
BOARD_TOTAL_H = 0
BOARD_LEFT = 0
BOARD_TOP = 0
BOARD_RIGHT = 0
BOARD_BOTTOM = 0
GRID_LEFT = 0
GRID_TOP = 0
STAR_POINTS = []


def compute_board_layout():
    """根据当前 BOARD_* 常量重新计算所有派生尺寸"""
    global BOARD_GRID_W, BOARD_GRID_H, BOARD_TOTAL_W, BOARD_TOTAL_H
    global BOARD_LEFT, BOARD_TOP, BOARD_RIGHT, BOARD_BOTTOM
    global GRID_LEFT, GRID_TOP
    BOARD_GRID_W = (BOARD_COLS - 1) * CELL_SIZE
    BOARD_GRID_H = (BOARD_ROWS - 1) * CELL_SIZE
    BOARD_TOTAL_W = BOARD_GRID_W + BOARD_PADDING * 2
    BOARD_TOTAL_H = BOARD_GRID_H + BOARD_PADDING * 2
    BOARD_LEFT = BOARD_MARGIN_LEFT
    BOARD_TOP = (WINDOW_HEIGHT - BOARD_TOTAL_H) // 2
    BOARD_RIGHT = BOARD_LEFT + BOARD_TOTAL_W
    BOARD_BOTTOM = BOARD_TOP + BOARD_TOTAL_H
    GRID_LEFT = BOARD_LEFT + BOARD_PADDING
    GRID_TOP = BOARD_TOP + BOARD_PADDING


def apply_board_config(variant):
    """根据游戏模式设置棋盘和窗口尺寸"""
    global BOARD_ROWS, BOARD_COLS, CELL_SIZE, BOARD_PADDING, BOARD_MARGIN_LEFT
    global WINDOW_WIDTH, WINDOW_HEIGHT, STAR_POINTS

    if variant == "arena":
        BOARD_ROWS = BOARD_COLS = 25
        CELL_SIZE = 22
        BOARD_PADDING = 28
        BOARD_MARGIN_LEFT = 22
        WINDOW_WIDTH, WINDOW_HEIGHT = 880, 680
        STAR_POINTS = [
            (3, 3), (3, 12), (3, 21),
            (12, 3), (12, 12), (12, 21),
            (21, 3), (21, 12), (21, 21),
        ]
    else:
        BOARD_ROWS = BOARD_COLS = 15
        CELL_SIZE = 34
        BOARD_PADDING = 38
        BOARD_MARGIN_LEFT = 28
        WINDOW_WIDTH, WINDOW_HEIGHT = 810, 620
        STAR_POINTS = [
            (3, 3), (3, 7), (3, 11),
            (7, 3), (7, 7), (7, 11),
            (11, 3), (11, 7), (11, 11),
        ]
    compute_board_layout()
    # 预渲染棋子（尺寸可能改变）
    global PIECE_BLACK_SURF, PIECE_WHITE_SURF, PIECE_SHADOW_SURF, PIECE_RADIUS
    PIECE_BLACK_SURF, PIECE_WHITE_SURF, PIECE_SHADOW_SURF, PIECE_RADIUS = \
        _pre_render_piece_surfaces()


# 初始化为经典模式（仅计算布局，棋子渲染由后续模块级代码完成）
compute_board_layout()

# ===================== 配色方案（暖木系） =====================
# 背景
COLOR_BG = (248, 243, 234)
COLOR_PANEL_BG = (237, 228, 212)

# 棋盘
COLOR_BOARD_SHADOW = (130, 100, 65, 160)
COLOR_BOARD_BEVEL_OUT = (170, 135, 85)      # 外框
COLOR_BOARD_BEVEL_HI = (215, 178, 120)       # 内框高光
COLOR_BOARD_BEVEL_LO = (140, 105, 60)        # 内框暗边
COLOR_BOARD_FACE = (222, 200, 150)           # 棋盘面板底色
COLOR_GRID_LINE = (72, 50, 20)               # 网格线
COLOR_STAR = (72, 50, 20)                    # 星位
COLOR_LABEL_TEXT = (130, 100, 65)            # 坐标标签

# 棋子
COLOR_BLACK = (28, 28, 30)
COLOR_BLACK_HIGHLIGHT = (100, 100, 105)
COLOR_WHITE = (248, 248, 248)
COLOR_WHITE_HIGHLIGHT = (255, 255, 255)
COLOR_PIECE_SHADOW = (110, 85, 45)           # 棋子投影
COLOR_HOVER_HIGHLIGHT = (255, 220, 140, 120)  # 悬浮高亮（半透明）

# 面板
COLOR_DIVIDER = (185, 162, 125)
COLOR_PANEL_TITLE = (70, 45, 22)
COLOR_PANEL_SEP = (200, 180, 148)
COLOR_PANEL_CARD_BG = (243, 236, 222)
COLOR_TURN_BLACK = (45, 30, 15)
COLOR_TURN_WHITE = (130, 110, 80)
COLOR_HINT = (155, 130, 100)

# 按钮
COLOR_BTN_RESTART = (130, 170, 130)
COLOR_BTN_RESTART_HOVER = (155, 195, 155)
COLOR_BTN_UNDO = (180, 158, 125)
COLOR_BTN_UNDO_HOVER = (205, 180, 145)
COLOR_BTN_QUIT = (200, 120, 115)
COLOR_BTN_QUIT_HOVER = (222, 145, 140)
COLOR_BTN_MODE_NORMAL = (140, 160, 185)
COLOR_BTN_MODE_HOVER = (165, 185, 210)
COLOR_BTN_TEXT = (255, 254, 248)
COLOR_BTN_BORDER = (145, 115, 80)
COLOR_BTN_SHADOW = (120, 90, 55, 100)

# 胜利动画
COLOR_PARTICLE_GOLD = (255, 230, 80)
COLOR_PARTICLE_WHITE = (255, 255, 240)
COLOR_PARTICLE_RED = (255, 100, 80)

# 竞技模式
COLOR_ARENA_HP_BG = (210, 195, 170)
COLOR_ARENA_HP_FILL = (130, 185, 130)
COLOR_ARENA_HP_FILL_LOW = (210, 110, 100)
COLOR_ARENA_HP_TEXT = (55, 35, 15)
COLOR_ARENA_HIGHLIGHT_GLOW = (255, 230, 60, 180)
COLOR_ARENA_FLASH = (255, 255, 100)
COLOR_ARENA_FLASH2 = (255, 80, 40)
COLOR_ARENA_GREEN_FLASH = (100, 255, 80)
COLOR_ARENA_GREEN_FLASH2 = (50, 200, 60)
COLOR_ARENA_RED_MARK = (220, 60, 40)
COLOR_ARENA_HEAL_POINT = (80, 240, 100)

# Toast 提示
COLOR_TOAST_BG = (80, 45, 18)
COLOR_TOAST_BG_WARN = (92, 28, 18)
COLOR_TOAST_TEXT = (255, 245, 228)
COLOR_TOAST_WARN_TEXT = (255, 180, 170)

# 字体 —— 直接加载系统 TTF/TTC 文件，确保中文正常显示
_CJK_FONT_PATHS = [
    # Windows 字体目录
    os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "msyh.ttc"),
    os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "msyhbd.ttc"),
    os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "simhei.ttf"),
    os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "simsun.ttc"),
    os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "simkai.ttf"),
    os.path.join(os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "simfang.ttf"),
    # macOS 字体目录
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    # Linux 常见中文字体
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
]


def _find_cjk_font_path():
    """查找第一个可用的中文字体文件路径"""
    for path in _CJK_FONT_PATHS:
        if os.path.isfile(path):
            return path
    return None


def make_font(size):
    """创建中文字体：优先用系统 TTF 文件，确保中文正常渲染"""
    path = _find_cjk_font_path()
    if path:
        try:
            return pygame.font.Font(path, size)
        except Exception:
            pass
    # 最终回退：尝试 SysFont
    for name in ["Microsoft YaHei", "SimHei", "SimSun", "KaiTi", "FangSong",
                 "Noto Sans CJK SC", "WenQuanYi Micro Hei", "PingFang SC"]:
        try:
            font = pygame.font.SysFont(name, size)
            # 验证字体是否真的支持中文（用"棋"字测试）
            test_surf = font.render("棋", True, (0, 0, 0))
            if test_surf.get_width() > size // 2:
                return font
        except Exception:
            continue
    return pygame.font.Font(None, size)


# ===================== 游戏状态 =====================
PLAYER_NONE = 0
PLAYER_BLACK = 1
PLAYER_WHITE = 2

board_state = [[PLAYER_NONE for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
current_player = PLAYER_BLACK
game_over = False
winner = PLAYER_NONE
move_history = []
toast_message = ""
toast_timer = 0
TOAST_DURATION = 90

game_mode = "pvp"
ai_move_pending = False
ai_move_countdown = 0
AI_DELAY = 25

last_move_pos = None                    # 最近一次落子位置 (row, col)，用于淡蓝微光提示

# 动画状态
animation_frame = 0                    # 全局帧计数器（用于所有动画）
victory_particles = []                 # 胜利粒子列表
hover_pos = None                       # 当前悬浮的棋盘交叉点 (row, col) 或 None

# 页面状态
game_state = "start"                   # "start" | "playing"
game_variant = "classic"               # "classic" | "arena"
show_rules = False                     # 规则弹窗

# 竞技模式状态
ARENA_INIT_HP = 14
arena_hp_black = ARENA_INIT_HP
arena_hp_white = ARENA_INIT_HP
arena_hp_display_black = float(ARENA_INIT_HP)
arena_hp_display_white = float(ARENA_INIT_HP)
arena_phase = "normal"                 # "normal" | "highlight" | "chain_place"
arena_winning_cells = []               # 五连棋子坐标列表 [(r,c), ...]
arena_highlight_timer = 0              # 高光动画计时器
arena_penalty_from = PLAYER_NONE       # 本轮五连方（被扣血方）
arena_removed_positions = []           # 本轮被移除的五连位置（前者）
arena_chain_winning_cells = []         # 后者（B）五连棋子坐标（绿色闪烁用）
arena_chain_highlight_timer = 0        # 后者五连绿色闪烁计时器
arena_heal_positions = []              # 绿色回血光点位置 [(r,c), ...]
arena_heal_move_counter = 0            # 步数计数器（每25步刷新光点）
ARENA_HEAL_COUNT = 3                   # 每次刷新的光点数量
ARENA_HEAL_REFRESH = 25                # 每N步刷新一次光点
ARENA_HEAL_PROXIMITY = 3               # 近棋判定距离（格数）


# ===================== 工具函数 =====================
def _create_radial_gradient_surface(radius, center_color, edge_color,
                                     highlight_color, highlight_offset=(0.30, 0.28)):
    """创建棋子径向渐变表面，模拟 3D 立体光泽。
    
    参数:
      radius: 棋子半径
      center_color: 中心颜色（亮色）
      edge_color: 边缘颜色（暗色，模拟弧度）
      highlight_color: 高光点颜色
      highlight_offset: 高光偏移比例 (x_ratio, y_ratio)
    
    返回一个带透明通道的 pygame.Surface。
    """
    size = radius * 2 + 4
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx = cy = size // 2

    # 多层叠加实现平滑渐变
    for i in range(radius, 0, -1):
        ratio = i / radius
        # 使用三次方缓入使边缘渐变更自然
        t = ratio ** 2.2
        r = int(center_color[0] * t + edge_color[0] * (1 - t))
        g = int(center_color[1] * t + edge_color[1] * (1 - t))
        b = int(center_color[2] * t + edge_color[2] * (1 - t))
        alpha = 255 if i > radius - 2 else 240
        pygame.draw.circle(surf, (r, g, b, alpha), (cx, cy), i)

    # 高光点（左上偏移）
    hx = int(cx - radius * highlight_offset[0])
    hy = int(cy - radius * highlight_offset[1])
    hr = max(radius // 3, 3)
    # 高光用多层小圈叠加
    for i in range(hr, 0, -1):
        a = int(160 * i / hr) if i > hr // 2 else int(220 * i / (hr // 2))
        pygame.draw.circle(surf, (*highlight_color[:3], a), (hx, hy), i)

    return surf


def _pre_render_piece_surfaces():
    """预渲染棋子表面，避免每帧重复创建"""
    r = CELL_SIZE // 2 - 2
    black_surf = _create_radial_gradient_surface(
        r, (90, 88, 85), COLOR_BLACK, COLOR_BLACK_HIGHLIGHT)
    white_surf = _create_radial_gradient_surface(
        r, (252, 250, 248), (195, 190, 182), COLOR_WHITE_HIGHLIGHT, (0.28, 0.26))
    shadow_surf = pygame.Surface((r * 2 + 6, r * 2 + 6), pygame.SRCALPHA)
    pygame.draw.circle(shadow_surf, (0, 0, 0, 90), (r + 3, r + 3), r)
    return black_surf, white_surf, shadow_surf, r


PIECE_BLACK_SURF, PIECE_WHITE_SURF, PIECE_SHADOW_SURF, PIECE_RADIUS = \
    _pre_render_piece_surfaces()


# ===================== 棋盘绘制 =====================
def draw_right_panel(screen):
    """绘制右侧控制面板背景，面板外框与棋盘边框上下对齐"""
    panel_x = BOARD_RIGHT + 14
    panel_w = WINDOW_WIDTH - panel_x
    # 面板范围与棋盘上下严格对齐
    panel_rect = pygame.Rect(panel_x, BOARD_TOP, panel_w, BOARD_TOTAL_H)
    pygame.draw.rect(screen, COLOR_PANEL_BG, panel_rect)
    # 外框，与棋盘外框风格统一
    pygame.draw.rect(screen, COLOR_BOARD_BEVEL_OUT, panel_rect, 2, border_radius=4)


def draw_board(screen):
    """绘制棋盘：双层阴影 → 木框 → 面板 → 网格 → 星位 → 坐标标签"""
    # 1. 外层阴影（大而淡）
    shadow_outer = pygame.Surface((BOARD_TOTAL_W + 12, BOARD_TOTAL_H + 12),
                                   pygame.SRCALPHA)
    shadow_outer.fill((0, 0, 0, 0))
    pygame.draw.rect(shadow_outer, (60, 35, 10, 40),
                     (6, 6, BOARD_TOTAL_W, BOARD_TOTAL_H), border_radius=5)
    screen.blit(shadow_outer, (BOARD_LEFT - 3, BOARD_TOP - 3))

    # 2. 内层阴影（小而深）
    shadow_inner = pygame.Surface((BOARD_TOTAL_W + 4, BOARD_TOTAL_H + 4),
                                   pygame.SRCALPHA)
    shadow_inner.fill((0, 0, 0, 0))
    pygame.draw.rect(shadow_inner, COLOR_BOARD_SHADOW,
                     (2, 2, BOARD_TOTAL_W, BOARD_TOTAL_H), border_radius=4)
    screen.blit(shadow_inner, (BOARD_LEFT, BOARD_TOP))

    # 3. 外边框（深木色）
    border_rect = pygame.Rect(BOARD_LEFT, BOARD_TOP, BOARD_TOTAL_W, BOARD_TOTAL_H)
    pygame.draw.rect(screen, COLOR_BOARD_BEVEL_OUT, border_rect, border_radius=4)

    # 4. 内框立体边
    bevel_thick = 4
    inner_rect = pygame.Rect(BOARD_LEFT + bevel_thick, BOARD_TOP + bevel_thick,
                             BOARD_TOTAL_W - bevel_thick * 2,
                             BOARD_TOTAL_H - bevel_thick * 2)
    pygame.draw.line(screen, COLOR_BOARD_BEVEL_HI,
                     inner_rect.topleft, inner_rect.topright, 2)
    pygame.draw.line(screen, COLOR_BOARD_BEVEL_HI,
                     inner_rect.topleft, inner_rect.bottomleft, 2)
    pygame.draw.line(screen, COLOR_BOARD_BEVEL_LO,
                     inner_rect.bottomleft, inner_rect.bottomright, 2)
    pygame.draw.line(screen, COLOR_BOARD_BEVEL_LO,
                     inner_rect.topright, inner_rect.bottomright, 2)

    # 5. 棋盘面板
    face_rect = pygame.Rect(BOARD_LEFT + 8, BOARD_TOP + 8,
                            BOARD_TOTAL_W - 16, BOARD_TOTAL_H - 16)
    pygame.draw.rect(screen, COLOR_BOARD_FACE, face_rect, border_radius=3)

    # 6. 网格线
    for row in range(BOARD_ROWS):
        y = GRID_TOP + row * CELL_SIZE
        pygame.draw.line(screen, COLOR_GRID_LINE,
                         (GRID_LEFT, y),
                         (GRID_LEFT + BOARD_GRID_W, y), 1)
    for col in range(BOARD_COLS):
        x = GRID_LEFT + col * CELL_SIZE
        pygame.draw.line(screen, COLOR_GRID_LINE,
                         (x, GRID_TOP),
                         (x, GRID_TOP + BOARD_GRID_H), 1)

    # 7. 星位
    for row, col in STAR_POINTS:
        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        pygame.draw.circle(screen, COLOR_STAR, (cx, cy), 4)

    # 8. 坐标标签（列标 A-O → 上方；行标 1-15 → 左侧）
    label_font = make_font(11)
    col_letters = [chr(ord('A') + i) for i in range(BOARD_COLS)]
    for i, ch in enumerate(col_letters):
        x = GRID_LEFT + i * CELL_SIZE
        lbl = label_font.render(ch, True, COLOR_LABEL_TEXT)
        rect = lbl.get_rect(center=(x, BOARD_TOP + 12))
        screen.blit(lbl, rect)
    for i in range(BOARD_ROWS):
        y = GRID_TOP + i * CELL_SIZE
        lbl = label_font.render(str(i + 1), True, COLOR_LABEL_TEXT)
        rect = lbl.get_rect(center=(BOARD_LEFT + 12, y))
        screen.blit(lbl, rect)


def get_grid_pos(mouse_x, mouse_y):
    """鼠标坐标 → 棋盘行列索引，不在有效范围返回 None"""
    col = (mouse_x - GRID_LEFT + CELL_SIZE // 2) // CELL_SIZE
    row = (mouse_y - GRID_TOP + CELL_SIZE // 2) // CELL_SIZE
    if 0 <= col < BOARD_COLS and 0 <= row < BOARD_ROWS:
        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        if ((mouse_x - cx) ** 2 + (mouse_y - cy) ** 2) <= (CELL_SIZE // 2) ** 2:
            return int(row), int(col)
    return None


# ===================== 棋子绘制 =====================
def draw_hover_highlight(screen, row, col):
    """在空交叉点上绘制半透明悬浮指示圈"""
    cx = GRID_LEFT + col * CELL_SIZE
    cy = GRID_TOP + row * CELL_SIZE
    r = CELL_SIZE // 2 - 1
    s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
    pygame.draw.circle(s, COLOR_HOVER_HIGHLIGHT, (r + 2, r + 2), r)
    screen.blit(s, (cx - r - 2, cy - r - 2))


def draw_last_move_glow(screen, row, col):
    """在最近落子处绘制淡蓝色微光提示（对手落子前持续显示）"""
    cx = GRID_LEFT + col * CELL_SIZE
    cy = GRID_TOP + row * CELL_SIZE
    r = CELL_SIZE // 2

    # 外层柔光晕：3 层极淡蓝色同心圆，半径贴近棋子
    glow_surf = pygame.Surface((r * 3 + 8, r * 3 + 8), pygame.SRCALPHA)
    mx = int(r * 1.5 + 4)
    my = int(r * 1.5 + 4)
    for i in range(3, 0, -1):
        alpha = int(16 + 5 * (3 - i))          # 16～26，极淡
        glow_radius = r + i * 2
        pygame.draw.circle(glow_surf, (80, 160, 240, alpha), (mx, my), glow_radius)
    screen.blit(glow_surf, (cx - mx, cy - my))

    # 内圈描边：极浅淡蓝光环，紧贴棋子边缘
    ring_r = r - 1
    ring_alpha = 25
    ring_surf = pygame.Surface((ring_r * 2 + 4, ring_r * 2 + 4), pygame.SRCALPHA)
    pygame.draw.circle(ring_surf, (80, 160, 240, ring_alpha),
                       (ring_r + 2, ring_r + 2), ring_r, 2)
    screen.blit(ring_surf, (cx - ring_r - 2, cy - ring_r - 2))


def draw_piece(screen, row, col, player):
    """在交叉点绘制预渲染的3D棋子（带阴影）"""
    cx = GRID_LEFT + col * CELL_SIZE
    cy = GRID_TOP + row * CELL_SIZE

    surf = PIECE_BLACK_SURF if player == PLAYER_BLACK else PIECE_WHITE_SURF
    shadow = PIECE_SHADOW_SURF
    r = PIECE_RADIUS

    # 阴影（偏移 3px）
    screen.blit(shadow, (cx - r - 3 + 3, cy - r - 3 + 3))
    # 棋子本体
    screen.blit(surf, (cx - r - 2, cy - r - 2))


def draw_all_pieces(screen):
    """遍历棋盘绘制所有棋子"""
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board_state[row][col] != PLAYER_NONE:
                draw_piece(screen, row, col, board_state[row][col])


# ===================== 右侧面板 =====================
def draw_right_panel_info(screen, font, small_font):
    """绘制右侧信息面板：模式标题 + 回合/状态卡片 + 提示 + 落子计数"""
    px = BOARD_RIGHT + 14 + 12
    py = BOARD_TOP + 12
    card_w = WINDOW_WIDTH - BOARD_RIGHT - 14 - 24
    gap = 10

    # ── 卡片 1：游戏模式标题 ──
    card_h1 = 40
    card1 = pygame.Rect(px, py, card_w, card_h1)
    pygame.draw.rect(screen, COLOR_PANEL_CARD_BG, card1, border_radius=8)
    pygame.draw.rect(screen, COLOR_PANEL_SEP, card1, 1, border_radius=8)
    if game_variant == "arena":
        title_text = "竞技 · 人机对战" if game_mode == "pve" else "竞技 · 双人对战"
    else:
        title_text = "人 机 对 战" if game_mode == "pve" else "双 人 对 战"
    title_surf = font.render(title_text, True, COLOR_PANEL_TITLE)
    title_rect = title_surf.get_rect(center=card1.center)
    screen.blit(title_surf, title_rect)
    py = card1.bottom + gap

    # ── 卡片 2：当前回合 / 胜负状态 ──
    card_h2 = 118
    card2 = pygame.Rect(px, py, card_w, card_h2)
    pygame.draw.rect(screen, COLOR_PANEL_CARD_BG, card2, border_radius=8)
    pygame.draw.rect(screen, COLOR_PANEL_SEP, card2, 1, border_radius=8)

    # 状态标签
    if game_variant == "arena" and arena_phase == "chain_highlight":
        side = "黑棋" if current_player == PLAYER_BLACK else "白棋"
        status_label = f"◇  {side} 五连移除中  ◇"
    elif game_variant == "arena" and arena_phase == "chain_place":
        # 对方正常落子后将依规则扣血
        side = "黑棋" if current_player == PLAYER_BLACK else "白棋"
        status_label = f"◇  {side} 落子判定中  ◇"
    elif game_variant == "arena" and arena_phase == "highlight":
        status_label = "◆  五连移除中  ◆"
    elif game_over:
        status_label = "★  胜  利  ★"
    else:
        status_label = "当  前  回  合"
    lbl_surf = small_font.render(status_label, True, COLOR_HINT)
    lbl_rect = lbl_surf.get_rect(midtop=(card2.centerx, py + 6))
    screen.blit(lbl_surf, lbl_rect)

    # 棋子信息
    if game_over:
        turn_text_val = "黑棋胜利" if winner == PLAYER_BLACK else "白棋胜利"
        piece_player = winner
    elif game_variant == "arena" and arena_phase == "chain_highlight":
        turn_text_val = "黑棋五连!" if current_player == PLAYER_BLACK else "白棋五连!"
        piece_player = current_player
    elif game_variant == "arena" and arena_phase == "highlight":
        # 高光阶段：显示五连方
        turn_text_val = "黑棋五连!" if arena_penalty_from == PLAYER_BLACK else "白棋五连!"
        piece_player = arena_penalty_from
    elif game_variant == "arena" and arena_phase == "chain_place":
        # 对方（非五连方）正常落子
        turn_text_val = "黑棋落子" if current_player == PLAYER_BLACK else "白棋落子"
        piece_player = current_player
    else:
        turn_text_val = "黑棋落子" if current_player == PLAYER_BLACK else "白棋落子"
        piece_player = current_player

    is_black = piece_player == PLAYER_BLACK
    piece_color_body = (55, 50, 45) if is_black else (240, 238, 235)
    piece_color_edge = (30, 28, 30) if is_black else (170, 165, 155)
    text_color = COLOR_TURN_BLACK if is_black else COLOR_TURN_WHITE

    # 棋子预览（居中，缩小半径确保不超出卡片边框）
    preview_cx = card2.centerx
    preview_cy = lbl_rect.bottom + 22
    pr = 22

    # 呼吸效果
    pulse = 1.0
    if not game_over:
        pulse = 1.0 + 0.03 * math.sin(animation_frame * 0.12)
    pr_pulse = int(pr * pulse)

    # 阴影
    pygame.draw.circle(screen, COLOR_PIECE_SHADOW,
                       (preview_cx + 2, preview_cy + 2), pr_pulse)
    # 主体
    pygame.draw.circle(screen, piece_color_body, (preview_cx, preview_cy), pr_pulse)
    # 边缘
    pygame.draw.circle(screen, piece_color_edge, (preview_cx, preview_cy), pr_pulse, 1)
    # 高光
    hl_color = COLOR_BLACK_HIGHLIGHT if is_black else COLOR_WHITE_HIGHLIGHT
    pygame.draw.circle(screen, hl_color,
                       (preview_cx - 5, preview_cy - 5), max(pr_pulse // 3, 3))

    # 棋子下方文字（与棋子居中对齐）
    turn_surf = small_font.render(turn_text_val, True, text_color)
    turn_rect = turn_surf.get_rect(midtop=(card2.centerx, preview_cy + pr + 6))
    screen.blit(turn_surf, turn_rect)

    py = card2.bottom + gap

    # ── 卡片 3：操作提示（游戏中显示）──
    if not game_over:
        card_h3 = 34
        card3 = pygame.Rect(px, py, card_w, card_h3)
        pygame.draw.rect(screen, COLOR_PANEL_CARD_BG, card3, border_radius=8)
        pygame.draw.rect(screen, COLOR_PANEL_SEP, card3, 1, border_radius=8)
        hint = small_font.render("点击棋盘交叉点落子", True, COLOR_HINT)
        hint_rect = hint.get_rect(center=card3.center)
        screen.blit(hint, hint_rect)
        py = card3.bottom + gap

    # ── 落子计数 ──
    total_pieces = len(move_history)
    count_label = small_font.render(f"已落子  {total_pieces}  步", True, COLOR_HINT)
    count_rect = count_label.get_rect(midtop=(card1.centerx, py + 2))
    screen.blit(count_label, count_rect)
    py = count_rect.bottom + 6

    # ── 竞技模式：HP 血条 ──
    if game_variant == "arena":
        draw_hp_bars(screen, small_font)


# ===================== 按钮 =====================
def get_button_rects():
    """返回所有按钮的矩形区域（根据信息面板高度动态计算起始位置）"""
    panel_content_x = BOARD_RIGHT + 14 + 12
    panel_content_w = WINDOW_WIDTH - BOARD_RIGHT - 14 - 24
    btn_w = panel_content_w
    btn_h = 40
    pad_x = panel_content_x
    btn_gap = 8

    # 动态计算上方信息面板底部位置
    info_h = BOARD_TOP + 12          # 面板起始
    info_h += 40 + 10                # 卡片1：模式标题
    info_h += 118 + 10               # 卡片2：当前回合/胜负
    if not game_over:
        info_h += 34 + 10            # 卡片3：操作提示
    info_h += 22 + 6                 # 落子计数
    if game_variant == "arena":
        info_h += (18 + 8) * 2 + 10  # HP血条 × 2 + 间距
    else:
        info_h += 10                 # 按钮间距

    mode_h = 30
    rules_h = 30
    small_y = info_h
    mode_y = small_y
    rules_y = mode_y + mode_h + 4

    # 动作按钮区域开始位置
    action_y = rules_y + rules_h + 8

    return [
        ("mode",    pygame.Rect(pad_x, mode_y, btn_w, mode_h)),
        ("rules",   pygame.Rect(pad_x, rules_y, btn_w, rules_h)),
        ("restart", pygame.Rect(pad_x, action_y, btn_w, btn_h)),
        ("undo",    pygame.Rect(pad_x, action_y + btn_h + btn_gap, btn_w, btn_h)),
        ("back",    pygame.Rect(pad_x, action_y + (btn_h + btn_gap) * 2, btn_w, btn_h)),
        ("quit",    pygame.Rect(pad_x, action_y + (btn_h + btn_gap) * 3, btn_w, btn_h)),
    ]


def draw_button(screen, rect, text, font, is_hover, color_normal, color_hover):
    """绘制带阴影的圆角按钮"""
    # 阴影
    shadow_rect = rect.copy()
    shadow_rect.y += 2
    shadow_s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(shadow_s, COLOR_BTN_SHADOW, (0, 0, rect.w, rect.h), border_radius=8)
    screen.blit(shadow_s, shadow_rect)

    # 主体
    bg = color_hover if is_hover else color_normal
    btn_s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    btn_s.fill((0, 0, 0, 0))
    pygame.draw.rect(btn_s, (*bg, 255), (0, 0, rect.w, rect.h), border_radius=8)
    if is_hover:
        # 悬浮高光：覆盖按钮内部区域，与边框协调
        pygame.draw.rect(btn_s, (255, 255, 255, 50),
                         (3, 2, rect.w - 6, rect.h - 4), border_radius=7)
    screen.blit(btn_s, rect)

    # 边框
    pygame.draw.rect(screen, COLOR_BTN_BORDER, rect, 2, border_radius=8)

    # 文字
    text_surf = font.render(text, True, COLOR_BTN_TEXT)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)


def draw_buttons(screen, font, small_font, mouse_pos):
    """绘制所有按钮"""
    btn_rects = get_button_rects()
    mx, my = mouse_pos

    # 模式切换按钮
    for action_id, rect in btn_rects:
        if action_id != "mode":
            continue
        is_hover = rect.collidepoint(mx, my)
        if game_variant == "arena":
            label = "竞技 · 人机对战" if game_mode == "pve" else "竞技 · 双人对战"
        else:
            label = "人 机 对 战" if game_mode == "pve" else "双 人 对 战"
        bg = COLOR_BTN_MODE_HOVER if is_hover else COLOR_BTN_MODE_NORMAL

        # 阴影
        sr = rect.copy()
        sr.y += 2
        ss = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(ss, COLOR_BTN_SHADOW, (0, 0, rect.w, rect.h), border_radius=6)
        screen.blit(ss, sr)

        pygame.draw.rect(screen, bg, rect, border_radius=6)
        pygame.draw.rect(screen, COLOR_BTN_BORDER, rect, 2, border_radius=6)
        txt = small_font.render(label, True, COLOR_BTN_TEXT)
        tr = txt.get_rect(center=rect.center)
        screen.blit(txt, tr)

    # 规则按钮
    for action_id, rect in btn_rects:
        if action_id != "rules":
            continue
        is_hover = rect.collidepoint(mx, my)
        bg = COLOR_BTN_MODE_HOVER if is_hover else COLOR_BTN_MODE_NORMAL
        sr = rect.copy(); sr.y += 2
        ss = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(ss, COLOR_BTN_SHADOW, (0, 0, rect.w, rect.h), border_radius=6)
        screen.blit(ss, sr)
        pygame.draw.rect(screen, bg, rect, border_radius=6)
        pygame.draw.rect(screen, COLOR_BTN_BORDER, rect, 2, border_radius=6)
        txt = small_font.render("规      则", True, COLOR_BTN_TEXT)
        tr = txt.get_rect(center=rect.center)
        screen.blit(txt, tr)

    # 动作按钮
    btn_config = [
        ("restart", "再 来 一 局", COLOR_BTN_RESTART, COLOR_BTN_RESTART_HOVER),
        ("undo",    "悔      棋", COLOR_BTN_UNDO,    COLOR_BTN_UNDO_HOVER),
        ("back",    "返 回 主 页", COLOR_BTN_MODE_NORMAL, COLOR_BTN_MODE_HOVER),
        ("quit",    "退 出 游 戏", COLOR_BTN_QUIT,    COLOR_BTN_QUIT_HOVER),
    ]
    if game_variant == "arena":
        btn_config = [b for b in btn_config if b[0] != "undo"]

    for (action_id, rect), (_, label, norm, hover) in zip(
            [b for b in btn_rects if b[0] not in ("mode", "rules")
             and (b[0] != "undo" or game_variant != "arena")], btn_config):
        is_hover = rect.collidepoint(mx, my)
        draw_button(screen, rect, label, font, is_hover, norm, hover)

    return btn_rects


# ===================== 胜利动画 =====================
def spawn_victory_particles():
    """生成胜利粒子"""
    global victory_particles
    victory_particles.clear()
    particle_colors = [COLOR_PARTICLE_GOLD, COLOR_PARTICLE_WHITE, COLOR_PARTICLE_RED,
                       COLOR_PARTICLE_GOLD, COLOR_PARTICLE_GOLD]

    for _ in range(40):
        vx = random.uniform(-3, 3)
        vy = random.uniform(-5, -0.5)
        color = random.choice(particle_colors)
        victory_particles.append({
            'x': random.randint(60, WINDOW_WIDTH - 60),
            'y': random.randint(WINDOW_HEIGHT // 2 - 40, WINDOW_HEIGHT - 30),
            'vx': vx,
            'vy': vy,
            'life': random.randint(50, 110),
            'max_life': 110,
            'size': random.randint(3, 7),
            'color': color,
        })


def update_and_draw_particles(screen):
    """更新并绘制胜利粒子"""
    global victory_particles
    to_remove = []
    for p in victory_particles:
        p['x'] += p['vx']
        p['y'] += p['vy']
        p['vy'] += 0.05   # 重力
        p['life'] -= 1

        if p['life'] <= 0:
            to_remove.append(p)
            continue

        alpha_ratio = p['life'] / p['max_life']
        alpha = int(255 * alpha_ratio)
        size = int(p['size'] * alpha_ratio)
        if size <= 0:
            continue

        c = p['color']
        s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*c[:3], alpha), (size, size), size)
        screen.blit(s, (int(p['x'] - size), int(p['y'] - size)))

    for p in to_remove:
        victory_particles.remove(p)


def _draw_gold_banner(screen, base_size):
    """通用金色胜利横幅：半透明背景 + 描边金色文字 + 放射金光（两个模式共用）"""
    banner_h = 80
    cx = WINDOW_WIDTH // 2
    cy = banner_h // 2

    # 半透明背景横幅
    banner = pygame.Surface((WINDOW_WIDTH, banner_h), pygame.SRCALPHA)
    if winner == PLAYER_BLACK:
        banner.fill((22, 20, 18, 200))
        text_str = "黑 棋 胜 利"
        stroke_color = (20, 20, 22)
    else:
        banner.fill((248, 248, 248, 200))
        text_str = "白 棋 胜 利"
        stroke_color = (240, 240, 240)
    screen.blit(banner, (0, 0))

    # 放射状闪烁金光（在文字后方绘制）
    draw_victory_radial_sparkles(screen, cx, cy, banner_w=WINDOW_WIDTH, banner_h=banner_h)

    # 呼吸缩放字体
    breath = 1.0 + 0.04 * math.sin(animation_frame * 0.06)
    cache_key = int(base_size * breath)
    if not hasattr(_draw_gold_banner, "_font_cache"):
        _draw_gold_banner._font_cache = {}
    if cache_key not in _draw_gold_banner._font_cache:
        _draw_gold_banner._font_cache[cache_key] = make_font(cache_key)
    big_font = _draw_gold_banner._font_cache[cache_key]

    # 金色文字颜色（带脉冲亮度）
    gold_brightness = 0.85 + 0.15 * math.sin(animation_frame * 0.1)
    gold_r = int(255 * gold_brightness)
    gold_g = int(215 * gold_brightness)
    gold_b = int(30 * gold_brightness)
    gold_color = (gold_r, max(gold_g, 160), max(gold_b, 0))

    # 描边层：向八个方向偏移绘制描边
    text_surf = big_font.render(text_str, True, gold_color)
    text_rect = text_surf.get_rect(center=(cx, cy))
    stroke_offsets = [(-2, 0), (2, 0), (0, -2), (0, 2),
                      (-1, -1), (1, -1), (-1, 1), (1, 1)]
    for dx, dy in stroke_offsets:
        stroke_surf = big_font.render(text_str, True, stroke_color)
        stroke_rect = stroke_surf.get_rect(center=(cx + dx, cy + dy))
        screen.blit(stroke_surf, stroke_rect)

    # 主体金色文字
    screen.blit(text_surf, text_rect)


def draw_victory_banner(screen):
    """经典模式胜利横幅"""
    _draw_gold_banner(screen, base_size=52)


def draw_arena_victory_banner(screen):
    """竞技模式胜利横幅"""
    _draw_gold_banner(screen, base_size=48)


def draw_victory_radial_sparkles(screen, cx, cy, banner_w, banner_h):
    """在胜利文字周围绘制放射状闪烁金光"""
    num_rays = 16
    max_len = 80
    for i in range(num_rays):
        angle = (i / num_rays) * 2 * math.pi + animation_frame * 0.015
        flicker = 0.4 + 0.6 * abs(math.sin(animation_frame * 0.1 + i * 0.7))
        ray_len = max_len * (0.4 + 0.6 * flicker)
        # 光线起始点（在文字区域外围）
        sx = cx + math.cos(angle) * 60
        sy = cy + math.sin(angle) * 18
        ex = cx + math.cos(angle) * (60 + ray_len)
        ey = cy + math.sin(angle) * (18 + ray_len * 0.3)
        # 限制在横幅范围内
        ey = max(10, min(banner_h - 10, ey))
        for t_idx in range(4):
            t = t_idx / 4.0
            px = int(sx + (ex - sx) * t)
            py = int(sy + (ey - sy) * t)
            alpha_fade = int(180 * (1 - t) * flicker)
            size_fade = int(4 * (1 - t))
            if size_fade <= 0:
                continue
            c = (255, 220, 80, alpha_fade)
            sp = pygame.Surface((size_fade * 2, size_fade * 2), pygame.SRCALPHA)
            pygame.draw.circle(sp, c, (size_fade, size_fade), size_fade)
            screen.blit(sp, (px - size_fade, py - size_fade))


# ===================== Toast 提示 =====================
def draw_toast(screen, font):
    """绘制底部提示消息（带图标 + 淡入淡出）"""
    global toast_timer

    if toast_timer <= 0 or not toast_message:
        return

    alpha = 255
    if toast_timer <= 15:
        alpha = int(255 * toast_timer / 15)
    elif toast_timer >= TOAST_DURATION - 25:
        fade_in = toast_timer - (TOAST_DURATION - 25)
        alpha = int(255 * fade_in / 25)
    alpha = max(0, min(255, alpha))
    if alpha <= 0:
        return

    is_warn = "无棋可悔" in toast_message or "为空" in toast_message
    icon = "[!]" if is_warn else "[OK]"
    full_text = f"{icon} {toast_message}"
    text_surf = font.render(full_text, True,
                            COLOR_TOAST_WARN_TEXT if is_warn else COLOR_TOAST_TEXT)

    pad_x, pad_y = 28, 10
    toast_w = text_surf.get_width() + pad_x * 2
    toast_h = text_surf.get_height() + pad_y * 2
    toast_x = (WINDOW_WIDTH - toast_w) // 2
    toast_y = WINDOW_HEIGHT - toast_h - 28

    toast_surf = pygame.Surface((toast_w, toast_h), pygame.SRCALPHA)
    bg = COLOR_TOAST_BG_WARN if is_warn else COLOR_TOAST_BG
    pygame.draw.rect(toast_surf, (*bg[:3], 215), (0, 0, toast_w, toast_h),
                     border_radius=10)
    toast_surf.set_alpha(alpha)
    screen.blit(toast_surf, (toast_x, toast_y))

    text_surf.set_alpha(alpha)
    text_rect = text_surf.get_rect(center=(toast_x + toast_w // 2,
                                           toast_y + toast_h // 2))
    screen.blit(text_surf, text_rect)


# ===================== AI 引擎 =====================
def _count_line(row, col, dr, dc, player):
    """统计方向连续棋子数和开放端"""
    count = 1
    open_ends = 0
    for i in range(1, 6):
        r, c = row + dr * i, col + dc * i
        if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS:
            if board_state[r][c] == player:
                count += 1
            elif board_state[r][c] == PLAYER_NONE:
                open_ends += 1
                break
            else:
                break
        else:
            break
    for i in range(1, 6):
        r, c = row - dr * i, col - dc * i
        if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS:
            if board_state[r][c] == player:
                count += 1
            elif board_state[r][c] == PLAYER_NONE:
                open_ends += 1
                break
            else:
                break
        else:
            break
    return count, open_ends


# ── AI 棋型评分数值常量 ──
SCORE_FIVE = 100000       # 五连/连五以上
SCORE_FOUR_OPEN = 10000   # 活四（两端开放）
SCORE_FOUR_BLOCKED = 3000 # 死四
SCORE_THREE_OPEN = 3000   # 活三
SCORE_THREE_BLOCKED = 500 # 死三
SCORE_TWO_OPEN = 200      # 活二
SCORE_TWO_BLOCKED = 50    # 死二
SCORE_ONE = 5             # 单子


def _line_score(consecutive, open_ends):
    """棋型评分"""
    if consecutive >= 5:
        return SCORE_FIVE
    if consecutive == 4:
        return SCORE_FOUR_OPEN if open_ends == 2 else SCORE_FOUR_BLOCKED
    if consecutive == 3:
        return SCORE_THREE_OPEN if open_ends == 2 else SCORE_THREE_BLOCKED
    if consecutive == 2:
        return SCORE_TWO_OPEN if open_ends == 2 else SCORE_TWO_BLOCKED
    if consecutive == 1:
        return SCORE_ONE
    return 0


def evaluate_position(row, col, player):
    """评估某位置对某方的价值"""
    score = 0
    for dr, dc in [(0, 1), (1, 0), (1, 1), (-1, 1)]:
        cons, opens = _count_line(row, col, dr, dc, player)
        score += _line_score(cons, opens)
    return score


def ai_get_best_move():
    """AI 选择最优落子（血量意识 + 防守强化 + 回血评估 + 链式减免）"""
    center_row, center_col = BOARD_ROWS // 2, BOARD_COLS // 2
    best_score = -1
    best_move = (center_row, center_col)
    max_dist = (center_row + center_col) // 2

    # ── 竞技模式：计算血量压力系数 ──
    blood_pressure = 1.0
    own_hp = ARENA_INIT_HP          # 默认满血（非竞技模式用）
    hp_ratio_own = 1.0
    hp_ratio_opp = 1.0
    in_chain = False
    if game_variant == "arena":
        own_hp = arena_hp_white
        opp_hp = arena_hp_black
        hp_ratio_own = own_hp / max(ARENA_INIT_HP, 1)
        hp_ratio_opp = opp_hp / max(ARENA_INIT_HP, 1)
        blood_pressure = 1.0 + max(0.0, (1.0 - hp_ratio_own) * 1.5)
        # 链式阶段：防守加压（更在意减少扣血量）
        if arena_phase == "chain_place":
            in_chain = True
            blood_pressure *= 1.5

    # ── 预扫描：评估全局威胁等级（用于回血决策） ──
    max_defense_global = 0
    if game_variant == "arena" and own_hp < ARENA_INIT_HP:
        for r in range(BOARD_ROWS):
            for c in range(BOARD_COLS):
                if board_state[r][c] == PLAYER_NONE:
                    d = evaluate_position(r, c, PLAYER_BLACK)
                    if d > max_defense_global:
                        max_defense_global = d
    danger_low = (game_variant == "arena" and
                  max_defense_global < SCORE_THREE_OPEN)

    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            if board_state[row][col] != PLAYER_NONE:
                continue

            offense = evaluate_position(row, col, PLAYER_WHITE)
            defense = evaluate_position(row, col, PLAYER_BLACK)

            # ── 防守权重：基础 1.3，随血量压力动态提升 ──
            defense_mult = 1.3 * blood_pressure
            # 玩家活四及以上 → 必须封堵
            if defense >= SCORE_FOUR_OPEN:
                defense_mult = 10.0
            # 玩家活三 → 高优先级封堵
            elif defense >= SCORE_THREE_OPEN:
                defense_mult = max(defense_mult, 2.0)

            score = max(offense, int(defense * defense_mult))

            # 中心加成
            center_bonus = max_dist - (abs(row - center_row) + abs(col - center_col)) // 2
            score += center_bonus

            # ── 竞技链式阶段：仅在「玩家先手五连」时优先重合位以减少扣血 ──
            # 若AI先手五连则玩家回合，AI无需理会，按平常优先级行动
            if in_chain and arena_penalty_from == PLAYER_BLACK \
                    and (row, col) in arena_removed_positions:
                # 重合位减少扣血：从5→4或从3→2
                # 分级加成：按自身棋型阶梯式提升优先级
                if offense >= SCORE_FIVE:
                    overlap_bonus = 130000      # 重合位+五连：最优解（扣血2）
                elif offense >= SCORE_FOUR_OPEN:
                    overlap_bonus = 90000       # 重合位+活四（扣血4→2）
                elif offense >= SCORE_FOUR_BLOCKED:
                    overlap_bonus = 80000       # 重合位+死四（扣血4→2）
                elif offense >= SCORE_THREE_OPEN:
                    overlap_bonus = 75000       # 重合位+活三（扣血4→2）
                else:
                    overlap_bonus = 60000       # 重合位+其他（扣血5→4）
                score += overlap_bonus

            # ── 竞技模式：回血光点评估（满血时忽略） ──
            if game_variant == "arena" and own_hp < ARENA_INIT_HP \
                    and (row, col) in arena_heal_positions:
                # 残血时回血价值更高
                heal_need = 1.0 + (1.0 - hp_ratio_own) * 2.0
                strategic_value = offense + int(defense * defense_mult)
                heal_bonus = int(strategic_value * 0.15 + 600 * heal_need)
                # 低危险（玩家无活三/死四/活四）时大幅提升回血意愿
                if danger_low:
                    heal_bonus = int(heal_bonus * 8.0)

                # 回血点紧邻己方棋子（距离1格）且在非关键时刻：几乎必定选择
                # 非关键 = 双方均未达到五连/活四级别
                near_own = any(
                    0 <= row + dr < BOARD_ROWS and 0 <= col + dc < BOARD_COLS
                    and board_state[row + dr][col + dc] == PLAYER_WHITE
                    for dr in (-1, 0, 1) for dc in (-1, 0, 1)
                    if dr != 0 or dc != 0
                )
                non_critical = (offense < SCORE_FIVE
                                and defense < SCORE_FOUR_OPEN)
                if near_own and non_critical:
                    heal_bonus = max(heal_bonus, 80000)

                score += heal_bonus

            if score > best_score:
                best_score = score
                best_move = (row, col)

    return best_move


def ai_make_move():
    """AI 执行落子"""
    global ai_move_pending
    ai_move_pending = False
    row, col = ai_get_best_move()
    return place_piece(row, col)


# ===================== 游戏逻辑 =====================
def place_piece(row, col):
    """落子。成功返回 True"""
    global current_player, game_over, winner, victory_particles
    global arena_winning_cells, arena_highlight_timer, arena_penalty_from, arena_phase
    global toast_message, toast_timer
    global arena_hp_black, arena_hp_white
    global arena_chain_winning_cells, arena_chain_highlight_timer
    global arena_heal_positions, arena_heal_move_counter
    global game_mode, ai_move_pending, ai_move_countdown
    global last_move_pos

    if board_state[row][col] != PLAYER_NONE:
        return False

    board_state[row][col] = current_player
    move_history.append((row, col, current_player))
    last_move_pos = (row, col)

    # ── 经典模式：五连即胜 ──
    if game_variant == "classic":
        if check_win(row, col, current_player):
            winner = current_player
            game_over = True
            spawn_victory_particles()
            return True
        current_player = PLAYER_WHITE if current_player == PLAYER_BLACK else PLAYER_BLACK
        return True

    # ── 竞技模式 ──
    # 回血光点检查（所有阶段均生效）
    check_and_apply_heal(row, col)
    arena_heal_move_counter += 1
    if arena_heal_move_counter >= ARENA_HEAL_REFRESH:
        spawn_arena_heal_points()

    # chain_place 阶段：A 刚完成五连移除，B 正常落一子后判定四条扣血规则
    if arena_phase == "chain_place":
        b_got_five = check_win(row, col, current_player)
        b_overlap = (row, col) in arena_removed_positions

        # ── 优先级判断四条规则 ──
        if b_got_five and b_overlap:
            damage = 2
        elif b_got_five:
            damage = 3
        elif b_overlap:
            damage = 4
        else:
            damage = 5

        # 扣血：current_player 是后者（B），始终由 B 承担
        if current_player == PLAYER_BLACK:
            arena_hp_black = max(0, arena_hp_black - damage)
        else:
            arena_hp_white = max(0, arena_hp_white - damage)

        side = "黑棋" if current_player == PLAYER_BLACK else "白棋"
        if b_got_five and b_overlap:
            dmg_type = "重合位"
        elif b_got_five:
            dmg_type = "链式五连"
        elif b_overlap:
            dmg_type = "五连位"
        else:
            dmg_type = "任意位"
        toast_message = f"{side} 被扣 {damage} 点血量（{dmg_type}）"
        toast_timer = TOAST_DURATION

        # 如果 B 也达成五连，触发绿色闪烁动画，暂不立即移除
        if b_got_five:
            arena_chain_winning_cells = get_winning_cells(row, col, current_player)
            arena_chain_highlight_timer = 90   # 1.5 秒绿色闪烁
            arena_phase = "chain_highlight"
            return True

        # B 未达成五连：直接清理状态
        # 检查死亡
        if arena_hp_black <= 0 or arena_hp_white <= 0:
            game_over = True
            winner = PLAYER_BLACK if arena_hp_white <= 0 else PLAYER_WHITE
            spawn_victory_particles()
            return True

        # 清理状态，回合切回 A（五连方）继续正常对局
        arena_phase = "normal"
        arena_winning_cells.clear()
        arena_removed_positions.clear()
        arena_chain_winning_cells.clear()
        current_player = arena_penalty_from
        # PVE 模式下若轮到 AI 则自动触发
        if game_mode == "pve" and current_player == PLAYER_WHITE:
            ai_move_pending = True
            ai_move_countdown = AI_DELAY
        return True

    # 普通落子后检测是否形成五连
    if check_win(row, col, current_player):
        arena_winning_cells = get_winning_cells(row, col, current_player)
        arena_highlight_timer = 90      # 1.5 秒高光动画
        arena_penalty_from = current_player
        arena_phase = "highlight"
        # 五连后回合交给对方，高光动画结束后对方正常落子
        current_player = PLAYER_WHITE if current_player == PLAYER_BLACK else PLAYER_BLACK
        return True

    current_player = PLAYER_WHITE if current_player == PLAYER_BLACK else PLAYER_BLACK
    return True


def reset_game():
    """重置棋盘"""
    global board_state, current_player, game_over, winner, move_history
    global toast_message, toast_timer, ai_move_pending, ai_move_countdown
    global victory_particles, arena_hp_black, arena_hp_white
    global arena_hp_display_black, arena_hp_display_white
    global arena_phase, arena_winning_cells, arena_highlight_timer
    global arena_penalty_from, arena_removed_positions
    global arena_chain_winning_cells, arena_chain_highlight_timer
    global arena_heal_positions, arena_heal_move_counter
    global last_move_pos
    board_state = [[PLAYER_NONE for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
    current_player = PLAYER_BLACK
    game_over = False
    winner = PLAYER_NONE
    move_history.clear()
    toast_message = ""
    toast_timer = 0
    ai_move_pending = False
    ai_move_countdown = 0
    victory_particles.clear()
    # 竞技模式重置
    arena_hp_black = ARENA_INIT_HP
    arena_hp_white = ARENA_INIT_HP
    arena_hp_display_black = float(ARENA_INIT_HP)
    arena_hp_display_white = float(ARENA_INIT_HP)
    arena_phase = "normal"
    arena_winning_cells.clear()
    arena_highlight_timer = 0
    arena_penalty_from = PLAYER_NONE
    arena_removed_positions.clear()
    arena_chain_winning_cells.clear()
    arena_chain_highlight_timer = 0
    arena_heal_positions.clear()
    arena_heal_move_counter = 0
    last_move_pos = None
    # 竞技模式开局立即生成光点
    spawn_arena_heal_points()


def undo_move():
    """悔棋"""
    global current_player, game_over, winner, toast_message, toast_timer, ai_move_pending
    global arena_phase, arena_winning_cells, arena_highlight_timer
    global arena_chain_winning_cells, arena_chain_highlight_timer
    global last_move_pos

    if not move_history:
        toast_message = "棋盘为空，无棋可悔"
        toast_timer = TOAST_DURATION
        return False

    ai_move_pending = False

    # 竞技模式：取消高光/扣血阶段
    if game_variant == "arena" and arena_phase != "normal":
        arena_phase = "normal"
        arena_highlight_timer = 0
        arena_chain_highlight_timer = 0
        arena_winning_cells.clear()
        arena_removed_positions.clear()
        arena_chain_winning_cells.clear()
        if not move_history:
            toast_message = "棋盘为空，无棋可悔"
            toast_timer = TOAST_DURATION
            return False
        row, col, player = move_history.pop()
        board_state[row][col] = PLAYER_NONE
        game_over = False
        winner = PLAYER_NONE
        current_player = player
        side_name = "黑棋" if player == PLAYER_BLACK else "白棋"
        toast_message = f"已撤销 {side_name} 一步棋"
        toast_timer = TOAST_DURATION
        # PVE 模式下若轮到 AI 则自动触发
        if game_mode == "pve" and current_player == PLAYER_WHITE:
            ai_move_pending = True
            ai_move_countdown = AI_DELAY
        last_move_pos = (move_history[-1][0], move_history[-1][1]) if move_history else None
        return True

    if game_mode == "pve":
        undone_steps = 0
        if move_history and move_history[-1][2] == PLAYER_WHITE:
            r, c, _ = move_history.pop()
            board_state[r][c] = PLAYER_NONE
            undone_steps += 1
        if move_history and move_history[-1][2] == PLAYER_BLACK:
            r, c, _ = move_history.pop()
            board_state[r][c] = PLAYER_NONE
            undone_steps += 1
        if undone_steps == 0:
            toast_message = "棋盘为空，无棋可悔"
            toast_timer = TOAST_DURATION
            return False
        game_over = False
        winner = PLAYER_NONE
        current_player = PLAYER_BLACK
        toast_message = "已撤销一轮对弈"
        toast_timer = TOAST_DURATION
        last_move_pos = (move_history[-1][0], move_history[-1][1]) if move_history else None
        return True
    else:
        row, col, player = move_history.pop()
        board_state[row][col] = PLAYER_NONE
        game_over = False
        winner = PLAYER_NONE
        current_player = player
        side_name = "黑棋" if player == PLAYER_BLACK else "白棋"
        toast_message = f"已撤销 {side_name} 一步棋"
        toast_timer = TOAST_DURATION
        last_move_pos = (move_history[-1][0], move_history[-1][1]) if move_history else None
        return True


def check_win(row, col, player):
    """检测五连（复用 _count_line，消除重复的方向遍历逻辑）"""
    for dr, dc in [(0, 1), (1, 0), (1, 1), (-1, 1)]:
        consecutive, _ = _count_line(row, col, dr, dc, player)
        if consecutive >= 5:
            return True
    return False


def get_winning_cells(row, col, player):
    """返回形成五连的具体坐标列表（最多5个）"""
    for dr, dc in [(0, 1), (1, 0), (1, 1), (-1, 1)]:
        consecutive, _ = _count_line(row, col, dr, dc, player)
        if consecutive < 5:
            continue
        cells = [(row, col)]
        # 正方向扩展
        for i in range(1, 6):
            r, c = row + dr * i, col + dc * i
            if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS \
                    and board_state[r][c] == player:
                cells.append((r, c))
            else:
                break
        # 反方向扩展
        for i in range(1, 6):
            r, c = row - dr * i, col - dc * i
            if 0 <= r < BOARD_ROWS and 0 <= c < BOARD_COLS \
                    and board_state[r][c] == player:
                cells.append((r, c))
            else:
                break
        # 取前5个
        return cells[:5]
    return []


# ===================== 竞技模式函数 =====================
def draw_winning_highlight(screen):
    """绘制五连棋子的高亮闪烁动画"""
    flash = abs(math.sin(arena_highlight_timer * 0.15))
    for row, col in arena_winning_cells:
        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        r = CELL_SIZE // 2 + 4
        # 外层光晕
        glow_r = int(r + 4 + 2 * flash)
        glow_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        alpha = int(100 + 80 * flash)
        glow_color = COLOR_ARENA_FLASH if flash > 0.5 else COLOR_ARENA_FLASH2
        for i in range(3, 0, -1):
            a = int(alpha * (i / 4))
            c = (*glow_color, a)
            pygame.draw.circle(glow_surf, c, (glow_r, glow_r), glow_r - i * 3)
        screen.blit(glow_surf, (cx - glow_r, cy - glow_r))
        # 描边闪烁
        ring_alpha = int(180 + 75 * math.sin(arena_highlight_timer * 0.2))
        ring_s = pygame.Surface((r * 2 + 6, r * 2 + 6), pygame.SRCALPHA)
        ring_color = (255, 240, 80, ring_alpha) \
            if arena_highlight_timer % 12 < 6 else (255, 100, 60, ring_alpha)
        pygame.draw.circle(ring_s, ring_color, (r + 3, r + 3), r + 1, 3)
        screen.blit(ring_s, (cx - r - 3, cy - r - 3))


def remove_winning_pieces():
    """移除五连棋子"""
    global arena_removed_positions
    arena_removed_positions = list(arena_winning_cells)
    for row, col in arena_winning_cells:
        board_state[row][col] = PLAYER_NONE


def draw_removed_position_markers(screen):
    """在已被移除的五连位置绘制淡红色标记（chain_place 阶段）"""
    for row, col in arena_removed_positions:
        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        r = CELL_SIZE // 2
        mark_surf = pygame.Surface((r * 2 + 6, r * 2 + 6), pygame.SRCALPHA)
        mx = r + 3
        my = r + 3
        # 多层半透明红色填充
        for i in range(r, 0, -2):
            alpha = int(100 * (i / r))
            pygame.draw.circle(mark_surf, (*COLOR_ARENA_RED_MARK, alpha), (mx, my), i)
        screen.blit(mark_surf, (cx - mx, cy - my))


def draw_chain_winning_highlight(screen):
    """绘制后者（B）五连棋子的绿色闪烁动画"""
    flash = abs(math.sin(arena_chain_highlight_timer * 0.15))
    for row, col in arena_chain_winning_cells:
        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        r = CELL_SIZE // 2 + 4
        # 外层光晕（绿色）
        glow_r = int(r + 4 + 2 * flash)
        glow_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        alpha = int(100 + 80 * flash)
        glow_color = COLOR_ARENA_GREEN_FLASH if flash > 0.5 else COLOR_ARENA_GREEN_FLASH2
        for i in range(3, 0, -1):
            a = int(alpha * (i / 4))
            c = (*glow_color, a)
            pygame.draw.circle(glow_surf, c, (glow_r, glow_r), glow_r - i * 3)
        screen.blit(glow_surf, (cx - glow_r, cy - glow_r))
        # 描边闪烁（绿色）
        ring_alpha = int(180 + 75 * math.sin(arena_chain_highlight_timer * 0.2))
        ring_s = pygame.Surface((r * 2 + 6, r * 2 + 6), pygame.SRCALPHA)
        ring_color = (100, 255, 80, ring_alpha) \
            if arena_chain_highlight_timer % 12 < 6 else (50, 200, 60, ring_alpha)
        pygame.draw.circle(ring_s, ring_color, (r + 3, r + 3), r + 1, 3)
        screen.blit(ring_s, (cx - r - 3, cy - r - 3))


def spawn_arena_heal_points():
    """在空位上随机生成回血光点（仅棋子周围3格内，越近权重越高）"""
    global arena_heal_positions, arena_heal_move_counter
    arena_heal_positions.clear()
    arena_heal_move_counter = 0

    # 收集已有棋子的所有位置
    occupied_set = set()
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            if board_state[r][c] != PLAYER_NONE:
                occupied_set.add((r, c))

    if not occupied_set:
        return

    proximity = ARENA_HEAL_PROXIMITY

    # 仅收集棋子周围 ≤3 格内的空位，并按最近棋子距离分层加权
    # 距离1格 ×10，距离2格 ×6，距离3格 ×3
    nearby_cells = []    # [(r, c, weight), ...]
    for r in range(BOARD_ROWS):
        for c in range(BOARD_COLS):
            if board_state[r][c] != PLAYER_NONE:
                continue
            min_dist = proximity + 1
            for dr in range(-proximity, proximity + 1):
                for dc in range(-proximity, proximity + 1):
                    d = abs(dr) + abs(dc)
                    if d <= proximity and (r + dr, c + dc) in occupied_set:
                        if d < min_dist:
                            min_dist = d
            if min_dist > proximity:
                continue                       # 不在3格范围内，跳过
            if min_dist == 1:
                w = 10.0
            elif min_dist == 2:
                w = 6.0
            else:
                w = 3.0
            nearby_cells.append((r, c, w))

    if not nearby_cells:
        return

    # 按权重不放回抽样
    count = min(ARENA_HEAL_COUNT, len(nearby_cells))
    cells = [(r, c) for r, c, _ in nearby_cells]
    wts = [w for _, _, w in nearby_cells]
    chosen = random.choices(cells, weights=wts, k=count)
    chosen = list(dict.fromkeys(chosen))
    while len(chosen) < count:
        remaining = [(r, c) for r, c in cells if (r, c) not in chosen]
        if not remaining:
            break
        extra = random.choices(remaining, k=1)[0]
        if extra not in chosen:
            chosen.append(extra)

    arena_heal_positions = chosen


def draw_heal_points(screen):
    """绘制绿色回血光点（带呼吸脉冲效果）"""
    pulse = 1.0 + 0.15 * math.sin(animation_frame * 0.08)
    for row, col in arena_heal_positions:
        cx = GRID_LEFT + col * CELL_SIZE
        cy = GRID_TOP + row * CELL_SIZE
        r = int(5 * pulse)
        glow_surf = pygame.Surface((r * 4 + 8, r * 4 + 8), pygame.SRCALPHA)
        mx = r * 2 + 4
        my = r * 2 + 4
        # 多层光晕
        for i in range(3, 0, -1):
            a = int(130 * (i / 3))
            pygame.draw.circle(glow_surf, (*COLOR_ARENA_HEAL_POINT, a),
                               (mx, my), r + i * 3)
        screen.blit(glow_surf, (cx - mx, cy - my))
        # 中心亮点
        pygame.draw.circle(screen, (180, 255, 150), (cx, cy), max(r - 2, 1))


def check_and_apply_heal(row, col):
    """检查当前位置是否有回血光点，有则回复1点血量。返回是否触发了回复"""
    global arena_hp_black, arena_hp_white, arena_heal_positions
    global toast_message, toast_timer

    if (row, col) not in arena_heal_positions:
        return False

    arena_heal_positions.remove((row, col))

    healed = False
    if current_player == PLAYER_BLACK:
        if arena_hp_black < ARENA_INIT_HP:
            arena_hp_black = min(ARENA_INIT_HP, arena_hp_black + 1)
            toast_message = "黑棋 回复 1 点血量"
            toast_timer = TOAST_DURATION
            healed = True
    else:
        if arena_hp_white < ARENA_INIT_HP:
            arena_hp_white = min(ARENA_INIT_HP, arena_hp_white + 1)
            toast_message = "白棋 回复 1 点血量"
            toast_timer = TOAST_DURATION
            healed = True

    if not healed:
        side = "黑棋" if current_player == PLAYER_BLACK else "白棋"
        toast_message = f"{side} 血量已满，无法回复"
        toast_timer = TOAST_DURATION

    return healed


def draw_hp_bars(screen, font):
    """在右侧面板绘制双方血量条"""
    px = BOARD_RIGHT + 14 + 12
    card_w = WINDOW_WIDTH - BOARD_RIGHT - 14 - 24
    py = BOARD_TOP + 12 + 40 + 10 + 118 + 10  # 卡片1 + 卡片2 底部
    if not game_over:
        py += 34 + 10                      # 卡片3
    py += 22 + 6                           # 落子计数后

    # 平滑血量显示过渡
    global arena_hp_display_black, arena_hp_display_white
    arena_hp_display_black += (arena_hp_black - arena_hp_display_black) * 0.15
    arena_hp_display_white += (arena_hp_white - arena_hp_display_white) * 0.15

    bar_h = 18
    bar_gap = 8

    for player, hp_val, display_hp, label in [
        (PLAYER_BLACK, arena_hp_black, arena_hp_display_black, "黑棋"),
        (PLAYER_WHITE, arena_hp_white, arena_hp_display_white, "白棋"),
    ]:
        bar_rect = pygame.Rect(px, py, card_w, bar_h)
        # 背景槽
        pygame.draw.rect(screen, COLOR_ARENA_HP_BG, bar_rect, border_radius=5)
        # 填充
        ratio = max(0, min(1, display_hp / ARENA_INIT_HP))
        fill_w = int((card_w - 4) * ratio)
        if fill_w > 2:
            fill_rect = pygame.Rect(px + 2, py + 2, fill_w, bar_h - 4)
            hp_color = COLOR_ARENA_HP_FILL if ratio > 0.3 else COLOR_ARENA_HP_FILL_LOW
            pygame.draw.rect(screen, hp_color, fill_rect, border_radius=4)
        # 血量数字
        hp_text = f"{label} HP  {hp_val}/{ARENA_INIT_HP}"
        hp_surf = font.render(hp_text, True, COLOR_ARENA_HP_TEXT)
        hp_rect = hp_surf.get_rect(center=bar_rect.center)
        screen.blit(hp_surf, hp_rect)
        py += bar_h + bar_gap


# ===================== 规则弹窗 =====================
def _get_rules_close_rect():
    """返回规则弹窗关闭按钮矩形"""
    popup_w, popup_h = 660, 540
    popup_x = (WINDOW_WIDTH - popup_w) // 2
    popup_y = (WINDOW_HEIGHT - popup_h) // 2
    btn_w, btn_h = 120, 40
    btn_x = popup_x + popup_w // 2 - btn_w // 2
    btn_y = popup_y + popup_h - btn_h - 24
    return pygame.Rect(btn_x, btn_y, btn_w, btn_h)


def draw_rules_overlay(screen, mouse_pos):
    """绘制规则弹窗覆盖层"""
    mx, my = mouse_pos

    # 半透明背景遮罩
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((30, 20, 10, 180))
    screen.blit(overlay, (0, 0))

    # 弹窗主体
    popup_w, popup_h = 660, 540
    popup_x = (WINDOW_WIDTH - popup_w) // 2
    popup_y = (WINDOW_HEIGHT - popup_h) // 2
    popup_rect = pygame.Rect(popup_x, popup_y, popup_w, popup_h)

    # 阴影
    shadow_r = popup_rect.copy()
    shadow_r.y += 4
    ss = pygame.Surface((popup_w, popup_h), pygame.SRCALPHA)
    pygame.draw.rect(ss, (40, 20, 5, 140), (0, 0, popup_w, popup_h), border_radius=14)
    screen.blit(ss, shadow_r)

    # 弹出框背景
    pygame.draw.rect(screen, COLOR_PANEL_BG, popup_rect, border_radius=14)
    pygame.draw.rect(screen, COLOR_BOARD_BEVEL_OUT, popup_rect, 3, border_radius=14)

    # 标题
    title_font = make_font(32)
    title_surf = title_font.render("游 戏 规 则", True, COLOR_PANEL_TITLE)
    title_rect = title_surf.get_rect(center=(popup_x + popup_w // 2, popup_y + 38))
    screen.blit(title_surf, title_rect)

    # 分隔线
    sep_y = popup_y + 68
    pygame.draw.line(screen, COLOR_DIVIDER,
                     (popup_x + 40, sep_y), (popup_x + popup_w - 40, sep_y), 1)

    # 规则文本
    text_font = make_font(17)
    small_text_font = make_font(15)

    if game_variant == "arena":
        rules = [
            ("┃ 竞技五子棋规则", True),
            ("", False),
            ("· 棋盘为 25×25，双方轮流落子", False),
            ("· 当一方（前者）形成五连时，该五连棋子将被移除", False),
            ("· 五连移除后，对方（后者）正常落一子", False),
            ("· 后者根据结果被扣血（由轻到重）：", False),
            ("  达成五连 + 放在前者五连位 → 扣 2 点血量", False),
            ("  达成五连 + 未放前者五连位 → 扣 3 点血量", False),
            ("  未达五连 + 放在前者五连位 → 扣 4 点血量", False),
            ("  未达五连 + 未放前者五连位 → 扣 5 点血量", False),
            ("· 后者若达成五连，其五连棋子也一并移除", False),
            ("· 双方初始血量各 14 点，血量归零者失败", False),
            ("· 五连不会直接获胜，以血量定胜负", False),
        ]
    else:
        rules = [
            ("┃ 经典五子棋规则", True),
            ("", False),
            ("· 棋盘为 15×15，黑棋先行", False),
            ("· 双方轮流在交叉点上落子", False),
            ("· 率先在横、竖、斜任意方向形成", False),
            ("  连续五子者获胜", False),
            ("· 支持双人对战和人机对战模式", False),
            ("· 人机模式下玩家执黑棋先行", False),
        ]

    line_y = sep_y + 16
    for text, is_title in rules:
        if is_title:
            surf = text_font.render(text, True, COLOR_PANEL_TITLE)
        else:
            surf = small_text_font.render(text, True, COLOR_HINT)
        screen.blit(surf, (popup_x + 36, line_y))
        line_y += 30

    # 关闭按钮
    close_rect = _get_rules_close_rect()
    close_hover = close_rect.collidepoint(mx, my)
    draw_button(screen, close_rect, "知 道 了", make_font(20),
                close_hover, COLOR_BTN_UNDO, COLOR_BTN_UNDO_HOVER)

    return close_rect


# ===================== 开始页面 =====================
def _get_start_button_rects():
    """返回开始页面两个按钮矩形"""
    btn_w, btn_h = 260, 56
    btn_x = WINDOW_WIDTH // 2 - btn_w // 2
    btn1_y = WINDOW_HEIGHT // 2 + 20
    btn2_y = btn1_y + btn_h + 18
    classic_rect = pygame.Rect(btn_x, btn1_y, btn_w, btn_h)
    arena_rect = pygame.Rect(btn_x, btn2_y, btn_w, btn_h)
    return classic_rect, arena_rect


def _draw_single_start_button(screen, rect, text, is_hover, color_normal, color_hover):
    """绘制单个开始页面按钮"""
    # 阴影
    shadow_r = rect.copy()
    shadow_r.y += 3
    ss = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(ss, COLOR_BTN_SHADOW, (0, 0, rect.w, rect.h), border_radius=10)
    screen.blit(ss, shadow_r)

    # 主体
    btn_bg = color_hover if is_hover else color_normal
    bs = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    bs.fill((0, 0, 0, 0))
    pygame.draw.rect(bs, (*btn_bg, 255), (0, 0, rect.w, rect.h), border_radius=10)
    if is_hover:
        pygame.draw.rect(bs, (255, 255, 255, 50),
                         (4, 3, rect.w - 8, rect.h - 6), border_radius=8)
    screen.blit(bs, rect)

    # 边框
    pygame.draw.rect(screen, COLOR_BTN_BORDER, rect, 2, border_radius=10)

    # 文字
    btn_font = make_font(28)
    txt_surf = btn_font.render(text, True, COLOR_BTN_TEXT)
    txt_rect = txt_surf.get_rect(center=rect.center)
    screen.blit(txt_surf, txt_rect)


def draw_start_screen(screen, mouse_pos):
    """绘制开始页面：背景 + 标题 + 装饰 + 两个模式按钮"""
    screen.fill(COLOR_BG)

    mx, my = mouse_pos

    # ── 装饰：淡色棋盘网格线 ──
    deco_alpha = 35
    deco_size = 24
    deco_left = WINDOW_WIDTH // 2 - 7 * deco_size
    deco_top = WINDOW_HEIGHT // 2 + 140
    for i in range(6):
        y = deco_top + i * deco_size
        deco_line = pygame.Surface((7 * deco_size * 2, 1), pygame.SRCALPHA)
        deco_line.fill((*COLOR_GRID_LINE, deco_alpha))
        screen.blit(deco_line, (deco_left, y))
    for i in range(6):
        x = deco_left + i * deco_size
        deco_line = pygame.Surface((1, 5 * deco_size), pygame.SRCALPHA)
        deco_line.fill((*COLOR_GRID_LINE, deco_alpha))
        screen.blit(deco_line, (x, deco_top))

    # ── 标题 ──
    title_font = make_font(54)
    title_surf = title_font.render("优雅五子棋", True, COLOR_PANEL_TITLE)
    title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 3 - 12))
    title_shadow = title_font.render("优雅五子棋", True, (210, 195, 165))
    shadow_rect = title_shadow.get_rect(center=(WINDOW_WIDTH // 2 + 2, WINDOW_HEIGHT // 3 - 10))
    screen.blit(title_shadow, shadow_rect)
    screen.blit(title_surf, title_rect)

    # ── 副标题 ──
    sub_font = make_font(18)
    sub_surf = sub_font.render("—  经典策略棋艺  —", True, COLOR_HINT)
    sub_rect = sub_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 3 + 42))
    screen.blit(sub_surf, sub_rect)

    # ── 装饰分隔线 ──
    sep_y = WINDOW_HEIGHT // 3 + 78
    sep_w = 160
    pygame.draw.line(screen, COLOR_DIVIDER,
                     (WINDOW_WIDTH // 2 - sep_w, sep_y),
                     (WINDOW_WIDTH // 2 + sep_w, sep_y), 1)

    # ── 模式选择按钮 ──
    classic_rect, arena_rect = _get_start_button_rects()
    classic_hover = classic_rect.collidepoint(mx, my)
    arena_hover = arena_rect.collidepoint(mx, my)

    # 经典五子棋按钮（绿色）
    _draw_single_start_button(
        screen, classic_rect, "经典五子棋", classic_hover,
        COLOR_BTN_RESTART, COLOR_BTN_RESTART_HOVER)

    # 竞技五子棋按钮（暖橙色）
    ARENA_BTN_NORMAL = (200, 140, 90)
    ARENA_BTN_HOVER = (222, 165, 115)
    _draw_single_start_button(
        screen, arena_rect, "竞技五子棋", arena_hover,
        ARENA_BTN_NORMAL, ARENA_BTN_HOVER)

    # ── 底部提示 ──
    tip_font = make_font(14)
    tip_surf = tip_font.render("选择模式开始游戏", True, (185, 175, 160))
    tip_rect = tip_surf.get_rect(center=(WINDOW_WIDTH // 2, arena_rect.bottom + 38))
    screen.blit(tip_surf, tip_rect)

    return classic_rect, arena_rect


# ===================== 主循环 =====================
def main():
    global toast_timer, toast_message, game_mode, game_state, game_variant
    global ai_move_pending, ai_move_countdown, animation_frame, hover_pos
    global arena_highlight_timer, arena_phase, arena_winning_cells, arena_removed_positions
    global arena_penalty_from, show_rules
    global arena_chain_winning_cells, arena_chain_highlight_timer
    global game_over, winner, current_player
    global arena_hp_black, arena_hp_white, victory_particles
    global WINDOW_WIDTH, WINDOW_HEIGHT

    pygame.init()
    # 初始按经典模式设置窗口（start 页面用）
    apply_board_config("classic")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    info_font = make_font(22)
    hint_font = make_font(16)

    running = True
    while running:
        current_mouse_pos = pygame.mouse.get_pos()

        # ── 事件处理 ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                # ----- 规则弹窗：点击关闭按钮 -----
                if show_rules:
                    close_btn = _get_rules_close_rect()
                    if close_btn.collidepoint(mx, my):
                        show_rules = False
                    continue

                # ----- 开始页面：检测两个模式按钮 -----
                if game_state == "start":
                    classic_btn, arena_btn = _get_start_button_rects()
                    if classic_btn.collidepoint(mx, my):
                        game_variant = "classic"
                        game_mode = "pvp"
                        game_state = "playing"
                        apply_board_config("classic")
                        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
                        reset_game()
                    elif arena_btn.collidepoint(mx, my):
                        game_variant = "arena"
                        game_mode = "pvp"           # 竞技模式默认双人对战
                        game_state = "playing"
                        apply_board_config("arena")
                        screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
                        reset_game()
                    continue

                # ----- 游戏中：按钮与棋盘交互 -----
                btn_clicked = False
                btn_rects = get_button_rects()

                for action_id, rect in btn_rects:
                    if rect.collidepoint(mx, my):
                        if action_id == "restart":
                            reset_game()
                        elif action_id == "undo":
                            if game_variant != "arena":
                                undo_move()
                        elif action_id == "quit":
                            running = False
                        elif action_id == "back":
                            game_state = "start"
                        elif action_id == "rules":
                            show_rules = True
                        elif action_id == "mode":
                            game_mode = "pve" if game_mode == "pvp" else "pvp"
                            reset_game()
                        btn_clicked = True
                        break

                if btn_clicked:
                    continue
                if game_over:
                    continue

                # 竞技模式特殊阶段：禁止普通落子
                if game_variant == "arena":
                    if arena_phase in ("highlight", "chain_highlight"):
                        continue
                    # chain_place 阶段：B 正常落子，走下方通用落子逻辑

                # AI 限制：PVE 模式下非玩家回合或 AI 等待中则阻止落子
                if game_mode == "pve" and \
                   (current_player != PLAYER_BLACK or ai_move_pending):
                    continue

                pos = get_grid_pos(mx, my)
                if pos is not None:
                    place_piece(pos[0], pos[1])
                    if game_mode == "pve" and not game_over \
                            and (game_variant != "arena" or arena_phase == "normal"):
                        ai_move_pending = True
                        ai_move_countdown = AI_DELAY

        # ── 开始页面：直接绘制并跳过游戏逻辑 ──
        if game_state == "start":
            draw_start_screen(screen, current_mouse_pos)
            animation_frame += 1
            pygame.display.flip()
            clock.tick(60)
            continue

        # ========== 以下是游戏画面逻辑 ==========

        # 竞技模式高光阶段计时
        if game_variant == "arena" and arena_phase == "highlight":
            arena_highlight_timer -= 1
            if arena_highlight_timer <= 0:
                remove_winning_pieces()
                # current_player 已在五连检测时切为对手，进入链式落子阶段
                arena_phase = "chain_place"
                # PVE 模式下若轮到 AI 则自动触发
                if game_mode == "pve" and current_player == PLAYER_WHITE:
                    ai_move_pending = True
                    ai_move_countdown = AI_DELAY

        # 竞技模式链式绿色闪烁阶段计时
        if game_variant == "arena" and arena_phase == "chain_highlight":
            arena_chain_highlight_timer -= 1
            if arena_chain_highlight_timer <= 0:
                # 移除 B 的五连棋子
                for r, c in arena_chain_winning_cells:
                    board_state[r][c] = PLAYER_NONE
                arena_chain_winning_cells.clear()
                # 检查死亡
                if arena_hp_black <= 0 or arena_hp_white <= 0:
                    game_over = True
                    winner = PLAYER_BLACK if arena_hp_white <= 0 else PLAYER_WHITE
                    spawn_victory_particles()
                else:
                    # 清理状态，回合切回 A（五连方）
                    arena_phase = "normal"
                    arena_winning_cells.clear()
                    arena_removed_positions.clear()
                    current_player = arena_penalty_from
                    # PVE 模式下若轮到 AI 则自动触发
                    if game_mode == "pve" and current_player == PLAYER_WHITE:
                        ai_move_pending = True
                        ai_move_countdown = AI_DELAY

        # 更新悬浮交叉点（高光和绿色闪烁阶段不显示）
        hover_pos = None
        if not game_over:
            blocked = (game_variant == "arena" and arena_phase in ("highlight", "chain_highlight"))
            if not blocked:
                pos = get_grid_pos(*current_mouse_pos)
                if pos is not None and board_state[pos[0]][pos[1]] == PLAYER_NONE:
                    if game_mode == "pvp" or \
                       (current_player == PLAYER_BLACK and not ai_move_pending):
                        hover_pos = pos

        # AI 回合（经典/竞技 PVE 通用，竞技高光/绿闪阶段不触发）
        if game_mode == "pve" and ai_move_pending and not game_over:
            if game_variant != "arena" or arena_phase not in ("highlight", "chain_highlight"):
                ai_move_countdown -= 1
                if ai_move_countdown <= 0:
                    ai_make_move()

        # ── 绘制 ──
        screen.fill(COLOR_BG)
        draw_right_panel(screen)
        draw_board(screen)

        # 高光阶段中闪烁的棋子照常绘制
        draw_all_pieces(screen)

        # 五连高光动画（在棋子上方绘制光晕）
        if game_variant == "arena" and arena_phase == "highlight":
            draw_winning_highlight(screen)

        # 链式落子阶段：绘制前者五连位的淡红色标记
        if game_variant == "arena" and arena_phase == "chain_place":
            draw_removed_position_markers(screen)

        # 后者五连绿色闪烁动画
        if game_variant == "arena" and arena_phase == "chain_highlight":
            draw_chain_winning_highlight(screen)

        # 回血光点（竞技模式下绘制，光点在棋子下方所以先画）
        if game_variant == "arena":
            draw_heal_points(screen)

        # 最近落子淡蓝微光提示（对手落子前持续显示）
        if last_move_pos is not None and not game_over:
            draw_last_move_glow(screen, last_move_pos[0], last_move_pos[1])

        # 悬浮高亮
        if hover_pos is not None:
            draw_hover_highlight(screen, hover_pos[0], hover_pos[1])

        draw_right_panel_info(screen, info_font, hint_font)
        draw_buttons(screen, info_font, hint_font, current_mouse_pos)

        if game_over:
            update_and_draw_particles(screen)
            if game_variant == "arena":
                draw_arena_victory_banner(screen)
            else:
                draw_victory_banner(screen)

        draw_toast(screen, hint_font)

        # 规则弹窗覆盖层（在最上层绘制）
        if show_rules:
            draw_rules_overlay(screen, current_mouse_pos)

        if toast_timer > 0:
            toast_timer -= 1

        animation_frame += 1

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
