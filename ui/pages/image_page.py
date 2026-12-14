
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageOps

import os

import rsa_image
import activity_log

from ui.pages.document_page import calculate_hash, check_paths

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
# IMAGE CONFIGURATION
# ==========================================

MAX_SIZE = 10_000_000

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".gif"
}

IMAGE_TYPES = [
    ("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif"),
    ("JPEG Image", "*.jpg *.jpeg"),
    ("PNG Image", "*.png"),
    ("BMP Image", "*.bmp"),
    ("GIF Image", "*.gif")
]


# ==========================================
# IMAGE PAGE
# ==========================================

class ImagePage(ctk.CTkScrollableFrame):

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
            title="Image Encryption",
            subtitle=(
                "Encrypt and restore image files "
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
        # RSA KEY STATUS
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
            0,
            weight=1,
            uniform="image"
        )

        workspace.columnconfigure(
            1,
            weight=1,
            uniform="image"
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
            text="Select and encrypt your original image.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # Original image preview
        self.original_preview = self.create_preview(
            encrypt_card,
            "No Image Selected"
        )

        self.original_name = ctk.CTkLabel(
            encrypt_card,
            text="Original Image",
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            wraplength=350
        )

        self.original_name.pack(
            padx=20,
            pady=(8, 4)
        )

        self.original_details = ctk.CTkLabel(
            encrypt_card,
            text="JPG, PNG, BMP or GIF",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350
        )

        self.original_details.pack(
            padx=20,
            pady=(0, 16)
        )


        # Choose Image
        SecondaryButton(
            encrypt_card,
            text="Choose Image",
            command=self.choose_image
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )


        # Encrypt Image
        PrimaryButton(
            encrypt_card,
            text="Encrypt Image",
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
            text="Restore your encrypted image.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # Restored image preview
        self.decrypted_preview = self.create_preview(
            decrypt_card,
            "No Restored Image"
        )

        self.decrypted_name = ctk.CTkLabel(
            decrypt_card,
            text="Restored Image",
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            wraplength=350
        )

        self.decrypted_name.pack(
            padx=20,
            pady=(8, 4)
        )

        self.decrypted_details = ctk.CTkLabel(
            decrypt_card,
            text="Waiting for decryption",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350
        )

        self.decrypted_details.pack(
            padx=20,
            pady=(0, 16)
        )


        # Choose encrypted file
        SecondaryButton(
            decrypt_card,
            text="Choose Encrypted File",
            command=self.choose_encrypted
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )


        # Decrypt image
        SuccessButton(
            decrypt_card,
            text="Decrypt Image",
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
            text="Encrypted Input",
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x",
            padx=20
        )

        self.encrypted_input = ctk.CTkLabel(
            decrypt_card,
            text="No encrypted file selected",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350,
            justify="left",
            anchor="w"
        )

        self.encrypted_input.pack(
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
            text="Open Restored Image",
            command=self.open_image,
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
                "image with the decrypted result."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=700,
            anchor="w",
            justify="left"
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
        # PASSWORD VERIFICATION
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
                "performing image decryption."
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
            text="Supported images | Maximum 10 MB"
        )

        self.local_status.pack(
            side="left"
        )

        SecondaryButton(
            footer,
            text="Reset Workspace",
            width=150,
            command=self.reset
        ).pack(
            side="right"
        )


    # ======================================
    # IMAGE PREVIEW COMPONENT
    # ======================================

    def create_preview(self, parent, placeholder):

        container = ctk.CTkFrame(
            parent,
            height=220,
            fg_color=Colors.SURFACE_HOVER,
            corner_radius=10,
            border_width=1,
            border_color=Colors.BORDER
        )

        container.pack(
            fill="x",
            padx=20,
            pady=(0, 8)
        )

        container.pack_propagate(False)

        label = ctk.CTkLabel(
            container,
            text=placeholder,
            font=Fonts.BODY,
            text_color=Colors.TEXT_MUTED
        )

        label.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        return label


    # ======================================
    # DISPLAY IMAGE
    # ======================================

    def show_preview(self, path, label):

        with Image.open(path) as image:

            image = ImageOps.exif_transpose(image)

            image = image.convert("RGBA")

            image.thumbnail(
                (320, 190),
                Image.Resampling.LANCZOS
            )

            preview = ctk.CTkImage(
                light_image=image.copy(),
                dark_image=image.copy(),
                size=image.size
            )

        label.configure(
            image=preview,
            text=""
        )

        label.image = preview


    # ======================================
    # CLEAR IMAGE PREVIEW
    # ======================================

    def clear_preview(self, label, placeholder):

        label.configure(
            image=None,
            text=placeholder
        )

        label.image = None


    # ======================================
    # IMAGE INFORMATION
    # ======================================

    def image_information(self, path):

        with Image.open(path) as image:

            width, height = image.size

            image_format = (
                image.format
                or Path(path).suffix.upper()
            )

        size = os.path.getsize(path) / 1024

        return (
            f"{image_format} | "
            f"{width} x {height} px | "
            f"{size:.2f} KiB"
        )


    # ======================================
    # VALIDATE IMAGE
    # ======================================

    def validate_image(self, path):

        extension = Path(path).suffix.lower()

        if extension not in IMAGE_EXTENSIONS:

            raise ValueError(
                "Unsupported image format."
            )

        size = os.path.getsize(path)

        if size == 0:

            raise ValueError(
                "The image file is empty."
            )

        if size > MAX_SIZE:

            raise ValueError(
                "Image size must not exceed 10 MB."
            )

        expected_formats = {
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
            ".png": "PNG",
            ".bmp": "BMP",
            ".gif": "GIF"
        }

        with Image.open(path) as image:

            if image.format != expected_formats[extension]:

                raise ValueError(
                    "Image content does not match "
                    "its file extension."
                )

            image.verify()


    # ======================================
    # CLEAR DECRYPTED RESULT
    # ======================================

    def clear_result(self):

        self.decrypted_path = None

        self.clear_preview(
            self.decrypted_preview,
            "No Restored Image"
        )

        self.decrypted_name.configure(
            text="Restored Image"
        )

        self.decrypted_details.configure(
            text="Waiting for decryption"
        )

        self.decryption_time.reset()

        self.open_button.configure(
            state="disabled"
        )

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

        self.encrypted_input.configure(
            text="No encrypted file selected"
        )

        self.encryption_time.reset()

        self.clear_result()


    # ======================================
    # CHOOSE ORIGINAL IMAGE
    # ======================================

    def choose_image(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Image",
            filetypes=IMAGE_TYPES
        )

        if not path:
            return

        try:

            self.validate_image(path)

            details = self.image_information(path)

            self.show_preview(
                path,
                self.original_preview
            )

            self.clear_encrypted()

            self.original_path = path

            self.original_name.configure(
                text=Path(path).name
            )

            self.original_details.configure(
                text=details
            )

            self.local_status.set_status(
                "Image selected successfully.",
                "success"
            )

            self.app.set_status(
                "Original image selected.",
                "success"
            )

        except (
            ValueError,
            OSError,
            Image.DecompressionBombError
        ) as error:

            messagebox.showerror(
                "Invalid Image",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # CHOOSE ENCRYPTED IMAGE
    # ======================================

    def choose_encrypted(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Encrypted Image",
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

            if os.path.getsize(path) == 0:

                raise ValueError(
                    "Encrypted file is empty."
                )

            original_name = Path(path).name[:-4]

            extension = Path(
                original_name
            ).suffix.lower()

            if extension and extension not in IMAGE_EXTENSIONS:

                raise ValueError(
                    "The encrypted file does not have "
                    "a supported image extension."
                )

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

            size = os.path.getsize(path) / 1024

            self.encrypted_input.configure(
                text=(
                    f"{Path(path).name}\n"
                    f"{size:.2f} KiB"
                )
            )

            self.local_status.set_status(
                "Encrypted image selected.",
                "success"
            )

            self.app.set_status(
                "Encrypted image selected.",
                "success"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Invalid Encrypted File",
                str(error)
            )


    # ======================================
    # ENCRYPT IMAGE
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
                "Image Required",
                "Choose an image first."
            )

            return

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Encrypted Image",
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

            self.validate_image(
                self.original_path
            )

            self.clear_encrypted()

            original_hash = calculate_hash(
                self.original_path
            )

            # Start encryption timer
            start_time = activity_log.start_timer()

            # Existing RSA image algorithm
            rsa_image.encrypt_image(
                self.original_path,
                output_path,
                self.app.public_key
            )

            # End encryption timer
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

            encrypted_size = (
                os.path.getsize(output_path) / 1024
            )

            output_info = (
                f"{Path(output_path).name}\n"
                f"{encrypted_size:.2f} KiB"
            )

            self.encrypted_output.configure(
                text=output_info
            )

            # Automatically transfer ciphertext file
            self.encrypted_input.configure(
                text=output_info
            )

            self.encryption_time.set_duration(
                duration
            )

            original_size = (
                os.path.getsize(self.original_path) / 1024
            )

            activity_log.add_log(
                activity="Enkripsi Image",
                description=(
                    f"{Path(self.original_path).name} | "
                    f"{original_size:.2f} KiB"
                ),
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "Image encrypted successfully.",
                "success"
            )

            self.app.set_status(
                f"Image encrypted | {duration:.6f} s",
                "success"
            )

            messagebox.showinfo(
                "Encryption Complete",
                f"Image encrypted successfully.\n\n"
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s",
                parent=self.winfo_toplevel()
            )

        except (
            ValueError,
            OSError,
            OverflowError,
            Image.DecompressionBombError
        ) as error:

            if duration is None and start_time is not None:

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Enkripsi Image",
                description="Image encryption failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Image encryption failed.",
                "error"
            )

            self.app.set_status(
                "Image encryption failed.",
                "error"
            )

            messagebox.showerror(
                "Encryption Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # DECRYPT IMAGE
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
                "Choose an encrypted image first."
            )

            return


        # Verify session password
        key_page = self.app.pages["keys"]

        if not key_page.verify_password():

            self.local_status.set_status(
                "Decryption access not authorized.",
                "warning"
            )

            return


        # Determine original image extension
        name = Path(
            self.encrypted_path
        ).name[:-4]

        extension = (
            self.original_extension
            or Path(name).suffix.lower()
        )

        if extension not in IMAGE_EXTENSIONS:

            extension = ""

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Restored Image",
            initialfile=(
                Path(name).stem
                + "_restored"
                + extension
            ),
            defaultextension=extension,
            filetypes=IMAGE_TYPES
        )

        if not output_path:
            return

        start_time = None
        duration = None

        try:

            output_extension = Path(
                output_path
            ).suffix.lower()

            if output_extension not in IMAGE_EXTENSIONS:

                raise ValueError(
                    "Unsupported output image format."
                )

            if extension and output_extension != extension:

                raise ValueError(
                    f"Use the original extension: {extension}"
                )


            # Protect encrypted file
            check_paths(
                self.encrypted_path,
                output_path
            )


            # Protect original image
            if self.original_path and os.path.exists(
                self.original_path
            ):

                check_paths(
                    self.original_path,
                    output_path
                )

            self.clear_result()


            # Check whether original hash is available
            can_verify = (
                self.original_hash is not None
                and self.encrypted_hash is not None
                and calculate_hash(self.encrypted_path)
                == self.encrypted_hash
            )


            # Start decryption timer
            start_time = activity_log.start_timer()


            # Existing RSA image algorithm
            rsa_image.decrypt_image(
                self.encrypted_path,
                output_path,
                self.app.private_key
            )


            # End decryption timer
            duration = activity_log.end_timer(
                start_time
            )


            # ==================================
            # VALIDATE RESTORED IMAGE
            # ==================================

            self.validate_image(output_path)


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
                        "File integrity verification failed."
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


            # Display restored image
            self.show_preview(
                output_path,
                self.decrypted_preview
            )

            self.decrypted_path = output_path

            self.decrypted_name.configure(
                text=Path(output_path).name
            )

            self.decrypted_details.configure(
                text=self.image_information(output_path)
            )

            self.decryption_time.set_duration(
                duration
            )

            self.open_button.configure(
                state="normal"
            )


            # Record activity
            size = os.path.getsize(output_path) / 1024

            activity_log.add_log(
                activity="Dekripsi Image",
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
                    "Image decrypted and verified.",
                    "success"
                )

            else:

                self.local_status.set_status(
                    "Decryption completed. Integrity unverified.",
                    "warning"
                )

            self.app.set_status(
                f"Image decrypted | {duration:.6f} s",
                "success" if can_verify else "warning"
            )

            messagebox.showinfo(
                "Decryption Complete",
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s\n\n"
                f"{integrity_result}",
                parent=self.winfo_toplevel()
            )

        except (
            ValueError,
            OSError,
            OverflowError,
            Image.DecompressionBombError
        ) as error:

            if duration is None and start_time is not None:

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Dekripsi Image",
                description=(
                    "Image decryption or "
                    "integrity verification failed"
                ),
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Image decryption failed.",
                "error"
            )

            self.app.set_status(
                "Image decryption failed.",
                "error"
            )

            messagebox.showerror(
                "Decryption Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # OPEN RESTORED IMAGE
    # ======================================

    def open_image(self):

        if self.decrypted_path is None:

            messagebox.showwarning(
                "Image Required",
                "Decrypt an image first."
            )

            return

        try:

            os.startfile(
                self.decrypted_path
            )

            self.app.set_status(
                "Restored image opened.",
                "success"
            )

        except OSError as error:

            messagebox.showerror(
                "Unable to Open Image",
                str(error)
            )


    # ======================================
    # RESET WORKSPACE
    # ======================================

    def reset(self):

        self.original_path = None

        self.clear_encrypted()

        self.clear_preview(
            self.original_preview,
            "No Image Selected"
        )

        self.original_name.configure(
            text="Original Image"
        )

        self.original_details.configure(
            text="JPG, PNG, BMP or GIF"
        )

        self.local_status.set_status(
            "Image workspace reset."
        )

        self.app.set_status(
            "Image workspace reset."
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
