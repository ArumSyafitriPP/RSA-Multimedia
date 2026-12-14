
import tkinter as tk
from tkinter import messagebox, filedialog
from math import gcd
from pathlib import Path
import os
import activity_log


# ==========================================
# KONFIGURASI
# ==========================================

public_key = None
private_key = None

BG = "#F0F4F8"
PRIMARY = "#18365C"
SECONDARY = "#64748B"

MAX_DOCUMENT = 10_000_000

DOCUMENT_TYPES = [
    ("Dokumen", "*.pdf *.doc *.docx *.xls *.xlsx *.txt *.csv"),
    ("PDF", "*.pdf"),
    ("Word", "*.doc *.docx"),
    ("Excel", "*.xls *.xlsx"),
    ("Text", "*.txt"),
    ("CSV", "*.csv")
]

EXTENSIONS = {
    ".pdf", ".doc", ".docx",
    ".xls", ".xlsx", ".txt", ".csv"
}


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

    public_key = (e, n)
    private_key = (d, n)

    return public_key, private_key


# ==========================================
# ENKRIPSI DAN DEKRIPSI TEKS
# ==========================================

def encrypt_text(plaintext, public_key):

    e, n = public_key
    ciphertext = []

    for char in plaintext:

        m = ord(char)

        if m >= n:
            raise ValueError(
                "Nilai karakter harus lebih kecil dari n"
            )

        c = pow(m, e, n)
        ciphertext.append(c)

    return ciphertext


def decrypt_text(ciphertext, private_key):

    d, n = private_key
    plaintext = ""

    for c in ciphertext:

        if c < 0 or c >= n:
            raise ValueError("Ciphertext tidak valid")

        m = pow(c, d, n)
        plaintext += chr(m)

    return plaintext


# ==========================================
# GUI ENKRIPSI TEKS MANUAL
# ==========================================

