
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

import os
import hashlib

import rsa_text
import activity_log

from ui.theme import Colors, Fonts

from ui.components import (
    PageHeader,
    Card,
    SectionTitle,
    PrimaryButton,
    SecondaryButton,
    SuccessButton,
    DurationLabel,
    StatusMessage,
    Divider
)


# ==========================================
# DOCUMENT CONFIGURATION
# ==========================================

MAX_SIZE = 10_000_000

DOCUMENT_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".txt",
    ".csv"
}

DOCUMENT_TYPES = [
    ("Documents", "*.pdf *.doc *.docx *.xls *.xlsx *.txt *.csv"),
    ("PDF Document", "*.pdf"),
    ("Word Document", "*.doc *.docx"),
    ("Excel Document", "*.xls *.xlsx"),
    ("Text Document", "*.txt"),
    ("CSV Document", "*.csv")
]


# ==========================================
# FILE INTEGRITY VERIFICATION
# ==========================================

def calculate_hash(path):

    sha256 = hashlib.sha256()

    with open(path, "rb") as file:

        while chunk := file.read(65536):

            sha256.update(chunk)

    return sha256.hexdigest()


def check_paths(source, target):

    if Path(source).resolve() == Path(target).resolve():

        raise ValueError(
            "Output file cannot overwrite the source file."
        )

    if os.path.exists(target):

        if os.path.samefile(source, target):

            raise ValueError(
                "Output file cannot overwrite the source file."
            )


# ==========================================
# DOCUMENT PAGE
# ==========================================

