import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
from math import gcd
import cv2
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


# Fungsi enkripsi video
def encrypt_video(input_path, output_path, public_key):
    e, n = public_key

    # Membaca file video dalam bentuk byte
    with open(input_path, "rb") as file:
        video_data = file.read(10_000_001)

    # Validasi ukuran maksimal 10 MB
    if len(video_data) > 10_000_000:
        raise ValueError("Ukuran video maksimal 10 MB")

    # Menentukan ukuran byte ciphertext
    byte_size = (n.bit_length() + 7) // 8

    # Proses enkripsi RSA
    encrypted_data = bytearray()

    for m in video_data:
        c = pow(m, e, n)
        encrypted_data.extend(c.to_bytes(byte_size, "big"))

    # Menyimpan hasil enkripsi
    with open(output_path, "wb") as file:
        file.write(encrypted_data)


# Fungsi dekripsi video
def decrypt_video(input_path, output_path, private_key):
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
video_path = ""
encrypted_path = ""
decrypted_path = ""

# Variabel pemutar video
cap = None
after_id = None
playing = False



# Tombol Pilih Video
def select_video():
    global video_path

    path = filedialog.askopenfilename(
        title="Pilih File Video",
        filetypes=[
            ("File Video", "*.mp4 *.avi *.mov *.mkv")
        ]
    )

    if path:
        try:
            if os.path.getsize(path) > 10_000_000:
                raise ValueError("Ukuran video maksimal 10 MB")

            show_preview(path, label_original)
            stop_video()

            video_path = path

            label_status.config(
                text="Status: Video berhasil dipilih"
            )

        except (ValueError, OSError, cv2.error) as error:
            messagebox.showerror("Error", str(error))


