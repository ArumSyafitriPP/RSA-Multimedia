
import tkinter as tk
from tkinter import messagebox, filedialog
from pathlib import Path
from math import gcd
import os
import pygame
import activity_log


# ==========================================
# KONFIGURASI
# ==========================================

public_key = None
private_key = None

original_path = None
encrypted_path = None
decrypted_path = None

BG = "#F0F4F8"
PRIMARY = "#18365C"
SECONDARY = "#64748B"

MAX_SIZE = 10_000_000

AUDIO_EXTENSIONS = {
    ".mp3", ".wav", ".ogg"
}

AUDIO_TYPES = [
    ("File Audio", "*.mp3 *.wav *.ogg"),
    ("MP3", "*.mp3"),
    ("WAV", "*.wav"),
    ("OGG", "*.ogg")
]


# ==========================================
# PEMBENTUKAN KUNCI RSA
# ==========================================

def is_prime(number):

    if number < 2:
        return False

    for i in range(2, int(number ** 0.5) + 1):

        if number % i == 0:
            return False

    return True


def generate_key(p, q, e):

    if not is_prime(p) or not is_prime(q):
        raise ValueError(
            "p dan q harus bilangan prima"
        )

    if p == q:
        raise ValueError(
            "p dan q harus berbeda"
        )

    n = p * q
    phi = (p - 1) * (q - 1)

    if not (1 < e < phi) or gcd(e, phi) != 1:
        raise ValueError(
            "Nilai e tidak valid"
        )

    d = pow(e, -1, phi)

    return (e, n), (d, n)


# ==========================================
# VALIDASI LOKASI FILE
# ==========================================

def check_paths(source, target):

    if Path(source).resolve() == Path(target).resolve():

        raise ValueError(
            "File tujuan tidak boleh sama dengan file sumber"
        )

    if os.path.exists(target):

        if os.path.samefile(source, target):

            raise ValueError(
                "File tujuan tidak boleh sama dengan file sumber"
            )


# ==========================================
# ENKRIPSI AUDIO RSA
# ==========================================

def encrypt_audio(input_path, output_path, public_key):

    check_paths(input_path, output_path)

    e, n = public_key

    if n <= 255:

        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    if Path(input_path).suffix.lower() not in AUDIO_EXTENSIONS:

        raise ValueError(
            "Gunakan file audio MP3, WAV, atau OGG"
        )

    # Membaca audio sebagai data biner
    with open(input_path, "rb") as file:

        data = file.read(MAX_SIZE + 1)

    # Validasi ukuran file
    if len(data) > MAX_SIZE:

        raise ValueError(
            "Ukuran audio maksimal 10 MB"
        )

    if not data:

        raise ValueError(
            "File audio kosong"
        )

    byte_size = (n.bit_length() + 7) // 8

    # Membentuk kemungkinan ciphertext setiap byte
    blocks = [
        pow(m, e, n).to_bytes(byte_size, "big")
        for m in range(256)
    ]

    # Menyimpan hasil enkripsi
    with open(output_path, "wb") as file:

        for i in range(0, len(data), 65536):

            file.write(
                b"".join(
                    blocks[m]
                    for m in data[i:i + 65536]
                )
            )


# ==========================================
# DEKRIPSI AUDIO RSA
# ==========================================

def decrypt_audio(input_path, output_path, private_key):

    check_paths(input_path, output_path)

    d, n = private_key

    if n <= 255:

        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    byte_size = (n.bit_length() + 7) // 8

    length = os.path.getsize(input_path)

    if length == 0:

        raise ValueError(
            "File enkripsi kosong"
        )

    if length % byte_size or length // byte_size > MAX_SIZE:

        raise ValueError(
            "Ukuran atau format file enkripsi tidak valid"
        )

    result = bytearray()
    cache = {}

    # Membaca file hasil enkripsi
    with open(input_path, "rb") as file:

        while chunk := file.read(byte_size * 65536):

            if len(chunk) % byte_size:

                raise ValueError(
                    "File enkripsi tidak lengkap"
                )

            for i in range(0, len(chunk), byte_size):

                block = chunk[i:i + byte_size]

                if block not in cache:

                    c = int.from_bytes(block, "big")

                    if c >= n:

                        raise ValueError(
                            "Ciphertext tidak valid"
                        )

                    m = pow(c, d, n)

                    if m > 255:

                        raise ValueError(
                            "Kunci dekripsi tidak sesuai"
                        )

                    cache[block] = m

                result.append(cache[block])

            if len(result) > MAX_SIZE:

                raise ValueError(
                    "Ukuran hasil melebihi 10 MB"
                )

    # Menyimpan kembali audio hasil dekripsi
    with open(output_path, "wb") as file:

        file.write(result)