class DocumentPage(ctk.CTkScrollableFrame):

    def __init__(self, master, app):

        super().__init__(
            master,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.app = app

        self.original_path = None
        self.encrypted_path = None
        self.decrypted_path = None

        self.original_hash = None
        self.encrypted_hash = None
        self.original_extension = None

        self.columnconfigure(0, weight=1)

        self.build_page()


    # ======================================
    # BUILD PAGE
    # ======================================

    def build_page(self):

        PageHeader(
            self,
            title="Document Encryption",
            subtitle=(
                "Encrypt and restore document files "
                "using the RSA algorithm."
            )
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(24, 20)
        )


        # ==================================
        # KEY STATUS
        # ==================================

        key_card = Card(self)

        key_card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        self.key_status = StatusMessage(
            key_card,
            text="RSA Key Not Available"
        )

        self.key_status.pack(
            side="left",
            padx=20,
            pady=18
        )

        PrimaryButton(
            key_card,
            text="Manage Keys",
            width=130,
            command=lambda: self.app.show_page("keys")
        ).pack(
            side="right",
            padx=20,
            pady=12
        )


        # ==================================
        # MAIN WORKSPACE
        # ==================================

        workspace = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        workspace.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        workspace.columnconfigure(
            0, weight=1, uniform="documents"
        )

        workspace.columnconfigure(
            1, weight=1, uniform="documents"
        )


        # ==================================
        # ENCRYPTION CARD
        # ==================================

        encrypt_card = Card(workspace)

        encrypt_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        SectionTitle(
            encrypt_card,
            text="01. Encryption"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            encrypt_card,
            text="Select your original document.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # Original document information
        (
            self.original_name,
            self.original_details
        ) = self.create_file_panel(
            encrypt_card,
            icon_text="DOC",
            title="No Document Selected",
            description="PDF, Word, Excel, TXT or CSV"
        )


        SecondaryButton(
            encrypt_card,
            text="Choose Document",
            command=self.choose_document
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        PrimaryButton(
            encrypt_card,
            text="Encrypt Document",
            command=self.encrypt
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        Divider(encrypt_card).pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        ctk.CTkLabel(
            encrypt_card,
            text="Encrypted Output",
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x",
            padx=20
        )

        self.encrypted_output = ctk.CTkLabel(
            encrypt_card,
            text="No encrypted file",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350,
            justify="left",
            anchor="w"
        )

        self.encrypted_output.pack(
            fill="x",
            padx=20,
            pady=(6, 12)
        )

        self.encryption_time = DurationLabel(
            encrypt_card,
            prefix="Encryption time"
        )

        self.encryption_time.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # DECRYPTION CARD
        # ==================================

        decrypt_card = Card(workspace)

        decrypt_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(8, 0)
        )

        SectionTitle(
            decrypt_card,
            text="02. Decryption"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            decrypt_card,
            text="Restore your encrypted document.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        (
            self.encrypted_name,
            self.encrypted_details
        ) = self.create_file_panel(
            decrypt_card,
            icon_text="ENC",
            title="No Encrypted File",
            description="Select an RSA encrypted file"
        )

        SecondaryButton(
            decrypt_card,
            text="Choose Encrypted File",
            command=self.choose_encrypted
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        SuccessButton(
            decrypt_card,
            text="Decrypt Document",
            command=self.decrypt
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        Divider(decrypt_card).pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        ctk.CTkLabel(
            decrypt_card,
            text="Decrypted Output",
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x",
            padx=20
        )

        self.decrypted_output = ctk.CTkLabel(
            decrypt_card,
            text="No decrypted file",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350,
            justify="left",
            anchor="w"
        )

        self.decrypted_output.pack(
            fill="x",
            padx=20,
            pady=(6, 12)
        )

        self.decryption_time = DurationLabel(
            decrypt_card,
            prefix="Decryption time"
        )

        self.decryption_time.pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        self.open_button = SecondaryButton(
            decrypt_card,
            text="Open Document",
            command=self.open_document,
            state="disabled"
        )

        self.open_button.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # FILE INTEGRITY CARD
        # ==================================

        integrity_card = Card(self)

        integrity_card.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        SectionTitle(
            integrity_card,
            text="03. File Integrity"
        ).pack(
            fill="x",
            padx=20,
            pady=(16, 6)
        )

        ctk.CTkLabel(
            integrity_card,
            text=(
                "SHA-256 verification compares the original "
                "document with the decrypted result."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=700,
            justify="left",
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        self.integrity_status = StatusMessage(
            integrity_card,
            text="Waiting for verification."
        )

        self.integrity_status.pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # ==================================
        # SECURITY NOTICE
        # ==================================

        security_card = Card(
            self,
            fg_color=Colors.INFO_LIGHT,
            border_color="#BAE6FD"
        )

        security_card.grid(
            row=4,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        ctk.CTkLabel(
            security_card,
            text="Password Verification",
            font=Fonts.BODY_BOLD,
            text_color=Colors.INFO,
            anchor="w"
        ).pack(
            fill="x",
            padx=16,
            pady=(12, 4)
        )

        ctk.CTkLabel(
            security_card,
            text=(
                "Your session password is required before "
                "performing document decryption."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_SECONDARY,
            wraplength=700,
            justify="left",
            anchor="w"
        ).pack(
            fill="x",
            padx=16,
            pady=(0, 12)
        )


        # ==================================
        # FOOTER
        # ==================================

        footer = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        footer.grid(
            row=5,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24)
        )

        self.local_status = StatusMessage(
            footer,
            text="Supported documents | Maximum 10 MB"
        )

        self.local_status.pack(side="left")

        SecondaryButton(
            footer,
            text="Reset Workspace",
            width=150,
            command=self.reset
        ).pack(side="right")


    # ======================================
    # REUSABLE FILE INFORMATION PANEL
    # ======================================

    def create_file_panel(
        self,
        parent,
        icon_text,
        title,
        description
    ):

        panel = ctk.CTkFrame(
            parent,
            fg_color=Colors.SURFACE_HOVER,
            corner_radius=10,
            border_width=1,
            border_color=Colors.BORDER
        )

        panel.pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        ctk.CTkLabel(
            panel,
            text=icon_text,
            font=("Consolas", 28, "bold"),
            text_color=Colors.PRIMARY
        ).pack(
            pady=(24, 8)
        )

        name_label = ctk.CTkLabel(
            panel,
            text=title,
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            wraplength=300
        )

        name_label.pack(
            padx=12,
            pady=4
        )

        detail_label = ctk.CTkLabel(
            panel,
            text=description,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=300
        )

        detail_label.pack(
            padx=12,
            pady=(0, 24)
        )

        return name_label, detail_label


    # ======================================
    # FILE INFORMATION
    # ======================================

    def file_information(self, path):

        extension = Path(path).suffix.upper()

        size = os.path.getsize(path) / 1024

        return f"{extension} | {size:.2f} KiB"


    # ======================================
    # CLEAR DECRYPTED RESULT
    # ======================================

    def clear_result(self):

        self.decrypted_path = None

        self.decrypted_output.configure(
            text="No decrypted file"
        )

        self.open_button.configure(
            state="disabled"
        )

        self.decryption_time.reset()

        self.integrity_status.set_status(
            "Waiting for verification."
        )


    # ======================================
    # CLEAR ENCRYPTED RESULT
    # ======================================

    def clear_encrypted(self):

        self.encrypted_path = None
        self.original_hash = None
        self.encrypted_hash = None
        self.original_extension = None

        self.encrypted_output.configure(
            text="No encrypted file"
        )

        self.encrypted_name.configure(
            text="No Encrypted File"
        )

        self.encrypted_details.configure(
            text="Select an RSA encrypted file"
        )

        self.encryption_time.reset()

        self.clear_result()


    # ======================================
    # CHOOSE ORIGINAL DOCUMENT
    # ======================================

    def choose_document(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Document",
            filetypes=DOCUMENT_TYPES
        )

        if not path:
            return

        try:

            extension = Path(path).suffix.lower()

            if extension not in DOCUMENT_EXTENSIONS:

                raise ValueError(
                    "Unsupported document format."
                )

            size = os.path.getsize(path)

            if size > MAX_SIZE:

                raise ValueError(
                    "Document size must not exceed 10 MB."
                )

            if size == 0:

                raise ValueError(
                    "The document is empty."
                )

            self.clear_encrypted()

            self.original_path = path

            self.original_name.configure(
                text=Path(path).name
            )

            self.original_details.configure(
                text=self.file_information(path)
            )

            self.local_status.set_status(
                "Document selected successfully.",
                "success"
            )

            self.app.set_status(
                "Original document selected.",
                "success"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Invalid Document",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # CHOOSE ENCRYPTED FILE
    # ======================================

    def choose_encrypted(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Encrypted Document",
            filetypes=[
                ("RSA Encrypted File", "*.enc")
            ]
        )

        if not path:
            return

        try:

            if Path(path).suffix.lower() != ".enc":

                raise ValueError(
                    "Please choose an .enc file."
                )

            size = os.path.getsize(path)

            if size == 0:

                raise ValueError(
                    "Encrypted file is empty."
                )

            # Keep the original hash only if this is
            # the same ciphertext previously generated.
            same_cipher = False

            if self.encrypted_hash is not None:

                same_cipher = (
                    calculate_hash(path)
                    == self.encrypted_hash
                )

            if not same_cipher:

                self.original_hash = None
                self.encrypted_hash = None
                self.original_extension = None

                self.encryption_time.reset()

                self.encrypted_output.configure(
                    text="External encrypted file"
                )

            self.clear_result()

            self.encrypted_path = path

            self.encrypted_name.configure(
                text=Path(path).name
            )

            self.encrypted_details.configure(
                text=f"RSA Encrypted File | {size / 1024:.2f} KiB"
            )

            self.local_status.set_status(
                "Encrypted file selected.",
                "success"
            )

            self.app.set_status(
                "Encrypted document selected.",
                "success"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Invalid File",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # ENCRYPT DOCUMENT
    # ======================================

    def encrypt(self):

        if self.app.public_key is None:

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first."
            )

            return

        if self.original_path is None:

            messagebox.showwarning(
                "Document Required",
                "Choose a document first."
            )

            return

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Encrypted Document",
            initialfile=Path(self.original_path).name + ".enc",
            defaultextension=".enc",
            filetypes=[
                ("RSA Encrypted File", "*.enc")
            ]
        )

        if not output_path:
            return

        start_time = None
        duration = None

        try:

            if Path(output_path).suffix.lower() != ".enc":

                raise ValueError(
                    "Encrypted file must use .enc extension."
                )

            check_paths(
                self.original_path,
                output_path
            )

            size = os.path.getsize(
                self.original_path
            )

            if size == 0 or size > MAX_SIZE:

                raise ValueError(
                    "Invalid document size."
                )

            self.clear_encrypted()

            original_hash = calculate_hash(
                self.original_path
            )

            # Start encryption timer
            start_time = activity_log.start_timer()

            # Existing RSA document algorithm
            rsa_text.encrypt_document(
                self.original_path,
                output_path,
                self.app.public_key
            )

            duration = activity_log.end_timer(
                start_time
            )

            encrypted_hash = calculate_hash(
                output_path
            )

            self.original_hash = original_hash
            self.encrypted_hash = encrypted_hash

            self.original_extension = Path(
                self.original_path
            ).suffix.lower()

            self.encrypted_path = output_path

            self.encrypted_output.configure(
                text=Path(output_path).name
            )

            # Automatically transfer encrypted file
            self.encrypted_name.configure(
                text=Path(output_path).name
            )

            self.encrypted_details.configure(
                text=self.file_information(output_path)
            )

            self.encryption_time.set_duration(
                duration
            )

            activity_log.add_log(
                activity="Enkripsi Document",
                description=(
                    f"{Path(self.original_path).name} | "
                    f"{size / 1024:.2f} KiB"
                ),
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "Document encrypted successfully.",
                "success"
            )

            self.app.set_status(
                f"Document encrypted | {duration:.6f} s",
                "success"
            )

            messagebox.showinfo(
                "Encryption Complete",
                f"Document encrypted successfully.\n\n"
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s"
            )

        except (ValueError, OSError, OverflowError) as error:

            if duration is None and start_time is not None:

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Enkripsi Document",
                description="Document encryption failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Document encryption failed.",
                "error"
            )

            self.app.set_status(
                "Document encryption failed.",
                "error"
            )

            messagebox.showerror(
                "Encryption Failed",
                str(error)
            )


    # ======================================
    # DECRYPT DOCUMENT
    # ======================================

    def decrypt(self):

        if self.app.private_key is None:

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first."
            )

            return

        if self.encrypted_path is None:

            messagebox.showwarning(
                "Encrypted File Required",
                "Choose an encrypted file first."
            )

            return

        # Verify password before decryption
        key_page = self.app.pages["keys"]

        if not key_page.verify_password():

            self.local_status.set_status(
                "Decryption access not authorized.",
                "warning"
            )

            return

        name = Path(
            self.encrypted_path
        ).name[:-4]

        extension = (
            self.original_extension
            or Path(name).suffix.lower()
        )

        if extension not in DOCUMENT_EXTENSIONS:

            extension = ""

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Decrypted Document",
            initialfile=(
                Path(name).stem
                + "_restored"
                + extension
            ),
            defaultextension=extension,
            filetypes=DOCUMENT_TYPES
        )

        if not output_path:
            return

        start_time = None
        duration = None

        try:

            output_extension = Path(
                output_path
            ).suffix.lower()

            if output_extension not in DOCUMENT_EXTENSIONS:

                raise ValueError(
                    "Unsupported output document format."
                )

            if extension and output_extension != extension:

                raise ValueError(
                    f"Use the original file extension: {extension}"
                )

            # Protect encrypted file from overwrite
            check_paths(
                self.encrypted_path,
                output_path
            )

            # Protect the original document
            if self.original_path and os.path.exists(
                self.original_path
            ):

                check_paths(
                    self.original_path,
                    output_path
                )

            self.clear_result()

            # Confirm that the ciphertext is still the
            # one associated with the original hash.
            can_verify = (
                self.original_hash is not None
                and self.encrypted_hash is not None
                and calculate_hash(self.encrypted_path)
                == self.encrypted_hash
            )

            # Start decryption timer
            start_time = activity_log.start_timer()

            # Existing RSA document algorithm
            rsa_text.decrypt_document(
                self.encrypted_path,
                output_path,
                self.app.private_key
            )

            duration = activity_log.end_timer(
                start_time
            )

            # ==================================
            # SHA-256 VERIFICATION
            # ==================================

            if can_verify:

                restored_hash = calculate_hash(
                    output_path
                )

                if self.original_hash != restored_hash:

                    self.integrity_status.set_status(
                        "SHA-256 mismatch. Files are not identical.",
                        "error"
                    )

                    raise ValueError(
                        "File integrity verification failed. "
                        "The output file is not identical "
                        "to the original document."
                    )

                self.integrity_status.set_status(
                    "SHA-256 verified - Files are identical.",
                    "success"
                )

                integrity_result = "SHA-256 matched"

            else:

                self.integrity_status.set_status(
                    "Original file hash unavailable. "
                    "Integrity could not be verified.",
                    "warning"
                )

                integrity_result = "Integrity unverified"

            self.decrypted_path = output_path

            size = os.path.getsize(
                output_path
            ) / 1024

            self.decrypted_output.configure(
                text=(
                    f"{Path(output_path).name}\n"
                    f"{size:.2f} KiB"
                )
            )

            self.decryption_time.set_duration(
                duration
            )

            self.open_button.configure(
                state="normal"
            )

            activity_log.add_log(
                activity="Dekripsi Document",
                description=(
                    f"{Path(output_path).name} | "
                    f"{size:.2f} KiB | "
                    f"{integrity_result}"
                ),
                duration=duration,
                status="Berhasil"
            )

            if can_verify:

                self.local_status.set_status(
                    "Document decrypted and verified.",
                    "success"
                )

            else:

                self.local_status.set_status(
                    "Decryption completed. Integrity unverified.",
                    "warning"
                )

            self.app.set_status(
                f"Document decrypted | {duration:.6f} s",
                "success" if can_verify else "warning"
            )

            messagebox.showinfo(
                "Decryption Complete",
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s\n\n"
                f"{integrity_result}"
            )

        except (ValueError, OSError, OverflowError) as error:

            if duration is None and start_time is not None:

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Dekripsi Document",
                description=(
                    "Document decryption or "
                    "integrity verification failed"
                ),
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Document decryption failed.",
                "error"
            )

            self.app.set_status(
                "Document decryption failed.",
                "error"
            )

            messagebox.showerror(
                "Decryption Failed",
                str(error)
            )


    # ======================================
    # OPEN DECRYPTED DOCUMENT
    # ======================================

    def open_document(self):

        if self.decrypted_path is None:

            messagebox.showwarning(
                "Document Required",
                "Decrypt a document first."
            )

            return

        try:

            os.startfile(
                self.decrypted_path
            )

            self.app.set_status(
                "Decrypted document opened.",
                "success"
            )

        except OSError as error:

            messagebox.showerror(
                "Unable to Open Document",
                str(error)
            )


    # ======================================
    # RESET WORKSPACE
    # ======================================

    def reset(self):

        self.original_path = None

        self.clear_encrypted()

        self.original_name.configure(
            text="No Document Selected"
        )

        self.original_details.configure(
            text="PDF, Word, Excel, TXT or CSV"
        )

        self.local_status.set_status(
            "Document workspace reset."
        )

        self.app.set_status(
            "Document workspace reset."
        )


    # ======================================
    # REFRESH KEY STATUS
    # ======================================

    def refresh(self):

        if self.app.public_key is not None:

            self.key_status.set_status(
                f"RSA Key Available | "
                f"Public Key: {self.app.public_key}",
                "success"
            )

        else:

            self.key_status.set_status(
                "RSA Key Not Available",
                "warning"
            )
