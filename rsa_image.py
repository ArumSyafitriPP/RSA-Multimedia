
import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
from pathlib import Path
from math import gcd
import os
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

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".gif"
}

IMAGE_TYPES = [
    ("File Gambar", "*.jpg *.jpeg *.png *.bmp *.gif"),
    ("JPEG", "*.jpg *.jpeg"),
    ("PNG", "*.png"),
    ("BMP", "*.bmp"),
    ("GIF", "*.gif")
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
        raise ValueError("p dan q harus bilangan prima")

    if p == q:
        raise ValueError("p dan q harus berbeda")

    n = p * q
    phi = (p - 1) * (q - 1)

    if not (1 < e < phi) or gcd(e, phi) != 1:
        raise ValueError("Nilai e tidak valid")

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
# ENKRIPSI GAMBAR RSA
# ==========================================

def encrypt_image(input_path, output_path, public_key):

    check_paths(input_path, output_path)

    e, n = public_key

    if n <= 255:
        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    # Membaca gambar sebagai data biner
    with open(input_path, "rb") as file:
        data = file.read(MAX_SIZE + 1)

    if len(data) > MAX_SIZE:
        raise ValueError(
            "Ukuran gambar maksimal 10 MB"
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
# DEKRIPSI GAMBAR RSA
# ==========================================

def decrypt_image(input_path, output_path, private_key):

    check_paths(input_path, output_path)

    d, n = private_key

    if n <= 255:
        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    byte_size = (n.bit_length() + 7) // 8

    length = os.path.getsize(input_path)

    if length % byte_size or length // byte_size > MAX_SIZE:

        raise ValueError(
            "Ukuran atau format file enkripsi tidak valid"
        )

    result = bytearray()
    cache = {}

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

    # Memastikan hasil dekripsi merupakan gambar
    from io import BytesIO

    with Image.open(BytesIO(result)) as image:

        image_format = image.format
        image.verify()

    # Memastikan ekstensi sesuai dengan format asli
    expected_formats = {
        ".jpg": "JPEG",
        ".jpeg": "JPEG",
        ".png": "PNG",
        ".bmp": "BMP",
        ".gif": "GIF"
    }

    extension = Path(output_path).suffix.lower()

    if expected_formats.get(extension) != image_format:
        raise ValueError(
            f"Format gambar hasil dekripsi adalah {image_format}. "
            "Gunakan ekstensi file yang sesuai."
        )

    # Menyimpan hasil dekripsi
    with open(output_path, "wb") as file:
        file.write(result)


# ==========================================
# MENAMPILKAN PREVIEW GAMBAR
# ==========================================

def show_image(path, label):

    with Image.open(path) as image:

        image.thumbnail((300, 170))

        photo = ImageTk.PhotoImage(
            image.copy(),
            master=root
        )

    label.config(
        image=photo,
        text=""
    )

    label.image = photo


# ==========================================
# MEMILIH GAMBAR ASLI
# ==========================================

def choose_image_gui():

    global original_path
    global encrypted_path
    global decrypted_path

    path = filedialog.askopenfilename(
        parent=root,
        title="Pilih Gambar",
        filetypes=IMAGE_TYPES
    )

    if not path:
        return

    try:

        if Path(path).suffix.lower() not in IMAGE_EXTENSIONS:
            raise ValueError(
                "Format gambar tidak didukung"
            )

        if os.path.getsize(path) > MAX_SIZE:
            raise ValueError(
                "Ukuran gambar maksimal 10 MB"
            )

        show_image(path, label_original)

        original_path = path
        encrypted_path = None
        decrypted_path = None

        label_decrypted.config(
            image="",
            text="Hasil Dekripsi"
        )

        label_decrypted.image = None

        encryption_time.set("Waktu enkripsi: -")
        decryption_time.set("Waktu dekripsi: -")

        original_info.set(
            f"{Path(path).name} | "
            f"{os.path.getsize(path) / 1024:.2f} KiB"
        )

        decrypted_info.set("Belum ada hasil dekripsi")

        label_status.config(
            text="Status: Gambar berhasil dipilih"
        )

    except (ValueError, OSError) as error:

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# GUI ENKRIPSI GAMBAR + DURASI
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
            "Pilih gambar terlebih dahulu!"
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

        filename = Path(original_path).name

        file_size = os.path.getsize(
            original_path
        ) / 1024

        # Menghapus tampilan hasil sebelumnya
        decrypted_path = None

        label_decrypted.config(
            image="",
            text="Hasil Dekripsi"
        )

        label_decrypted.image = None

        decrypted_info.set("Belum ada hasil dekripsi")

        encryption_time.set("Waktu enkripsi: -")
        decryption_time.set("Waktu dekripsi: -")

        # Mulai menghitung waktu
        start_time = activity_log.start_timer()

        encrypt_image(
            original_path,
            output_path,
            public_key
        )

        # Menghitung durasi enkripsi
        duration = activity_log.end_timer(start_time)

        encrypted_path = output_path

        # Menampilkan durasi pada GUI
        encryption_time.set(
            f"Waktu enkripsi: {duration:.6f} detik"
        )

        label_status.config(
            text=f"Status: Enkripsi gambar berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Enkripsi Image",
            description=f"{filename} | {file_size:.2f} KiB",
            duration=duration,
            status="Berhasil"
        )

        messagebox.showinfo(
            "Berhasil",
            f"Gambar berhasil dienkripsi!\n\n"
            f"Nama file: {filename}\n"
            f"Ukuran: {file_size:.2f} KiB\n"
            f"Waktu proses: {duration:.6f} detik"
        )

    except (ValueError, OSError, OverflowError) as error:

        if duration is None and start_time is not None:
            duration = activity_log.end_timer(start_time)

        encryption_time.set("Waktu enkripsi: -")

        activity_log.add_log(
            activity="Enkripsi Image",
            description="Enkripsi gambar gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Enkripsi gambar gagal"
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

    encrypted_path = path
    decrypted_path = None

    label_decrypted.config(
        image="",
        text="Hasil Dekripsi"
    )

    label_decrypted.image = None

    decrypted_info.set(
        f"File dipilih: {Path(path).name}"
    )

    decryption_time.set(
        "Waktu dekripsi: -"
    )

    label_status.config(
        text="Status: File enkripsi berhasil dipilih"
    )


# ==========================================
# GUI DEKRIPSI GAMBAR + DURASI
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

    # Menentukan nama dan ekstensi hasil
    name = Path(
        encrypted_path
    ).name.removesuffix(".enc")

    ext = Path(name).suffix.lower()

    if ext not in IMAGE_EXTENSIONS:

        if original_path:
            ext = Path(original_path).suffix.lower()
        else:
            ext = ".jpg"

    output_path = filedialog.asksaveasfilename(
        parent=root,
        title="Simpan Hasil Dekripsi",
        initialfile=Path(name).stem + "_hasil" + ext,
        defaultextension=ext,
        filetypes=IMAGE_TYPES
    )

    if not output_path:
        return

    start_time = None
    duration = None

    try:

        if Path(output_path).suffix.lower() not in IMAGE_EXTENSIONS:

            raise ValueError(
                "Gunakan ekstensi gambar yang sesuai"
            )

        # Mencegah gambar asli tertimpa
        if original_path and os.path.exists(original_path):

            check_paths(
                original_path,
                output_path
            )

        decrypted_path = None

        label_decrypted.config(
            image="",
            text="Hasil Dekripsi"
        )

        label_decrypted.image = None

        decryption_time.set("Waktu dekripsi: -")
        decrypted_info.set("Belum ada hasil dekripsi")

        # Mulai menghitung waktu dekripsi
        start_time = activity_log.start_timer()

        decrypt_image(
            encrypted_path,
            output_path,
            private_key
        )

        # Menghitung durasi dekripsi
        duration = activity_log.end_timer(start_time)

        # Menampilkan gambar hasil dekripsi
        show_image(
            output_path,
            label_decrypted
        )

        decrypted_path = output_path

        file_size = os.path.getsize(
            output_path
        ) / 1024

        # Informasi file hasil
        decrypted_info.set(
            f"{Path(output_path).name} | "
            f"{file_size:.2f} KiB"
        )

        # Menampilkan durasi pada GUI
        decryption_time.set(
            f"Waktu dekripsi: {duration:.6f} detik"
        )

        label_status.config(
            text=f"Status: Dekripsi gambar berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Dekripsi Image",
            description=(
                f"{Path(encrypted_path).name} | "
                f"Hasil: {file_size:.2f} KiB"
            ),
            duration=duration,
            status="Berhasil"
        )

        messagebox.showinfo(
            "Berhasil",
            f"Gambar berhasil didekripsi!\n\n"
            f"Nama file: {Path(output_path).name}\n"
            f"Ukuran hasil: {file_size:.2f} KiB\n"
            f"Waktu proses: {duration:.6f} detik"
        )

    except (ValueError, OSError, OverflowError) as error:

        if duration is None and start_time is not None:
            duration = activity_log.end_timer(start_time)

        decryption_time.set("Waktu dekripsi: -")

        activity_log.add_log(
            activity="Dekripsi Image",
            description="Dekripsi gambar gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Dekripsi gambar gagal"
        )

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# RESET GAMBAR
# ==========================================

def reset_gui():

    global original_path
    global encrypted_path
    global decrypted_path

    original_path = None
    encrypted_path = None
    decrypted_path = None

    label_original.config(
        image="",
        text="Gambar Asli"
    )

    label_decrypted.config(
        image="",
        text="Hasil Dekripsi"
    )

    label_original.image = None
    label_decrypted.image = None

    original_info.set("Belum ada gambar")
    decrypted_info.set("Belum ada hasil dekripsi")

    encryption_time.set("Waktu enkripsi: -")
    decryption_time.set("Waktu dekripsi: -")

    label_status.config(
        text="Status: Gambar berhasil direset"
    )


# ==========================================
# GUI UTAMA TAB RSA IMAGE
# ==========================================

def build_tab(parent, main_root, status):

    global root
    global label_status
    global label_original
    global label_decrypted
    global original_info
    global decrypted_info
    global encryption_time
    global decryption_time

    root = main_root
    label_status = status

    original_info = tk.StringVar(
        master=parent,
        value="Belum ada gambar"
    )

    decrypted_info = tk.StringVar(
        master=parent,
        value="Belum ada hasil dekripsi"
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
    # CONTAINER TOMBOL RESET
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
        text="2. Enkripsi dan Dekripsi Gambar",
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
        0,
        weight=1
    )

    frame_main.columnconfigure(
        1,
        weight=1
    )


    # ======================================
    # BAGIAN GAMBAR ASLI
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

    tk.Label(
        frame_original,
        text="Gambar Asli",
        font=("Arial", 11, "bold"),
        bg=BG
    ).pack(pady=3)

    # Container preview gambar
    preview_original = tk.Frame(
        frame_original,
        width=300,
        height=170,
        bg="white",
        highlightbackground="#64748B",
        highlightthickness=1
    )

    preview_original.pack(pady=3)
    preview_original.pack_propagate(False)

    label_original = tk.Label(
        preview_original,
        text="Gambar Asli",
        bg="white"
    )

    label_original.pack(
        fill="both",
        expand=True
    )

    # Informasi gambar asli
    tk.Label(
        frame_original,
        textvariable=original_info,
        font=("Arial", 9),
        bg=BG,
        wraplength=350
    ).pack(pady=2)

    tk.Button(
        frame_original,
        text="Pilih Gambar",
        command=choose_image_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=2)

    tk.Button(
        frame_original,
        text="Enkripsi Gambar",
        command=encrypt_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=2)

    # Durasi enkripsi
    tk.Label(
        frame_original,
        textvariable=encryption_time,
        font=("Arial", 10, "bold"),
        bg=BG,
        fg="#15803D"
    ).pack(pady=4)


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

    tk.Label(
        frame_decrypted,
        text="Hasil Dekripsi",
        font=("Arial", 11, "bold"),
        bg=BG
    ).pack(pady=3)

    # Container preview hasil
    preview_decrypted = tk.Frame(
        frame_decrypted,
        width=300,
        height=170,
        bg="white",
        highlightbackground="#64748B",
        highlightthickness=1
    )

    preview_decrypted.pack(pady=3)
    preview_decrypted.pack_propagate(False)

    label_decrypted = tk.Label(
        preview_decrypted,
        text="Hasil Dekripsi",
        bg="white"
    )

    label_decrypted.pack(
        fill="both",
        expand=True
    )

    # Informasi gambar hasil
    tk.Label(
        frame_decrypted,
        textvariable=decrypted_info,
        font=("Arial", 9),
        bg=BG,
        wraplength=350
    ).pack(pady=2)

    tk.Button(
        frame_decrypted,
        text="Pilih File Enkripsi",
        command=choose_encrypted_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=2)

    tk.Button(
        frame_decrypted,
        text="Dekripsi Gambar",
        command=decrypt_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=2)

    # Durasi dekripsi
    tk.Label(
        frame_decrypted,
        textvariable=decryption_time,
        font=("Arial", 10, "bold"),
        bg=BG,
        fg="#15803D"
    ).pack(pady=4)