# ==========================================
# INISIALISASI PEMUTAR AUDIO
# ==========================================

def initialize_audio():

    if not pygame.mixer.get_init():

        pygame.mixer.init()


# ==========================================
# MEMUTAR AUDIO
# ==========================================

def play_audio(path, description):

    if not path:

        messagebox.showwarning(
            "Peringatan",
            "Belum ada file audio yang dipilih!"
        )

        return

    if not os.path.exists(path):

        messagebox.showerror(
            "Error",
            "File audio tidak ditemukan"
        )

        return

    try:

        initialize_audio()

        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

        pygame.mixer.music.load(path)
        pygame.mixer.music.play()

        label_status.config(
            text=f"Status: Memutar {description}"
        )

    except (pygame.error, OSError) as error:

        label_status.config(
            text="Status: Audio gagal diputar"
        )

        messagebox.showerror(
            "Error",
            f"Audio tidak dapat diputar:\n{error}"
        )


def play_original():

    play_audio(
        original_path,
        "audio asli"
    )


def play_decrypted():

    play_audio(
        decrypted_path,
        "audio hasil dekripsi"
    )


# ==========================================
# MENGHENTIKAN AUDIO
# ==========================================

def stop_audio():

    if pygame.mixer.get_init():

        pygame.mixer.music.stop()
        pygame.mixer.music.unload()

    label_status.config(
        text="Status: Pemutaran audio dihentikan"
    )


# ==========================================
# MEMILIH AUDIO ASLI
# ==========================================

def choose_audio_gui():

    global original_path
    global encrypted_path
    global decrypted_path

    path = filedialog.askopenfilename(
        parent=root,
        title="Pilih Audio",
        filetypes=AUDIO_TYPES
    )

    if not path:
        return

    try:

        # Validasi format audio
        if Path(path).suffix.lower() not in AUDIO_EXTENSIONS:

            raise ValueError(
                "Format audio tidak didukung.\n"
                "Gunakan MP3, WAV, atau OGG."
            )

        # Validasi ukuran audio
        if os.path.getsize(path) > MAX_SIZE:

            raise ValueError(
                "Ukuran audio maksimal 10 MB"
            )

        if os.path.getsize(path) == 0:

            raise ValueError(
                "File audio kosong"
            )

        stop_audio()

        original_path = path
        encrypted_path = None
        decrypted_path = None

        original_info.set(
            Path(path).name
        )

        original_size.set(
            f"Ukuran: {os.path.getsize(path) / 1024:.2f} KiB"
        )

        decrypted_info.set(
            "Belum ada hasil dekripsi"
        )

        decrypted_size.set(
            "Ukuran: -"
        )

        encryption_time.set(
            "Waktu enkripsi: -"
        )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        label_status.config(
            text="Status: Audio berhasil dipilih"
        )

    except (ValueError, OSError) as error:

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# GUI ENKRIPSI AUDIO + DURASI
# ==========================================

