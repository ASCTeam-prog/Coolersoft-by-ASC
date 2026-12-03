import serial
import time
import colorsys
import customtkinter as ctk

COM_PORT = 'COM6'
BAUD_RATE = 115200
NUM_LEDS = 12 

# =====================================================================
# ОКНО 1: КВАНТОВЫЙ РГБ СПЕКТР (С АВТО-СБРОСОМ В СТАТИКУ)
# =====================================================================
class QuantumSpectrumPicker(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("🚀 NEXUS Quantum Spectrum")
        self.geometry("400x260")
        self.resizable(False, False)
        self.configure(fg_color="#0b0b0d")
        self.parent = parent
        self.chosen_rgb = (0, 255, 255)
        self.attributes("-topmost", True)
        
        lbl = ctk.CTkLabel(self, text="ВЫБОР ОТТЕНКА НА СПЕКТРЕ", font=("Helvetica", 12, "bold"), text_color="#aaa")
        lbl.pack(pady=(15, 10))

        self.canvas = ctk.CTkCanvas(self, width=360, height=60, bg="#0b0b0d", highlightthickness=0)
        self.canvas.pack(pady=5)
        
        for x in range(360):
            r, g, b = colorsys.hsv_to_rgb(x / 360.0, 1.0, 1.0)
            hex_color = f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"
            self.canvas.create_line(x, 0, x, 60, fill=hex_color)

        self.canvas.bind("<Button-1>", self.click_spectrum)
        self.canvas.bind("<B1-Motion>", self.click_spectrum)

        preview_frame = ctk.CTkFrame(self, fg_color="transparent")
        preview_frame.pack(pady=15, fill="x", padx=20)

        self.preview_box = ctk.CTkFrame(preview_frame, width=50, height=35, fg_color="#00ffff", corner_radius=6)
        self.preview_box.pack(side="left", padx=10)

        self.btn_apply = ctk.CTkButton(preview_frame, text="ПРИМЕНИТЬ ЦВЕТ", fg_color="#16161f", hover_color=self.parent.accent_color, text_color="#fff", font=("Helvetica", 11, "bold"), command=self.apply_color)
        self.btn_apply.pack(side="right", fill="x", expand=True, padx=10)

    def click_spectrum(self, event):
        x = event.x
        if x < 0: x = 0
        if x > 359: x = 359
        
        r, g, b = colorsys.hsv_to_rgb(x / 360.0, 1.0, 1.0)
        self.chosen_rgb = (int(r*255), int(g*255), int(b*255))
        hex_color = f"#{self.chosen_rgb[0]:02x}{self.chosen_rgb[1]:02x}{self.chosen_rgb[2]:02x}"
        self.preview_box.configure(fg_color=hex_color)

    def apply_color(self):
        self.parent.send_command("M0") 
        time.sleep(0.02)
        self.parent.send_command(f"C{self.chosen_rgb[0]},{self.chosen_rgb[1]},{self.chosen_rgb[2]}")
        self.parent.log_status(f"Статика: ({self.chosen_rgb[0]},{self.chosen_rgb[1]},{self.chosen_rgb[2]})")
        self.destroy()

# =====================================================================
# ОКНО 2: СУПЕР-HEX ТЕРМИНАЛ + СПЕКТР + HSV СЛАЙДЕРЫ
# =====================================================================
class HexSaturationPicker(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("⚡ NEXUS Advanced Color Lab")
        self.geometry("420x460")
        self.resizable(False, False)
        self.configure(fg_color="#0b0b0d")
        self.parent = parent
        
        self.current_hue = 180 / 360.0 
        self.final_rgb = (0, 255, 255)
        self.attributes("-topmost", True)

        ctk.CTkLabel(self, text="ВЫБЕРИТЕ БАЗОВЫЙ ТОН НА ШКАЛЕ", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(pady=(15, 2))
        self.canvas = ctk.CTkCanvas(self, width=360, height=40, bg="#0b0b0d", highlightthickness=0)
        self.canvas.pack(pady=5)
        
        for x in range(360):
            r, g, b = colorsys.hsv_to_rgb(x / 360.0, 1.0, 1.0)
            hex_color = f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"
            self.canvas.create_line(x, 0, x, 40, fill=hex_color)
            
        self.canvas.bind("<Button-1>", self.click_spectrum)
        self.canvas.bind("<B1-Motion>", self.click_spectrum)

        ctk.CTkLabel(self, text="ИНЖЕНЕРНЫЙ HEX КОД", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(pady=(10, 2))
        self.hex_entry = ctk.CTkEntry(self, width=150, placeholder_text="#00ffff", font=("Courier", 14, "bold"), border_color="#222", justify="center")
        self.hex_entry.pack(pady=2)
        self.hex_entry.insert(0, "#00ffff")
        self.hex_entry.bind("<KeyRelease>", self.on_hex_type)

        ctk.CTkLabel(self, text="НАСЫЩЕННОСТЬ (SATURATION)", font=("Helvetica", 10, "bold"), text_color="#888").pack(pady=(10, 2))
        self.sat_slider = ctk.CTkSlider(self, from_=0, to=100, button_color=self.parent.accent_color, progress_color=self.parent.accent_color, command=self.recalculate_from_sliders)
        self.sat_slider.set(100)
        self.sat_slider.pack(pady=2, padx=40, fill="x")

        ctk.CTkLabel(self, text="ЯРКОСТЬ ТОНА (VALUE / BRIGHTNESS)", font=("Helvetica", 10, "bold"), text_color="#888").pack(pady=(10, 2))
        self.val_slider = ctk.CTkSlider(self, from_=0, to=100, button_color=self.parent.accent_color, progress_color=self.parent.accent_color, command=self.recalculate_from_sliders)
        self.val_slider.set(100)
        self.val_slider.pack(pady=2, padx=40, fill="x")

        ctk.CTkLabel(self, text="РЕЗУЛЬТИРУЮЩИЙ ПРЕВЬЮ ПОТОК", font=("Helvetica", 10, "bold"), text_color="#666").pack(pady=(10, 2))
        self.preview_box = ctk.CTkFrame(self, width=90, height=40, fg_color="#00ffff", corner_radius=6)
        self.preview_box.pack(pady=5)

        ctk.CTkButton(self, text="УТВЕРДИТЬ И СБРОСИТЬ В СТАТИКУ", fg_color="#12121a", hover_color=self.parent.accent_color, text_color="#fff", font=("Helvetica", 11, "bold"), command=self.apply_color).pack(pady=15, padx=40, fill="x")

    def click_spectrum(self, event):
        x = event.x
        if x < 0: x = 0
        if x > 359: x = 359
        self.current_hue = x / 360.0
        self.update_ui_from_hsv()

    def on_hex_type(self, event):
        hex_str = self.hex_entry.get().strip().lstrip('#')
        if len(hex_str) != 6: return
        try:
            r = int(hex_str[0:2], 16) / 255.0
            g = int(hex_str[2:4], 16) / 255.0
            b = int(hex_str[4:6], 16) / 255.0
            h, s, v = colorsys.rgb_to_hsv(r, g, b)
            self.current_hue = h
            self.sat_slider.set(int(s * 100))
            self.val_slider.set(int(v * 100))
            self.final_rgb = (int(r*255), int(g*255), int(b*255))
            self.preview_box.configure(fg_color=f"#{hex_str}")
        except: pass

    def recalculate_from_sliders(self, *args):
        s = self.sat_slider.get() / 100.0
        v = self.val_slider.get() / 100.0
        r, g, b = colorsys.hsv_to_rgb(self.current_hue, s, v)
        self.final_rgb = (int(r*255), int(g*255), int(b*255))
        hex_color = f"#{self.final_rgb[0]:02x}{self.final_rgb[1]:02x}{self.final_rgb[2]:02x}"
        self.preview_box.configure(fg_color=hex_color)
        self.hex_entry.delete(0, "end")
        self.hex_entry.insert(0, hex_color)

    def update_ui_from_hsv(self):
        s = self.sat_slider.get() / 100.0
        v = self.val_slider.get() / 100.0
        r, g, b = colorsys.hsv_to_rgb(self.current_hue, s, v)
        self.final_rgb = (int(r*255), int(g*255), int(b*255))
        hex_color = f"#{self.final_rgb[0]:02x}{self.final_rgb[1]:02x}{self.final_rgb[2]:02x}"
        self.preview_box.configure(fg_color=hex_color)
        self.hex_entry.delete(0, "end")
        self.hex_entry.insert(0, hex_color)

    def apply_color(self):
        self.parent.send_command("M0") 
        time.sleep(0.02)
        self.parent.send_command(f"C{self.final_rgb[0]},{self.final_rgb[1]},{self.final_rgb[2]}")
        self.parent.log_status(f"Статика принудительно: {self.final_rgb}")
        self.destroy()

# =====================================================================
# ГЛАВНЫЙ ИНТЕРФЕЙС NEXUS HUB v3.5
# =====================================================================
class NexusHubV35(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("NEXUS Hardware Control Center v3.5")
        self.geometry("980x730")
        self.resizable(False, False)
        
        ctk.set_appearance_mode("Dark")
        self.accent_color = "#00ffff"  
        self.panel_bg = "#111114"

        self.ser = None
        self.connect_serial()
        
        self.brush_color = "#00ffff"

        # Контейнеры
        self.sidebar = ctk.CTkFrame(self, width=310, fg_color=self.panel_bg, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        
        self.tabview = ctk.CTkTabview(self, width=640, height=630, fg_color="#0b0b0d", command=self.on_tab_changed)
        self.tabview.pack(side="right", fill="both", expand=True, padx=15, pady=(5, 5))
        
        self.tab_effects = self.tabview.add("🌌 РЕЖИМЫ РАБОТЫ")
        self.tab_paint = self.tabview.add("🎨 КАСТОМНЫЙ PAINT")
        self.tab_fans = self.tabview.add("🌀 ОХЛАЖДЕНИЕ")
        self.tab_settings = self.tabview.add("⚙️ НАСТРОЙКИ NEXUS")  

        self.build_sidebar()
        self.build_effects_tab()
        self.build_paint_tab()
        self.build_fans_tab()
        self.build_settings_tab()
        self.build_status_bar()

    def connect_serial(self):
        try:
            self.ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.05)
            time.sleep(1.5)
            print(f"Успешно подключено к {COM_PORT}")
        except:
            print(f"Оффлайн режим. {COM_PORT} не найден.")

    def send_command(self, cmd):
        if self.ser and self.ser.is_open:
            try:
                self.ser.write(f"{cmd}\n".encode())
            except: pass

    def on_tab_changed(self):
        active_tab = self.tabview.get()
        if active_tab == "🎨 КАСТОМНЫЙ PAINT":
            self.send_command("M70")
            self.log_status("Матрица рисования (M70) активна.")
        else:
            # БАГ ФИКС: Больше не сбрасываем режимы при кликах по вкладкам!
            self.log_status(f"Переключено на вкладку: {active_tab}")

    def build_sidebar(self):
        ctk.CTkLabel(self.sidebar, text="NEXUS HUB v3.5", font=("Impact", 28), text_color=self.accent_color).pack(pady=(20, 2))
        self.sub_lbl = ctk.CTkLabel(self.sidebar, text="LABS & HARDWARE CONTROL", font=("Helvetica", 9, "bold"), text_color="#555")
        self.sub_lbl.pack(pady=(0, 15))

        ctk.CTkLabel(self.sidebar, text="ОБЩАЯ ЯРКОСТЬ ХАБА", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(pady=(5, 2))
        self.b_slider = ctk.CTkSlider(self.sidebar, from_=0, to=255, button_color=self.accent_color, progress_color=self.accent_color, command=lambda v: self.send_command(f"B{int(v)}"))
        self.b_slider.set(150)
        self.b_slider.pack(pady=5, padx=25, fill="x")

        ctk.CTkLabel(self.sidebar, text="СКОРОСТЬ ДИНАМИКИ", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(pady=(10, 2))
        self.s_slider = ctk.CTkSlider(self.sidebar, from_=5, to=100, button_color=self.accent_color, progress_color=self.accent_color, command=lambda v: self.send_command(f"S{int(105-v)}"))
        self.s_slider.set(75)
        self.s_slider.pack(pady=5, padx=25, fill="x")

        ctk.CTkFrame(self.sidebar, height=2, fg_color="#222").pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(self.sidebar, text="ИНЖЕНЕРНЫЙ ПОДБОР ЦВЕТА", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(pady=5)
        
        self.btn_spec = ctk.CTkButton(self.sidebar, text="🌌 КВАНТОВЫЙ РГБ СПЕКТР", fg_color="#1f1f29", hover_color=self.accent_color, text_color="#fff", font=("Helvetica", 11, "bold"), command=self.open_spectrum_picker)
        self.btn_spec.pack(pady=6, padx=25, fill="x")
        self.btn_hex = ctk.CTkButton(self.sidebar, text="💻 ADVANCED COLOR LAB", fg_color="#1f1f29", hover_color=self.accent_color, text_color="#fff", font=("Helvetica", 11, "bold"), command=self.open_hex_sat_picker)
        self.btn_hex.pack(pady=6, padx=25, fill="x")

        ctk.CTkFrame(self.sidebar, height=2, fg_color="#222").pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(self.sidebar, text="БЫСТРАЯ ПАЛИТРА (СТАТИКА)", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(pady=2)
        palette_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        palette_frame.pack(pady=5, padx=15)

        preset_colors = [
            ("#00FFFF", "Циан"), ("#FF007F", "Маджента"), ("#00FF00", "Лайм"),
            ("#FF5500", "Оранж"), ("#7B00FF", "Фиолет"), ("#FFFF00", "Желтый"),
            ("#0022FF", "Синий"), ("#FFFFFF", "Белый")
        ]

        for idx, (hex_code, name) in enumerate(preset_colors):
            r, c = idx // 4, idx % 4
            btn = ctk.CTkButton(palette_frame, text="", width=50, height=35, fg_color=hex_code, hover_color=hex_code, corner_radius=6, command=lambda h=hex_code: self.apply_preset_color(h))
            btn.grid(row=r, column=c, padx=4, pady=4)

        self.btn_white = ctk.CTkButton(self.sidebar, text="❄️ ЛЕДЯНАЯ СТАБИЛИЗАЦИЯ", fg_color="#004466", hover_color="#006699", font=("Helvetica", 11, "bold"), command=self.set_perfect_white)
        self.btn_white.pack(pady=10, padx=25, fill="x")

    def open_spectrum_picker(self):
        QuantumSpectrumPicker(self)

    def open_hex_sat_picker(self):
        HexSaturationPicker(self)

    def apply_preset_color(self, hex_val):
        r, g, b = int(hex_val[1:3], 16), int(hex_val[3:5], 16), int(hex_val[5:7], 16)
        if hex_val == "#FFFFFF": r, g, b = 140, 190, 255
        self.send_command("M0") 
        time.sleep(0.02)
        self.send_command(f"C{r},{g},{b}")
        self.log_status(f"Сброс в статику: {hex_val}")

    def set_perfect_white(self):
        self.send_command("M0")
        time.sleep(0.02)
        self.send_command("C140,190,255")
        self.log_status("Активирован морозный белый.")

    def build_effects_tab(self):
        scroll = ctk.CTkScrollableFrame(self.tab_effects, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=5, pady=5)

        # ПОЛНЫЙ ФИКС: Все 70 режимов восстановлены!
        effects = [
            "Статический цвет", "Эффект Дыхания", "Бегущая Радуга", "Огонь Fire2012",
            "Уютный мягкий огонь", "Искры / Хаос", "Эффект Конфетти", "Жонглирование",
            "Цифровая Матрица", "Неоновый Киберпанк", "Метеор с хвостом", "Радужная Палитра",
            "Полиция (Сектора)", "Жесткий Стробоскоп", "Мерцающие звезды", "Волна яркости",
            "Океанская бездна", "Кислотная Плазма", "Лесной бриз", "Лед и Пламя",
            "Спираль ДНК", "Сердцебиение", "Системный RGB", "Токсичные отходы",
            "Новогодний леденец", "Кибер-Глитч", "Бенгальский огонь", "Неоновый Драйв",
            "Полярное Сияние", "Бегущие пиксели", "Киберпанк Пульс", "Вспышки Грозы", 
            "Движение Лавы", "Глитч-Матрица", "Радиация", "Неоновая Сетка", 
            "Квантовая Пена", "Токсичный Пар", "Закат Синтвейв", "Ледяные Кристаллы", 
            "Плазмо-Шторм", "Изумрудное Пламя", "Солнечная Вспышка", "Космическая Бездна", 
            "Гиперпрыжок", "Стимпанк Мотор", "Призрачный Свет", "Кислотный Дождь", 
            "Кровь Ксеноморфа", "Искра Овердрайва", "Пульсация Пустоты", "Выстрел Бластера",
            "Ядерные Отходы", "Дрифт Сакуры", "Янтарные Волны", "Ледяной Щит",
            "Корка Магмы", "Варп Туманности", "Медные Искры", "Биологическая Угроза",
            "Звездная Пыль", "Небо Глитчей", "Обморожение", "Ретро Аркада",
            "Токсичная Жижа", "Гиперзвуковой Варп", "Солнечный Горизонт", "Катушка Теслы",
            "Тёмная Материя", "Кибер-Тревога"
        ]

        for i, name in enumerate(effects):
            r, c = i // 2, i % 2
            card = ctk.CTkFrame(scroll, fg_color="#0e0e12", border_width=1, border_color="#1a1a22", height=45)
            card.grid(row=r, column=c, padx=6, pady=5, sticky="ew")
            card.grid_propagate(False)

            lbl = ctk.CTkLabel(card, text=f"{i:02d} • {name}", font=("Helvetica", 12, "bold"), text_color="#bbb")
            lbl.pack(side="left", padx=12, fill="y")

            btn = ctk.CTkButton(card, text="RUN", width=60, height=24, fg_color="#16161f", hover_color=self.accent_color, text_color="#fff", font=("Helvetica", 10, "bold"), command=lambda m_id=i: self.send_command(f"M{m_id}"))
            btn.pack(side="right", padx=8, pady=10)

        scroll.grid_columnconfigure((0, 1), weight=1)

    def build_paint_tab(self):
        top_bar = ctk.CTkFrame(self.tab_paint, fg_color="transparent")
        top_bar.pack(fill="x", pady=10, padx=10)

        ctk.CTkLabel(top_bar, text="КИСТЬ:", font=("Helvetica", 11, "bold"), text_color="#aaa").pack(side="left", padx=5)
        self.brush_indicator = ctk.CTkButton(top_bar, text="", width=30, height=20, fg_color=self.brush_color, corner_radius=4)
        self.brush_indicator.pack(side="left", padx=5)

        brush_presets = ["#FF0055", "#00FFCC", "#00FF00", "#FFFF00", "#9900FF", "#FF5500", "#FFFFFF", "#000000"]
        for c in brush_presets:
            btn = ctk.CTkButton(top_bar, text="", width=20, height=20, fg_color=c, hover_color=c, corner_radius=10, command=lambda color=c: self.set_brush(color))
            btn.pack(side="left", padx=3)

        ctk.CTkButton(top_bar, text="ОЧИСТИТЬ", fg_color="#3a1111", hover_color="#661111", text_color="#ffaaaa", font=("Helvetica", 11, "bold"), command=self.clear_paint_matrix).pack(side="right", padx=10)

        self.grid_container = ctk.CTkFrame(self.tab_paint, fg_color="#08080a", border_width=1, border_color="#181822")
        self.grid_container.pack(fill="both", expand=True, padx=15, pady=15)

        self.led_nodes = []
        for i in range(NUM_LEDS):
            r, c = i // 6, i % 6
            node = ctk.CTkButton(
                self.grid_container, text=str(i), width=65, height=65, corner_radius=32,
                fg_color="#13131a", hover_color="#22222f", border_width=1, border_color="#232330",
                font=("Courier", 11, "bold"),
                command=lambda idx=i: self.draw_pixel_on_hardware(idx)
            )
            node.grid(row=r, column=c, padx=15, pady=25)
            self.led_nodes.append(node)

        self.grid_container.grid_columnconfigure(list(range(6)), weight=1)

    def set_brush(self, color_hex):
        self.brush_color = color_hex
        self.brush_indicator.configure(fg_color=color_hex)

    def draw_pixel_on_hardware(self, led_idx):
        h = self.brush_color.lstrip('#')
        rgb = tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
        self.led_nodes[led_idx].configure(fg_color=self.brush_color, text_color="#000" if self.brush_color=="#FFFFFF" else "#FFF")
        self.send_command(f"P{led_idx},{rgb[0]},{rgb[1]},{rgb[2]}")

    def clear_paint_matrix(self):
        for node in self.led_nodes:
            node.configure(fg_color="#13131a", text_color="#FFF")
        self.send_command("M70")
        self.log_status("Матрица очищена.")

    def build_fans_tab(self):
        frame = ctk.CTkFrame(self.tab_fans, fg_color="#08080a", border_width=1, border_color="#181822")
        frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(frame, text="HIGH-FREQUENCY PWM FAN", font=("Impact", 24), text_color=self.accent_color).pack(pady=30)
        self.fan_lbl = ctk.CTkLabel(frame, text="ТЕКУЩИЕ ОБОРОТЫ: 50%", font=("Helvetica", 14, "bold"))
        self.fan_lbl.pack(pady=10)

        self.fan_slider = ctk.CTkSlider(frame, from_=0, to=100, width=380, button_color=self.accent_color, progress_color=self.accent_color, command=self.send_fan_pwm)
        self.fan_slider.set(50)
        self.fan_slider.pack(pady=20)

    def send_fan_pwm(self, value):
        pct = int(value)
        self.fan_lbl.configure(text=f"ТЕКУЩИЕ ОБОРОТЫ: {pct}%")
        pwm_8bit = int((pct / 100) * 255)
        self.send_command(f"F{pwm_8bit}")

    # =====================================================================
    # ПРОКАЧАННАЯ ВКЛАДКА НАСТРОЕК (МОРДО-КАСТОМИЗАЦИЯ И СТИЛИ)
    # =====================================================================
    def build_settings_tab(self):
        self.sett_frame = ctk.CTkFrame(self.tab_settings, fg_color="#08080a", border_width=1, border_color="#181822")
        self.sett_frame.pack(fill="both", expand=True, padx=30, pady=30)

        ctk.CTkLabel(self.sett_frame, text="NEXUS INDUSTRIAL CUSTOM CENTER", font=("Impact", 22), text_color=self.accent_color).pack(pady=(20, 15))

        # ТЕ СЛЫМЫЕ СТИЛИ ОКНА (ВКЛЮЧАЯ СТЕКЛО)
        ctk.CTkLabel(self.sett_frame, text="ГЛОБАЛЬНЫЙ СТИЛЬ КОРПУСА ОКНА:", font=("Helvetica", 12, "bold"), text_color="#aaa").pack(pady=5)
        
        styles_menu = ctk.CTkSegmentedButton(self.sett_frame, values=["CYBER-NEON", "OLED BLACK", "iOS GLASS", "RETRO MATRIX"], command=self.change_window_style)
        styles_menu.set("CYBER-NEON")
        styles_menu.pack(pady=10, padx=20, fill="x")

        # Выбор цвета акцента
        ctk.CTkLabel(self.sett_frame, text="АКЦЕНТНЫЙ НЕОН ИНТЕРФЕЙСА:", font=("Helvetica", 12, "bold"), text_color="#aaa").pack(pady=(15, 5))
        themes_frame = ctk.CTkFrame(self.sett_frame, fg_color="transparent")
        themes_frame.pack(pady=5)

        colors = [("#00ffff", "CYAN"), ("#ff007f", "MAGENTA"), ("#00ff00", "LIME"), ("#ff5500", "ORANGE")]
        for hex_c, name in colors:
            btn = ctk.CTkButton(themes_frame, text=name, font=("Helvetica", 10, "bold"), width=80, fg_color="#16161f", text_color=hex_c, border_width=1, border_color=hex_c, command=lambda h=hex_c: self.change_app_accent(h))
            btn.pack(side="left", padx=6)

        # Слайдер прозрачности
        ctk.CTkLabel(self.sett_frame, text="ПРОЗРАЧНОСТЬ ОКНА ПРОГРАММЫ (ALPHA):", font=("Helvetica", 12, "bold"), text_color="#aaa").pack(pady=(20, 5))
        self.opacity_slider = ctk.CTkSlider(self.sett_frame, from_=30, to=100, width=320, button_color=self.accent_color, progress_color=self.accent_color, command=self.change_opacity)
        self.opacity_slider.set(100)
        self.opacity_slider.pack(pady=5)

    def change_window_style(self, style_name):
        if style_name == "CYBER-NEON":
            bg, side, inner = "#0b0b0d", "#111114", "#08080a"
            self.change_opacity(100)
            self.opacity_slider.set(100)
        elif style_name == "OLED BLACK":
            bg, side, inner = "#000000", "#040405", "#000000"
            self.change_opacity(100)
            self.opacity_slider.set(100)
        elif style_name == "iOS GLASS":
            # Имитация матового стекла через прозрачность и светлую подложку Apple
            bg, side, inner = "#1c1c1e", "#2c2c2e", "#252529"
            self.change_opacity(85)
            self.opacity_slider.set(85)
        elif style_name == "RETRO MATRIX":
            bg, side, inner = "#010801", "#041404", "#020c02"
            self.change_opacity(93)
            self.opacity_slider.set(93)

        self.configure(fg_color=bg)
        self.sidebar.configure(fg_color=side)
        self.tabview.configure(fg_color=bg)
        self.sett_frame.configure(fg_color=inner)
        self.grid_container.configure(fg_color=inner)
        self.log_status(f"Применен стиль: {style_name}")

    def change_app_accent(self, new_hex):
        self.accent_color = new_hex
        self.b_slider.configure(button_color=new_hex, progress_color=new_hex)
        self.s_slider.configure(button_color=new_hex, progress_color=new_hex)
        self.btn_spec.configure(hover_color=new_hex)
        self.btn_hex.configure(hover_color=new_hex)
        self.opacity_slider.configure(button_color=new_hex, progress_color=new_hex)
        self.log_status(f"Интерфейс перекрашен в {new_hex}")

    def change_opacity(self, value):
        alpha_val = value / 100.0
        self.attributes("-alpha", alpha_val)

    def build_status_bar(self):
        self.status_bar = ctk.CTkLabel(self.sidebar, text="Статус: Запуск системы...", font=("Helvetica", 11), text_color="gray")
        self.status_bar.pack(side="bottom", pady=15)

    def log_status(self, text):
        self.status_bar.configure(text=f"Лог: {text}")

if __name__ == "__main__":
    app = NexusHubV35()
    app.mainloop()