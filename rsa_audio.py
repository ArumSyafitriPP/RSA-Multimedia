import tkinter as tk
from tkinter import messagebox, filedialog
from math import gcd
import pygame
import os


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

    public_key = (e, n)
    private_key = (d, n)

    print("Nilai n   :", n)
    print("Nilai phi :", phi)
    print("Nilai d   :", d)

    return public_key, private_key


# Fungsi enkripsi audio
def encrypt_audio(input_path, output_path, public_key):
    e, n = public_key

    # Membaca file audio dalam bentuk byte
    with open(input_path, "rb") as file:
        audio_data = file.read(10_000_001)

    # Validasi ukuran maksimal 10 MB
    if len(audio_data) > 10_000_000:
        raise ValueError("Ukuran audio maksimal 10 MB")

    # Menentukan ukuran byte ciphertext
    byte_size = (n.bit_length() + 7) // 8

    # Proses enkripsi RSA
    encrypted_data = bytearray()

    for m in audio_data:
        c = pow(m, e, n)
        encrypted_data.extend(c.to_bytes(byte_size, "big"))

    # Menyimpan hasil enkripsi
    with open(output_path, "wb") as file:
        file.write(encrypted_data)


# Fungsi dekripsi audio
def decrypt_audio(input_path, output_path, private_key):
    d, n = private_key

    # Membaca file hasil enkripsi
    with open(input_path, "rb") as file:
        encrypted_data = file.read()

    # Menentukan ukuran byte ciphertext
    byte_size = (n.bit_length() + 7) // 8

    # Validasi data terenkripsi
    if len(encrypted_data) % byte_size != 0:
        raise ValueError("File enkripsi tidak valid")

    decrypted_data = bytearray()

    # Proses dekripsi RSA
    for i in range(0, len(encrypted_data), byte_size):
        block = encrypted_data[i:i + byte_size]

        c = int.from_bytes(block, "big")

        if c >= n:
            raise ValueError("Ciphertext tidak valid")

        m = pow(c, d, n)

        if m > 255:
            raise ValueError("Kunci dekripsi tidak sesuai")

        decrypted_data.append(m)

    # Menyimpan hasil dekripsi
    with open(output_path, "wb") as file:
        file.write(decrypted_data)


# Variabel penyimpanan kunci dan file
public_key = None
private_key = None
audio_path = ""
encrypted_path = ""
decrypted_path = ""



# Tombol Pilih Audio
def select_audio():
    global audio_path

    path = filedialog.askopenfilename(
        title="Pilih File Audio",
        filetypes=[
            ("File Audio", "*.mp3 *.wav *.ogg *.mpeg"),
            ("Semua File", "*.*")
        ]
    )

    if path:
        try:
            if os.path.getsize(path) > 10_000_000:
                raise ValueError("Ukuran audio maksimal 10 MB")

            audio_path = path

            label_original.config(
                text=os.path.basename(audio_path)
            )

            label_status.config(
                text="Status: Audio berhasil dipilih"
            )

        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))


# Tombol Enkripsi Audio
def encrypt_gui():
    global encrypted_path

    if public_key is None:
        messagebox.showwarning(
            "Peringatan", "Generate key terlebih dahulu!"
        )
        return

    if not audio_path:
        messagebox.showwarning(
            "Peringatan", "Pilih audio terlebih dahulu!"
        )
        return

    output_path = filedialog.asksaveasfilename(
        title="Simpan Hasil Enkripsi",
        initialfile=os.path.basename(audio_path) + ".enc",
        defaultextension=".enc",
        filetypes=[("File Enkripsi", "*.enc")]
    )

    if output_path:
        try:
            if os.path.abspath(output_path) == os.path.abspath(audio_path):
                raise ValueError("Jangan menimpa file audio asli")

            encrypt_audio(
                audio_path, output_path, public_key
            )

            encrypted_path = output_path

            label_status.config(
                text="Status: Enkripsi audio berhasil"
            )

            messagebox.showinfo(
                "Berhasil", "Audio berhasil dienkripsi!"
            )

        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))


# Tombol Pilih File Enkripsi
def select_encrypted():
    global encrypted_path

    path = filedialog.askopenfilename(
        title="Pilih File Enkripsi",
        filetypes=[("File Enkripsi", "*.enc")]
    )

    if path:
        encrypted_path = path

        label_status.config(
            text="Status: File enkripsi berhasil dipilih"
        )


# Tombol Dekripsi Audio
def decrypt_gui():
    global decrypted_path

    if private_key is None:
        messagebox.showwarning(
            "Peringatan", "Generate key terlebih dahulu!"
        )
        return

    if not encrypted_path:
        messagebox.showwarning(
            "Peringatan", "Pilih file enkripsi terlebih dahulu!"
        )
        return

    # Mengambil ekstensi file asli
    original_name = os.path.splitext(encrypted_path)[0]
    extension = os.path.splitext(original_name)[1]

    if not extension:
        extension = ".mp3"

    output_path = filedialog.asksaveasfilename(
        title="Simpan Hasil Dekripsi",
        initialfile="hasil_dekripsi_audio" + extension,
        defaultextension=extension,
        filetypes=[
            ("MP3", "*.mp3"),
            ("WAV", "*.wav"),
            ("OGG", "*.ogg"),
            ("MPEG", "*.mpeg")
        ]
    )

    if output_path:
        try:
            if os.path.abspath(output_path) == os.path.abspath(encrypted_path):
                raise ValueError("Jangan menimpa file enkripsi")

            if audio_path and os.path.abspath(output_path) == os.path.abspath(audio_path):
                raise ValueError("Jangan menimpa file audio asli")

            decrypt_audio(
                encrypted_path, output_path, private_key
            )

            decrypted_path = output_path

            label_decrypted.config(
                text=os.path.basename(decrypted_path)
            )

            label_status.config(
                text="Status: Dekripsi audio berhasil"
            )

            messagebox.showinfo(
                "Berhasil", "Audio berhasil didekripsi!"
            )

        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))


