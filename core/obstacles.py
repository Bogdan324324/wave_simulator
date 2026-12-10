import numpy as np


def _clear_and_border(mask, N):
    mask[:, :] = False
    mask[0, :] = True   # Верхняя
    mask[-1, :] = True  # Нижняя
    mask[:, -1] = True  # Правая
    # Левую границу (столбец 0) НЕ закрываем, чтобы волна могла выйти из источника


def add_double_slit(mask, N):
    _clear_and_border(mask, N)
    # Вертикальная стена
    mask[:, int(N / 4):int(N * 9 / 32)] = True
    # Две горизонтальные щели
    mask[int(N * 5 / 16):int(N * 3 / 8), 1:N - 1] = False
    mask[int(N * 5 / 8):int(N * 11 / 16), 1:N - 1] = False
    return mask


def add_circle_obstacle(mask, N):
    _clear_and_border(mask, N)
    Y, X = np.ogrid[:N, :N]
    center = N // 2
    radius = N // 8
    mask[(Y - center)**2 + (X - center)**2 <= radius**2] = True
    return mask


def add_triangle_obstacle(mask, N):
    _clear_and_border(mask, N)
    left = int(N * 3 / 8)
    right = int(N * 5 / 8)
    mid = N // 2
    half_height_max = N // 8
    for j in range(left, right):
        height = int((j - left) / (right - left) * half_height_max)
        mask[mid - height:mid + height, j] = True
    return mask


def add_grating(mask, N):
    _clear_and_border(mask, N)
    wall_start = int(N * 4 / 16)
    wall_end = int(N * 9 / 32)
    mask[:, wall_start:wall_end] = True
    slit_width = 14
    spacing = 28
    for start_row in range(N // 4, N * 3 // 4, spacing):
        mask[start_row:start_row + slit_width, wall_start:wall_end] = False
    return mask


def add_square_obstacle(mask, N):
    _clear_and_border(mask, N)
    start = N // 3
    end = 2 * N // 3
    mask[start:end, start:end] = True
    return mask


def add_cross_obstacle(mask, N):
    _clear_and_border(mask, N)
    center = N // 2
    thickness = N // 12
    length = N // 4
    mask[center - thickness:center + thickness, center - length:center + length] = True
    mask[center - length:center + length, center - thickness:center + thickness] = True
    return mask


def add_wedge_obstacle(mask, N):
    _clear_and_border(mask, N)
    Y, X = np.ogrid[:N, :N]
    mask[np.abs((Y - N * 0.7) - (X - N * 0.3)) < 10] = True
    return mask


def add_rotating_bar(mask, N, angle):
    _clear_and_border(mask, N)
    cx, cy = N // 2, N // 2
    half_len = N // 4
    half_thick = N // 20

    Y, X = np.ogrid[:N, :N]
    dX = X - cx
    dY = Y - cy

    cos_a = np.cos(angle)
    sin_a = np.sin(angle)

    X_rot = dX * cos_a + dY * sin_a
    Y_rot = -dX * sin_a + dY * cos_a

    inside = (np.abs(X_rot) <= half_thick) & (np.abs(Y_rot) <= half_len)
    mask[inside] = True
    return mask