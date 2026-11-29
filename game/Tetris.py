import curses
import random
import time

BOARD_W, BOARD_H = 10, 20
CELL_W = 2  # 每个格子占 2 个字符宽

# (形状, 背景色)
SHAPES = [
    ([[1, 1, 1, 1]],                 curses.COLOR_CYAN),     # I
    ([[1, 1], [1, 1]],               curses.COLOR_YELLOW),   # O
    ([[0, 1, 0], [1, 1, 1]],         curses.COLOR_MAGENTA),  # T
    ([[0, 1, 1], [1, 1, 0]],         curses.COLOR_GREEN),    # S
    ([[1, 1, 0], [0, 1, 1]],         curses.COLOR_RED),      # Z
    ([[1, 0, 0], [1, 1, 1]],         curses.COLOR_BLUE),     # J
    ([[0, 0, 1], [1, 1, 1]],         curses.COLOR_WHITE),    # L
]


class Bag:
    """7-bag 随机：每 7 个方块各出现一次，更公平"""

    def __init__(self):
        self.queue = []

    def next(self):
        if not self.queue:
            self.queue = list(range(len(SHAPES)))
            random.shuffle(self.queue)
        return self.queue.pop()


class Game:
    def __init__(self):
        self.reset()

    def reset(self):
        self.board = [[0] * BOARD_W for _ in range(BOARD_H)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.bag = Bag()
        self.next_idx = self.bag.next()
        self.over = False
        self.spawn()

    def spawn(self):
        idx = self.next_idx
        self.next_idx = self.bag.next()
        self.shape = [row[:] for row in SHAPES[idx][0]]
        self.pair = idx + 1                      # 颜色对编号
        self.px = (BOARD_W - len(self.shape[0])) // 2
        self.py = 0
        if self.collides(self.px, self.py, self.shape):
            self.over = True

    def collides(self, px, py, shape):
        for r, row in enumerate(shape):
            for c, v in enumerate(row):
                if not v:
                    continue
                x, y = px + c, py + r
                if x < 0 or x >= BOARD_W or y >= BOARD_H:
                    return True
                if y >= 0 and self.board[y][x]:
                    return True
        return False

    def move(self, dx, dy):
        if self.over:
            return False
        if not self.collides(self.px + dx, self.py + dy, self.shape):
            self.px += dx
            self.py += dy
            return True
        return False

    def rotate(self):
        if self.over:
            return
        new_shape = [list(row) for row in zip(*self.shape[::-1])]
        for dx in (0, -1, 1, -2, 2):             # 简易踢墙
            if not self.collides(self.px + dx, self.py, new_shape):
                self.shape = new_shape
                self.px += dx
                return

    def hard_drop(self):
        if self.over:
            return
        while not self.collides(self.px, self.py + 1, self.shape):
            self.py += 1
        self.lock()

    def lock(self):
        for r, row in enumerate(self.shape):
            for c, v in enumerate(row):
                if v:
                    y, x = self.py + r, self.px + c
                    if 0 <= y < BOARD_H and 0 <= x < BOARD_W:
                        self.board[y][x] = self.pair
        self.clear_lines()
        self.spawn()

    def clear_lines(self):
        remaining = [row for row in self.board if any(v == 0 for v in row)]
        cleared = BOARD_H - len(remaining)
        if cleared:
            self.board = [[0] * BOARD_W for _ in range(cleared)] + remaining
            self.lines += cleared
            self.score += [0, 100, 300, 500, 800][cleared] * self.level
            self.level = self.lines // 10 + 1

    def drop_interval(self):
        return max(0.05, 0.8 - (self.level - 1) * 0.07)


def init_colors():
    curses.start_color()
    try:
        curses.use_default_colors()
    except curses.error:
        pass
    for i, (_, color) in enumerate(SHAPES, start=1):
        curses.init_pair(i, curses.COLOR_BLACK, color)


def draw(stdscr, game, paused=False):
    stdscr.erase()
    top, left = 1, 1
    right = left + BOARD_W * CELL_W

    # 场地边框
    stdscr.addstr(top - 1, 0, "+" + "-" * (BOARD_W * CELL_W) + "+")
    for r in range(BOARD_H):
        stdscr.addstr(top + r, 0, "|")
        stdscr.addstr(top + r, right, "|")
    stdscr.addstr(top + BOARD_H, 0, "+" + "-" * (BOARD_W * CELL_W) + "+")

    # 已固定的方块
    for r in range(BOARD_H):
        for c in range(BOARD_W):
            v = game.board[r][c]
            if v:
                stdscr.addstr(top + r, left + c * CELL_W, "  ", curses.color_pair(v))

    # 当前方块
    if not game.over:
        for r, row in enumerate(game.shape):
            for c, v in enumerate(row):
                if v:
                    y, x = game.py + r, game.px + c
                    if 0 <= y < BOARD_H and 0 <= x < BOARD_W:
                        stdscr.addstr(top + y, left + x * CELL_W, "  ",
                                      curses.color_pair(game.pair))

    # 右侧信息面板
    px = right + 2
    stdscr.addstr(1, px, "TETRIS")
    stdscr.addstr(3, px, f"Score {game.score:>6}")
    stdscr.addstr(4, px, f"Lines {game.lines:>6}")
    stdscr.addstr(5, px, f"Level {game.level:>6}")
    stdscr.addstr(7, px, "Next:")
    idx = game.next_idx
    for r, row in enumerate(SHAPES[idx][0]):
        for c, v in enumerate(row):
            if v:
                stdscr.addstr(8 + r, px + c * CELL_W, "  ", curses.color_pair(idx + 1))

    # 操作说明
    stdscr.addstr(BOARD_H + 3, 0, "Move:<- ->   Rotate:^   Drop:Space")
    stdscr.addstr(BOARD_H + 4, 0, "Pause:P   Quit:Q   (also hjkl / wasd)")

    if paused:
        msg = "PAUSED"
        stdscr.addstr(top + BOARD_H // 2,
                      left + (BOARD_W * CELL_W - len(msg)) // 2,
                      msg, curses.A_BOLD | curses.A_REVERSE)

    if game.over:
        msg = "GAME OVER"
        stdscr.addstr(top + BOARD_H // 2 - 1,
                      left + (BOARD_W * CELL_W - len(msg)) // 2,
                      msg, curses.A_BOLD | curses.A_REVERSE)
        msg2 = "R: restart  Q: quit"
        stdscr.addstr(top + BOARD_H // 2 + 1,
                      left + (BOARD_W * CELL_W - len(msg2)) // 2,
                      msg2, curses.A_BOLD)


def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)
    init_colors()

    h, w = stdscr.getmaxyx()
    if h < BOARD_H + 5 or w < 40:
        stdscr.addstr(0, 0, "Window too small (need at least 40x25). Press any key.")
        stdscr.refresh()
        stdscr.timeout(-1)
        stdscr.getch()
        return

    game = Game()
    last_fall = time.time()
    paused = False

    while True:
        ch = stdscr.getch()

        if ch in (ord('q'), ord('Q')):
            break

        if game.over:
            if ch in (ord('r'), ord('R')):
                game.reset()
                last_fall = time.time()
                paused = False
        elif ch in (ord('p'), ord('P')):
            paused = not paused
        elif paused:
            pass
        else:
            if ch in (curses.KEY_LEFT, ord('h'), ord('a')):
                game.move(-1, 0)
            elif ch in (curses.KEY_RIGHT, ord('l'), ord('d')):
                game.move(1, 0)
            elif ch in (curses.KEY_DOWN, ord('j'), ord('s')):
                if not game.move(0, 1):
                    game.lock()
                last_fall = time.time()
            elif ch in (curses.KEY_UP, ord('k'), ord('w')):
                game.rotate()
            elif ch == ord(' '):
                game.hard_drop()
                last_fall = time.time()

        # 自动下落
        if not paused and not game.over:
            now = time.time()
            if now - last_fall >= game.drop_interval():
                last_fall = now
                if not game.move(0, 1):
                    game.lock()

        draw(stdscr, game, paused)
        stdscr.refresh()
        time.sleep(0.01)


if __name__ == "__main__":
    curses.wrapper(main)