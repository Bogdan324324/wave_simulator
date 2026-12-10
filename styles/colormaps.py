import matplotlib.pyplot as plt


def get_white_bg_cmap():
    # Возвращаем стандартную палитру seismic (синий - белый - красный)
    # Она идеальна для волновых процессов: 0 = белый, экстремумы = насыщенные цвета.
    cmap = plt.cm.seismic
    return cmap