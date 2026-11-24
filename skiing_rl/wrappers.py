"""Skiing 전용 래퍼: RAM에서 게임 정보를 읽어 기록하고, (선택) 보상을 재정의한다.

RAM 주소 (ale-py 0.12, ALE/Skiing-v5에서 직접 확인 — docs/ram_map.md 참고)
- RAM[25]  : 스키어 x좌표 (시작 76, RIGHT를 누르면 증가, LEFT면 감소)
- RAM[107] : 아직 통과하지 못한 게이트 수, BCD 표기 (시작 0x20 = 20)
             게이트를 제대로 통과할 때마다 1씩 줄고, 끝났을 때 남은 값 = 놓친 게이트 수
- RAM[104], RAM[105], RAM[106] : 경과 시간 분·초·1/100초 (BCD)

BCD(Binary-Coded Decimal): 16진수 한 자리마다 10진수 한 자리를 담는 방식.
예) 0x19 → "19". 그래서 10진수로 바꿀 때 (v >> 4) * 10 + (v & 0xF).
"""
import gymnasium as gym

RAM_PLAYER_X = 25
RAM_GATES_REMAINING = 107
RAM_CLOCK = (104, 105, 106)
TOTAL_GATES = 20


def bcd_to_int(v):
    v = int(v)
    return (v >> 4) * 10 + (v & 0xF)


def read_ram_info(ram):
    """RAM 128바이트에서 분석에 쓸 값들을 꺼낸다."""
    m, s, cs = (bcd_to_int(ram[i]) for i in RAM_CLOCK)
    return {
        "player_x": int(ram[RAM_PLAYER_X]),
        "gates_remaining": bcd_to_int(ram[RAM_GATES_REMAINING]),
        "clock_sec": m * 60 + s + cs / 100,
    }


class SkiingInfo(gym.Wrapper):
    """매 step info에 게임 정보를 넣는다. 보상은 건드리지 않는다.

    info에 추가되는 값
    - player_x, gates_remaining, clock_sec : 현재 상태
    - gate_passed : 이번 step에 게이트를 통과했으면 True
    - (에피소드가 끝난 step에만) gates_passed, missed_gates
      * 완주하지 못하고 시간 제한(5분)으로 끝나면 남은 게이트를 모두 놓친 것으로 센다
    obs_type이 RAM이 아니어도 동작하도록 RAM은 ale.getRAM()으로 직접 읽는다.
    """

    def __init__(self, env):
        super().__init__(env)
        self._prev_remaining = TOTAL_GATES

    def _ram(self):
        return self.env.unwrapped.ale.getRAM()

    def reset(self, **kwargs):
        obs, info = self.env.reset(**kwargs)
        game = read_ram_info(self._ram())
        self._prev_remaining = game["gates_remaining"]
        info.update(game, gate_passed=False)
        return obs, info

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        game = read_ram_info(self._ram())
        info.update(game)
        info["gate_passed"] = game["gates_remaining"] < self._prev_remaining
        self._prev_remaining = game["gates_remaining"]
        if terminated or truncated:
            info["missed_gates"] = game["gates_remaining"]
            info["gates_passed"] = TOTAL_GATES - game["gates_remaining"]
        return obs, reward, terminated, truncated, info


class GateBonusReward(gym.Wrapper):
    """보상 재정의: 게이트를 통과한 그 step에 즉시 보너스를 준다.

    원래 Skiing은 놓친 게이트 벌점(게이트당 약 −500)을 에피소드 끝에 한꺼번에 준다(지연 보상).
    통과하는 순간 +gate_bonus를 주면, 게이트 통과의 가치가 바로 그 행동에 연결된다.
    (근거: 07강 p.20 응용 표의 '오차 감소 +', '주행 진척 +' 같은 중간 보상)

    - 학습에는 재정의된 보상을 쓰고, 평가는 info["original_reward"]의 합(원래 게임 점수)으로 한다.
    - SkiingInfo로 감싼 환경 위에 씌워야 한다 (info["gate_passed"]를 사용).
    """

    def __init__(self, env, gate_bonus=500.0):
        super().__init__(env)
        self.gate_bonus = gate_bonus

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        info["original_reward"] = reward
        if info.get("gate_passed"):
            reward = reward + self.gate_bonus
        return obs, reward, terminated, truncated, info
