import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

import os
import pygame

import rsa_audio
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
# AUDIO CONFIGURATION
# ==========================================

MAX_SIZE = 10_000_000

AUDIO_EXTENSIONS = {
    ".mp3",
    ".wav",
    ".ogg",
    ".mpeg",
    ".mpg"
}

AUDIO_TYPES = [
    ("Audio Files", "*.mp3 *.wav *.ogg *.mpeg *.mpg"),
    ("MP3 Audio", "*.mp3"),
    ("WAV Audio", "*.wav"),
    ("OGG Audio", "*.ogg"),
    ("MPEG Audio", "*.mpeg *.mpg")
]


# ==========================================
# AUDIO PAGE
# ==========================================

class AudioPage(ctk.CTkScrollableFrame):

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

        self.playing_label = None
        self.playback_job = None

        self.columnconfigure(0, weight=1)

        self.build_page()

        self.bind(
            "<Destroy>",
            self.cleanup,
            add="+"
        )


    # ======================================
    # BUILD PAGE
    # ======================================

    def build_page(self):

        PageHeader(
            self,
            title="Audio Encryption",
            subtitle=(
                "Encrypt and restore audio files "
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
            uniform="audio"
        )

        workspace.columnconfigure(
            1,
            weight=1,
            uniform="audio"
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
            text="Select and encrypt your original audio.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # Original audio player
        (
            self.original_name,
            self.original_details,
            self.original_playback,
            self.original_play_button
        ) = self.create_audio_panel(
            encrypt_card,
            title="No Audio Selected",
            description="MP3, WAV, OGG or MPEG",
            play_command=self.play_original
        )


        SecondaryButton(
            encrypt_card,
            text="Choose Audio",
            command=self.choose_audio
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        PrimaryButton(
            encrypt_card,
            text="Encrypt Audio",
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
            text="Restore your encrypted audio.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # Restored audio player
        (
            self.decrypted_name,
            self.decrypted_details,
            self.decrypted_playback,
            self.decrypted_play_button
        ) = self.create_audio_panel(
            decrypt_card,
            title="No Restored Audio",
            description="Click Decrypt Audio to restore",
            play_command=self.play_decrypted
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
            text="Decrypt Audio",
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
            text="Open Restored Audio",
            command=self.open_audio,
            state="disabled"
        )

        self.open_button.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )


        # ==================================
        # FILE INTEGRITY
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
                "audio with the decrypted result."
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
            text="Not yet verified. Complete decryption first."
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
                "performing audio decryption."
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
            text="MP3, WAV, OGG | Maximum 10 MB"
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
    # REUSABLE AUDIO PLAYER COMPONENT
    # ======================================

    def create_audio_panel(
        self,
        parent,
        title,
        description,
        play_command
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


        # Music icon
        icon_frame = ctk.CTkFrame(
            panel,
            width=64,
            height=64,
            corner_radius=32,
            fg_color="#DBEAFE"
        )

        icon_frame.pack(
            pady=(20, 12)
        )

        icon_frame.pack_propagate(False)

        ctk.CTkLabel(
            icon_frame,
            text="♫",
            font=("Segoe UI Symbol", 32),
            text_color=Colors.PRIMARY
        ).pack(
            fill="both",
            expand=True
        )


        # Audio name
        name_label = ctk.CTkLabel(
            panel,
            text=title,
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            wraplength=350
        )

        name_label.pack(
            padx=12,
            pady=4
        )


        # Audio information
        detail_label = ctk.CTkLabel(
            panel,
            text=description,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350
        )

        detail_label.pack(
            padx=12,
            pady=(0, 12)
        )


        # Playback controls
        controls = ctk.CTkFrame(
            panel,
            fg_color="transparent"
        )

        controls.pack(
            pady=5
        )

        play_button = PrimaryButton(
            controls,
            text="Play",
            width=90,
            command=play_command,
            state="disabled"
        )

        play_button.pack(
            side="left",
            padx=5
        )

        SecondaryButton(
            controls,
            text="Stop",
            width=90,
            command=self.stop_audio
        ).pack(
            side="left",
            padx=5
        )


        # Playback status
        playback_status = StatusMessage(
            panel,
            text="Not playing",
            anchor="center"
        )

        playback_status.pack(
            fill="x",
            padx=12,
            pady=(8, 16)
        )

        return (
            name_label,
            detail_label,
            playback_status,
            play_button
        )


    # ======================================
    # AUDIO PLAYER
    # ======================================

    def initialize_audio(self):

        if not pygame.mixer.get_init():

            pygame.mixer.init()


    def validate_playback(self, path):

        self.initialize_audio()

        try:

            pygame.mixer.music.load(path)

        finally:

            pygame.mixer.music.unload()


    def play_audio(self, path, status_label):

        if not path:

            messagebox.showwarning(
                "Audio Required",
                "Choose or decrypt an audio file first.",
                parent=self.winfo_toplevel()
            )

            return

        try:

            self.stop_audio(update_status=False)

            self.initialize_audio()

            pygame.mixer.music.load(path)

            pygame.mixer.music.play()

            self.playing_label = status_label

            status_label.set_status(
                "Playing audio...",
                "success"
            )

            self.app.set_status(
                f"Playing: {Path(path).name}",
                "success"
            )

            self.monitor_playback()

        except (pygame.error, OSError) as error:

            self.stop_audio(update_status=False)

            status_label.set_status(
                "Unable to play audio.",
                "error"
            )

            messagebox.showerror(
                "Playback Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    def monitor_playback(self):

        self.playback_job = None

        if self.playing_label is None:

            return

        if (
            pygame.mixer.get_init()
            and pygame.mixer.music.get_busy()
        ):

            self.playback_job = self.after(
                200,
                self.monitor_playback
            )

        else:

            current_label = self.playing_label

            self.stop_audio(
                update_status=False
            )

            current_label.set_status(
                "Playback completed.",
                "success"
            )

            self.app.set_status(
                "Audio playback completed.",
                "success"
            )


    def play_original(self):

        self.play_audio(
            self.original_path,
            self.original_playback
        )


    def play_decrypted(self):

        self.play_audio(
            self.decrypted_path,
            self.decrypted_playback
        )


    def stop_audio(self, update_status=True):

        if self.playback_job is not None:

            self.after_cancel(
                self.playback_job
            )

            self.playback_job = None

        if pygame.mixer.get_init():

            pygame.mixer.music.stop()

            pygame.mixer.music.unload()

        if self.playing_label is not None:

            self.playing_label.set_status(
                "Playback stopped."
            )

            self.playing_label = None

        if update_status:

            self.app.set_status(
                "Audio playback stopped."
            )


    # ======================================
    # FILE INFORMATION
    # ======================================

    def file_information(self, path):

        extension = Path(path).suffix.upper()

        size = os.path.getsize(path) / 1024

        return f"{extension} | {size:.2f} KiB"


    def validate_audio(self, path):

        extension = Path(path).suffix.lower()

        if extension not in AUDIO_EXTENSIONS:

            raise ValueError(
                "Unsupported audio format. "
                "Use MP3, WAV, OGG or MPEG."
            )

        size = os.path.getsize(path)

        if size == 0:

            raise ValueError(
                "The audio file is empty."
            )

        if size > MAX_SIZE:

            raise ValueError(
                "Audio size must not exceed 10 MB."
            )


    # ======================================
    # CLEAR DECRYPTED RESULT
    # ======================================

    def clear_result(self):

        self.stop_audio(
            update_status=False
        )

        self.decrypted_path = None

        self.decrypted_name.configure(
            text="No Restored Audio"
        )

        self.decrypted_details.configure(
            text="Click Decrypt Audio to restore"
        )

        self.decrypted_playback.set_status(
            "Not playing"
        )

        self.decrypted_play_button.configure(
            state="disabled"
        )

        self.open_button.configure(
            state="disabled"
        )

        self.decryption_time.reset()

        self.integrity_status.set_status(
            "Not yet verified. Complete decryption first."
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
    # CHOOSE ORIGINAL AUDIO
    # ======================================

    def choose_audio(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Audio",
            filetypes=AUDIO_TYPES
        )

        if not path:

            return

        try:

            self.validate_audio(path)

            self.stop_audio(
                update_status=False
            )

            self.clear_encrypted()

            self.original_path = path

            self.original_name.configure(
                text=Path(path).name
            )

            self.original_details.configure(
                text=self.file_information(path)
            )

            self.original_playback.set_status(
                "Ready to play"
            )

            self.original_play_button.configure(
                state="normal"
            )

            self.local_status.set_status(
                "Audio selected successfully.",
                "success"
            )

            self.app.set_status(
                "Original audio selected.",
                "success"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Invalid Audio",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # CHOOSE ENCRYPTED AUDIO
    # ======================================

    def choose_encrypted(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Encrypted Audio",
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

            name = Path(path).name[:-4]

            extension = Path(
                name
            ).suffix.lower()

            if (
                extension
                and extension not in AUDIO_EXTENSIONS
            ):

                raise ValueError(
                    "The encrypted file does not have "
                    "a supported audio extension."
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

            self.decrypted_details.configure(
                text="Click Decrypt Audio to continue"
            )

            self.local_status.set_status(
                "Encrypted audio selected.",
                "success"
            )

            self.app.set_status(
                "Encrypted audio selected.",
                "success"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Invalid Encrypted File",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # ENCRYPT AUDIO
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
                "Audio Required",
                "Choose an audio file first."
            )

            return

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Encrypted Audio",
            initialfile=Path(
                self.original_path
            ).name + ".enc",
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

            self.validate_audio(
                self.original_path
            )

            self.clear_encrypted()

            original_hash = calculate_hash(
                self.original_path
            )


            # Start encryption timer
            start_time = activity_log.start_timer()


            # Existing RSA audio algorithm
            rsa_audio.encrypt_audio(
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

            # Automatically transfer encrypted file
            self.encrypted_input.configure(
                text=output_info
            )

            self.decrypted_details.configure(
                text="Click Decrypt Audio to restore"
            )

            self.encryption_time.set_duration(
                duration
            )

            original_size = (
                os.path.getsize(
                    self.original_path
                ) / 1024
            )


            # Record activity
            activity_log.add_log(
                activity="Enkripsi Audio",
                description=(
                    f"{Path(self.original_path).name} | "
                    f"{original_size:.2f} KiB"
                ),
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "Audio encrypted successfully.",
                "success"
            )

            self.app.set_status(
                f"Audio encrypted | {duration:.6f} s",
                "success"
            )

            messagebox.showinfo(
                "Encryption Complete",
                f"Audio encrypted successfully.\n\n"
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s",
                parent=self.winfo_toplevel()
            )

        except (
            ValueError,
            OSError,
            OverflowError,
            pygame.error
        ) as error:

            if (
                duration is None
                and start_time is not None
            ):

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Enkripsi Audio",
                description="Audio encryption failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Audio encryption failed.",
                "error"
            )

            self.app.set_status(
                "Audio encryption failed.",
                "error"
            )

            messagebox.showerror(
                "Encryption Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # DECRYPT AUDIO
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
                "Choose an encrypted audio file first."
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


        # Determine original audio extension
        name = Path(
            self.encrypted_path
        ).name[:-4]

        extension = (
            self.original_extension
            or Path(name).suffix.lower()
        )

        if extension not in AUDIO_EXTENSIONS:

            extension = ""

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Restored Audio",
            initialfile=(
                Path(name).stem
                + "_restored"
                + extension
            ),
            defaultextension=extension,
            filetypes=AUDIO_TYPES
        )

        if not output_path:

            return

        start_time = None
        duration = None

        try:

            output_extension = Path(
                output_path
            ).suffix.lower()

            if output_extension not in AUDIO_EXTENSIONS:

                raise ValueError(
                    "Unsupported output audio format."
                )

            if (
                extension
                and output_extension != extension
            ):

                raise ValueError(
                    f"Use the original extension: {extension}"
                )


            # Protect encrypted file
            check_paths(
                self.encrypted_path,
                output_path
            )


            # Protect original audio
            if self.original_path and os.path.exists(
                self.original_path
            ):

                check_paths(
                    self.original_path,
                    output_path
                )

            self.clear_result()


            # Check original hash availability
            can_verify = (
                self.original_hash is not None
                and self.encrypted_hash is not None
                and calculate_hash(
                    self.encrypted_path
                ) == self.encrypted_hash
            )


            # Start decryption timer
            start_time = activity_log.start_timer()


            # Existing RSA audio algorithm
            rsa_audio.decrypt_audio(
                self.encrypted_path,
                output_path,
                self.app.private_key
            )


            # End decryption timer
            duration = activity_log.end_timer(
                start_time
            )

            self.validate_audio(
                output_path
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


            # ==================================
            # UPDATE RESTORED AUDIO
            # ==================================

            self.decrypted_path = output_path

            self.decrypted_name.configure(
                text=Path(output_path).name
            )

            self.decrypted_details.configure(
                text=self.file_information(
                    output_path
                )
            )

            self.decrypted_play_button.configure(
                state="normal"
            )

            self.open_button.configure(
                state="normal"
            )

            self.decryption_time.set_duration(
                duration
            )


            # Playback validation is separate from RSA
            playback_error = None

            try:

                self.validate_playback(
                    output_path
                )

                self.decrypted_playback.set_status(
                    "Ready to play",
                    "success"
                )

            except (pygame.error, OSError) as error:

                playback_error = str(error)

                self.decrypted_playback.set_status(
                    "Playback validation unavailable.",
                    "warning"
                )


            # Record activity
            size = os.path.getsize(
                output_path
            ) / 1024

            description = (
                f"{Path(output_path).name} | "
                f"{size:.2f} KiB | "
                f"{integrity_result}"
            )

            if playback_error:

                description += " | Playback unavailable"

            activity_log.add_log(
                activity="Dekripsi Audio",
                description=description,
                duration=duration,
                status="Berhasil"
            )

            if can_verify:

                self.local_status.set_status(
                    "Audio decrypted and verified.",
                    "success"
                )

            else:

                self.local_status.set_status(
                    "Decryption completed. Integrity unverified.",
                    "warning"
                )

            self.app.set_status(
                f"Audio decrypted | {duration:.6f} s",
                "success" if can_verify else "warning"
            )

            result_message = (
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s\n\n"
                f"{integrity_result}"
            )

            if playback_error:

                result_message += (
                    "\n\nAudio restored, but the built-in "
                    "player could not validate playback."
                )

            messagebox.showinfo(
                "Decryption Complete",
                result_message,
                parent=self.winfo_toplevel()
            )

        except (
            ValueError,
            OSError,
            OverflowError
        ) as error:

            if (
                duration is None
                and start_time is not None
            ):

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Dekripsi Audio",
                description=(
                    "Audio decryption or "
                    "integrity verification failed"
                ),
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Audio decryption failed.",
                "error"
            )

            self.app.set_status(
                "Audio decryption failed.",
                "error"
            )

            messagebox.showerror(
                "Decryption Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # OPEN RESTORED AUDIO
    # ======================================

    def open_audio(self):

        if self.decrypted_path is None:

            messagebox.showwarning(
                "Audio Required",
                "Decrypt an audio file first."
            )

            return

        try:

            self.stop_audio(
                update_status=False
            )

            os.startfile(
                self.decrypted_path
            )

            self.app.set_status(
                "Restored audio opened.",
                "success"
            )

        except OSError as error:

            messagebox.showerror(
                "Unable to Open Audio",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # RESET WORKSPACE
    # ======================================

    def reset(self):

        self.stop_audio(
            update_status=False
        )

        self.original_path = None

        self.clear_encrypted()

        self.original_name.configure(
            text="No Audio Selected"
        )

        self.original_details.configure(
            text="MP3, WAV, OGG or MPEG"
        )

        self.original_playback.set_status(
            "Not playing"
        )

        self.original_play_button.configure(
            state="disabled"
        )

        self.local_status.set_status(
            "Audio workspace reset."
        )

        self.app.set_status(
            "Audio workspace reset."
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


    # ======================================
    # STOP AUDIO WHEN LEAVING PAGE
    # ======================================

    def on_hide(self):

        self.stop_audio(
            update_status=False
        )


    # ======================================
    # CLEANUP
    # ======================================

    def cleanup(self, event):

        if event.widget is self:

            if self.playback_job is not None:

                try:

                    self.after_cancel(
                        self.playback_job
                    )

                except Exception:

                    pass

                self.playback_job = None

            if pygame.mixer.get_init():

                pygame.mixer.music.stop()

                pygame.mixer.music.unload()

            self.playing_label = None
