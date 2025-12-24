#!/usr/bin/env python3
"""
🐱 Terminal 互動電子寵物
使用 threading 讓寵物數值隨時間變化，同時可接受玩家指令
"""

import threading
import time
import sys
import os
from dataclasses import dataclass


@dataclass
class PetStats:
    """寵物數值"""
    hunger: int = 50      # 飢餓度 (0-100, 越高越餓)
    happiness: int = 50   # 快樂度 (0-100, 越高越快樂)
    energy: int = 50      # 體力 (0-100, 越高越有精神)


class VirtualPet:
    """虛擬寵物類別"""

    # ASCII Art 寵物外觀 - 根據狀態顯示不同表情
    CAT_HAPPY = r"""
    /\_____/\
   /  o   o  \
  ( ==  ^  == )
   )         (
  (           )
 ( (  )   (  ) )
(__(__)___(__)__)
    """

    CAT_NORMAL = r"""
    /\_____/\
   /  -   -  \
  ( ==  ^  == )
   )         (
  (           )
 ( (  )   (  ) )
(__(__)___(__)__)
    """

    CAT_SAD = r"""
    /\_____/\
   /  T   T  \
  ( ==  ^  == )
   )    ~    (
  (           )
 ( (  )   (  ) )
(__(__)___(__)__)
    """

    CAT_HUNGRY = r"""
    /\_____/\
   /  @   @  \
  ( ==  ^  == )
   )   ~~~   (
  (    ___    )
 ( (  )   (  ) )
(__(__)___(__)__)
    """

    CAT_SLEEPING = r"""
    /\_____/\
   /  -   -  \
  ( ==  ^  == )
   )   zzZ   (
  (           )
 ( (  )   (  ) )
(__(__)___(__)__)
    """

    CAT_DEAD = r"""
    /\_____/\
   /  x   x  \
  ( ==  ^  == )
   )   ___   (
  (           )
 ( (  )   (  ) )
(__(__)___(__)__)
    """

    def __init__(self, name: str = "小咪"):
        self.name = name
        self.stats = PetStats()
        self.is_alive = True
        self.is_sleeping = False
        self.running = True
        self.lock = threading.Lock()

    def get_ascii_art(self) -> str:
        """根據寵物狀態返回對應的 ASCII Art"""
        if not self.is_alive:
            return self.CAT_DEAD
        if self.is_sleeping:
            return self.CAT_SLEEPING
        if self.stats.hunger >= 80:
            return self.CAT_HUNGRY
        if self.stats.happiness <= 20:
            return self.CAT_SAD
        if self.stats.happiness >= 70:
            return self.CAT_HAPPY
        return self.CAT_NORMAL

    def get_status_bar(self, value: int, label: str, reverse: bool = False) -> str:
        """生成狀態條"""
        display_value = 100 - value if reverse else value
        filled = int(display_value / 10)
        empty = 10 - filled

        # 根據數值選擇顏色
        if display_value >= 70:
            color = "\033[92m"  # 綠色
        elif display_value >= 40:
            color = "\033[93m"  # 黃色
        else:
            color = "\033[91m"  # 紅色

        reset = "\033[0m"
        bar = f"{color}{'█' * filled}{'░' * empty}{reset}"
        return f"{label}: [{bar}] {display_value}%"

    def display(self):
        """顯示寵物狀態"""
        # 清除螢幕
        os.system('clear' if os.name == 'posix' else 'cls')

        print("=" * 50)
        print(f"  🐱 {self.name} 的狀態")
        print("=" * 50)
        print(self.get_ascii_art())
        print("-" * 50)

        with self.lock:
            # 飢餓度是反向的（越低越好）
            print(self.get_status_bar(self.stats.hunger, "🍖 飽足度", reverse=True))
            print(self.get_status_bar(self.stats.happiness, "😊 快樂度"))
            print(self.get_status_bar(self.stats.energy, "⚡ 體力值"))

        print("-" * 50)

        if not self.is_alive:
            print("\n  💀 你的寵物已經離開了... 請重新開始遊戲")
        elif self.is_sleeping:
            print("\n  💤 寵物正在睡覺中...")
        else:
            self._show_mood()

        print("\n" + "=" * 50)
        print("  指令: [f]餵食 [p]玩耍 [s]睡覺 [w]叫醒 [q]離開")
        print("=" * 50)
        print("\n請輸入指令: ", end="", flush=True)

    def _show_mood(self):
        """顯示寵物心情描述"""
        messages = []

        if self.stats.hunger >= 80:
            messages.append("肚子好餓啊喵～")
        elif self.stats.hunger >= 60:
            messages.append("有點餓了喵...")

        if self.stats.happiness <= 20:
            messages.append("好無聊喵...")
        elif self.stats.happiness >= 80:
            messages.append("超開心喵！")

        if self.stats.energy <= 20:
            messages.append("好累想睡覺喵...")
        elif self.stats.energy >= 80:
            messages.append("精力充沛喵！")

        if not messages:
            messages.append("狀態良好喵～")

        print(f"\n  💬 {self.name}: {' '.join(messages)}")

    def feed(self) -> str:
        """餵食"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if self.is_sleeping:
            return f"{self.name} 正在睡覺，不想吃東西喵..."

        with self.lock:
            old_hunger = self.stats.hunger
            self.stats.hunger = max(0, self.stats.hunger - 30)
            self.stats.happiness = min(100, self.stats.happiness + 10)

        if old_hunger < 20:
            return f"{self.name}: 已經很飽了喵..."
        return f"{self.name}: 好吃好吃喵！🐟"

    def play(self) -> str:
        """玩耍"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if self.is_sleeping:
            return f"{self.name} 正在睡覺，不想玩喵..."

        with self.lock:
            if self.stats.energy < 20:
                return f"{self.name}: 太累了，不想動喵..."

            self.stats.happiness = min(100, self.stats.happiness + 25)
            self.stats.energy = max(0, self.stats.energy - 20)
            self.stats.hunger = min(100, self.stats.hunger + 10)

        return f"{self.name}: 好好玩喵！🎾"

    def sleep(self) -> str:
        """睡覺"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if self.is_sleeping:
            return f"{self.name} 已經在睡覺了喵..."

        self.is_sleeping = True
        return f"{self.name}: 晚安喵... 💤"

    def wake_up(self) -> str:
        """叫醒"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if not self.is_sleeping:
            return f"{self.name} 沒有在睡覺喵..."

        self.is_sleeping = False
        with self.lock:
            self.stats.happiness = max(0, self.stats.happiness - 10)
        return f"{self.name}: 喵...被吵醒了..."

    def update_stats(self):
        """更新寵物數值（隨時間變化）"""
        with self.lock:
            if self.is_sleeping:
                # 睡覺時恢復體力，但會變餓
                self.stats.energy = min(100, self.stats.energy + 5)
                self.stats.hunger = min(100, self.stats.hunger + 2)
                # 睡飽自動醒來
                if self.stats.energy >= 100:
                    self.is_sleeping = False
            else:
                # 清醒時消耗體力和飽足度
                self.stats.hunger = min(100, self.stats.hunger + 3)
                self.stats.happiness = max(0, self.stats.happiness - 2)
                self.stats.energy = max(0, self.stats.energy - 2)

            # 檢查是否死亡
            if self.stats.hunger >= 100 and self.stats.happiness <= 0:
                self.is_alive = False