def encrypt_gui():

    global encrypted_path
    global decrypted_path

    if public_key is None:

        messagebox.showwarning(
            "Peringatan",
            "Generate key terlebih dahulu!"
        )

        return

    if original_path is None:

        messagebox.showwarning(
            "Peringatan",
            "Pilih audio terlebih dahulu!"
        )

        return

    output_path = filedialog.asksaveasfilename(
        parent=root,
        title="Simpan Hasil Enkripsi",
        defaultextension=".enc",
        initialfile=Path(original_path).name + ".enc",
        filetypes=[
            ("File Enkripsi", "*.enc")
        ]
    )

    if not output_path:
        return

    start_time = None
    duration = None

    try:

        if Path(output_path).suffix.lower() != ".enc":

            raise ValueError(
                "Gunakan ekstensi .enc"
            )

        stop_audio()

        filename = Path(original_path).name

        file_size = os.path.getsize(
            original_path
        ) / 1024

        encrypted_path = None
        decrypted_path = None

        encryption_time.set(
            "Waktu enkripsi: -"
        )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        decrypted_info.set(
            "Belum ada hasil dekripsi"
        )

        decrypted_size.set(
            "Ukuran: -"
        )

        # Mulai menghitung durasi
        start_time = activity_log.start_timer()

        encrypt_audio(
            original_path,
            output_path,
            public_key
        )

        # Menghitung waktu enkripsi
        duration = activity_log.end_timer(start_time)

        encrypted_path = output_path

        # Menampilkan durasi enkripsi
        encryption_time.set(
            f"Waktu enkripsi: {duration:.6f} detik"
        )

        label_status.config(
            text=f"Status: Enkripsi audio berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Enkripsi Audio",
            description=f"{filename} | {file_size:.2f} KiB",
            duration=duration,
            status="Berhasil"
        )

        # Menampilkan informasi keberhasilan
        messagebox.showinfo(
            "Berhasil",
            f"Audio berhasil dienkripsi!\n\n"
            f"Nama file: {filename}\n"
            f"Ukuran: {file_size:.2f} KiB\n"
            f"Waktu proses: {duration:.6f} detik"
        )

    except (ValueError, OSError, OverflowError, pygame.error) as error:

        if duration is None and start_time is not None:

            duration = activity_log.end_timer(
                start_time
            )

        encryption_time.set(
            "Waktu enkripsi: -"
        )

        activity_log.add_log(
            activity="Enkripsi Audio",
            description="Enkripsi audio gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Enkripsi audio gagal"
        )

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# MEMILIH FILE ENKRIPSI
# ==========================================

def choose_encrypted_gui():

    global encrypted_path
    global decrypted_path

    path = filedialog.askopenfilename(
        parent=root,
        title="Pilih File Enkripsi",
        filetypes=[
            ("File Enkripsi", "*.enc")
        ]
    )

    if not path:
        return

    if Path(path).suffix.lower() != ".enc":

        messagebox.showwarning(
            "Peringatan",
            "Pilih file dengan ekstensi .enc"
        )

        return

    # Memeriksa ekstensi audio sebelum .enc
    original_name = Path(path).name.removesuffix(".enc")
    original_ext = Path(original_name).suffix.lower()

    if original_ext and original_ext not in AUDIO_EXTENSIONS:

        messagebox.showwarning(
            "Peringatan",
            "File tersebut bukan file enkripsi audio."
        )

        return

    stop_audio()

    encrypted_path = path
    decrypted_path = None

    decrypted_info.set(
        f"File dipilih: {Path(path).name}"
    )

    decrypted_size.set(
        "Ukuran hasil: -"
    )

    decryption_time.set(
        "Waktu dekripsi: -"
    )

    label_status.config(
        text="Status: File enkripsi berhasil dipilih"
    )


# ==========================================
# GUI DEKRIPSI AUDIO + DURASI
# ==========================================