# Fungsi memutar audio
def play_audio(path):
    if not path:
        messagebox.showwarning(
            "Peringatan", "Belum ada file audio!"
        )
        return

    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(path)
        pygame.mixer.music.play()

        label_status.config(
            text="Status: Sedang memutar " + os.path.basename(path)
        )

    except (pygame.error, OSError) as error:
        messagebox.showerror(
            "Error", "Audio tidak dapat diputar:\n" + str(error)
        )


# Tombol Play Audio Asli
def play_original():
    play_audio(audio_path)


# Tombol Play Hasil Dekripsi
def play_decrypted():
    play_audio(decrypted_path)


# Tombol Stop Audio
def stop_audio():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

    label_status.config(text="Status: Audio dihentikan")


# Tombol Reset
def reset_gui():
    global audio_path, encrypted_path, decrypted_path

    stop_audio()

    audio_path = ""
    encrypted_path = ""
    decrypted_path = ""



    label_original.config(text="Belum ada audio")
    label_decrypted.config(text="Belum ada hasil dekripsi")

    label_status.config(text="Status: Siap digunakan")



# Memasang GUI modul pada tab aplikasi utama
def build_tab(parent, main_root, status):
    global root, label_status, label_original, label_decrypted
    root = main_root
    label_status = status
    # Bagian enkripsi dan dekripsi audio
    frame_audio = tk.LabelFrame(
        parent,
        text="2. Enkripsi dan Dekripsi Audio",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8",
        padx=10,
        pady=3
    )
    frame_audio.pack(fill="x", padx=12, pady=3)

    frame_audio.columnconfigure(0, weight=1)
    frame_audio.columnconfigure(1, weight=1)


    # Panel audio asli
    frame_original = tk.LabelFrame(
        frame_audio,
        text="Audio Asli",
        font=("Arial", 11, "bold"),
        bg="white",
        padx=15,
        pady=3
    )
    frame_original.grid(
        row=0, column=0, padx=10, pady=3, sticky="nsew"
    )

    label_original = tk.Label(
        frame_original,
        text="Belum ada audio",
        font=("Arial", 11),
        bg="white",
        wraplength=280
    )
    label_original.pack(pady=3)


    # Tombol Play audio asli
    tk.Button(
        frame_original,
        text="Play Audio Asli",
        command=play_original,
        bg="#18365C",
        fg="white",
        width=20
    ).pack(pady=3)


    # Tombol Stop audio asli
    tk.Button(
        frame_original,
        text="Stop",
        command=stop_audio,
        bg="#64748B",
        fg="white",
        width=20
    ).pack(pady=3)


    # Panel hasil dekripsi
    frame_decrypted = tk.LabelFrame(
        frame_audio,
        text="Hasil Dekripsi",
        font=("Arial", 11, "bold"),
        bg="white",
        padx=15,
        pady=3
    )
    frame_decrypted.grid(
        row=0, column=1, padx=10, pady=3, sticky="nsew"
    )

    label_decrypted = tk.Label(
        frame_decrypted,
        text="Belum ada hasil dekripsi",
        font=("Arial", 11),
        bg="white",
        wraplength=280
    )
    label_decrypted.pack(pady=3)


    # Tombol Play hasil dekripsi
    tk.Button(
        frame_decrypted,
        text="Play Hasil Dekripsi",
        command=play_decrypted,
        bg="#18365C",
        fg="white",
        width=20
    ).pack(pady=3)


    # Tombol Stop hasil dekripsi
    tk.Button(
        frame_decrypted,
        text="Stop",
        command=stop_audio,
        bg="#64748B",
        fg="white",
        width=20
    ).pack(pady=3)


    # Tombol Pilih Audio
    tk.Button(
        frame_audio,
        text="Pilih Audio",
        command=select_audio,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=1, column=0, pady=3)


    # Tombol Pilih File Enkripsi
    tk.Button(
        frame_audio,
        text="Pilih File Enkripsi",
        command=select_encrypted,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=1, column=1, pady=3)


    # Tombol Enkripsi Audio
    tk.Button(
        frame_audio,
        text="Enkripsi Audio",
        command=encrypt_gui,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=2, column=0, pady=3)


    # Tombol Dekripsi Audio
    tk.Button(
        frame_audio,
        text="Dekripsi Audio",
        command=decrypt_gui,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=2, column=1, pady=3)


    # Tombol Reset
    tk.Button(
        parent,
        text="Reset",
        command=reset_gui,
        bg="#64748B",
        fg="white",
        width=20
    ).pack(pady=3)