class PetGame:
    """遊戲主類別"""

    def __init__(self):
        self.pet = VirtualPet()
        self.message = ""
        self.update_interval = 3  # 每 3 秒更新一次數值

    def stats_updater(self):
        """背景執行緒：定期更新寵物數值"""
        while self.pet.running and self.pet.is_alive:
            time.sleep(self.update_interval)
            if self.pet.running and self.pet.is_alive:
                self.pet.update_stats()
                self.refresh_display()

    def refresh_display(self):
        """刷新顯示"""
        self.pet.display()
        if self.message:
            print(f"\n  📢 {self.message}")
            self.message = ""

    def process_command(self, cmd: str) -> bool:
        """處理玩家指令"""
        cmd = cmd.lower().strip()

        if cmd == 'q':
            self.pet.running = False
            return False
        elif cmd == 'f':
            self.message = self.pet.feed()
        elif cmd == 'p':
            self.message = self.pet.play()
        elif cmd == 's':
            self.message = self.pet.sleep()
        elif cmd == 'w':
            self.message = self.pet.wake_up()
        else:
            self.message = "未知指令，請輸入 f/p/s/w/q"

        return True

    def run(self):
        """啟動遊戲"""
        print("\n" + "=" * 50)
        print("  🎮 歡迎來到虛擬寵物遊戲！")
        print("=" * 50)

        name = input("\n  請為你的寵物取名 (直接按 Enter 使用預設名稱): ").strip()
        if name:
            self.pet.name = name

        # 啟動背景執行緒更新數值
        update_thread = threading.Thread(target=self.stats_updater, daemon=True)
        update_thread.start()

        self.refresh_display()

        # 主迴圈：接受玩家輸入
        while self.pet.running:
            try:
                cmd = input()
                if not self.process_command(cmd):
                    break
                self.refresh_display()
            except (KeyboardInterrupt, EOFError):
                self.pet.running = False
                break

        print("\n" + "=" * 50)
        print(f"  👋 再見！感謝照顧 {self.pet.name}！")
        print("=" * 50 + "\n")


def main():
    """主程式進入點"""
    game = PetGame()
    game.run()


if __name__ == "__main__":
    main()