def encrypt_gui():

    if public_key is None:

        messagebox.showwarning(
            "Peringatan",
            "Generate key terlebih dahulu!"
        )

        return

    start_time = None

    try:

        plaintext = text_plain.get("1.0", "end-1c")

        if not plaintext.strip():
            raise ValueError("Plaintext belum diisi")

        # Mulai menghitung waktu
        start_time = activity_log.start_timer()

        ciphertext = encrypt_text(
            plaintext,
            public_key
        )

        # Menghitung durasi enkripsi
        duration = activity_log.end_timer(start_time)

        text_cipher.delete("1.0", tk.END)

        text_cipher.insert(
            tk.END,
            " ".join(map(str, ciphertext))
        )

        text_result.delete("1.0", tk.END)

        # Menampilkan status
        label_status.config(
            text=f"Status: Enkripsi teks berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        # Mencatat Activity Log
        activity_log.add_log(
            activity="Enkripsi Text",
            description=f"Enkripsi {len(plaintext)} karakter berhasil",
            duration=duration,
            status="Berhasil"
        )

    except ValueError as error:

        duration = (
            activity_log.end_timer(start_time)
            if start_time is not None else None
        )

        activity_log.add_log(
            activity="Enkripsi Text",
            description="Enkripsi teks gagal",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Enkripsi teks gagal"
        )

        messagebox.showerror("Error", str(error))


# ==========================================
# GUI DEKRIPSI TEKS MANUAL
# ==========================================

def decrypt_gui():

    if private_key is None:

        messagebox.showwarning(
            "Peringatan",
            "Generate key terlebih dahulu!"
        )

        return

    start_time = None

    try:

        ciphertext = text_cipher.get("1.0", "end-1c")

        if not ciphertext.strip():
            raise ValueError("Ciphertext belum diisi")

        ciphertext = list(
            map(int, ciphertext.split())
        )

        # Mulai menghitung waktu
        start_time = activity_log.start_timer()

        hasil = decrypt_text(
            ciphertext,
            private_key
        )

        # Menghitung durasi dekripsi
        duration = activity_log.end_timer(start_time)

        text_result.delete("1.0", tk.END)
        text_result.insert(tk.END, hasil)

        label_status.config(
            text=f"Status: Dekripsi teks berhasil | "
                 f"Waktu proses: {duration:.6f} detik"
        )

        activity_log.add_log(
            activity="Dekripsi Text",
            description=f"Dekripsi {len(ciphertext)} blok berhasil",
            duration=duration,
            status="Berhasil"
        )

    except ValueError as error:

        duration = (
            activity_log.end_timer(start_time)
            if start_time is not None else None
        )

        activity_log.add_log(
            activity="Dekripsi Text",
            description="Dekripsi teks gagal atau input tidak valid",
            duration=duration,
            status="Gagal"
        )

        label_status.config(
            text="Status: Dekripsi teks gagal"
        )

        messagebox.showerror("Error", str(error))


# ==========================================
# RESET TEKS MANUAL
# ==========================================

def reset_gui():

    text_plain.delete("1.0", tk.END)
    text_cipher.delete("1.0", tk.END)
    text_result.delete("1.0", tk.END)

    label_status.config(
        text="Status: Teks berhasil direset"
    )


# ==========================================
# VALIDASI FILE DOKUMEN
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
# ENKRIPSI DOKUMEN RSA
# ==========================================

def encrypt_document(source, target, key):

    check_paths(source, target)

    e, n = key

    if n <= 255:

        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    # Membaca dokumen dalam bentuk biner
    with open(source, "rb") as file:

        data = file.read(MAX_DOCUMENT + 1)

    # Validasi ukuran file
    if len(data) > MAX_DOCUMENT:

        raise ValueError(
            "Ukuran dokumen maksimal 10 MB"
        )

    size = (n.bit_length() + 7) // 8

    # Membentuk blok ciphertext RSA
    blocks = [
        pow(m, e, n).to_bytes(size, "big")
        for m in range(256)
    ]

    # Menyimpan hasil enkripsi
    with open(target, "wb") as file:

        for i in range(0, len(data), 65536):

            file.write(
                b"".join(
                    blocks[m]
                    for m in data[i:i + 65536]
                )
            )


# ==========================================
# DEKRIPSI DOKUMEN RSA
# ==========================================

def decrypt_document(source, target, key):

    check_paths(source, target)

    d, n = key

    if n <= 255:

        raise ValueError(
            "Nilai n harus lebih besar dari 255"
        )

    size = (n.bit_length() + 7) // 8

    length = os.path.getsize(source)

    if length % size or length // size > MAX_DOCUMENT:

        raise ValueError(
            "Ukuran atau format file enkripsi tidak valid"
        )

    result = bytearray()
    cache = {}

    # Membaca file terenkripsi
    with open(source, "rb") as file:

        while chunk := file.read(size * 65536):

            if len(chunk) % size:

                raise ValueError(
                    "File enkripsi tidak lengkap"
                )

            for i in range(0, len(chunk), size):

                block = chunk[i:i + size]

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

            if len(result) > MAX_DOCUMENT:

                raise ValueError(
                    "Ukuran dokumen melebihi 10 MB"
                )

    # Menyimpan dokumen hasil dekripsi
    with open(target, "wb") as file:

        file.write(result)


# ==========================================
# GUI UPLOAD DOKUMEN
# ==========================================

def build_document_panel(parent):

    original = tk.StringVar(master=parent)
    encrypted = tk.StringVar(master=parent)
    restored = tk.StringVar(master=parent)

    encryption_time = tk.StringVar(
        master=parent,
        value="Waktu enkripsi: -"
    )

    decryption_time = tk.StringVar(
        master=parent,
        value="Waktu dekripsi: -"
    )


    # ======================================
    # MEMILIH DOKUMEN ASLI
    # ======================================

    def choose_original():

        path = filedialog.askopenfilename(
            parent=root,
            title="Pilih Dokumen",
            filetypes=DOCUMENT_TYPES
        )

        if not path:
            return

        try:

            if Path(path).suffix.lower() not in EXTENSIONS:

                raise ValueError(
                    "Format dokumen tidak didukung"
                )

            if os.path.getsize(path) > MAX_DOCUMENT:

                raise ValueError(
                    "Ukuran dokumen maksimal 10 MB"
                )

            original.set(path)
            encrypted.set("")
            restored.set("")

            encryption_time.set("Waktu enkripsi: -")
            decryption_time.set("Waktu dekripsi: -")

            label_status.config(
                text="Status: Dokumen berhasil dipilih"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ======================================
    # MEMILIH FILE TERENKRIPSI
    # ======================================

    def choose_encrypted():

        path = filedialog.askopenfilename(
            parent=root,
            title="Pilih File Terenkripsi",
            filetypes=[
                ("File RSA", "*.enc")
            ]
        )

        if path:

            encrypted.set(path)
            restored.set("")

            decryption_time.set("Waktu dekripsi: -")

            label_status.config(
                text="Status: File terenkripsi dipilih"
            )


    # ======================================
    # GUI ENKRIPSI DOKUMEN + DURASI
    # ======================================

    def encrypt():

        if public_key is None:

            messagebox.showwarning(
                "Peringatan",
                "Generate key terlebih dahulu!"
            )

            return

        if not original.get():

            messagebox.showwarning(
                "Peringatan",
                "Pilih dokumen terlebih dahulu!"
            )

            return

        target = filedialog.asksaveasfilename(
            parent=root,
            title="Simpan Hasil Enkripsi",
            defaultextension=".enc",
            initialfile=Path(original.get()).name + ".enc",
            filetypes=[
                ("File RSA", "*.enc")
            ]
        )

        if not target:
            return

        start_time = None

        try:

            if Path(target).suffix.lower() != ".enc":

                raise ValueError(
                    "File enkripsi harus menggunakan ekstensi .enc"
                )

            # Informasi dokumen
            filename = Path(original.get()).name

            file_size = os.path.getsize(
                original.get()
            ) / 1024

            restored.set("")
            encryption_time.set("Waktu enkripsi: -")
            decryption_time.set("Waktu dekripsi: -")

            # Mulai menghitung waktu enkripsi
            start_time = activity_log.start_timer()

            encrypt_document(
                original.get(),
                target,
                public_key
            )

            # Menghitung durasi enkripsi
            duration = activity_log.end_timer(start_time)

            encrypted.set(target)

            # Menampilkan durasi pada GUI
            encryption_time.set(
                f"Waktu enkripsi: {duration:.6f} detik"
            )

            # Menampilkan status proses
            label_status.config(
                text=f"Status: Enkripsi dokumen berhasil | "
                     f"Waktu proses: {duration:.6f} detik"
            )

            # Mencatat Activity Log
            activity_log.add_log(
                activity="Enkripsi Document",
                description=f"{filename} | {file_size:.2f} KB",
                duration=duration,
                status="Berhasil"
            )

            # Pesan keberhasilan
            messagebox.showinfo(
                "Berhasil",
                f"Dokumen berhasil dienkripsi!\n\n"
                f"Nama file: {filename}\n"
                f"Ukuran: {file_size:.2f} KB\n"
                f"Waktu proses: {duration:.6f} detik"
            )

        except (ValueError, OSError, OverflowError) as error:

            duration = (
                activity_log.end_timer(start_time)
                if start_time is not None else None
            )

            encryption_time.set("Waktu enkripsi: -")

            activity_log.add_log(
                activity="Enkripsi Document",
                description="Enkripsi dokumen gagal",
                duration=duration,
                status="Gagal"
            )

            label_status.config(
                text="Status: Enkripsi dokumen gagal"
            )

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ======================================
    # GUI DEKRIPSI DOKUMEN + DURASI
    # ======================================

    def decrypt():

        if private_key is None:

            messagebox.showwarning(
                "Peringatan",
                "Generate key terlebih dahulu!"
            )

            return

        if not encrypted.get():

            messagebox.showwarning(
                "Peringatan",
                "Pilih file terenkripsi terlebih dahulu!"
            )

            return

        name = Path(
            encrypted.get()
        ).name.removesuffix(".enc")

        ext = Path(name).suffix.lower()

        if ext not in EXTENSIONS:
            ext = ""

        target = filedialog.asksaveasfilename(
            parent=root,
            title="Simpan Hasil Dekripsi",
            initialfile=Path(name).stem + "_hasil" + ext,
            defaultextension=ext,
            filetypes=DOCUMENT_TYPES + [
                ("Semua file", "*.*")
            ]
        )

        if not target:
            return

        start_time = None

        try:

            if Path(target).suffix.lower() not in EXTENSIONS:

                raise ValueError(
                    "Gunakan ekstensi dokumen yang sesuai"
                )

            if ext and Path(target).suffix.lower() != ext:

                raise ValueError(
                    "Gunakan ekstensi dokumen asli: " + ext
                )

            # Mencegah dokumen asli tertimpa
            if original.get() and Path(original.get()).exists():

                check_paths(
                    original.get(),
                    target
                )

            filename = Path(encrypted.get()).name

            restored.set("")
            decryption_time.set("Waktu dekripsi: -")

            # Mulai menghitung waktu dekripsi
            start_time = activity_log.start_timer()

            decrypt_document(
                encrypted.get(),
                target,
                private_key
            )

            # Menghitung durasi dekripsi
            duration = activity_log.end_timer(start_time)

            restored.set(target)

            file_size = os.path.getsize(target) / 1024

            # Menampilkan durasi pada GUI
            decryption_time.set(
                f"Waktu dekripsi: {duration:.6f} detik"
            )

            # Menampilkan status proses
            label_status.config(
                text=f"Status: Dekripsi dokumen selesai | "
                     f"Waktu proses: {duration:.6f} detik"
            )

            # Mencatat Activity Log
            activity_log.add_log(
                activity="Dekripsi Document",
                description=f"{filename} | Hasil: {file_size:.2f} KB",
                duration=duration,
                status="Berhasil"
            )

            # Pesan keberhasilan
            messagebox.showinfo(
                "Selesai",
                f"Proses dekripsi dokumen selesai!\n\n"
                f"Nama file: {Path(target).name}\n"
                f"Ukuran hasil: {file_size:.2f} KB\n"
                f"Waktu proses: {duration:.6f} detik"
            )

        except (ValueError, OSError, OverflowError) as error:

            duration = (
                activity_log.end_timer(start_time)
                if start_time is not None else None
            )

            decryption_time.set("Waktu dekripsi: -")

            activity_log.add_log(
                activity="Dekripsi Document",
                description="Dekripsi dokumen gagal",
                duration=duration,
                status="Gagal"
            )

            label_status.config(
                text="Status: Dekripsi dokumen gagal"
            )

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ======================================
    # MEMBUKA HASIL DEKRIPSI
    # ======================================

    def open_result():

        if not restored.get():

            messagebox.showwarning(
                "Peringatan",
                "Dekripsi dokumen terlebih dahulu!"
            )

            return

        try:

            os.startfile(restored.get())

        except OSError as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # ======================================
    # RESET DOKUMEN
    # ======================================

    def reset():

        original.set("")
        encrypted.set("")
        restored.set("")

        encryption_time.set("Waktu enkripsi: -")
        decryption_time.set("Waktu dekripsi: -")

        label_status.config(
            text="Status: Dokumen berhasil direset"
        )


    # ======================================
    # TAMPILAN DOKUMEN
    # ======================================

    tk.Label(
        parent,
        text="RSA Document Encryption & Decryption",
        font=("Arial", 13, "bold"),
        bg=BG,
        fg=PRIMARY
    ).pack(pady=3)

    tk.Label(
        parent,
        text="PDF, Word, Excel, TXT, CSV | Maksimal 10 MB",
        font=("Arial", 10),
        bg=BG
    ).pack(pady=2)


    # Membuat bagian input dan tombol
    for title, var, actions in [

        (
            "1. Dokumen Asli",
            original,
            [
                ("Pilih Dokumen", choose_original),
                ("Enkripsi", encrypt)
            ]
        ),

        (
            "2. File Terenkripsi (.enc)",
            encrypted,
            [
                ("Pilih File Enkripsi", choose_encrypted),
                ("Dekripsi", decrypt)
            ]
        ),

        (
            "3. Hasil Dekripsi",
            restored,
            [
                ("Buka Hasil Dokumen", open_result),
                ("Reset", reset)
            ]
        )

    ]:

        frame = tk.LabelFrame(
            parent,
            text=title,
            font=("Arial", 10, "bold"),
            bg=BG,
            padx=8,
            pady=2
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=2
        )

        tk.Entry(
            frame,
            textvariable=var,
            state="readonly",
            font=("Arial", 10)
        ).pack(
            fill="x",
            pady=2
        )

        buttons = tk.Frame(
            frame,
            bg=BG
        )

        buttons.pack(pady=2)

        for caption, command in actions:

            tk.Button(
                buttons,
                text=caption,
                command=command,
                width=20,
                bg=SECONDARY if caption == "Reset" else PRIMARY,
                fg="white"
            ).pack(
                side="left",
                padx=4
            )


    # ======================================
    # INFORMASI DURASI PROSES
    # ======================================

    frame_duration = tk.LabelFrame(
        parent,
        text="Informasi Durasi Proses",
        font=("Arial", 10, "bold"),
        bg=BG,
        padx=8,
        pady=3
    )

    frame_duration.pack(
        fill="x",
        padx=12,
        pady=3
    )

    tk.Label(
        frame_duration,
        textvariable=encryption_time,
        font=("Arial", 10, "bold"),
        bg=BG,
        fg="#15803D"
    ).pack(
        side="left",
        expand=True,
        padx=10
    )

    tk.Label(
        frame_duration,
        textvariable=decryption_time,
        font=("Arial", 10, "bold"),
        bg=BG,
        fg="#15803D"
    ).pack(
        side="left",
        expand=True,
        padx=10
    )


# ==========================================
# GUI UTAMA TAB RSA TEXT
# ==========================================

def build_tab(parent, main_root, status):

    global root, label_status
    global text_plain, text_cipher, text_result

    root = main_root
    label_status = status


    # Pilihan jenis input
    mode = tk.StringVar(
        master=parent,
        value="manual"
    )

    pilihan = tk.Frame(
        parent,
        bg=BG
    )

    pilihan.pack(
        fill="x",
        padx=12,
        pady=4
    )


    # Halaman teks manual
    manual = tk.Frame(
        parent,
        bg=BG
    )


    # Halaman upload dokumen
    dokumen = tk.Frame(
        parent,
        bg=BG
    )


    # Mengganti jenis input
    def switch_mode():

        manual.pack_forget()
        dokumen.pack_forget()

        if mode.get() == "manual":

            manual.pack(
                fill="both",
                expand=True
            )

        else:

            dokumen.pack(
                fill="both",
                expand=True
            )


    # Radio button input teks manual
    tk.Radiobutton(
        pilihan,
        text="Input Teks Manual",
        variable=mode,
        value="manual",
        command=switch_mode,
        font=("Arial", 11),
        bg=BG
    ).pack(
        side="left",
        padx=8
    )


    # Radio button upload dokumen
    tk.Radiobutton(
        pilihan,
        text="Upload Dokumen",
        variable=mode,
        value="file",
        command=switch_mode,
        font=("Arial", 11),
        bg=BG
    ).pack(
        side="left",
        padx=8
    )


    # ======================================
    # TAMPILAN ENKRIPSI TEKS
    # ======================================

    frame_encrypt = tk.LabelFrame(
        manual,
        text="2. Enkripsi Teks",
        font=("Arial", 11, "bold"),
        bg=BG,
        padx=10,
        pady=3
    )

    frame_encrypt.pack(
        fill="x",
        padx=12,
        pady=3
    )

    tk.Label(
        frame_encrypt,
        text="Masukkan Plaintext:",
        bg=BG
    ).pack(anchor="w")

    text_plain = tk.Text(
        frame_encrypt,
        height=2,
        font=("Arial", 11)
    )

    text_plain.pack(
        fill="x",
        pady=3
    )

    tk.Button(
        frame_encrypt,
        text="Enkripsi",
        command=encrypt_gui,
        bg=PRIMARY,
        fg="white",
        width=20
    ).pack(pady=3)


    # ======================================
    # TAMPILAN DEKRIPSI TEKS
    # ======================================

    frame_decrypt = tk.LabelFrame(
        manual,
        text="3. Dekripsi Teks",
        font=("Arial", 11, "bold"),
        bg=BG,
        padx=10,
        pady=3
    )

    frame_decrypt.pack(
        fill="x",
        padx=12,
        pady=3
    )

    tk.Label(
        frame_decrypt,
        text="Ciphertext:",
        bg=BG
    ).pack(anchor="w")

    text_cipher = tk.Text(
        frame_decrypt,
        height=2,
        font=("Arial", 11)
    )

    text_cipher.pack(
        fill="x",
        pady=3
    )

    tk.Button(
        frame_decrypt,
        text="Dekripsi",
        command=decrypt_gui,
        bg=PRIMARY,
        fg="white",
        width=20
    ).pack(pady=3)

    tk.Label(
        frame_decrypt,
        text="Hasil Dekripsi:",
        bg=BG
    ).pack(anchor="w")

    text_result = tk.Text(
        frame_decrypt,
        height=2,
        font=("Arial", 11)
    )

    text_result.pack(
        fill="x",
        pady=3
    )


    # Tombol Reset teks manual
    tk.Button(
        manual,
        text="Reset",
        command=reset_gui,
        bg=SECONDARY,
        fg="white",
        width=20
    ).pack(pady=3)


    # Memasang tampilan dokumen
    build_document_panel(dokumen)

    # Menampilkan halaman awal
    switch_mode()
