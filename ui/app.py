import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np

from core.grid import WaveGrid
from core.solver import WaveSolver
from core.obstacles import (
    add_double_slit, add_circle_obstacle,
    add_triangle_obstacle, add_grating,
    add_square_obstacle, add_cross_obstacle,
    add_wedge_obstacle, add_rotating_bar,
)
from ui.plotter import WavePlotter
from styles.retro_theme import RetroTheme


class WaveApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WaveSim 98")
        self.geometry("950x680")
        self.configure(bg=RetroTheme.BG_COLOR)
        self.resizable(False, False)
        
        try:
            self.iconbitmap("styles/assets/icon.ico")
        except Exception:
            pass

        RetroTheme.apply(self)

        self.grid = WaveGrid()
        self.solver = WaveSolver(self.grid)
        self.running = False
        self.freq = 20.0
        self.speed_var = tk.DoubleVar(value=1.0) # Переменная скорости
        self._shutting_down = False
        self.sim_job = None

        self.rotating_active = False
        self.rotation_angle = 0.0
        self.rotation_speed = 0.05

        self.protocol("WM_DELETE_WINDOW", self.shutdown_sequence)
        self.withdraw()
        self._show_splash()
        
    def _show_splash(self):
        splash = tk.Toplevel(self)
        splash.title("Загрузка WaveSim 98")
        splash.geometry("400x250")
        splash.configure(bg="#C0C0C0")
        splash.overrideredirect(True) 
        
        splash.update_idletasks()
        x = (splash.winfo_screenwidth() - 400) // 2
        y = (splash.winfo_screenheight() - 250) // 2
        splash.geometry(f"+{x}+{y}")

        tk.Label(splash, text="WaveSim 98", font=("MS Sans Serif", 24, "bold"), bg="#C0C0C0").pack(pady=(30, 10))
        tk.Label(splash, text="Numerical Methods Edition", font=("MS Sans Serif", 10), bg="#C0C0C0").pack()
        
        progress_var = tk.DoubleVar()
        progress_bar = ttk.Progressbar(splash, variable=progress_var, maximum=100, length=300)
        progress_bar.pack(pady=30)

        def run_progress():
            if not splash.winfo_exists(): return
            val = progress_var.get()
            if val < 100:
                progress_var.set(val + 5)
                splash.after(50, run_progress)
            else:
                splash.destroy()
                self.deiconify() 
                self._build_menu()
                self._build_ui()
                self._apply_obstacle("double_slit")

        run_progress()

    def _build_menu(self):
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Сброс", command=self.reset_sim)
        file_menu.add_separator()
        file_menu.add_command(label="Завершить работу...", command=self.shutdown_sequence)
        menubar.add_cascade(label="Файл", menu=file_menu)
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self._show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)
        self.config(menu=menubar)

    def _build_ui(self):
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        plot_frame = ttk.Frame(main_frame)
        plot_frame.pack(side="left", fill="both", expand=True)
        self.plotter = WavePlotter(plot_frame, on_click_callback=self._create_pulse)

        control_frame = ttk.Frame(main_frame, width=260)
        control_frame.pack(side="right", fill="y", padx=(10, 0))
        control_frame.pack_propagate(False)

        ctrl_group = ttk.LabelFrame(control_frame, text=" Управление ")
        ctrl_group.pack(fill="x", pady=5)

        self.btn_toggle = ttk.Button(ctrl_group, text="Старт", command=self.toggle_sim)
        self.btn_toggle.pack(fill="x", padx=5, pady=5)

        ttk.Button(ctrl_group, text="Сброс", command=self.reset_sim).pack(
            fill="x", padx=5, pady=5
        )

        params_group = ttk.LabelFrame(control_frame, text=" Параметры ")
        params_group.pack(fill="x", pady=5)

        ttk.Label(params_group, text="Частота:").pack(anchor="w", padx=5, pady=(5, 0))
        self.freq_var = tk.DoubleVar(value=20.0)
        ttk.Scale(
            params_group, from_=5, to=50,
            variable=self.freq_var, command=self.update_freq,
        ).pack(fill="x", padx=5, pady=5)

        # ПОЛЗУНОК СКОРОСТИ
        ttk.Label(params_group, text="Скорость симуляции:").pack(anchor="w", padx=5, pady=(10, 0))
        ttk.Scale(
            params_group, from_=0.2, to=3.0,
            variable=self.speed_var
        ).pack(fill="x", padx=5, pady=5)

        obs_group = ttk.LabelFrame(control_frame, text=" Объекты ")
        obs_group.pack(fill="x", pady=5)

        btn_frame = ttk.Frame(obs_group)
        btn_frame.pack(fill="x", padx=2, pady=2)

        objects = [
            ("Две щели",    "double_slit", 0, 0),
            ("Решётка",     "grating",     0, 1),
            ("Круг",        "circle",      1, 0),
            ("Квадрат",     "square",      1, 1),
            ("Треугольник", "triangle",    2, 0),
            ("Крест",       "cross",       2, 1),
            ("Клин",        "wedge",       3, 0),
            ("Вращение",    "rotating",    3, 1),
        ]

        for label, kind, r, c in objects:
            ttk.Button(
                btn_frame, text=label,
                command=lambda k=kind: self._apply_obstacle(k),
            ).grid(row=r, column=c, sticky="ew", padx=2, pady=2)

        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)

        ttk.Button(
            control_frame, text="Завершить работу", 
            command=self.shutdown_sequence
        ).pack(side="bottom", fill="x", pady=10)

        self.status_var = tk.StringVar(value="Готов к работе")
        ttk.Label(
            self, textvariable=self.status_var, relief="sunken", anchor="w"
        ).pack(side="bottom", fill="x")

    def toggle_sim(self):
        self.running = not self.running
        self.btn_toggle.config(text="Пауза" if self.running else "Старт")
        if self.running:
            self._simulation_loop()
        else:
            if self.sim_job is not None:
                self.after_cancel(self.sim_job)
                self.sim_job = None

    def reset_sim(self):
        self.running = False
        self.btn_toggle.config(text="Старт")
        if self.sim_job is not None:
            self.after_cancel(self.sim_job)
            self.sim_job = None

        self.solver.reset()
        self.rotation_angle = 0.0
        if self.rotating_active:
            self.grid.mask = add_rotating_bar(self.grid.mask, self.grid.N, self.rotation_angle)
            
        self.plotter.update(self.grid.U, self.grid.mask)
        self.status_var.set("Симуляция сброшена")

    def update_freq(self, _event=None):
        self.freq = self.freq_var.get()

    def _apply_obstacle(self, kind):
        self.rotating_active = (kind == "rotating")
        
        if kind == "double_slit":
            self.grid.mask = add_double_slit(self.grid.mask, self.grid.N)
        elif kind == "circle":
            self.grid.mask = add_circle_obstacle(self.grid.mask, self.grid.N)
        elif kind == "triangle":
            self.grid.mask = add_triangle_obstacle(self.grid.mask, self.grid.N)
        elif kind == "grating":
            self.grid.mask = add_grating(self.grid.mask, self.grid.N)
        elif kind == "square":
            self.grid.mask = add_square_obstacle(self.grid.mask, self.grid.N)
        elif kind == "cross":
            self.grid.mask = add_cross_obstacle(self.grid.mask, self.grid.N)
        elif kind == "wedge":
            self.grid.mask = add_wedge_obstacle(self.grid.mask, self.grid.N)
        elif kind == "rotating":
            self.rotation_angle = 0.0
            self.grid.mask = add_rotating_bar(self.grid.mask, self.grid.N, self.rotation_angle)

        self.grid.U[self.grid.mask] = 0
        self.grid.prevU[self.grid.mask] = 0
        self.plotter.update(self.grid.U, self.grid.mask)
        
        label = "Вращающийся объект" if self.rotating_active else kind
        self.status_var.set(f"Объект: {label}")

    def _create_pulse(self, xdata, ydata):
        if self.running:
            return
        i_click = max(0, min(self.grid.N - 1, int(round(xdata))))
        j_click = max(0, min(self.grid.N - 1, int(round(ydata))))
        if self.grid.mask[i_click, j_click]:
            return

        Y, X = np.ogrid[:self.grid.N, :self.grid.N]
        dist_sq = (Y - i_click) ** 2 + (X - j_click) ** 2
        pulse = np.exp(-dist_sq / (2 * 8.0 ** 2))

        self.grid.U += pulse * 2.0
        self.grid.prevU += pulse * 2.0
        self.plotter.update(self.grid.U, self.grid.mask)
        self.status_var.set(f"Импульс в ({i_click}, {j_click})")

    def _simulation_loop(self):
        if not self.running:
            return

        if self.rotating_active:
            self.rotation_angle += self.rotation_speed * self.speed_var.get()
            self.grid.mask = add_rotating_bar(self.grid.mask, self.grid.N, self.rotation_angle)
            self.grid.U[self.grid.mask] = 0
            self.grid.prevU[self.grid.mask] = 0

        # Берем скорость с ползунка (минимум 1 шаг)
        speed_factor = max(1, int(self.speed_var.get() * 2))
        for _ in range(speed_factor):
            self.solver.step(frequency=self.freq)

        self.plotter.update(self.grid.U, self.grid.mask)
        
        t_str = f"Время: {self.solver.t:.3f}"
        if self.rotating_active:
            t_str += f" | Угол: {np.degrees(self.rotation_angle)%360:.0f}°"
            
        self.status_var.set(t_str)
        
        # Пауза 15 мс между кадрами
        self.sim_job = self.after(15, self._simulation_loop)

    def shutdown_sequence(self):
        if getattr(self, "_shutting_down", False):
            return
        self._shutting_down = True
        self.running = False
        
        if self.sim_job is not None:
            self.after_cancel(self.sim_job)
            self.sim_job = None

        shutdown_win = tk.Toplevel(self)
        shutdown_win.title("Завершение работы")
        shutdown_win.geometry("400x200")
        shutdown_win.configure(bg="#000000")
        shutdown_win.overrideredirect(True)
        shutdown_win.transient(self)
        shutdown_win.grab_set()

        x = (shutdown_win.winfo_screenwidth() - 400) // 2
        y = (shutdown_win.winfo_screenheight() - 200) // 2
        shutdown_win.geometry(f"+{x}+{y}")

        tk.Label(
            shutdown_win, text="WaveSim 98",
            font=("MS Sans Serif", 18, "bold"), fg="#FFA500", bg="#000000"
        ).pack(pady=(40, 10))

        tk.Label(
            shutdown_win, text="Сохранение настроек...",
            font=("MS Sans Serif", 10), fg="#FFFFFF", bg="#000000"
        ).pack()

        progress = ttk.Progressbar(shutdown_win, length=200, mode='indeterminate')
        progress.pack(pady=20)
        progress.start(10)

        def finish_shutdown():
            try:
                progress.stop()
            except tk.TclError:
                pass
            try:
                shutdown_win.destroy()
            except tk.TclError:
                pass
            try:
                self.quit()
            except tk.TclError:
                pass
            try:
                self.destroy()
            except tk.TclError:
                pass

        shutdown_win.after(2500, finish_shutdown)

    def _show_about(self):
        messagebox.showinfo(
            "О программе",
            "WaveSim 98\n\n"
            "Симулятор волнового уравнения\n"
            "Метод конечных разностей (МКР)\n\n"
            "(c) 1998-2024",
        )