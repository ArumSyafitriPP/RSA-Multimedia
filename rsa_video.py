
import tkinter as tk
from tkinter import messagebox, filedialog
from pathlib import Path
from math import gcd
from PIL import Image, ImageTk
import cv2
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

video_capture = None
video_job = None

BG = "#F0F4F8"
PRIMARY = "#18365C"
SECONDARY = "#64748B"

MAX_SIZE = 10_000_000

VIDEO_EXTENSIONS = {
    ".mp4", ".avi", ".mov", ".mkv"
}

VIDEO_TYPES = [
    ("File Video", "*.mp4 *.avi *.mov *.mkv"),
    ("MP4", "*.mp4"),
    ("AVI", "*.avi"),
    ("MOV", "*.mov"),
    ("MKV", "*.mkv")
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
# ENKRIPSI VIDEO RSA
# ==========================================

def encrypt_video(input_path, output_path, public_key):

    check_paths(input_path, output_path)

    e, n = public_key

    if n <= 255:

        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    if Path(input_path).suffix.lower() not in VIDEO_EXTENSIONS:

        raise ValueError(
            "Format video tidak didukung"
        )

    # Membaca video dalam bentuk biner
    with open(input_path, "rb") as file:

        data = file.read(MAX_SIZE + 1)

    if len(data) > MAX_SIZE:

        raise ValueError(
            "Ukuran video maksimal 10 MB"
        )

    if not data:

        raise ValueError(
            "File video kosong"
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
# DEKRIPSI VIDEO RSA
# ==========================================

def decrypt_video(input_path, output_path, private_key):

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

    # Menyimpan hasil dekripsi
    with open(output_path, "wb") as file:

        file.write(result)


# ==========================================
# MENAMPILKAN FRAME VIDEO
# ==========================================

def display_frame(frame, label):

    frame_rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    image = Image.fromarray(frame_rgb)

    image.thumbnail((320, 180))

    photo = ImageTk.PhotoImage(
        image,
        master=root
    )

    label.config(
        image=photo,
        text=""
    )

    label.image = photo


# ==========================================
# MENAMPILKAN PREVIEW VIDEO
# ==========================================

def show_preview(path, label):

    capture = cv2.VideoCapture(path)

    try:

        success, frame = capture.read()

        if not success:

            raise ValueError(
                "Video tidak dapat dibuka atau format tidak didukung"
            )

        display_frame(
            frame,
            label
        )

    finally:

        capture.release()


# ==========================================
# MENGHENTIKAN VIDEO
# ==========================================

def stop_video(update_status=True):

    global video_capture
    global video_job

    if video_job is not None:

        try:
            root.after_cancel(video_job)
        except tk.TclError:
            pass

        video_job = None

    if video_capture is not None:

        video_capture.release()
        video_capture = None

    if update_status:

        label_status.config(
            text="Status: Pemutaran video dihentikan"
        )


# ==========================================
# MEMUTAR VIDEO
# ==========================================

def play_video(path, label, description):

    global video_capture
    global video_job

    if not path:

        messagebox.showwarning(
            "Peringatan",
            "Belum ada file video yang dipilih!"
        )

        return

    if not os.path.exists(path):

        messagebox.showerror(
            "Error",
            "File video tidak ditemukan"
        )

        return

    stop_video(False)

    video_capture = cv2.VideoCapture(path)

    if not video_capture.isOpened():

        stop_video(False)

        messagebox.showerror(
            "Error",
            "Video tidak dapat diputar"
        )

        return

    fps = video_capture.get(cv2.CAP_PROP_FPS)

    if not (0 < fps < 1000):
        fps = 25

    delay = max(1, int(1000 / fps))

    label_status.config(
        text=f"Status: Memutar {description}"
    )

    def update_frame():

        global video_job

        video_job = None

        if video_capture is None:
            return

        success, frame = video_capture.read()

        if success:

            display_frame(
                frame,
                label
            )

            video_job = root.after(
                delay,
                update_frame
            )

        else:

            stop_video(False)

            label_status.config(
                text="Status: Pemutaran video selesai"
            )

    update_frame()


def play_original():

    play_video(
        original_path,
        label_original,
        "video asli"
    )


def play_decrypted():

    play_video(
        decrypted_path,
        label_decrypted,
        "video hasil dekripsi"
    )


# ==========================================
# MEMILIH VIDEO ASLI
# ==========================================

def choose_video_gui():

    global original_path
    global encrypted_path
    global decrypted_path

    path = filedialog.askopenfilename(
        parent=root,
        title="Pilih Video",
        filetypes=VIDEO_TYPES
    )

    if not path:
        return

    try:

        if Path(path).suffix.lower() not in VIDEO_EXTENSIONS:

            raise ValueError(
                "Gunakan video MP4, AVI, MOV, atau MKV"
            )

        if os.path.getsize(path) > MAX_SIZE:

            raise ValueError(
                "Ukuran video maksimal 10 MB"
            )

        if os.path.getsize(path) == 0:

            raise ValueError(
                "File video kosong"
            )

        stop_video(False)

        show_preview(
            path,
            label_original
        )

        original_path = path
        encrypted_path = None
        decrypted_path = None

        original_info.set(
            f"{Path(path).name} | "
            f"{os.path.getsize(path) / 1024:.2f} KiB"
        )

        decrypted_info.set(
            "Belum ada hasil dekripsi"
        )

        label_decrypted.config(
            image="",
            text="Hasil Dekripsi"
        )

        label_decrypted.image = None

        encryption_time.set(
            "Waktu enkripsi: -"
        )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        label_status.config(
            text="Status: Video berhasil dipilih"
        )

    except (ValueError, OSError, cv2.error) as error:

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# GUI ENKRIPSI VIDEO + DURASI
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
            "Pilih video terlebih dahulu!"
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

        stop_video(False)

        filename = Path(original_path).name

        file_size = os.path.getsize(
            original_path
        ) / 1024

        encrypted_path = None
        decrypted_path = None

        label_decrypted.config(
            image="",
            text="Hasil Dekripsi"
        )

        label_decrypted.image = None

        decrypted_info.set(
            "Belum ada hasil dekripsi"
        )

        encryption_time.set(
            "Waktu enkripsi: -"
        )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        # Mulai menghitung waktu enkripsi
        start_time = activity_log.start_timer()

        encrypt_video(
            original_path,
            output_path,
            public_key
        )

        # Menghitung durasi enkripsi
        duration = activity_log.end_timer(start_time)

        encrypted_path = output_path

        # Menampilkan waktu enkripsi
        encryption_time.set(
            f"Waktu enkripsi: {duration:.6f} detik"
        )

        label_status.config(
            text=f"Status: Enkripsi video berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Enkripsi Video",
            description=f"{filename} | {file_size:.2f} KiB",
            duration=duration,
            status="Berhasil"
        )

        messagebox.showinfo(
            "Berhasil",
            f"Video berhasil dienkripsi!\n\n"
            f"Nama file: {filename}\n"
            f"Ukuran: {file_size:.2f} KiB\n"
            f"Waktu proses: {duration:.6f} detik"
        )

    except (ValueError, OSError, OverflowError) as error:

        if duration is None and start_time is not None:

            duration = activity_log.end_timer(start_time)

        encryption_time.set(
            "Waktu enkripsi: -"
        )

        activity_log.add_log(
            activity="Enkripsi Video",
            description="Enkripsi video gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Enkripsi video gagal"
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

    name = Path(path).name[:-4]
    ext = Path(name).suffix.lower()

    if ext and ext not in VIDEO_EXTENSIONS:

        messagebox.showwarning(
            "Peringatan",
            "File tersebut bukan file enkripsi video"
        )

        return

    stop_video(False)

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
# GUI DEKRIPSI VIDEO + DURASI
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

    name = Path(encrypted_path).name[:-4]

    ext = Path(name).suffix.lower()

    if ext and ext not in VIDEO_EXTENSIONS:

        messagebox.showwarning(
            "Peringatan",
            "Format video tidak didukung"
        )

        return

    if ext in VIDEO_EXTENSIONS:

        default_ext = ext

    elif original_path:

        default_ext = Path(original_path).suffix.lower()

    else:

        default_ext = ".mp4"

    output_path = filedialog.asksaveasfilename(
        parent=root,
        title="Simpan Hasil Dekripsi",
        initialfile=Path(name).stem + "_hasil" + default_ext,
        defaultextension=default_ext,
        filetypes=VIDEO_TYPES
    )

    if not output_path:
        return

    start_time = None
    duration = None

    try:

        output_ext = Path(
            output_path
        ).suffix.lower()

        if output_ext not in VIDEO_EXTENSIONS:

            raise ValueError(
                "Gunakan ekstensi video yang sesuai"
            )

        if ext in VIDEO_EXTENSIONS and output_ext != ext:

            raise ValueError(
                f"Gunakan ekstensi video asli: {ext}"
            )

        # Mencegah video asli tertimpa
        if original_path and os.path.exists(original_path):

            check_paths(
                original_path,
                output_path
            )

        stop_video(False)

        decrypted_path = None

        label_decrypted.config(
            image="",
            text="Hasil Dekripsi"
        )

        label_decrypted.image = None

        decrypted_info.set(
            "Belum ada hasil dekripsi"
        )

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        # Mulai menghitung waktu dekripsi
        start_time = activity_log.start_timer()

        decrypt_video(
            encrypted_path,
            output_path,
            private_key
        )

        # Menghitung durasi dekripsi
        duration = activity_log.end_timer(start_time)

        # Menampilkan preview hasil dekripsi
        show_preview(
            output_path,
            label_decrypted
        )

        decrypted_path = output_path

        file_size = os.path.getsize(
            output_path
        ) / 1024

        decrypted_info.set(
            f"{Path(output_path).name} | "
            f"{file_size:.2f} KiB"
        )

        # Menampilkan waktu dekripsi
        decryption_time.set(
            f"Waktu dekripsi: {duration:.6f} detik"
        )

        label_status.config(
            text=f"Status: Dekripsi video berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Dekripsi Video",
            description=(
                f"{Path(encrypted_path).name} | "
                f"Hasil: {file_size:.2f} KiB"
            ),
            duration=duration,
            status="Berhasil"
        )

        messagebox.showinfo(
            "Berhasil",
            f"Video berhasil didekripsi!\n\n"
            f"Nama file: {Path(output_path).name}\n"
            f"Ukuran hasil: {file_size:.2f} KiB\n"
            f"Waktu proses: {duration:.6f} detik"
        )

    except (ValueError, OSError, OverflowError, cv2.error) as error:

        if duration is None and start_time is not None:

            duration = activity_log.end_timer(start_time)

        decryption_time.set(
            "Waktu dekripsi: -"
        )

        activity_log.add_log(
            activity="Dekripsi Video",
            description="Dekripsi atau validasi video gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Dekripsi atau validasi video gagal"
        )

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# RESET VIDEO
# ==========================================

def reset_gui():

    global original_path
    global encrypted_path
    global decrypted_path

    stop_video(False)

    original_path = None
    encrypted_path = None
    decrypted_path = None

    label_original.config(
        image="",
        text="Video Asli"
    )

    label_decrypted.config(
        image="",
        text="Hasil Dekripsi"
    )

    label_original.image = None
    label_decrypted.image = None

    original_info.set(
        "Belum ada video"
    )

    decrypted_info.set(
        "Belum ada hasil dekripsi"
    )

    encryption_time.set(
        "Waktu enkripsi: -"
    )

    decryption_time.set(
        "Waktu dekripsi: -"
    )

    label_status.config(
        text="Status: Video berhasil direset"
    )


# ==========================================
# GUI UTAMA TAB RSA VIDEO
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
        value="Belum ada video"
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
        pady=5
    )


    # ======================================
    # CONTAINER UTAMA
    # ======================================

    frame_main = tk.LabelFrame(
        parent,
        text="2. Enkripsi dan Dekripsi Video",
        font=("Arial", 11, "bold"),
        bg=BG,
        padx=10,
        pady=3
    )

    frame_main.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=3
    )

    frame_main.columnconfigure(
        0, weight=1
    )

    frame_main.columnconfigure(
        1, weight=1
    )


    # ======================================
    # BAGIAN VIDEO ASLI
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
        text="Video Asli",
        font=("Arial", 11, "bold"),
        bg=BG
    ).pack(pady=2)

    preview_original = tk.Frame(
        frame_original,
        width=320,
        height=180,
        bg="white",
        highlightbackground=SECONDARY,
        highlightthickness=1
    )

    preview_original.pack(pady=2)
    preview_original.pack_propagate(False)

    label_original = tk.Label(
        preview_original,
        text="Video Asli",
        bg="white"
    )

    label_original.pack(
        fill="both",
        expand=True
    )

    # Informasi video asli
    tk.Label(
        frame_original,
        textvariable=original_info,
        font=("Arial", 9),
        bg=BG,
        wraplength=380
    ).pack(pady=2)

    # Container tombol Play dan Stop
    control_original = tk.Frame(
        frame_original,
        bg=BG
    )

    control_original.pack(pady=2)

    tk.Button(
        control_original,
        text="Play Video Asli",
        command=play_original,
        bg=PRIMARY,
        fg="white",
        width=16
    ).pack(
        side="left",
        padx=3
    )

    tk.Button(
        control_original,
        text="Stop",
        command=stop_video,
        bg=SECONDARY,
        fg="white",
        width=10
    ).pack(
        side="left",
        padx=3
    )

    tk.Button(
        frame_original,
        text="Pilih Video",
        command=choose_video_gui,
        bg=PRIMARY,
        fg="white",
        width=25
    ).pack(pady=2)

    tk.Button(
        frame_original,
        text="Enkripsi Video",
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
    ).pack(pady=3)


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
    ).pack(pady=2)

    preview_decrypted = tk.Frame(
        frame_decrypted,
        width=320,
        height=180,
        bg="white",
        highlightbackground=SECONDARY,
        highlightthickness=1
    )

    preview_decrypted.pack(pady=2)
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

    # Informasi video hasil
    tk.Label(
        frame_decrypted,
        textvariable=decrypted_info,
        font=("Arial", 9),
        bg=BG,
        wraplength=380
    ).pack(pady=2)

    # Container tombol Play dan Stop
    control_decrypted = tk.Frame(
        frame_decrypted,
        bg=BG
    )

    control_decrypted.pack(pady=2)

    tk.Button(
        control_decrypted,
        text="Play Hasil Dekripsi",
        command=play_decrypted,
        bg=PRIMARY,
        fg="white",
        width=18
    ).pack(
        side="left",
        padx=3
    )

    tk.Button(
        control_decrypted,
        text="Stop",
        command=stop_video,
        bg=SECONDARY,
        fg="white",
        width=10
    ).pack(
        side="left",
        padx=3
    )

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
        text="Dekripsi Video",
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
    ).pack(pady=3)


    # ======================================
    # INFORMASI FORMAT VIDEO
    # ======================================

    tk.Label(
        frame_main,
        text="Format video: MP4, AVI, MOV, MKV | Maksimal 10 MB",
        font=("Arial", 9),
        bg=BG,
        fg=SECONDARY
    ).grid(
        row=1,
        column=0,
        columnspan=2,
        pady=3
    )


    # Menghentikan pemutaran saat tab dihancurkan
    def cleanup(event):

        if event.widget == parent:
            stop_video(False)

    parent.bind(
        "<Destroy>",
        cleanup,
        add="+"
    )
