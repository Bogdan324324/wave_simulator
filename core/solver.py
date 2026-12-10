import numpy as np


class WaveSolver:
    def __init__(self, grid):
        self.grid = grid
        self.t = 0.0

    def step(self, frequency=20.0):
        grid = self.grid
        U = grid.U
        prevU = grid.prevU

        # Оператор Лапласа (5-точечный шаблон)
        ULX = np.roll(U, 1, axis=0)
        URX = np.roll(U, -1, axis=0)
        ULY = np.roll(U, 1, axis=1)
        URY = np.roll(U, -1, axis=1)
        laplacian = (ULX + ULY - 4 * U + URX + URY)

        # Шаг по времени
        newU = 2 * U - prevU + grid.fac * laplacian

        # Применяем маску препятствий
        newU[grid.mask] = 0

        # ИСТОЧНИК: на 10-м столбце
        source_col = 10
        newU[:, source_col] = 2.5 * (
            np.sin(frequency * np.pi * self.t) * np.sin(np.pi * grid.xlin) ** 2
        )

        grid.prevU = np.copy(U)
        grid.U = np.copy(newU)
        self.t += grid.deltaT

    def reset(self):
        self.t = 0.0
        self.grid.U.fill(0)
        self.grid.prevU.fill(0)