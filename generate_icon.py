# generate_icon.py
import os
from PIL import Image, ImageDraw

def create_icon():
    # Создаем папку, если нет
    os.makedirs("styles/assets", exist_ok=True)
    
    size = 64
    img = Image.new('RGB', (size, size), color='#C0C0C0') # Серый фон Windows
    draw = ImageDraw.Draw(img)
    
    # Рисуем пиксельную волну
    for x in range(size):
        y = int(size/2 + (size/3) * __import__('math').sin(x / 8.0))
        # Рисуем пиксель 2x2 для ретро-эффекта
        draw.rectangle([x, y, x+1, y+1], fill='#000080') # Темно-синий
        draw.rectangle([x, y-2, x+1, y-1], fill='#FF0000') # Красный гребень
        
    img.save("styles/assets/icon.ico", format="ICO", sizes=[(64, 64), (32, 32), (16, 16)])
    print("Иконка создана: styles/assets/icon.ico")

if __name__ == "__main__":
    create_icon()