#!/usr/bin/env python3
"""
🐱 Virtual Pet - 互動式電子寵物遊戲
使用 threading 實現數值自動變化，同時保持輸入響應
支援 Claude AI 對話功能，讓寵物更有生命力！
"""

import threading
import time
import os
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

# Claude API
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    print("⚠️  提示：安裝 anthropic 套件以啟用 AI 對話功能")
    print("   pip install anthropic\n")


class PetMood(Enum):
    HAPPY = "happy"
    NORMAL = "normal"
    SAD = "sad"
    SLEEPING = "sleeping"
    HUNGRY = "hungry"
    TIRED = "tired"
    EXHAUSTED = "exhausted"  # 體力耗盡昏倒


# ASCII Art 寵物外觀
PET_ART = {
    PetMood.HAPPY: r"""
    /\_/\
   ( ^.^ ) ♥
    > ^ <
   /|   |\
  (_|   |_)
    """,
    PetMood.NORMAL: r"""
    /\_/\
   ( o.o )
    > ^ <
   /|   |\
  (_|   |_)
    """,
    PetMood.SAD: r"""
    /\_/\
   ( T.T )
    > ~ <
   /|   |\
  (_|   |_)
    """,
    PetMood.SLEEPING: r"""
    /\_/\
   ( -.- ) z Z Z
    > ^ <
   /|   |\
  (_|   |_)
    """,
    PetMood.HUNGRY: r"""
    /\_/\
   ( o.o ) 🍖?
    > o <
   /|   |\
  (_|   |_)
    """,
    PetMood.TIRED: r"""
    /\_/\
   ( =.= )
    > ~ <
   /|   |\
  (_|   |_)
    """,
    PetMood.EXHAUSTED: r"""
      /\_/\
    ~( x.x )~  💫
       > ~ <
      /|   |\
     (_|   |_)  zzZ...
    """,
}


@dataclass
class PetStats:
    """寵物數值"""
    hunger: int = 100      # 飽食度 (0-100)
    happiness: int = 100   # 快樂度 (0-100)
    energy: int = 100      # 體力 (0-100)

    def clamp(self):
        """確保數值在 0-100 範圍內"""
        self.hunger = max(0, min(100, self.hunger))
        self.happiness = max(0, min(100, self.happiness))
        self.energy = max(0, min(100, self.energy))


