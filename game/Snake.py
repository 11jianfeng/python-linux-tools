import curses
import random
import time
from collections import deque

W, H = 40, 20          # 游戏区域宽高
TICK = 0.25           # 初始移动间隔，越小越快


def init_colors():
    curses.start_color()
    try:
        curses.use_default_colors()
    except curses.error:
        pass
    curses.init_pair(1, curses.COLOR_GREEN, -1)   # 蛇身
    curses.init_pair(2, curses.COLOR_RED, -1)     # 食物
    curses.init_pair(3, curses.COLOR_YELLOW, -1)  # 蛇头


def random_food(snake):
    empty = [(x, y) for y in range(H) for x in range(W) if (x, y) not in snake]
    return random.choice(empty) if empty else None


def draw(stdscr, snake, food, score, paused, over):
    stdscr.erase()
    top, left = 1, 2

    # 边框
    stdscr.addstr(top - 1, left - 1, "+" + "-" * W + "+")
    for y in range(H):
        stdscr.addstr(top + y, left - 1, "|")
        stdscr.addstr(top + y, left + W, "|")
    stdscr.addstr(top + H, left - 1, "+" + "-" * W + "+")

    # 食物
    if food:
        fx, fy = food
        stdscr.addstr(top + fy, left + fx, "●", curses.color_pair(2))

    # 蛇
    for i, (x, y) in enumerate(snake):
        ch = "@" if i == 0 else "o"
        color = curses.color_pair(3) if i == 0 else curses.color_pair(1)
        stdscr.addstr(top + y, left + x, ch, color)

    # 信息
    px = left + W + 3
    stdscr.addstr(top, px, "SNAKE")
    stdscr.addstr(top + 2, px, f"Score: {score}")
    stdscr.addstr(top + 4, px, "Move: arrow / WASD")
    stdscr.addstr(top + 5, px, "Pause: P")
    stdscr.addstr(top + 6, px, "Quit: Q")
    stdscr.addstr(top + 7, px, "Restart: R")

    if paused:
        msg = "PAUSED"
        stdscr.addstr(top + H // 2, left + (W - len(msg)) // 2,
                      msg, curses.A_BOLD | curses.A_REVERSE)

    if over:
        msg = "GAME OVER"
        stdscr.addstr(top + H // 2 - 1, left + (W - len(msg)) // 2,
                      msg, curses.A_BOLD | curses.A_REVERSE)
        msg2 = "R: restart   Q: quit"
        stdscr.addstr(top + H // 2 + 1, left + (W - len(msg2)) // 2,
                      msg2, curses.A_BOLD)


def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)
    init_colors()

    h, w = stdscr.getmaxyx()
    if h < H + 6 or w < W + 20:
        stdscr.addstr(0, 0, f"Window too small. Need at least {W + 20}x{H + 6}.")
        stdscr.refresh()
        stdscr.timeout(-1)
        stdscr.getch()
        return

    while True:
        # 初始化/重开
        snake = deque([(W // 2, H // 2), (W // 2 - 1, H // 2), (W // 2 - 2, H // 2)])
        direction = (1, 0)       # 当前方向
        next_dir = (1, 0)        # 下一次移动方向
        food = random_food(snake)
        score = 0
        paused = False
        over = False
        last_move = time.time()

        while True:
            ch = stdscr.getch()

            if ch in (ord('q'), ord('Q')):
                return

            if over:
                if ch in (ord('r'), ord('R')):
                    break
            else:
                if ch in (ord('p'), ord('P')):
                    paused = not paused
                elif not paused:
                    if ch in (curses.KEY_UP, ord('w'), ord('W')):
                        next_dir = (0, -1)
                    elif ch in (curses.KEY_DOWN, ord('s'), ord('S')):
                        next_dir = (0, 1)
                    elif ch in (curses.KEY_LEFT, ord('a'), ord('A')):
                        next_dir = (-1, 0)
                    elif ch in (curses.KEY_RIGHT, ord('d'), ord('D')):
                        next_dir = (1, 0)

            if not paused and not over:
                now = time.time()
                if now - last_move >= TICK:
                    last_move = now

                    # 禁止直接反向
                    if (next_dir[0] != -direction[0] or next_dir[1] != -direction[1]):
                        direction = next_dir

                    head_x, head_y = snake[0]
                    nx, ny = head_x + direction[0], head_y + direction[1]

                    # 撞墙或撞自己
                    if nx < 0 or nx >= W or ny < 0 or ny >= H or (nx, ny) in snake:
                        over = True
                    else:
                        snake.appendleft((nx, ny))
                        if (nx, ny) == food:
                            score += 10
                            food = random_food(snake)
                            if food is None:
                                over = True
                        else:
                            snake.pop()

            draw(stdscr, snake, food, score, paused, over)
            stdscr.refresh()
            time.sleep(0.01)


if __name__ == "__main__":
    curses.wrapper(main)