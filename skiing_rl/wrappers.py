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
import numpy as np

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
    """보상 재정의: 게이트를 통과한 그 step에 즉시 +gate_bonus를 준다.

    원래 점수 = −(경과 시간, 1/100초) − 500 × 놓친 게이트 수 (마지막 step에 한꺼번에)
             = −시간 + 500 × 통과 게이트 − 10000         (게이트 20개이므로)

    mode="redistribute" (기본, 권장)
        통과 순간 +500을 주고, 대신 마지막 step의 놓친 게이트 벌점을 되돌린다(+500 × 놓친 수).
        → 에피소드 보상 합 = −시간 + 500 × 통과 게이트 = 원래 점수 + 10000 (상수 차이)
        → 벌점을 받는 "시점"만 앞당기고 목표 자체는 원래 게임과 같다(γ=1 기준).
    mode="add"
        통과 순간 +gate_bonus만 더하고 마지막 벌점은 그대로 둔다.
        → 합 = −시간 + (500 + gate_bonus) × 통과 게이트 − 10000
        → 게이트 하나의 가치가 원래보다 커져서, 원래 게임과 다른 목표가 된다(비교 실험용).

    예외: 5분 시간 초과로 끝나면 원래 게임도 게이트 벌점을 주지 않으므로 되돌릴 벌점이 없다.

    - 학습에는 재정의된 보상을 쓰고, 평가는 info["original_reward"]의 합(원래 게임 점수)으로 한다.
    - SkiingInfo로 감싼 환경 위에 씌워야 한다 (info["gate_passed"], info["missed_gates"] 사용).
    (근거: 07강 p.20 응용 표의 '오차 감소 +', '주행 진척 +' 같은 중간 보상)
    """

    GATE_PENALTY = 500.0

    def __init__(self, env, gate_bonus=500.0, mode="redistribute"):
        super().__init__(env)
        assert mode in ("redistribute", "add")
        self.gate_bonus = gate_bonus
        self.mode = mode

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        info["original_reward"] = reward
        shaped = reward
        if info.get("gate_passed"):
            shaped += self.gate_bonus
        if self.mode == "redistribute" and (terminated or truncated):
            missed = info["missed_gates"]
            penalty = self.GATE_PENALTY * missed
            # 완주했을 때만 마지막 보상에 벌점이 들어 있다 (시간 초과면 벌점 없음)
            if missed > 0 and reward <= -penalty:
                shaped += penalty
        return obs, shaped, terminated, truncated, info


# 화면 물체(게이트·나무·둔덕) 슬롯: x좌표 RAM[62..69], y좌표 RAM[86..93] (docs/ram_map.md)
RAM_OBJ_X = 62
RAM_OBJ_Y = 86
N_SLOTS = 8


class CourseShuffle(gym.Wrapper):
    """물체가 화면에 새로 들어올 때마다 x좌표를 무작위로 옮겨 "처음 보는 코스"를 만든다.

    Skiing은 코스가 하나뿐이라 새 맵 시험이 불가능 → 정책이 코스를 외운 것인지 확인하려고 만듦
    (STUDY 11절 #3). 처음엔 평가 전용이었고, 11-28부터 학습에도 씀 (train.py --course-shuffle, 8-11 ③).

    RAM에서 직접 확인한 물체 슬롯 동작 (scripts/... 없이 직진 한 판 기록으로 확인, 2026-11-28)
    - 물체 8개가 슬롯 0~7에 y 순서로 들어 있음 (슬롯 7 = 가장 늦게 들어온 = 화면 아래쪽)
    - 맨 위 물체가 화면을 벗어나면 배열이 한 칸씩 당겨지고, 새 물체가 슬롯 7에 들어옴
      → 슬롯 7의 y가 이전 step보다 **작아지면** 새 물체가 들어온 것
    - 들어온 순간 그 x를 바꾸면 이후 그 물체는 바뀐 자리에 그려지고 통과 판정도 따라감
      (11-25 시험: 시작 때 전부 +25 → 통과 판정 정상, 직진 −9,013 → −8,182)

    max_shift: 물체마다 [−max_shift, +max_shift] 안에서 고른 정수만큼 옮김. 화면 밖으로 안 나가게 자름.
    seed: 코스를 만드는 난수. 같은 seed = 같은 섞인 코스 (에피소드마다 reset(seed=)로 바꿀 수 있음)
    SkiingInfo보다 **안쪽**(원래 환경 바로 위)에 씌워야 관측·정보가 바뀐 RAM 기준이 된다.
    """

    X_MIN, X_MAX = 8, 150  # 원래 코스에서 본 x 범위(7~159) 안쪽으로 — 화면 끝 물체가 잘리지 않게

    def __init__(self, env, max_shift=30, seed=0):
        super().__init__(env)
        self.max_shift = max_shift
        self.rng = np.random.default_rng(seed)
        self._prev_last_y = None

    def _ale(self):
        return self.env.unwrapped.ale

    def _move(self, slot):
        ale = self._ale()
        x = int(ale.getRAM()[RAM_OBJ_X + slot])
        new_x = int(np.clip(x + self.rng.integers(-self.max_shift, self.max_shift + 1), self.X_MIN, self.X_MAX))
        ale.setRAM(RAM_OBJ_X + slot, new_x)

    def _obs(self, obs):
        # RAM 관측이면 바꾼 뒤의 RAM을 돌려줌 (화면 관측은 다음 step부터 반영)
        return self._ale().getRAM().copy() if self.env.unwrapped._obs_type == "ram" else obs

    def reset(self, seed=None, **kwargs):
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        obs, info = self.env.reset(seed=seed, **kwargs)
        for slot in range(N_SLOTS):  # 처음 화면에 있는 물체도 모두 옮김
            self._move(slot)
        self._prev_last_y = int(self._ale().getRAM()[RAM_OBJ_Y + N_SLOTS - 1])
        return self._obs(obs), info

    def step(self, action):
        obs, reward, terminated, truncated, info = self.env.step(action)
        last_y = int(self._ale().getRAM()[RAM_OBJ_Y + N_SLOTS - 1])
        if last_y < self._prev_last_y:  # 새 물체가 슬롯 7에 들어옴
            self._move(N_SLOTS - 1)
        self._prev_last_y = last_y
        return self._obs(obs), reward, terminated, truncated, info


class ScreenPreprocess(gym.ObservationWrapper):
    """화면 입력 전처리 (CNN DQN용): 흑백 210×160 → 2×2 칸 평균으로 105×80.

    - 평균을 쓰는 이유: 깃발이 폭 1~2픽셀이라 한 칸씩 건너뛰어 줄이면 사라질 수 있음. 평균이면 흐려질 뿐 남음
    - 위쪽 숫자(남은 게이트 수, 시간)도 그대로 둠 — 상태의 일부
    - 4프레임 쌓기는 envs.make_env에서 FrameStackObservation으로 (움직임을 보려고)
    """

    def __init__(self, env):
        super().__init__(env)
        h, w = env.observation_space.shape
        self.observation_space = gym.spaces.Box(0, 255, (h // 2, w // 2), np.uint8)

    def observation(self, obs):
        h, w = obs.shape
        return obs.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3)).astype(np.uint8)
