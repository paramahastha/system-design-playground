"""Virtual clock for simulation ticks."""


class Clock:
    def __init__(self, tick_interval_ms: int = 100):
        self.tick_interval_ms = tick_interval_ms
        self.current_tick: int = 0

    def advance(self) -> int:
        self.current_tick += 1
        return self.current_tick

    def elapsed_ms(self) -> int:
        return self.current_tick * self.tick_interval_ms

    def reset(self) -> None:
        self.current_tick = 0
