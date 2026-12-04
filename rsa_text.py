
import tkinter as tk
from tkinter import messagebox, filedialog
from math import gcd
from pathlib import Path
import os


# ==========================================
# KONFIGURASI
# ==========================================

public_key = None
private_key = None

BG = "#F0F4F8"
PRIMARY = "#18365C"
SECONDARY = "#64748B"

# Maksimal ukuran dokumen 10 MB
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

    print("Nilai n   :", n)
    print("Nilai phi :", phi)
    print("Nilai d   :", d)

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
# FUNGSI TOMBOL TEKS MANUAL
# ==========================================

def encrypt_gui():

    if public_key is None:
        messagebox.showwarning(
            "Peringatan",
            "Generate key terlebih dahulu!"
        )
        return

    try:

        plaintext = text_plain.get("1.0", "end-1c")

        if not plaintext.strip():
            raise ValueError("Plaintext belum diisi")

        ciphertext = encrypt_text(
            plaintext,
            public_key
        )

        text_cipher.delete("1.0", tk.END)

        text_cipher.insert(
            tk.END,
            " ".join(map(str, ciphertext))
        )

        text_result.delete("1.0", tk.END)

        label_status.config(
            text="Status: Enkripsi teks berhasil"
        )

    except ValueError as error:
        messagebox.showerror("Error", str(error))


def decrypt_gui():

    if private_key is None:
        messagebox.showwarning(
            "Peringatan",
            "Generate key terlebih dahulu!"
        )
        return

    try:

        ciphertext = text_cipher.get("1.0", "end-1c")

        if not ciphertext.strip():
            raise ValueError("Ciphertext belum diisi")

        ciphertext = list(
            map(int, ciphertext.split())
        )

        hasil = decrypt_text(
            ciphertext,
            private_key
        )

        text_result.delete("1.0", tk.END)
        text_result.insert(tk.END, hasil)

        label_status.config(
            text="Status: Dekripsi teks berhasil"
        )

    except ValueError as error:
        messagebox.showerror("Error", str(error))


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

    # Validasi ukuran dokumen
    if len(data) > MAX_DOCUMENT:
        raise ValueError(
            "Ukuran dokumen maksimal 10 MB"
        )

    # Menghitung ukuran blok ciphertext
    size = (n.bit_length() + 7) // 8

    # Menghitung kemungkinan enkripsi setiap byte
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

    # Menyimpan kembali dokumen asli
    with open(target, "wb") as file:
        file.write(result)


# ==========================================
# GUI UPLOAD DOKUMEN
# ==========================================

def build_document_panel(parent):

    original = tk.StringVar(master=parent)
    encrypted = tk.StringVar(master=parent)
    restored = tk.StringVar(master=parent)


    # Memilih dokumen asli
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

            label_status.config(
                text="Status: Dokumen berhasil dipilih"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # Memilih file terenkripsi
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

            label_status.config(
                text="Status: File terenkripsi dipilih"
            )


    # Tombol enkripsi dokumen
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

        try:

            encrypt_document(
                original.get(),
                target,
                public_key
            )

            encrypted.set(target)
            restored.set("")

            label_status.config(
                text="Status: Enkripsi dokumen berhasil"
            )

            messagebox.showinfo(
                "Berhasil",
                "Dokumen berhasil dienkripsi!"
            )

        except (ValueError, OSError, OverflowError) as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # Tombol dekripsi dokumen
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

            decrypt_document(
                encrypted.get(),
                target,
                private_key
            )

            restored.set(target)

            label_status.config(
                text="Status: Dekripsi dokumen selesai"
            )

            messagebox.showinfo(
                "Selesai",
                "Proses dekripsi dokumen selesai!"
            )

        except (ValueError, OSError, OverflowError) as error:

            messagebox.showerror(
                "Error",
                str(error)
            )


    # Membuka hasil dekripsi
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


    # Reset dokumen
    def reset():

        original.set("")
        encrypted.set("")
        restored.set("")

        label_status.config(
            text="Status: Dokumen berhasil direset"
        )


    # Judul bagian dokumen
    tk.Label(
        parent,
        text="RSA Document Encryption & Decryption",
        font=("Arial", 13, "bold"),
        bg=BG
    ).pack(pady=5)

    tk.Label(
        parent,
        text="PDF, Word, Excel, TXT, CSV | Maksimal 10 MB",
        font=("Arial", 10),
        bg=BG
    ).pack(pady=3)


    # Membuat bagian input dan tombol dokumen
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
            pady=3
        )

        frame.pack(
            fill="x",
            padx=12,
            pady=3
        )

        tk.Entry(
            frame,
            textvariable=var,
            state="readonly",
            font=("Arial", 10)
        ).pack(
            fill="x",
            pady=3
        )

        buttons = tk.Frame(
            frame,
            bg=BG
        )

        buttons.pack(pady=3)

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


    # Tombol reset teks manual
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
