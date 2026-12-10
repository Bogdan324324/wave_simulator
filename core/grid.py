import numpy as np


class WaveGrid:
    def __init__(self, N=384, boxsize=1.0, c=1.0):
        self.N = N
        self.boxsize = boxsize
        self.c = c

        self.deltaX = boxsize / N
        # Небольшой запас для стабильности (0.95 от предела Куранта)
        self.deltaT = 0.95 * (np.sqrt(2) / 2) * self.deltaX / c
        self.fac = self.deltaT ** 2 * c ** 2 / self.deltaX ** 2

        self.xlin = np.linspace(0.5 * self.deltaX, boxsize - 0.5 * self.deltaX, N)
        self.y, self.x = np.meshgrid(self.xlin, self.xlin)

        self.U = np.zeros((N, N))
        self.prevU = np.zeros((N, N))
        self.mask = np.zeros((N, N), dtype=bool)