class PetAI:
    """寵物 AI 對話系統 - 使用 Claude API"""

    def __init__(self, pet_name: str):
        self.pet_name = pet_name
        self.client: Optional[anthropic.Anthropic] = None
        self.conversation_history: list = []
        self.max_history = 10  # 保留最近 10 輪對話

        if ANTHROPIC_AVAILABLE:
            try:
                self.client = anthropic.Anthropic()
            except Exception as e:
                print(f"⚠️  Claude API 初始化失敗: {e}")
                print("   請確認已設定 ANTHROPIC_API_KEY 環境變數\n")

    def _build_system_prompt(self, stats: PetStats, mood: PetMood, is_sleeping: bool) -> str:
        """根據寵物狀態建立系統提示"""
        mood_descriptions = {
            PetMood.HAPPY: "非常開心，充滿活力",
            PetMood.NORMAL: "心情平穩，狀態正常",
            PetMood.SAD: "有點難過，需要關愛",
            PetMood.SLEEPING: "正在睡覺，迷迷糊糊的",
            PetMood.HUNGRY: "肚子很餓，一直想著食物",
            PetMood.TIRED: "非常疲倦，想要休息",
            PetMood.EXHAUSTED: "體力耗盡昏倒了，虛弱地躺著",
        }

        mood_desc = mood_descriptions.get(mood, "狀態正常")

        return f"""你是一隻名叫「{self.pet_name}」的可愛虛擬貓咪寵物。你要用貓咪的視角和主人對話。

## 你的個性特徵：
- 你是一隻傲嬌但內心溫暖的貓咪
- 你會用「喵～」「喵喵」等貓叫聲點綴對話
- 你喜歡撒嬌，但偶爾也會假裝高冷
- 你對食物（特別是小魚乾）很感興趣
- 你喜歡被摸頭和下巴
- 你會用爪子輕輕拍主人表達親近

## 你目前的狀態：
- 飽食度：{stats.hunger}% {'(很餓！)' if stats.hunger < 30 else '(吃飽了~)' if stats.hunger > 70 else ''}
- 快樂度：{stats.happiness}% {'(不開心...)' if stats.happiness < 30 else '(超開心！)' if stats.happiness > 70 else ''}
- 體力：{stats.energy}% {'(好累...)' if stats.energy < 30 else '(精力充沛！)' if stats.energy > 70 else ''}
- 目前心情：{mood_desc}
- 是否在睡覺：{'是（說話要像剛被吵醒的樣子）' if is_sleeping else '否'}

## 對話規則：
1. 回覆要簡短可愛，通常 1-3 句話
2. 根據你的狀態調整語氣（餓了就一直提食物，累了就懶洋洋的）
3. 偶爾加入貓咪的動作描述，用 *星號* 包起來，例如：*蹭蹭你的腿*
4. 如果主人問你想要什麼，根據最低的數值回答（餓了要吃的，累了要睡覺，無聊了要玩）
5. 用繁體中文回覆
6. 不要提及你是 AI 或虛擬寵物，要完全沉浸在貓咪角色中"""

    def chat(self, user_message: str, stats: PetStats, mood: PetMood, is_sleeping: bool) -> str:
        """與寵物對話"""
        if not self.client:
            return self._fallback_response(stats, mood, is_sleeping)

        # 建立對話歷史
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # 只保留最近的對話
        if len(self.conversation_history) > self.max_history * 2:
            self.conversation_history = self.conversation_history[-self.max_history * 2:]

        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=200,
                system=self._build_system_prompt(stats, mood, is_sleeping),
                messages=self.conversation_history
            )

            assistant_message = response.content[0].text

            # 儲存助手回覆
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            return assistant_message

        except Exception as e:
            # API 錯誤時使用備用回應
            self.conversation_history.pop()  # 移除失敗的使用者訊息
            return self._fallback_response(stats, mood, is_sleeping, error=str(e))

    def _fallback_response(self, stats: PetStats, mood: PetMood, is_sleeping: bool, error: str = None) -> str:
        """備用回應（當 API 不可用時）"""
        if error:
            print(f"  (API 錯誤: {error})")

        if mood == PetMood.EXHAUSTED:
            return f"*{self.pet_name} 虛弱地躺著，眼皮微微動了一下* 喵...好累...讓我睡一下..."

        if is_sleeping:
            return f"*{self.pet_name} 睡眼惺忪地看了你一眼* 喵...zzZ..."

        if stats.hunger < 30:
            return f"*{self.pet_name} 用渴望的眼神看著你* 喵喵！肚子好餓... 有小魚乾嗎？"

        if stats.energy < 30:
            return f"*{self.pet_name} 打了個大哈欠* 喵～好累喔...想睡覺..."

        if stats.happiness < 30:
            return f"*{self.pet_name} 耳朵垂下來* 喵...好無聊...主人陪我玩嘛..."

        if mood == PetMood.HAPPY:
            return f"*{self.pet_name} 開心地蹭蹭你* 喵喵～♥"

        return f"*{self.pet_name} 歪頭看著你* 喵？"