def decrypt_gui():

    global decrypted_path

    if private_key is None:

        messagebox.showwarning(
            "Peringatan",
            "Generate key terlebih dahulu!"
        )

        return

    if encrypted_path is None:

        messagebox.showwarning(
            "Peringatan",
            "Pilih file enkripsi terlebih dahulu!"
        )

        return

    # Menentukan nama dan ekstensi audio asli
    name = Path(
        encrypted_path
    ).name.removesuffix(".enc")

    ext = Path(name).suffix.lower()

    if ext and ext not in AUDIO_EXTENSIONS:

        messagebox.showwarning(
            "Peringatan",
            "Format file enkripsi bukan audio yang didukung."
        )

        return

    if ext in AUDIO_EXTENSIONS:

        default_ext = ext

    elif original_path:

        default_ext = Path(original_path).suffix.lower()

    else:

        default_ext = ".mp3"

    output_path = filedialog.asksaveasfilename(
        parent=root,
        title="Simpan Hasil Dekripsi",
        initialfile=Path(name).stem + "_hasil" + default_ext,
        defaultextension=default_ext,
        filetypes=AUDIO_TYPES
    )

    if not output_path:
        return

    start_time = None
    duration = None

    try:

        output_ext = Path(
            output_path
        ).suffix.lower()

        if output_ext not in AUDIO_EXTENSIONS:

            raise ValueError(
                "Gunakan format MP3, WAV, atau OGG"
            )

        if ext in AUDIO_EXTENSIONS and output_ext != ext:

            raise ValueError(
                f"Gunakan ekstensi audio asli: {ext}"
            )

        # Mencegah audio asli tertimpa
        if original_path and os.path.exists(original_path):

            check_paths(
                original_path,
                output_path
            )

        stop_audio()

        decrypted_path = None

        decrypted_info.set(
            "Belum ada hasil dekripsi"
        )

        decrypted_size.set(
            "Ukuran: -"
        )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        # Mulai menghitung durasi
        start_time = activity_log.start_timer()

        decrypt_audio(
            encrypted_path,
            output_path,
            private_key
        )

        # Menghitung durasi dekripsi
        duration = activity_log.end_timer(start_time)

        # Memeriksa apakah hasil dapat dimuat
        initialize_audio()

        pygame.mixer.music.load(output_path)
        pygame.mixer.music.unload()

        decrypted_path = output_path

        file_size = os.path.getsize(
            output_path
        ) / 1024

        decrypted_info.set(
            Path(output_path).name
        )

        decrypted_size.set(
            f"Ukuran: {file_size:.2f} KiB"
        )

        decryption_time.set(
            f"Waktu dekripsi: {duration:.6f} detik"
        )

        label_status.config(
            text=f"Status: Dekripsi audio berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Dekripsi Audio",
            description=(
                f"{Path(encrypted_path).name} | "
                f"Hasil: {file_size:.2f} KiB"
            ),
            duration=duration,
            status="Berhasil"
        )

        messagebox.showinfo(
            "Berhasil",
            f"Audio berhasil didekripsi!\n\n"
            f"Nama file: {Path(output_path).name}\n"
            f"Ukuran hasil: {file_size:.2f} KiB\n"
            f"Waktu proses: {duration:.6f} detik"
        )

    except (ValueError, OSError, OverflowError, pygame.error) as error:

        if duration is None and start_time is not None:

            duration = activity_log.end_timer(
                start_time
            )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        activity_log.add_log(
            activity="Dekripsi Audio",
            description="Dekripsi atau validasi audio gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Dekripsi atau validasi audio gagal"
        )

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# RESET AUDIO
# ==========================================

def reset_gui():

    global original_path
    global encrypted_path
    global decrypted_path

    stop_audio()

    original_path = None
    encrypted_path = None
    decrypted_path = None

    original_info.set(
        "Belum ada audio"
    )

    decrypted_info.set(
        "Belum ada hasil dekripsi"
    )

    original_size.set(
        "Ukuran: -"
    )

    decrypted_size.set(
        "Ukuran: -"
    )

    encryption_time.set(
        "Waktu enkripsi: -"
    )

    decryption_time.set(
        "Waktu dekripsi: -"
    )

    label_status.config(
        text="Status: Audio berhasil direset"
    )


# ==========================================
# GUI UTAMA TAB RSA AUDIO
# ==========================================

