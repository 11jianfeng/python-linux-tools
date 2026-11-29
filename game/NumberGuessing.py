import random

def play():
    answer = random.randint(1, 100)
    tries = 0
    print("我想了一个 1~100 之间的整数。")
    print("输入 q 退出，输入 r 重新开始。")

    while True:
        s = input("请输入你的猜测：").strip().lower()

        if s == "q":
            print("已退出。")
            return False
        if s == "r":
            print("重新开始！")
            return True

        if not s.lstrip("-").isdigit():
            print("请输入一个整数。")
            continue

        guess = int(s)
        tries += 1

        if guess < 1 or guess > 100:
            print("范围是 1~100，请重新输入。")
        elif guess < answer:
            print("太小了！")
        elif guess > answer:
            print("太大了！")
        else:
            print(f"猜对了！答案是 {answer}，你用了 {tries} 次。")
            again = input("再玩一局？(y/n)：").strip().lower()
            return again == "y"

def main():
    print("=== 猜数字游戏 ===")
    while play():
        pass
    print("游戏结束，再见！")

if __name__ == "__main__":
    main()