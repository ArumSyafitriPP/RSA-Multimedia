import tkinter as tk
from tkinter import messagebox, filedialog
from PIL import Image, ImageTk
from math import gcd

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


# Fungsi enkripsi gambar
def encrypt_image(input_path, output_path, public_key):
    e, n = public_key

    # Membaca file gambar dalam bentuk byte
    with open(input_path, "rb") as file:
        image_data = file.read(10_000_001)

    # Validasi ukuran maksimal 10 MB
    if len(image_data) > 10_000_000:
        raise ValueError("Ukuran gambar maksimal 10 MB")

    # Menentukan ukuran byte ciphertext
    byte_size = (n.bit_length() + 7) // 8

    # Proses enkripsi RSA
    encrypted_data = bytearray()

    for m in image_data:
        c = pow(m, e, n)
        encrypted_data.extend(c.to_bytes(byte_size, "big"))

    # Menyimpan hasil enkripsi
    with open(output_path, "wb") as file:
        file.write(encrypted_data)


# Fungsi dekripsi gambar
def decrypt_image(input_path, output_path, private_key):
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
image_path = ""
encrypted_path = ""



# Menampilkan preview gambar
def show_image(path, label):
    with Image.open(path) as img:
        img.thumbnail((250, 150))
        photo = ImageTk.PhotoImage(img)

    label.config(image=photo, text="")
    label.image = photo


# Tombol Pilih Gambar
def select_image():
    global image_path

    path = filedialog.askopenfilename(
        title="Pilih Gambar",
        filetypes=[
            ("File Gambar", "*.jpg *.jpeg *.png")
        ]
    )

    if path:
        try:
            import os

            if os.path.getsize(path) > 10_000_000:
                raise ValueError("Ukuran gambar maksimal 10 MB")

            show_image(path, label_original)
            image_path = path

            label_status.config(
                text="Status: Gambar berhasil dipilih"
            )

        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))


# Tombol Enkripsi Gambar
def encrypt_gui():
    global encrypted_path

    if public_key is None:
        messagebox.showwarning(
            "Peringatan", "Generate key terlebih dahulu!"
        )
        return

    if not image_path:
        messagebox.showwarning(
            "Peringatan", "Pilih gambar terlebih dahulu!"
        )
        return

    output_path = filedialog.asksaveasfilename(
        title="Simpan Hasil Enkripsi",
        defaultextension=".enc",
        filetypes=[("File Enkripsi", "*.enc")]
    )

    if output_path:
        try:
            import os

            if os.path.abspath(output_path) == os.path.abspath(image_path):
                raise ValueError("Jangan menimpa file gambar asli")

            encrypt_image(
                image_path, output_path, public_key
            )

            encrypted_path = output_path

            label_status.config(
                text="Status: Enkripsi gambar berhasil"
            )

            messagebox.showinfo(
                "Berhasil", "Gambar berhasil dienkripsi!"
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


# Tombol Dekripsi Gambar
def decrypt_gui():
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

    output_path = filedialog.asksaveasfilename(
        title="Simpan Hasil Dekripsi",
        defaultextension=".jpg",
        filetypes=[
            ("JPEG", "*.jpg"),
            ("PNG", "*.png")
        ]
    )

    if output_path:
        try:
            import os

            if os.path.abspath(output_path) == os.path.abspath(encrypted_path):
                raise ValueError("Jangan menimpa file enkripsi")

            if image_path and os.path.abspath(output_path) == os.path.abspath(image_path):
                raise ValueError("Jangan menimpa gambar asli")

            decrypt_image(
                encrypted_path, output_path, private_key
            )

            show_image(output_path, label_decrypted)

            label_status.config(
                text="Status: Dekripsi gambar berhasil"
            )

            messagebox.showinfo(
                "Berhasil", "Gambar berhasil didekripsi!"
            )

        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))


# Tombol Reset
def reset_gui():
    global image_path, encrypted_path

    image_path = ""
    encrypted_path = ""



    label_original.config(image="", text="Gambar Asli")
    label_original.image = None

    label_decrypted.config(image="", text="Hasil Dekripsi")
    label_decrypted.image = None

    label_status.config(text="Status: Siap digunakan")



# Memasang GUI modul pada tab aplikasi utama
def build_tab(parent, main_root, status):
    global root, label_status, label_original, label_decrypted
    root = main_root
    label_status = status
    # Bagian enkripsi dan dekripsi gambar
    frame_image = tk.LabelFrame(
        parent,
        text="2. Enkripsi dan Dekripsi Gambar",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8",
        padx=10,
        pady=3
    )
    frame_image.pack(fill="x", padx=12, pady=3)

    frame_image.columnconfigure(0, weight=1)
    frame_image.columnconfigure(1, weight=1)


    # Judul preview gambar
    tk.Label(
        frame_image,
        text="Gambar Asli",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8"
    ).grid(row=0, column=0, pady=3)

    tk.Label(
        frame_image,
        text="Hasil Dekripsi",
        font=("Arial", 11, "bold"),
        bg="#F0F4F8"
    ).grid(row=0, column=1, pady=3)


    # Tempat preview gambar asli
    preview_original = tk.Frame(
        frame_image,
        width=280,
        height=160,
        bg="white",
        relief="solid",
        bd=1
    )
    preview_original.grid(row=1, column=0, padx=10)
    preview_original.pack_propagate(False)

    label_original = tk.Label(
        preview_original,
        text="Gambar Asli",
        bg="white"
    )
    label_original.pack(fill="both", expand=True)


    # Tempat preview gambar hasil dekripsi
    preview_decrypted = tk.Frame(
        frame_image,
        width=280,
        height=160,
        bg="white",
        relief="solid",
        bd=1
    )
    preview_decrypted.grid(row=1, column=1, padx=10)
    preview_decrypted.pack_propagate(False)

    label_decrypted = tk.Label(
        preview_decrypted,
        text="Hasil Dekripsi",
        bg="white"
    )
    label_decrypted.pack(fill="both", expand=True)


    # Tombol Pilih Gambar
    tk.Button(
        frame_image,
        text="Pilih Gambar",
        command=select_image,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=2, column=0, pady=3)


    # Tombol Pilih File Enkripsi
    tk.Button(
        frame_image,
        text="Pilih File Enkripsi",
        command=select_encrypted,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=2, column=1, pady=3)


    # Tombol Enkripsi
    tk.Button(
        frame_image,
        text="Enkripsi Gambar",
        command=encrypt_gui,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=3, column=0, pady=3)


    # Tombol Dekripsi
    tk.Button(
        frame_image,
        text="Dekripsi Gambar",
        command=decrypt_gui,
        bg="#18365C",
        fg="white",
        width=25
    ).grid(row=3, column=1, pady=3)


    # Tombol Reset
    tk.Button(
        parent,
        text="Reset",
        command=reset_gui,
        bg="#64748B",
        fg="white",
        width=20
    ).pack(pady=3)