# Tombol Enkripsi Video
def encrypt_gui():
    global encrypted_path

    if public_key is None:
        messagebox.showwarning(
            "Peringatan", "Generate key terlebih dahulu!"
        )
        return

    if not video_path:
        messagebox.showwarning(
            "Peringatan", "Pilih video terlebih dahulu!"
        )
        return

    output_path = filedialog.asksaveasfilename(
        title="Simpan Hasil Enkripsi",
        initialfile=os.path.basename(video_path) + ".enc",
        defaultextension=".enc",
        filetypes=[("File Enkripsi", "*.enc")]
    )

    if output_path:
        try:
            if os.path.normcase(os.path.abspath(output_path)) == os.path.normcase(os.path.abspath(video_path)):
                raise ValueError("Jangan menimpa video asli")

            encrypt_video(
                video_path, output_path, public_key
            )

            encrypted_path = output_path

            label_status.config(
                text="Status: Enkripsi video berhasil"
            )

            messagebox.showinfo(
                "Berhasil", "Video berhasil dienkripsi!"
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


# Tombol Dekripsi Video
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

    original_name = os.path.splitext(encrypted_path)[0]
    extension = os.path.splitext(original_name)[1]

    if extension.lower() not in (".mp4", ".avi", ".mov", ".mkv"):
        extension = ".mp4"

    output_path = filedialog.asksaveasfilename(
        title="Simpan Hasil Dekripsi",
        initialfile="hasil_dekripsi_video" + extension,
        defaultextension=extension,
        filetypes=[
            ("MP4", "*.mp4"),
            ("AVI", "*.avi"),
            ("MOV", "*.mov"),
            ("MKV", "*.mkv")
        ]
    )

    if output_path:
        try:
            output_abs = os.path.normcase(os.path.abspath(output_path))

            for path in (encrypted_path, video_path):
                if path and output_abs == os.path.normcase(os.path.abspath(path)):
                    raise ValueError("Jangan menimpa file asli atau file enkripsi")

            stop_video()

            decrypt_video(
                encrypted_path, output_path, private_key
            )

            show_preview(output_path, label_decrypted)

            decrypted_path = output_path

            label_status.config(
                text="Status: Dekripsi video berhasil"
            )

            messagebox.showinfo(
                "Berhasil", "Video berhasil didekripsi!"
            )

        except (ValueError, OSError, cv2.error) as error:
            messagebox.showerror("Error", str(error))


# Menampilkan frame video
def display_frame(frame, label):
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    image = Image.fromarray(frame)
    image.thumbnail((280, 140))

    photo = ImageTk.PhotoImage(image)

    label.config(image=photo, text="")
    label.image = photo


# Menampilkan preview video
def show_preview(path, label):
    video = cv2.VideoCapture(path)

    try:
        ret, frame = video.read()

        if not ret:
            raise ValueError("Video tidak dapat dibaca")

        display_frame(frame, label)

    finally:
        video.release()


# Fungsi memutar video
def play_video(path, label):
    global cap, playing

    if not path:
        messagebox.showwarning(
            "Peringatan", "Belum ada file video!"
        )
        return

    stop_video()

    cap = cv2.VideoCapture(path)

    if not cap.isOpened():
        cap.release()
        cap = None

        messagebox.showerror(
            "Error", "Video tidak dapat diputar"
        )
        return

    playing = True

    label_status.config(
        text="Status: Sedang memutar " + os.path.basename(path)
    )

    update_video(label)


# Memperbarui frame video
def update_video(label):
    global cap, playing, after_id

    after_id = None

    if not playing or cap is None:
        return

    ret, frame = cap.read()

    if ret:
        display_frame(frame, label)

        fps = cap.get(cv2.CAP_PROP_FPS)

        if not (0 < fps <= 240):
            fps = 25

        delay = max(1, int(1000 / fps))

        after_id = root.after(
            delay, lambda: update_video(label)
        )

    else:
        stop_video()
        label_status.config(
            text="Status: Video selesai diputar"
        )


# Tombol Play Video Asli
def play_original():
    play_video(video_path, label_original)


# Tombol Play Hasil Dekripsi
def play_decrypted():
    play_video(decrypted_path, label_decrypted)


# Tombol Stop Video
def stop_video():
    global cap, playing, after_id

    playing = False

    if after_id is not None:
        root.after_cancel(after_id)
        after_id = None

    if cap is not None:
        cap.release()
        cap = None

    label_status.config(
        text="Status: Video dihentikan"
    )


# Tombol Reset
def reset_gui():
    global video_path, encrypted_path, decrypted_path

    stop_video()


    video_path = ""
    encrypted_path = ""
    decrypted_path = ""



    label_original.config(image="", text="Video Asli")
    label_original.image = None

    label_decrypted.config(image="", text="Hasil Dekripsi")
    label_decrypted.image = None

    label_status.config(text="Status: Siap digunakan")



# Memasang GUI modul pada tab aplikasi utama
def build_tab(parent, main_root, status):
    global root, label_status, label_original, label_decrypted
    root = main_root
    label_status = status
    # Bagian enkripsi dan dekripsi video
    frame_video = tk.LabelFrame(
        parent,
        text="2. Enkripsi dan Dekripsi Video",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8",
        padx=10,
        pady=3
    )
    frame_video.pack(fill="x", padx=12, pady=3)

    frame_video.columnconfigure(0, weight=1)
    frame_video.columnconfigure(1, weight=1)


    # Judul preview video
    tk.Label(
        frame_video,
        text="Video Asli",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8"
    ).grid(row=0, column=0, pady=3)

    tk.Label(
        frame_video,
        text="Hasil Dekripsi",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8"
    ).grid(row=0, column=1, pady=3)


    # Tempat preview video asli
    preview_original = tk.Frame(
        frame_video,
        width=300,
        height=150,
        bg="black",
        relief="solid",
        bd=1
    )
    preview_original.grid(row=1, column=0, padx=10)
    preview_original.pack_propagate(False)

    label_original = tk.Label(
        preview_original,
        text="Video Asli",
        bg="black",
        fg="white"
    )
    label_original.pack(fill="both", expand=True)


    # Tempat preview hasil dekripsi
    preview_decrypted = tk.Frame(
        frame_video,
        width=300,
        height=150,
        bg="black",
        relief="solid",
        bd=1
    )
    preview_decrypted.grid(row=1, column=1, padx=10)
    preview_decrypted.pack_propagate(False)

    label_decrypted = tk.Label(
        preview_decrypted,
        text="Hasil Dekripsi",
        bg="black",
        fg="white"
    )
    label_decrypted.pack(fill="both", expand=True)


    # Kontrol video asli
    control_original = tk.Frame(
        frame_video, bg="#F0F4F8"
    )
    control_original.grid(row=2, column=0, pady=3)

    tk.Button(
        control_original,
        text="Play",
        command=play_original,
        bg="#18365C",
        fg="white",
        width=10
    ).pack(side="left", padx=5)

    tk.Button(
        control_original,
        text="Stop",
        command=stop_video,
        bg="#64748B",
        fg="white",
        width=10
    ).pack(side="left", padx=5)


    # Kontrol video hasil dekripsi
    control_decrypted = tk.Frame(
        frame_video, bg="#F0F4F8"
    )
    control_decrypted.grid(row=2, column=1, pady=3)

    tk.Button(
        control_decrypted,
        text="Play",
        command=play_decrypted,
        bg="#18365C",
        fg="white",
        width=10
    ).pack(side="left", padx=5)

    tk.Button(
        control_decrypted,
        text="Stop",
        command=stop_video,
        bg="#64748B",
        fg="white",
        width=10
    ).pack(side="left", padx=5)


    # Tombol Pilih Video
    tk.Button(
        frame_video,
        text="Pilih Video",
        command=select_video,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=3, column=0, pady=3)


    # Tombol Pilih File Enkripsi
    tk.Button(
        frame_video,
        text="Pilih File Enkripsi",
        command=select_encrypted,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=3, column=1, pady=3)


    # Tombol Enkripsi Video
    tk.Button(
        frame_video,
        text="Enkripsi Video",
        command=encrypt_gui,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=4, column=0, pady=3)


    # Tombol Dekripsi Video
    tk.Button(
        frame_video,
        text="Dekripsi Video",
        command=decrypt_gui,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=4, column=1, pady=3)


    # Tombol Reset
    tk.Button(
        parent,
        text="Reset",
        command=reset_gui,
        bg="#64748B",
        fg="white",
        width=20
    ).pack(pady=3)