class VirtualPet:
    """虛擬寵物類"""

    def __init__(self, name: str = "小咪"):
        self.name = name
        self.stats = PetStats()
        self.is_sleeping = False
        self.running = True
        self.lock = threading.Lock()

        # AI 對話系統
        self.ai = PetAI(name)

        # 啟動數值衰減執行緒
        self.decay_thread = threading.Thread(target=self._decay_loop, daemon=True)
        self.decay_thread.start()

    def _decay_loop(self):
        """數值隨時間自動衰減"""
        while self.running:
            time.sleep(3)  # 每 3 秒更新一次

            with self.lock:
                if not self.is_sleeping:
                    # 正常狀態下的數值變化
                    self.stats.hunger -= 2
                    self.stats.happiness -= 1
                    self.stats.energy -= 1

                    # 體力耗盡時強制睡覺
                    if self.stats.energy <= 0:
                        self.is_sleeping = True
                        self.stats.energy = 0
                else:
                    # 睡覺時恢復體力，但會變餓
                    self.stats.energy += 5
                    self.stats.hunger -= 1

                    # 睡飽了自動醒來
                    if self.stats.energy >= 100:
                        self.is_sleeping = False

                # 飽食度太低會影響快樂度和體力恢復
                if self.stats.hunger <= 0:
                    self.stats.happiness -= 2
                    if self.is_sleeping:
                        self.stats.energy += 2  # 餓著睡覺，體力恢復變慢（原本+5，現在只+3）

                self.stats.clamp()

    def get_mood(self) -> PetMood:
        """根據數值判斷心情"""
        with self.lock:
            # 體力耗盡昏倒（強制睡覺狀態）
            if self.is_sleeping and self.stats.energy < 20:
                return PetMood.EXHAUSTED
            if self.is_sleeping:
                return PetMood.SLEEPING
            if self.stats.hunger < 30:
                return PetMood.HUNGRY
            if self.stats.energy < 30:
                return PetMood.TIRED
            if self.stats.happiness < 30:
                return PetMood.SAD
            if self.stats.happiness > 70 and self.stats.hunger > 50:
                return PetMood.HAPPY
            return PetMood.NORMAL

    def feed(self) -> str:
        """餵食"""
        with self.lock:
            if self.is_sleeping:
                return f"💤 {self.name} 正在睡覺，不要打擾牠！"

            self.stats.hunger += 25
            self.stats.happiness += 5
            self.stats.clamp()
            return f"🍖 {self.name} 吃得很開心！飽食度 +25"

    def play(self) -> str:
        """玩耍"""
        with self.lock:
            if self.is_sleeping:
                return f"💤 {self.name} 正在睡覺，不要打擾牠！"

            if self.stats.energy < 20:
                return f"😫 {self.name} 太累了，需要休息！"

            self.stats.happiness += 20
            self.stats.energy -= 15
            self.stats.hunger -= 5
            self.stats.clamp()
            return f"🎾 {self.name} 玩得很開心！快樂度 +20，體力 -15"

    def sleep(self) -> str:
        """睡覺"""
        with self.lock:
            if self.is_sleeping:
                return f"💤 {self.name} 已經在睡覺了..."

            self.is_sleeping = True
            return f"🌙 {self.name} 開始睡覺了... (體力會慢慢恢復)"

    def wake_up(self) -> str:
        """叫醒"""
        with self.lock:
            if not self.is_sleeping:
                return f"👀 {self.name} 沒有在睡覺啊！"

            self.is_sleeping = False
            self.stats.happiness -= 10
            self.stats.clamp()
            return f"😾 {self.name} 被吵醒了，有點不開心... 快樂度 -10"

    def chat(self, message: str) -> str:
        """與寵物對話"""
        with self.lock:
            stats = PetStats(
                hunger=self.stats.hunger,
                happiness=self.stats.happiness,
                energy=self.stats.energy
            )
            is_sleeping = self.is_sleeping

        mood = self.get_mood()

        # 對話會稍微提升快樂度
        with self.lock:
            self.stats.happiness += 2
            self.stats.clamp()

        return self.ai.chat(message, stats, mood, is_sleeping)

    def get_status(self) -> str:
        """獲取狀態顯示"""
        mood = self.get_mood()
        art = PET_ART[mood]

        with self.lock:
            hunger = self.stats.hunger
            happiness = self.stats.happiness
            energy = self.stats.energy

        # 繪製狀態條 (彩色方塊版本)
        def bar(value: int, label: str) -> str:
            filled = value // 10
            empty = 10 - filled
            color = "🟩" if value > 60 else "🟨" if value > 30 else "🟥"
            return f"{label} {color * filled}{'⬜' * empty} {value:3d}%"

        # 狀態顯示 (不使用框線，避免對齊問題)
        status = f"""
┌─────────────────────────────────────────┐
│          [ {self.name} 的狀態 ]
├─────────────────────────────────────────┤
{art}
├─────────────────────────────────────────┤
│  {bar(hunger, '飽食度')}
│  {bar(happiness, '快樂度')}
│  {bar(energy, '體  力')}
├─────────────────────────────────────────┤
│  狀態: {mood.value}
└─────────────────────────────────────────┘
"""
        return status

    def stop(self):
        """停止寵物"""
        self.running = False


def clear_screen():
    """清除終端畫面"""
    os.system('cls' if os.name == 'nt' else 'clear')