def build_tab(parent, main_root, status):

    global root
    global label_status

    global original_info
    global decrypted_info

    global original_size
    global decrypted_size

    global encryption_time
    global decryption_time

    root = main_root
    label_status = status

    original_info = tk.StringVar(
        master=parent,
        value="Belum ada audio"
    )

    decrypted_info = tk.StringVar(
        master=parent,
        value="Belum ada hasil dekripsi"
    )

    original_size = tk.StringVar(
        master=parent,
        value="Ukuran: -"
    )

    decrypted_size = tk.StringVar(
        master=parent,
        value="Ukuran: -"
    )

    encryption_time = tk.StringVar(
        master=parent,
        value="Waktu enkripsi: -"
    )

    decryption_time = tk.StringVar(
        master=parent,
        value="Waktu dekripsi: -"
    )


    # ======================================
    # TOMBOL RESET
    # ======================================

    tk.Button(
        parent,
        text="Reset",
        command=reset_gui,
        bg=SECONDARY,
        fg="white",
        width=20
    ).pack(
        side="bottom",
        pady=8
    )


    # ======================================
    # CONTAINER UTAMA
    # ======================================

    frame_main = tk.LabelFrame(
        parent,
        text="2. Enkripsi dan Dekripsi Audio",
        font=("Arial", 11, "bold"),
        bg=BG,
        padx=10,
        pady=5
    )

    frame_main.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=5
    )

    frame_main.columnconfigure(
        0, weight=1
    )

    frame_main.columnconfigure(
        1, weight=1
    )


    # ======================================
    # BAGIAN AUDIO ASLI
    # ======================================

    frame_original = tk.Frame(
        frame_main,
        bg=BG
    )

    frame_original.grid(
        row=0,
        column=0,
        sticky="nsew",
        padx=10
    )

    audio_original = tk.LabelFrame(
        frame_original,
        text="Audio Asli",
        font=("Arial", 11, "bold"),
        bg="white",
        padx=10,
        pady=8
    )

    audio_original.pack(
        fill="x",
        pady=5
    )

    # Nama audio asli
    tk.Label(
        audio_original,
        textvariable=original_info,
        font=("Arial", 11),
        bg="white",
        wraplength=350
    ).pack(pady=4)

    # Ukuran audio asli
    tk.Label(
        audio_original,
        textvariable=original_size,
        font=("Arial", 10),
        bg="white",
        fg=SECONDARY
    ).pack(pady=2)

    # Tombol Play Audio Asli
    tk.Button(
        audio_original,
        text="Play Audio Asli",
        command=play_original,
        bg=PRIMARY,
        fg="white",
        width=20
    ).pack(pady=3)

    # Tombol Stop
    tk.Button(
        audio_original,
        text="Stop",
        command=stop_audio,
        bg=SECONDARY,
        fg="white",
        width=20
    ).pack(pady=3)

    # Tombol Pilih Audio
    tk.Button(
        frame_original,
        text="Pilih Audio",
        command=choose_audio_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=3)

    # Tombol Enkripsi
    tk.Button(
        frame_original,
        text="Enkripsi Audio",
        command=encrypt_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=3)

    # Durasi enkripsi
    tk.Label(
        frame_original,
        textvariable=encryption_time,
        font=("Arial", 10, "bold"),
        bg=BG,
        fg="#15803D"
    ).pack(pady=5)


    # ======================================
    # BAGIAN HASIL DEKRIPSI
    # ======================================

    frame_decrypted = tk.Frame(
        frame_main,
        bg=BG
    )

    frame_decrypted.grid(
        row=0,
        column=1,
        sticky="nsew",
        padx=10
    )

    audio_decrypted = tk.LabelFrame(
        frame_decrypted,
        text="Hasil Dekripsi",
        font=("Arial", 11, "bold"),
        bg="white",
        padx=10,
        pady=8
    )

    audio_decrypted.pack(
        fill="x",
        pady=5
    )

    # Nama hasil dekripsi
    tk.Label(
        audio_decrypted,
        textvariable=decrypted_info,
        font=("Arial", 11),
        bg="white",
        wraplength=350
    ).pack(pady=4)

    # Ukuran hasil dekripsi
    tk.Label(
        audio_decrypted,
        textvariable=decrypted_size,
        font=("Arial", 10),
        bg="white",
        fg=SECONDARY
    ).pack(pady=2)

    # Tombol Play Hasil Dekripsi
    tk.Button(
        audio_decrypted,
        text="Play Hasil Dekripsi",
        command=play_decrypted,
        bg=PRIMARY,
        fg="white",
        width=20
    ).pack(pady=3)

    # Tombol Stop
    tk.Button(
        audio_decrypted,
        text="Stop",
        command=stop_audio,
        bg=SECONDARY,
        fg="white",
        width=20
    ).pack(pady=3)

    # Tombol Pilih File Enkripsi
    tk.Button(
        frame_decrypted,
        text="Pilih File Enkripsi",
        command=choose_encrypted_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=3)

    # Tombol Dekripsi
    tk.Button(
        frame_decrypted,
        text="Dekripsi Audio",
        command=decrypt_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=3)

    # Durasi dekripsi
    tk.Label(
        frame_decrypted,
        textvariable=decryption_time,
        font=("Arial", 10, "bold"),
        bg=BG,
        fg="#15803D"
    ).pack(pady=5)


    # ======================================
    # INFORMASI FORMAT AUDIO
    # ======================================

    tk.Label(
        frame_main,
        text="Format audio: MP3, WAV, OGG | Maksimal 10 MB",
        font=("Arial", 9),
        bg=BG,
        fg=SECONDARY
    ).grid(
        row=1,
        column=0,
        columnspan=2,
        pady=10
    )
