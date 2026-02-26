import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageTk
import numpy as np
from scipy.io import wavfile
import pygame
import threading
import time
import os
import webbrowser  # المكتبة المسؤولة عن فتح الروابط

# إعدادات الثيم الأسطوري
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class MatrixTransceiver(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Matrix Transceiver X-7 - Edition 2026")
        self.geometry("900x800")
        
        pygame.mixer.init()
        self.sampling_rate = 44100
        self.img_size = (160, 120)

        # العنوان الرئيسي
        self.header = ctk.CTkLabel(self, text="MATRIX TRANSCEIVER X-7", font=("Courier", 35, "bold"), text_color="#00FF00")
        self.header.pack(pady=20)

        # --- زر التليجرام الخاص بك (الميزة الجديدة) ---
        self.btn_telegram = ctk.CTkButton(self, text="📱 CONTACT DEVELOPER (TELEGRAM)", 
                                         fg_color="#0088cc", hover_color="#005580",
                                         font=("Arial", 14, "bold"),
                                         command=self.open_telegram)
        self.btn_telegram.pack(pady=5)

        # حاوية الأقسام
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(expand=True, fill="both", padx=20)

        # --- قسم الإرسال ---
        self.sender_frame = ctk.CTkFrame(self.main_container, border_width=2, border_color="#00FF00")
        self.sender_frame.pack(side="left", padx=10, pady=10, expand=True, fill="both")
        
        ctk.CTkLabel(self.sender_frame, text="SENDER UNIT", font=("Arial", 16, "bold")).pack(pady=10)
        self.btn_select = ctk.CTkButton(self.sender_frame, text="SELECT IMAGE", command=self.select_image)
        self.btn_select.pack(pady=10)
        self.btn_encode = ctk.CTkButton(self.sender_frame, text="ENCODE TO AUDIO", fg_color="#1b5e20", command=self.encode_to_audio)
        self.btn_encode.pack(pady=10)

        # --- قسم الاستقبال ---
        self.receiver_frame = ctk.CTkFrame(self.main_container, border_width=2, border_color="#00FF00")
        self.receiver_frame.pack(side="right", padx=10, pady=10, expand=True, fill="both")
        
        ctk.CTkLabel(self.receiver_frame, text="RECEIVER UNIT", font=("Arial", 16, "bold")).pack(pady=10)
        self.btn_load_wav = ctk.CTkButton(self.receiver_frame, text="LOAD WAV FILE", command=self.load_wav)
        self.btn_load_wav.pack(pady=10)
        self.btn_live_scan = ctk.CTkButton(self.receiver_frame, text="START LIVE SCAN 📡", fg_color="#1b5e20", command=self.start_scan_thread)
        self.btn_live_scan.pack(pady=10)

        # --- منطقة العرض (الرادار) ---
        self.canvas_frame = ctk.CTkFrame(self, fg_color="black", border_width=1, border_color="#00FF00")
        self.canvas_frame.pack(pady=20, padx=20)
        
        self.canvas = tk.Canvas(self.canvas_frame, width=480, height=360, bg="black", highlightthickness=0)
        self.canvas.pack(pady=10, padx=10)
        
        self.status_bar = ctk.CTkLabel(self, text="SYSTEM ONLINE // SECURE CONNECTION ESTABLISHED", font=("Courier", 12), text_color="#00FF00")
        self.status_bar.pack(pady=10)

        self.image_path = None
        self.wav_path = None

    def open_telegram(self):
        # فتح رابط التليجرام الخاص بك في المتصفح الافتراضي
        webbrowser.open("https://t.me/Matrix77508")

    def select_image(self):
        self.image_path = ctk.filedialog.askopenfilename()
        if self.image_path:
            self.status_bar.configure(text=f"IMG LOADED: {os.path.basename(self.image_path)}")

    def encode_to_audio(self):
        if not self.image_path: return
        self.status_bar.configure(text="ENCODING DATA... PLEASE WAIT")
        img = Image.open(self.image_path).convert('L').resize(self.img_size)
        data = np.array(img)
        audio_data = []
        
        for row in data:
            sync_t = np.linspace(0, 0.02, int(self.sampling_rate * 0.02))
            audio_data.extend(0.5 * np.sin(2 * np.pi * 1200 * sync_t))
            for pixel in row:
                freq = 1500 + (pixel / 255) * 1000
                t = np.linspace(0, 0.01, int(self.sampling_rate * 0.01))
                audio_data.extend(0.5 * np.sin(2 * np.pi * freq * t))
        
        wavfile.write("matrix_signal.wav", self.sampling_rate, np.array(audio_data).astype(np.float32))
        self.status_bar.configure(text="SUCCESS: matrix_signal.wav GENERATED")

    def load_wav(self):
        self.wav_path = ctk.filedialog.askopenfilename(filetypes=[("WAV files", "*.wav")])
        if self.wav_path:
            self.status_bar.configure(text=f"SIGNAL LOADED: {os.path.basename(self.wav_path)}")

    def start_scan_thread(self):
        if not self.wav_path: return
        threading.Thread(target=self.live_scan_process, daemon=True).start()

    def live_scan_process(self):
        try:
            samplerate, data = wavfile.read(self.wav_path)
            if len(data.shape) > 1: data = data[:, 0]
            
            self.canvas.delete("all")
            pygame.mixer.music.load(self.wav_path)
            pygame.mixer.music.play()

            px_samples = int(samplerate * 0.01)
            sync_samples = int(samplerate * 0.02)
            idx = 0

            for y in range(self.img_size[1]):
                idx += sync_samples
                for x in range(self.img_size[0]):
                    if idx + px_samples > len(data): break
                    segment = data[idx : idx + px_samples]
                    zero_crosses = np.where(np.diff(np.sign(segment)))[0]
                    if len(segment) > 0:
                        freq = (len(zero_crosses) * samplerate) / (2 * len(segment))
                        pixel_val = int(max(0, min(255, (freq - 1500) * 255 / 1000)))
                        color = f'#00{pixel_val:02x}00' 
                        self.canvas.create_rectangle(x*3, y*3, x*3+3, y*3+3, fill=color, outline="")
                    idx += px_samples
                self.update()
                time.sleep(0.005)
            self.status_bar.configure(text="DECODING COMPLETE // DATA RECOVERED")
        except Exception as e:
            self.status_bar.configure(text=f"ERROR: {str(e)}")

if __name__ == "__main__":
    app = MatrixTransceiver()
    app.mainloop()
