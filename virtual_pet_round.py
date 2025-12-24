#!/usr/bin/env python3
"""
🐹 Terminal 互動電子寵物 - 圓滾滾版
使用 threading 讓寵物數值隨時間變化，同時可接受玩家指令
"""

import threading
import time
import os
from dataclasses import dataclass


@dataclass
class PetStats:
    """寵物數值"""
    hunger: int = 50      # 飢餓度 (0-100, 越高越餓)
    happiness: int = 50   # 快樂度 (0-100, 越高越快樂)
    energy: int = 50      # 體力 (0-100, 越高越有精神)


class VirtualPet:
    """虛擬寵物類別 - 圓滾滾造型"""

    # ASCII Art 圓滾滾寵物外觀
    PET_HAPPY = r"""
         ╭───────────╮
        ╱             ╲
       │   ◕    ◕     │
       │      ▽       │
       │    ╰───╯     │
       │              │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_NORMAL = r"""
         ╭───────────╮
        ╱             ╲
       │   ●    ●     │
       │      ▽       │
       │    ────      │
       │              │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_SAD = r"""
         ╭───────────╮
        ╱             ╲
       │   ╥    ╥     │
       │      ▽       │
       │    ╭───╮     │
       │              │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_HUNGRY = r"""
         ╭───────────╮
        ╱             ╲
       │   ◎    ◎     │
       │      ▽       │
       │    ~~~~      │
       │    (空)      │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_SLEEPING = r"""
         ╭───────────╮
        ╱  ☆ zZZ      ╲
       │   ─    ─     │
       │      ▽       │
       │    ────      │
       │              │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_TIRED = r"""
         ╭───────────╮
        ╱             ╲
       │   ≡    ≡     │
       │      ▽       │
       │    ~~~       │
       │     💤       │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_EATING = r"""
         ╭───────────╮
        ╱             ╲
       │   ◕    ◕     │
       │      ▽       │
       │   ⊂🍙⊃      │
       │    もぐもぐ   │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_PLAYING = r"""
         ╭───────────╮
        ╱   ✧  ✧      ╲
       │   ★    ★     │
       │      ▽       │
       │    ╰▽╯      │
       │    ♪ ♫      │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    PET_DEAD = r"""
         ╭───────────╮
        ╱             ╲
       │   ✕    ✕     │
       │      ▽       │
       │    ────      │
       │    R.I.P     │
        ╲    ︵︵    ╱
         ╰──●───●──╯
    """

    def __init__(self, name: str = "圓圓"):
        self.name = name
        self.stats = PetStats()
        self.is_alive = True
        self.is_sleeping = False
        self.running = True
        self.lock = threading.Lock()
        self.special_state = None  # 用於顯示特殊動作

    def get_ascii_art(self) -> str:
        """根據寵物狀態返回對應的 ASCII Art"""
        if not self.is_alive:
            return self.PET_DEAD
        if self.special_state == "eating":
            return self.PET_EATING
        if self.special_state == "playing":
            return self.PET_PLAYING
        if self.is_sleeping:
            return self.PET_SLEEPING
        if self.stats.energy <= 20:
            return self.PET_TIRED
        if self.stats.hunger >= 80:
            return self.PET_HUNGRY
        if self.stats.happiness <= 20:
            return self.PET_SAD
        if self.stats.happiness >= 70:
            return self.PET_HAPPY
        return self.PET_NORMAL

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
        bar = f"{color}{'●' * filled}{'○' * empty}{reset}"
        return f"{label}: [{bar}] {display_value}%"

    def display(self):
        """顯示寵物狀態"""
        os.system('clear' if os.name == 'posix' else 'cls')

        print("╔" + "═" * 48 + "╗")
        print(f"║  🐹 {self.name} 的狀態" + " " * (40 - len(self.name) * 2) + "║")
        print("╠" + "═" * 48 + "╣")

        for line in self.get_ascii_art().split('\n'):
            if line:
                print(f"║{line:^48}║")

        print("╠" + "═" * 48 + "╣")

        with self.lock:
            print(f"║  {self.get_status_bar(self.stats.hunger, '🍖 飽足度', reverse=True):<44}║")
            print(f"║  {self.get_status_bar(self.stats.happiness, '😊 快樂度'):<44}║")
            print(f"║  {self.get_status_bar(self.stats.energy, '⚡ 體力值'):<44}║")

        print("╠" + "═" * 48 + "╣")

        if not self.is_alive:
            msg = "💀 你的寵物已經離開了..."
        elif self.is_sleeping:
            msg = "💤 寵物正在睡覺中..."
        else:
            msg = self._get_mood()

        print(f"║  💬 {msg:<43}║")

        print("╠" + "═" * 48 + "╣")
        print("║  指令: [f]餵食 [p]玩耍 [s]睡覺 [w]叫醒 [q]離開  ║")
        print("╚" + "═" * 48 + "╝")
        print("\n請輸入指令: ", end="", flush=True)

    def _get_mood(self) -> str:
        """取得寵物心情描述"""
        if self.stats.hunger >= 80:
            return f"{self.name}: 肚子咕嚕咕嚕叫..."
        if self.stats.happiness <= 20:
            return f"{self.name}: 好無聊，想玩..."
        if self.stats.energy <= 20:
            return f"{self.name}: 好睏想睡覺..."
        if self.stats.happiness >= 80 and self.stats.hunger <= 30:
            return f"{self.name}: 超～級～開～心！"
        if self.stats.happiness >= 60:
            return f"{self.name}: 心情不錯呢～"
        return f"{self.name}: 狀態還可以～"

    def feed(self) -> str:
        """餵食"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if self.is_sleeping:
            return f"{self.name} 正在睡覺，不想吃東西..."

        with self.lock:
            old_hunger = self.stats.hunger
            self.stats.hunger = max(0, self.stats.hunger - 30)
            self.stats.happiness = min(100, self.stats.happiness + 10)

        if old_hunger < 20:
            return f"{self.name}: 已經很飽了啦～"

        self.special_state = "eating"
        return f"{self.name}: 好吃好吃！もぐもぐ 🍙"

    def play(self) -> str:
        """玩耍"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if self.is_sleeping:
            return f"{self.name} 正在睡覺，不想玩..."

        with self.lock:
            if self.stats.energy < 20:
                return f"{self.name}: 太累了，不想動..."

            self.stats.happiness = min(100, self.stats.happiness + 25)
            self.stats.energy = max(0, self.stats.energy - 20)
            self.stats.hunger = min(100, self.stats.hunger + 10)

        self.special_state = "playing"
        return f"{self.name}: 好好玩！♪ ♫ ♪"

    def sleep(self) -> str:
        """睡覺"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if self.is_sleeping:
            return f"{self.name} 已經在睡覺了..."

        self.is_sleeping = True
        self.special_state = None
        return f"{self.name}: 晚安～ zZZ"

    def wake_up(self) -> str:
        """叫醒"""
        if not self.is_alive:
            return "寵物已經不在了..."
        if not self.is_sleeping:
            return f"{self.name} 沒有在睡覺..."

        self.is_sleeping = False
        with self.lock:
            self.stats.happiness = max(0, self.stats.happiness - 10)
        return f"{self.name}: 唔...被吵醒了..."

    def update_stats(self):
        """更新寵物數值（隨時間變化）"""
        # 清除特殊狀態
        self.special_state = None

        with self.lock:
            if self.is_sleeping:
                self.stats.energy = min(100, self.stats.energy + 5)
                self.stats.hunger = min(100, self.stats.hunger + 2)
                if self.stats.energy >= 100:
                    self.is_sleeping = False
            else:
                self.stats.hunger = min(100, self.stats.hunger + 3)
                self.stats.happiness = max(0, self.stats.happiness - 2)
                self.stats.energy = max(0, self.stats.energy - 2)

            if self.stats.hunger >= 100 and self.stats.happiness <= 0:
                self.is_alive = False


class PetGame:
    """遊戲主類別"""

    def __init__(self):
        self.pet = VirtualPet()
        self.message = ""
        self.update_interval = 3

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
        print("\n╔" + "═" * 48 + "╗")
        print("║  🎮 歡迎來到圓滾滾寵物遊戲！                  ║")
        print("╚" + "═" * 48 + "╝")

        name = input("\n  請為你的圓滾滾寵物取名 (直接按 Enter 使用預設): ").strip()
        if name:
            self.pet.name = name

        update_thread = threading.Thread(target=self.stats_updater, daemon=True)
        update_thread.start()

        self.refresh_display()

        while self.pet.running:
            try:
                cmd = input()
                if not self.process_command(cmd):
                    break
                self.refresh_display()
            except (KeyboardInterrupt, EOFError):
                self.pet.running = False
                break

        print("\n╔" + "═" * 48 + "╗")
        print(f"║  👋 再見！感謝照顧 {self.pet.name}！" + " " * (27 - len(self.pet.name) * 2) + "║")
        print("╚" + "═" * 48 + "╝\n")


def main():
    """主程式進入點"""
    game = PetGame()
    game.run()


if __name__ == "__main__":
    main()