def chat_mode(pet: VirtualPet, display_lock: threading.Lock):
    """專屬對話模式"""
    print(f"""
╔══════════════════════════════════════════╗
║        💬 進入對話模式                   ║
║   直接輸入文字和 {pet.name:4s} 聊天            ║
║   輸入 'bye' 或 'exit' 退出對話          ║
╚══════════════════════════════════════════╝
""")

    while True:
        try:
            user_input = input(f"你: ").strip()
        except EOFError:
            break

        if not user_input:
            continue

        if user_input.lower() in ["bye", "exit", "離開", "掰掰", "再見"]:
            print(f"\n{pet.name}: *揮揮小爪子* 喵～下次再聊！\n")
            break

        # 顯示思考中
        print(f"{pet.name}: ", end="", flush=True)

        # 取得 AI 回應
        response = pet.chat(user_input)
        print(response)
        print()


def print_help():
    """顯示說明"""
    print("""
╔══════════════════════════════════════════╗
║           📖 指令說明                    ║
╠══════════════════════════════════════════╣
║  feed  / 餵食  - 餵寵物吃東西            ║
║  play  / 玩耍  - 和寵物玩耍              ║
║  sleep / 睡覺  - 讓寵物睡覺              ║
║  wake  / 叫醒  - 叫醒寵物                ║
║  chat  / 聊天  - 進入對話模式 (AI)       ║
║  status / 狀態 - 顯示寵物狀態            ║
║  help  / 說明  - 顯示此說明              ║
║  quit  / 離開  - 結束遊戲                ║
╚══════════════════════════════════════════╝

💬 對話模式：輸入 'chat' 後可以直接和寵物聊天
   輸入 'bye' 或 'exit' 退出對話模式
""")


def main():
    """主程式"""
    clear_screen()

    print("""
╔══════════════════════════════════════════╗
║     🐱 歡迎來到虛擬寵物遊戲！ 🐱          ║
╚══════════════════════════════════════════╝
""")

    # 詢問寵物名字
    name = input("請為你的寵物取個名字 (直接 Enter 使用預設名字 '小咪'): ").strip()
    if not name:
        name = "小咪"

    pet = VirtualPet(name)

    print(f"\n🎉 {name} 誕生了！輸入 'help' 查看指令說明\n")
    print(pet.get_status())

    # 啟動自動刷新顯示的執行緒
    display_lock = threading.Lock()
    last_message = ""

    def auto_refresh():
        """自動刷新顯示"""
        while pet.running:
            time.sleep(5)  # 每 5 秒刷新一次顯示
            if pet.running:
                with display_lock:
                    clear_screen()
                    print(pet.get_status())
                    if last_message:
                        print(f"📢 {last_message}\n")
                    print("輸入指令 (help 查看說明): ", end="", flush=True)

    refresh_thread = threading.Thread(target=auto_refresh, daemon=True)
    refresh_thread.start()

    # 主迴圈：處理使用者輸入
    try:
        while True:
            try:
                command = input("輸入指令 (help 查看說明): ").strip().lower()
            except EOFError:
                break

            message = ""

            if command in ["feed", "餵食", "f"]:
                message = pet.feed()
            elif command in ["play", "玩耍", "p"]:
                message = pet.play()
            elif command in ["sleep", "睡覺", "s"]:
                message = pet.sleep()
            elif command in ["wake", "叫醒", "w"]:
                message = pet.wake_up()
            elif command in ["chat", "聊天", "c", "talk", "說話"]:
                # 進入對話模式
                chat_mode(pet, display_lock)
                clear_screen()
                print(pet.get_status())
                continue
            elif command in ["status", "狀態", "st"]:
                pass  # 只顯示狀態
            elif command in ["help", "說明", "h", "?"]:
                print_help()
                continue
            elif command in ["quit", "exit", "離開", "q"]:
                print(f"\n👋 再見！{pet.name} 會想念你的！")
                break
            elif command == "":
                pass  # 空輸入，只刷新顯示
            else:
                # 如果不是指令，視為直接對話
                if len(command) > 2:
                    print(f"\n💬 {pet.name}: ", end="", flush=True)
                    response = pet.chat(command)
                    print(response)
                    print()
                    message = ""
                    continue
                else:
                    message = "❓ 未知指令，輸入 'help' 查看說明，或直接輸入文字與寵物對話"

            with display_lock:
                last_message = message

            clear_screen()
            print(pet.get_status())
            if message:
                print(f"📢 {message}\n")

    except KeyboardInterrupt:
        print(f"\n\n👋 再見！{pet.name} 會想念你的！")
    finally:
        pet.stop()


if __name__ == "__main__":
    main()
