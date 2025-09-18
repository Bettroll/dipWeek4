import numpy as np
from PIL import Image, ImageTk, ImageDraw
import tkinter as tk
from tkinter import ttk, colorchooser
from scipy.fftpack import fft2, fftshift

class SinusoidalWaveGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Sinusoidal Wave Generator & Spectrum")

        self.amplitude = 1.0
        self.frequency = 1.0
        self.phase = 0.0
        self.rotation_angle = 0
        self.width = 300 # Diperkecil agar muat 2 gambar
        self.height = 300 # Diperkecil agar muat 2 gambar
        self.color1 = (0, 0, 0) # Hitam
        self.color2 = (255, 255, 255) # Putih

        self.create_widgets()
        self.generate_and_display_image()

    def create_widgets(self):
        # Frame untuk kontrol slider
        control_frame = ttk.LabelFrame(self.root, text="Pengaturan Gelombang")
        control_frame.pack(padx=10, pady=10, fill="x")

        # Amplitude
        ttk.Label(control_frame, text="Amplitudo:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.amplitude_scale = ttk.Scale(control_frame, from_=0.1, to_=2.0, orient="horizontal",
                                           command=self.update_image_on_slider_change)
        self.amplitude_scale.set(self.amplitude)
        self.amplitude_scale.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        self.amplitude_value_label = ttk.Label(control_frame, text=f"{self.amplitude:.2f}")
        self.amplitude_value_label.grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.amplitude_scale.bind("<Motion>", lambda event: self.amplitude_value_label.config(text=f"{self.amplitude_scale.get():.2f}"))


        # Frequency
        ttk.Label(control_frame, text="Frekuensi:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.frequency_scale = ttk.Scale(control_frame, from_=0.1, to_=10.0, orient="horizontal",
                                           command=self.update_image_on_slider_change)
        self.frequency_scale.set(self.frequency)
        self.frequency_scale.grid(row=1, column=1, padx=5, pady=2, sticky="ew")
        self.frequency_value_label = ttk.Label(control_frame, text=f"{self.frequency:.2f}")
        self.frequency_value_label.grid(row=1, column=2, padx=5, pady=2, sticky="w")
        self.frequency_scale.bind("<Motion>", lambda event: self.frequency_value_label.config(text=f"{self.frequency_scale.get():.2f}"))

        # Phase
        ttk.Label(control_frame, text="Fase:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.phase_scale = ttk.Scale(control_frame, from_=0.0, to_=2 * np.pi, orient="horizontal",
                                       command=self.update_image_on_slider_change)
        self.phase_scale.set(self.phase)
        self.phase_scale.grid(row=2, column=1, padx=5, pady=2, sticky="ew")
        self.phase_value_label = ttk.Label(control_frame, text=f"{self.phase:.2f}")
        self.phase_value_label.grid(row=2, column=2, padx=5, pady=2, sticky="w")
        self.phase_scale.bind("<Motion>", lambda event: self.phase_value_label.config(text=f"{self.phase_scale.get():.2f}"))


        # Rotation
        ttk.Label(control_frame, text="Rotasi (°):").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.rotation_scale = ttk.Scale(control_frame, from_=0, to_=360, orient="horizontal",
                                          command=self.update_image_on_slider_change)
        self.rotation_scale.set(self.rotation_angle)
        self.rotation_scale.grid(row=3, column=1, padx=5, pady=2, sticky="ew")
        self.rotation_value_label = ttk.Label(control_frame, text=f"{self.rotation_angle:.0f}")
        self.rotation_value_label.grid(row=3, column=2, padx=5, pady=2, sticky="w")
        self.rotation_scale.bind("<Motion>", lambda event: self.rotation_value_label.config(text=f"{self.rotation_scale.get():.0f}"))


        # Color Pickers
        color_frame = ttk.LabelFrame(self.root, text="Warna Gradasi")
        color_frame.pack(padx=10, pady=5, fill="x")

        self.color1_button = tk.Button(color_frame, text="Pilih Warna 1", command=lambda: self.choose_color(1))
        self.color1_button.grid(row=0, column=0, padx=5, pady=2)
        self.color1_display = tk.Canvas(color_frame, width=30, height=20, bg="#000000", relief="solid", borderwidth=1)
        self.color1_display.grid(row=0, column=1, padx=5, pady=2)

        self.color2_button = tk.Button(color_frame, text="Pilih Warna 2", command=lambda: self.choose_color(2))
        self.color2_button.grid(row=0, column=2, padx=5, pady=2)
        self.color2_display = tk.Canvas(color_frame, width=30, height=20, bg="#FFFFFF", relief="solid", borderwidth=1)
        self.color2_display.grid(row=0, column=3, padx=5, pady=2)

        # Tombol reset
        reset_button = ttk.Button(self.root, text="Reset Semua Pengaturan", command=self.reset_settings)
        reset_button.pack(pady=5)

        # Area untuk menampilkan gambar (sinusoidal dan spektrum)
        # Menggunakan Frame untuk menempatkan dua label gambar berdampingan
        image_display_frame = ttk.Frame(self.root)
        image_display_frame.pack(padx=10, pady=10)

        self.image_label = ttk.Label(image_display_frame)
        self.image_label.pack(side="left", padx=5) # Citra sinusoidal di kiri

        self.spectrum_label = ttk.Label(image_display_frame)
        self.spectrum_label.pack(side="right", padx=5) # Spektrum di kanan


        control_frame.grid_columnconfigure(1, weight=1)

    def choose_color(self, color_num):
        color_code = colorchooser.askcolor(title="Pilih Warna")
        if color_code[1]: # Jika warna dipilih
            rgb = tuple(int(c) for c in color_code[0])
            if color_num == 1:
                self.color1 = rgb
                self.color1_display.config(bg=color_code[1])
            else:
                self.color2 = rgb
                self.color2_display.config(bg=color_code[1])
            self.generate_and_display_image()

    def update_image_on_slider_change(self, event=None):
        self.amplitude = self.amplitude_scale.get()
        self.frequency = self.frequency_scale.get()
        self.phase = self.phase_scale.get()
        self.rotation_angle = self.rotation_scale.get()
        self.generate_and_display_image()

    def reset_settings(self):
        self.amplitude = 1.0
        self.frequency = 1.0
        self.phase = 0.0
        self.rotation_angle = 0
        self.color1 = (0, 0, 0)
        self.color2 = (255, 255, 255)

        self.amplitude_scale.set(self.amplitude)
        self.frequency_scale.set(self.frequency)
        self.phase_scale.set(self.phase)
        self.rotation_scale.set(self.rotation_angle)
        self.color1_display.config(bg="#000000")
        self.color2_display.config(bg="#FFFFFF")

        self.amplitude_value_label.config(text=f"{self.amplitude:.2f}")
        self.frequency_value_label.config(text=f"{self.frequency:.2f}")
        self.phase_value_label.config(text=f"{self.phase:.2f}")
        self.rotation_value_label.config(text=f"{self.rotation_angle:.0f}")

        self.generate_and_display_image()

    def generate_sinusoidal_image(self):
        # Hitung ukuran diagonal untuk memastikan tidak ada pemotongan saat rotasi awal
        diagonal = int(np.sqrt(self.width**2 + self.height**2))
        # Buat kanvas awal yang lebih besar
        initial_width, initial_height = diagonal, diagonal

        # Buat grid koordinat untuk kanvas yang lebih besar
        x = np.linspace(0, 2 * np.pi, initial_width)
        y = np.linspace(0, 2 * np.pi, initial_height)
        X, Y = np.meshgrid(x, y)

        wave_values = self.amplitude * np.sin(self.frequency * X + self.phase)
        normalized_wave = (wave_values + self.amplitude) / (2 * self.amplitude)
        normalized_wave = np.clip(normalized_wave, 0, 1)

        img_data = np.zeros((initial_height, initial_width, 3), dtype=np.uint8)
        
        c1 = np.array(self.color1)
        c2 = np.array(self.color2)

        for i in range(initial_height):
            for j in range(initial_width):
                img_data[i, j] = c1 * (1 - normalized_wave[i, j]) + c2 * normalized_wave[i, j]

        image = Image.fromarray(img_data, 'RGB')

        # Terapkan rotasi
        if self.rotation_angle != 0:
            image = image.rotate(self.rotation_angle, expand=False, resample=Image.BICUBIC) # Gunakan resample untuk kualitas lebih baik
        
        # Potong gambar kembali ke ukuran asli (width x height)
        # Hitung koordinat tengah dari gambar yang lebih besar
        center_x, center_y = image.width // 2, image.height // 2
        # Hitung koordinat untuk memotong
        left = center_x - self.width // 2
        top = center_y - self.height // 2
        right = center_x + self.width // 2
        bottom = center_y + self.height // 2
        
        image = image.crop((left, top, right, bottom))

        return image

    def generate_spectrum_image(self, original_image):
        # Konversi gambar ke grayscale untuk FFT
        # Jika gambar Anda sudah grayscale (misal, 1 kanal), ini tidak perlu
        # Tapi untuk gambar RGB, kita perlu satu kanal untuk FFT
        gray_image = original_image.convert('L')
        img_array = np.array(gray_image)

        # Hitung 2D FFT
        f = fft2(img_array)
        fshift = fftshift(f) # Geser komponen frekuensi nol ke tengah

        # Hitung magnitudo spektrum dan terapkan logaritma
        magnitude_spectrum = 20 * np.log(np.abs(fshift) + 1) # Tambah 1 untuk menghindari log(0)

        # Normalisasi ke rentang 0-255 (uint8)
        spectrum_normalized = np.interp(magnitude_spectrum, (magnitude_spectrum.min(), magnitude_spectrum.max()), (0, 255)).astype(np.uint8)
        
        # Buat gambar dari array spektrum
        spectrum_image = Image.fromarray(spectrum_normalized, 'L') # 'L' untuk grayscale

        return spectrum_image


    def generate_and_display_image(self):
        image_sinusoidal = self.generate_sinusoidal_image()
        image_spectrum = self.generate_spectrum_image(image_sinusoidal)

        self.tk_image_sinusoidal = ImageTk.PhotoImage(image_sinusoidal)
        self.image_label.config(image=self.tk_image_sinusoidal)

        self.tk_image_spectrum = ImageTk.PhotoImage(image_spectrum)
        self.spectrum_label.config(image=self.tk_image_spectrum)

if __name__ == "__main__":
    root = tk.Tk()
    app = SinusoidalWaveGenerator(root)
    root.mainloop()