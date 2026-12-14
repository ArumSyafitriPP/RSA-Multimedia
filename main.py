import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from math import gcd
from PIL import Image, ImageTk
import pygame
import cv2
import os
import rsa_text
import rsa_image
import rsa_audio
import rsa_video
import activity_log

modules = (rsa_text, rsa_image, rsa_audio, rsa_video)


# Variabel penyimpanan kunci RSA
public_key = None
private_key = None


# Memeriksa bilangan prima
def is_prime(number):
    if number < 2:
        return False

    for i in range(2, int(number ** 0.5) + 1):
        if number % i == 0:
            return False

    return True


# Membuat pasangan kunci RSA
def generate_key(p, q, e):
    if not is_prime(p) or not is_prime(q):
        raise ValueError("p dan q harus bilangan prima")

    if p == q:
        raise ValueError("p dan q harus berbeda")

    n = p * q
    phi = (p - 1) * (q - 1)

    if n <= 255:
        raise ValueError("Nilai n harus lebih besar dari 255")

    if not (1 < e < phi) or gcd(e, phi) != 1:
        raise ValueError("Nilai e tidak valid")

    d = pow(e, -1, phi)

    return (e, n), (d, n)


# Tombol Generate Key
def generate_key_gui():
    global public_key, private_key

    start_time = activity_log.start_timer()

    try:
        p = int(entry_p.get())
        q = int(entry_q.get())
        e = int(entry_e.get())

        public_key, private_key = generate_key(p, q, e)

        # Menghitung durasi pembentukan kunci
        duration = activity_log.end_timer(start_time)

        # Membagikan kunci ke seluruh modul RSA
        for module in modules:
            module.public_key = public_key
            module.private_key = private_key

        n = p * q
        phi = (p - 1) * (q - 1)
        d = private_key[0]

        label_result.config(
            text=f"n = {n}     phi = {phi}     d = {d}\n"
                 f"Public Key : {public_key}\n"
                 f"Private Key : {private_key}"
        )

        # Menampilkan status dan durasi proses
        label_status.config(
            text=f"Status: Kunci RSA berhasil dibuat | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat aktivitas berhasil
        activity_log.add_log(
            activity="Generate Key",
            description="Pembentukan pasangan kunci RSA berhasil",
            duration=duration,
            status="Berhasil"
        )

    except ValueError as error:

        duration = activity_log.end_timer(start_time)

        public_key = None
        private_key = None

        for module in modules:
            module.public_key = None
            module.private_key = None

        label_result.config(
            text="Belum ada kunci RSA"
        )

        label_status.config(
            text="Status: Gagal membuat kunci"
        )

        # Mencatat aktivitas gagal
        activity_log.add_log(
            activity="Generate Key",
            description="Input atau parameter RSA tidak valid",
            duration=duration,
            status="Gagal"
        )

        messagebox.showerror("Error", str(error))

# Membuat jendela utama
root = tk.Tk()
root.title("RSA Multimedia Encryption & Decryption")
root.geometry("950x750")
root.state("zoomed") if os.name == "nt" else None
root.configure(bg="#F0F4F8")


# Judul aplikasi
tk.Label(
    root,
    text="RSA MULTIMEDIA",
    font=("Arial", 24, "bold"),
    bg="#18365C",
    fg="white",
    pady=8
).pack(fill="x")

tk.Label(
    root,
    text="Aplikasi Enkripsi dan Dekripsi Kriptografi RSA",
    font=("Arial", 11),
    bg="#F0F4F8"
).pack(pady=8)


# Bagian pembentukan kunci RSA
frame_key = tk.LabelFrame(
    root,
    text="Pembentukan Kunci RSA",
    font=("Arial", 11, "bold"),
    bg="#F0F4F8",
    padx=10,
    pady=10
)
frame_key.pack(fill="x", padx=20, pady=5)

for i in range(3):
    frame_key.columnconfigure(i, weight=1)


# Label input p, q, dan e
tk.Label(
    frame_key, text="Nilai p", bg="#F0F4F8"
).grid(row=0, column=0)

tk.Label(
    frame_key, text="Nilai q", bg="#F0F4F8"
).grid(row=0, column=1)

tk.Label(
    frame_key, text="Nilai e", bg="#F0F4F8"
).grid(row=0, column=2)


# Kolom input p, q, dan e
entry_p = tk.Entry(frame_key, width=20)
entry_p.grid(row=1, column=0, padx=5, pady=5)

entry_q = tk.Entry(frame_key, width=20)
entry_q.grid(row=1, column=1, padx=5, pady=5)

entry_e = tk.Entry(frame_key, width=20)
entry_e.grid(row=1, column=2, padx=5, pady=5)


# Tombol Generate Key
tk.Button(
    frame_key,
    text="Generate Key",
    command=generate_key_gui,
    bg="#18365C",
    fg="white",
    width=20
).grid(row=2, column=0, columnspan=3, pady=5)


# Menampilkan hasil pembentukan kunci
label_result = tk.Label(
    frame_key,
    text="Belum ada kunci RSA",
    bg="white",
    font=("Arial", 10),
    justify="left",
    anchor="w",
    padx=10,
    pady=5
)
label_result.grid(
    row=3, column=0, columnspan=3, sticky="ew"
)

# Pengaturan tampilan tab
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TNotebook.Tab",
    font=("Arial", 11, "bold"),
    padding=(20, 6)
)


# Membuat menu tab
notebook = ttk.Notebook(root)
notebook.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)


# Membuat halaman setiap fitur
tab_text = tk.Frame(notebook, bg="#F0F4F8")
tab_image = tk.Frame(notebook, bg="#F0F4F8")
tab_audio = tk.Frame(notebook, bg="#F0F4F8")
tab_video = tk.Frame(notebook, bg="#F0F4F8")
tab_log = tk.Frame(notebook, bg="#F0F4F8")

# Menambahkan halaman ke menu tab
notebook.add(tab_text, text="TEXT")
notebook.add(tab_image, text="IMAGE")
notebook.add(tab_audio, text="AUDIO")
notebook.add(tab_video, text="VIDEO")
notebook.add(tab_log, text="ACTIVITY LOG")


# Menampilkan status aplikasi
label_status = tk.Label(
    root,
    text="Status: Siap digunakan",
    font=("Arial", 10),
    bg="white",
    fg="#18365C",
    anchor="w",
    padx=10,
    pady=8
)
label_status.pack(side="bottom", fill="x", padx=20, pady=5, before=notebook)


# Memasang modul yang sudah dibuat ke masing-masing tab
for module, tab in zip(modules, (tab_text, tab_image, tab_audio, tab_video)):
    module.build_tab(tab, root, label_status)

# Memasang tampilan Activity Log
activity_log.build_tab(tab_log, root, label_status)

def change_tab(event):
    rsa_video.stop_video()
    rsa_audio.stop_audio()
    label_status.config(text="Status: Siap digunakan")


def close_app():
    rsa_video.stop_video()
    rsa_audio.stop_audio()
    if pygame.mixer.get_init():
        pygame.mixer.quit()
    root.destroy()


notebook.bind("<<NotebookTabChanged>>", change_tab)
root.protocol("WM_DELETE_WINDOW", close_app)

# Menjalankan aplikasi
root.mainloop()
