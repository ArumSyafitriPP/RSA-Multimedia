
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
import time
import csv


# ==========================================
# KONFIGURASI TAMPILAN
# ==========================================

BG = "#F0F4F8"
PRIMARY = "#18365C"
SECONDARY = "#64748B"

activity_table = None
activity_data = []


# ==========================================
# MENGHITUNG WAKTU PROSES
# ==========================================

def start_timer():
    return time.perf_counter()


def end_timer(start_time):
    return time.perf_counter() - start_time


# ==========================================
# MENAMBAHKAN ACTIVITY LOG
# ==========================================

def add_log(activity, description, duration=None,
            status="Berhasil"):

    current_time = datetime.now().strftime(
        "%d/%m/%Y %H:%M:%S"
    )

    if duration is None:
        duration_text = "-"
    else:
        duration_text = f"{duration:.6f} detik"

    data = (
        current_time,
        activity,
        description,
        duration_text,
        status
    )

    activity_data.append(data)

    if activity_table is not None:

        tag = "success" if status == "Berhasil" else "failed"

        item = activity_table.insert(
            "",
            tk.END,
            values=data,
            tags=(tag,)
        )

        activity_table.see(item)


# ==========================================
# MENGHAPUS ACTIVITY LOG
# ==========================================

def clear_log():

    if not activity_data:

        messagebox.showinfo(
            "Informasi",
            "Belum ada riwayat aktivitas."
        )

        return

    confirm = messagebox.askyesno(
        "Konfirmasi",
        "Apakah Anda ingin menghapus seluruh activity log?"
    )

    if confirm:

        activity_data.clear()

        if activity_table is not None:

            for item in activity_table.get_children():
                activity_table.delete(item)


# ==========================================
# EXPORT ACTIVITY LOG
# ==========================================

def export_log():

    if not activity_data:

        messagebox.showwarning(
            "Peringatan",
            "Belum ada activity log untuk disimpan."
        )

        return

    file_path = filedialog.asksaveasfilename(
        title="Simpan Activity Log",
        defaultextension=".csv",
        initialfile="RSA_Activity_Log.csv",
        filetypes=[
            ("CSV File", "*.csv")
        ]
    )

    if not file_path:
        return

    try:

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Waktu",
                "Aktivitas",
                "Deskripsi",
                "Durasi Proses",
                "Status"
            ])

            writer.writerows(activity_data)

        messagebox.showinfo(
            "Berhasil",
            "Activity log berhasil disimpan."
        )

    except OSError as error:

        messagebox.showerror(
            "Error",
            str(error)
        )


# ==========================================
# GUI ACTIVITY LOG
# ==========================================

