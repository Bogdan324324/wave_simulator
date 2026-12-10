import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class WavePlotter:
    def __init__(self, parent_frame, on_click_callback=None):
        self.BG = '#FFFFFF'
        self.OBSTACLE_COLOR = '#333333'

        self.fig, self.ax = plt.subplots(figsize=(7, 7), dpi=80)
        self.fig.patch.set_facecolor(self.BG)
        self.ax.set_facecolor(self.BG)

        self.cmap = plt.cm.seismic
        self.cmap.set_bad(self.OBSTACLE_COLOR)

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)

        self.im = self.ax.imshow(
            [[0]], cmap=self.cmap, vmin=-1.0, vmax=1.0,
            interpolation='nearest', aspect='equal',
            origin='lower',
        )
        self.ax.get_xaxis().set_visible(False)
        self.ax.get_yaxis().set_visible(False)

        self.on_click_callback = on_click_callback
        self.canvas.mpl_connect('button_press_event', self._on_click)

    def _on_click(self, event):
        if event.inaxes is not None and self.on_click_callback is not None:
            self.on_click_callback(event.xdata, event.ydata)

    def update(self, U, mask):
        Uplot = U.copy()
        Uplot[mask] = np.nan
        self.im.set_data(Uplot)
        self.canvas.draw_idle()