from __future__ import annotations

from dataclasses import replace

from .types import MotionCommand, MotionState


class _PIDChannel:
    _MAX_SUBSTEP: float = 0.10  

    def __init__(self,
                 kp: float,
                 max_heat_rate: float, cool_coeff: float,
                 inertia_tau: float = 0.0,
                 ambient: float = 25.0) -> None:
        self.kp            = kp
        self.max_heat_rate = max_heat_rate
        self.cool_coeff    = cool_coeff
        self.ambient       = ambient
        self.inertia_tau   = inertia_tau  
        self._rate: float  = 0.0

    def reset(self) -> None:
        self._rate = 0.0

    def step(self, current: float, target: float, dt: float) -> float:
        remaining = dt
        while remaining > 0.0:
            h = min(remaining, self._MAX_SUBSTEP)
            remaining -= h
            current = self._substep(current, target, h)
        return current

    def _substep(self, current: float, target: float, h: float) -> float:
        error = target - current
        ff    = self.cool_coeff * max(0.0, target - self.ambient) / self.max_heat_rate
        output = max(0.0, min(1.0, ff + self.kp * error))

        desired_rate = (output * self.max_heat_rate
                        - self.cool_coeff * (current - self.ambient))

        if self.inertia_tau > 0:
            alpha = h / max(self.inertia_tau, h)
            self._rate += (desired_rate - self._rate) * alpha
            actual_rate = self._rate
        else:
            actual_rate = desired_rate

        return current + actual_rate * h


class ThermalModel:
    def __init__(self, ambient: float = 25.0) -> None:
        self.ambient       = ambient
        self.target_nozzle = ambient
        self.target_bed    = ambient

        self._nozzle = _PIDChannel(kp=0.30, max_heat_rate=38.0, cool_coeff=0.09,
                                   inertia_tau=1.2, ambient=ambient)
        self._bed    = _PIDChannel(kp=0.25, max_heat_rate=5.0,  cool_coeff=0.022,
                                   inertia_tau=3.0, ambient=ambient)

    def reset(self) -> None:
        self._nozzle.reset()
        self._bed.reset()
        self.target_nozzle = self.ambient
        self.target_bed    = self.ambient

    def apply(self, state: MotionState, cmd: MotionCommand, dt: float) -> MotionState:
        next_state = replace(state)
        if cmd.nozzle_temp is not None:
            self.target_nozzle = cmd.nozzle_temp
        if cmd.bed_temp is not None:
            self.target_bed = cmd.bed_temp

        next_state.nozzle_temp = self._nozzle.step(
            next_state.nozzle_temp, self.target_nozzle, dt)
        next_state.bed_temp = self._bed.step(
            next_state.bed_temp, self.target_bed, dt)
        return next_state