def build_tab(parent, main_root, status):

    global activity_table

    parent.configure(bg=BG)


    # ======================================
    # JUDUL HALAMAN
    # ======================================

    tk.Label(
        parent,
        text="RSA MULTIMEDIA ACTIVITY LOG",
        font=("Arial", 16, "bold"),
        bg=BG,
        fg=PRIMARY
    ).pack(pady=(12, 5))

    tk.Label(
        parent,
        text="Riwayat aktivitas dan waktu proses "
             "enkripsi serta dekripsi RSA",
        font=("Arial", 10),
        bg=BG
    ).pack(pady=(0, 10))


    # ======================================
    # CONTAINER TOMBOL
    # ======================================

    frame_button = tk.Frame(
        parent,
        bg=BG
    )

    frame_button.pack(
        side="bottom",
        fill="x",
        pady=10
    )

    # Container agar tombol berada di tengah
    button_center = tk.Frame(
        frame_button,
        bg=BG
    )

    button_center.pack()


    # Tombol Export Log
    tk.Button(
        button_center,
        text="Export Log",
        command=export_log,
        bg=PRIMARY,
        fg="white",
        font=("Arial", 10),
        width=20
    ).pack(
        side="left",
        padx=5
    )


    # Tombol Clear Log
    tk.Button(
        button_center,
        text="Clear Log",
        command=clear_log,
        bg=SECONDARY,
        fg="white",
        font=("Arial", 10),
        width=20
    ).pack(
        side="left",
        padx=5
    )


    # ======================================
    # CONTAINER TABEL
    # ======================================

    frame_table = tk.Frame(
        parent,
        bg=BG
    )

    frame_table.pack(
        fill="both",
        expand=True,
        padx=15,
        pady=5
    )


    # ======================================
    # PENGATURAN STYLE TABEL
    # ======================================

    style = ttk.Style(main_root)

    style.configure(
        "Activity.Treeview",
        font=("Arial", 10),
        rowheight=28,
        background="white",
        fieldbackground="white"
    )

    style.configure(
        "Activity.Treeview.Heading",
        font=("Arial", 10, "bold"),
        background=PRIMARY,
        foreground="white"
    )

    style.map(
        "Activity.Treeview.Heading",
        background=[("active", PRIMARY)]
    )


    # ======================================
    # KOLOM ACTIVITY LOG
    # ======================================

    columns = (
        "waktu",
        "aktivitas",
        "deskripsi",
        "durasi",
        "status"
    )

    activity_table = ttk.Treeview(
        frame_table,
        columns=columns,
        show="headings",
        style="Activity.Treeview",
        height=5
    )


    # Judul setiap kolom
    activity_table.heading(
        "waktu",
        text="Waktu"
    )

    activity_table.heading(
        "aktivitas",
        text="Aktivitas"
    )

    activity_table.heading(
        "deskripsi",
        text="Deskripsi"
    )

    activity_table.heading(
        "durasi",
        text="Durasi Proses"
    )

    activity_table.heading(
        "status",
        text="Status"
    )


    # ======================================
    # LEBAR SETIAP KOLOM
    # ======================================

    activity_table.column(
        "waktu",
        width=155,
        minwidth=140,
        anchor="center"
    )

    activity_table.column(
        "aktivitas",
        width=140,
        minwidth=110,
        anchor="center"
    )

    activity_table.column(
        "deskripsi",
        width=300,
        minwidth=200,
        anchor="w"
    )

    activity_table.column(
        "durasi",
        width=130,
        minwidth=110,
        anchor="center"
    )

    activity_table.column(
        "status",
        width=90,
        minwidth=75,
        anchor="center"
    )


    # ======================================
    # WARNA STATUS AKTIVITAS
    # ======================================

    activity_table.tag_configure(
        "success",
        foreground="#15803D"
    )

    activity_table.tag_configure(
        "failed",
        foreground="#DC2626"
    )


    # ======================================
    # SCROLLBAR VERTIKAL
    # ======================================

    scrollbar_y = ttk.Scrollbar(
        frame_table,
        orient="vertical",
        command=activity_table.yview
    )

    activity_table.configure(
        yscrollcommand=scrollbar_y.set
    )


    # ======================================
    # SCROLLBAR HORIZONTAL
    # ======================================

    scrollbar_x = ttk.Scrollbar(
        frame_table,
        orient="horizontal",
        command=activity_table.xview
    )

    activity_table.configure(
        xscrollcommand=scrollbar_x.set
    )


    # ======================================
    # MENAMPILKAN TABEL
    # ======================================

    frame_table.rowconfigure(
        0,
        weight=1
    )

    frame_table.columnconfigure(
        0,
        weight=1
    )

    activity_table.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    scrollbar_y.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    scrollbar_x.grid(
        row=1,
        column=0,
        sticky="ew"
    )


    # ======================================
    # MENAMPILKAN RIWAYAT AKTIVITAS
    # ======================================

    for data in activity_data:

        tag = (
            "success"
            if data[4] == "Berhasil"
            else "failed"
        )

        activity_table.insert(
            "",
            tk.END,
            values=data,
            tags=(tag,)
        )
