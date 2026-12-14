
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image

import os
import cv2
import math
import time

import rsa_video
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
# VIDEO CONFIGURATION
# ==========================================

MAX_SIZE = 10_000_000

VIDEO_EXTENSIONS = {
    ".mp4",
    ".avi",
    ".mov",
    ".mkv"
}

VIDEO_TYPES = [
    ("Video Files", "*.mp4 *.avi *.mov *.mkv"),
    ("MP4 Video", "*.mp4"),
    ("AVI Video", "*.avi"),
    ("MOV Video", "*.mov"),
    ("MKV Video", "*.mkv")
]


# ==========================================
# VIDEO PAGE
# ==========================================

class VideoPage(ctk.CTkScrollableFrame):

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

        # Video playback state
        self.capture = None
        self.playback_job = None
        self.playing_preview = None
        self.playing_status = None
        self.playing_path = None

        self.frame_interval = 33

        self.columnconfigure(0, weight=1)

        self.build_page()


    # ======================================
    # BUILD PAGE
    # ======================================

    def build_page(self):

        PageHeader(
            self,
            title="Video Encryption",
            subtitle=(
                "Encrypt and restore video files "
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
            uniform="video"
        )

        workspace.columnconfigure(
            1,
            weight=1,
            uniform="video"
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
            text="Select and encrypt your original video.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        (
            self.original_preview,
            self.original_name,
            self.original_details,
            self.original_playback,
            self.original_play_button
        ) = self.create_video_panel(
            encrypt_card,
            title="No Video Selected",
            description="MP4, AVI, MOV or MKV",
            play_command=self.play_original
        )

        SecondaryButton(
            encrypt_card,
            text="Choose Video",
            command=self.choose_video
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        PrimaryButton(
            encrypt_card,
            text="Encrypt Video",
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
            text="Restore your encrypted video.",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        (
            self.decrypted_preview,
            self.decrypted_name,
            self.decrypted_details,
            self.decrypted_playback,
            self.decrypted_play_button
        ) = self.create_video_panel(
            decrypt_card,
            title="No Restored Video",
            description="Click Decrypt Video to restore",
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
            text="Decrypt Video",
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
            text="Open Restored Video",
            command=self.open_video,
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
                "video with the decrypted result."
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
                "performing video decryption."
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
            text="Supported videos | Maximum 10 MB"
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
    # VIDEO PLAYER COMPONENT
    # ======================================

    def create_video_panel(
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

        preview_frame = ctk.CTkFrame(
            panel,
            fg_color="#0F172A",
            corner_radius=8,
            height=210
        )

        preview_frame.pack(
            fill="x",
            padx=10,
            pady=(10, 12)
        )

        preview_frame.pack_propagate(False)

        preview = ctk.CTkLabel(
            preview_frame,
            text="No Video Preview",
            font=Fonts.BODY,
            text_color="#94A3B8"
        )

        preview.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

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

        detail_label = ctk.CTkLabel(
            panel,
            text=description,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            wraplength=350
        )

        detail_label.pack(
            padx=12,
            pady=(0, 10)
        )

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
            command=self.stop_video
        ).pack(
            side="left",
            padx=5
        )

        playback_status = StatusMessage(
            panel,
            text="Not playing"
        )

        playback_status.pack(
            padx=12,
            pady=(8, 6)
        )

        ctk.CTkLabel(
            panel,
            text="Built-in preview without sound",
            font=Fonts.CAPTION,
            text_color=Colors.TEXT_MUTED
        ).pack(
            pady=(0, 12)
        )

        return (
            preview,
            name_label,
            detail_label,
            playback_status,
            play_button
        )


    # ======================================
    # DISPLAY VIDEO FRAME
    # ======================================

    def display_frame(self, frame, label):

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = Image.fromarray(
            rgb_frame
        )

        image.thumbnail(
            (320, 190),
            Image.Resampling.LANCZOS
        )

        preview = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=image.size
        )

        label.configure(
            image=preview,
            text=""
        )

        label.image = preview


    def clear_preview(self, label):

        label.configure(
            image=None,
            text="No Video Preview"
        )

        label.image = None


    # ======================================
    # VIDEO INFORMATION AND THUMBNAIL
    # ======================================

    def inspect_video(self, path):

        capture = cv2.VideoCapture(path)

        try:

            if not capture.isOpened():

                raise ValueError(
                    "Unable to open video. "
                    "The video codec may not be supported."
                )

            width = int(
                capture.get(cv2.CAP_PROP_FRAME_WIDTH)
            )

            height = int(
                capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
            )

            fps = capture.get(
                cv2.CAP_PROP_FPS
            )

            frame_count = capture.get(
                cv2.CAP_PROP_FRAME_COUNT
            )

            duration_text = "--:--"

            if (
                math.isfinite(fps)
                and fps > 0
                and math.isfinite(frame_count)
                and frame_count > 0
            ):

                seconds = int(frame_count / fps)

                minutes, seconds = divmod(
                    seconds,
                    60
                )

                duration_text = (
                    f"{minutes:02d}:{seconds:02d}"
                )

            success, frame = capture.read()

            if not success:

                raise ValueError(
                    "Unable to read the first video frame."
                )

            size = os.path.getsize(path) / 1024

            extension = Path(
                path
            ).suffix.upper().lstrip(".")

            details = (
                f"{extension} | "
                f"{width} x {height} px\n"
                f"{size:.2f} KiB | "
                f"Duration: {duration_text}"
            )

            return frame, details

        finally:

            capture.release()


    def show_thumbnail(self, path, label):

        frame, details = self.inspect_video(path)

        self.display_frame(
            frame,
            label
        )

        return details


    # ======================================
    # VIDEO PLAYBACK
    # ======================================

    def play_video(
        self,
        path,
        preview_label,
        status_label
    ):

        if not path:

            messagebox.showwarning(
                "Video Required",
                "Choose or decrypt a video first.",
                parent=self.winfo_toplevel()
            )

            return

        self.stop_video(
            update_status=False
        )

        try:

            self.capture = cv2.VideoCapture(path)

            if not self.capture.isOpened():

                raise ValueError(
                    "Unable to play this video."
                )

            fps = self.capture.get(
                cv2.CAP_PROP_FPS
            )

            if not math.isfinite(fps) or fps <= 0:

                fps = 30

            self.frame_interval = max(
                1,
                int(1000 / fps)
            )

            self.playing_path = path

            self.playing_preview = preview_label

            self.playing_status = status_label

            status_label.set_status(
                "Playing video...",
                "success"
            )

            self.app.set_status(
                f"Playing: {Path(path).name}",
                "success"
            )

            self.update_video_frame()

        except (
            ValueError,
            OSError,
            cv2.error
        ) as error:

            self.stop_video(
                update_status=False
            )

            status_label.set_status(
                "Playback failed.",
                "error"
            )

            messagebox.showerror(
                "Playback Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    def update_video_frame(self):

        self.playback_job = None

        if self.capture is None:

            return

        started = time.perf_counter()

        try:

            success, frame = self.capture.read()

            if not success:

                current_status = self.playing_status

                self.stop_video(
                    update_status=False
                )

                if current_status is not None:

                    current_status.set_status(
                        "Playback ended."
                    )

                self.app.set_status(
                    "Video playback ended."
                )

                return

            self.display_frame(
                frame,
                self.playing_preview
            )

            elapsed = int(
                (time.perf_counter() - started) * 1000
            )

            delay = max(
                1,
                self.frame_interval - elapsed
            )

            self.playback_job = self.after(
                delay,
                self.update_video_frame
            )

        except Exception as error:

            self.stop_video(
                update_status=False
            )

            self.app.set_status(
                "Video playback failed.",
                "error"
            )

            messagebox.showerror(
                "Playback Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    def play_original(self):

        self.play_video(
            self.original_path,
            self.original_preview,
            self.original_playback
        )


    def play_decrypted(self):

        self.play_video(
            self.decrypted_path,
            self.decrypted_preview,
            self.decrypted_playback
        )


    def stop_video(self, update_status=True):

        if self.playback_job is not None:

            self.after_cancel(
                self.playback_job
            )

            self.playback_job = None

        if self.capture is not None:

            self.capture.release()

            self.capture = None

        if self.playing_status is not None:

            self.playing_status.set_status(
                "Playback stopped."
            )

        self.playing_path = None
        self.playing_preview = None
        self.playing_status = None

        if update_status:

            self.app.set_status(
                "Video playback stopped."
            )


    # ======================================
    # VALIDATE VIDEO
    # ======================================

    def validate_video(self, path):

        extension = Path(path).suffix.lower()

        if extension not in VIDEO_EXTENSIONS:

            raise ValueError(
                "Unsupported video format. "
                "Use MP4, AVI, MOV or MKV."
            )

        size = os.path.getsize(path)

        if size == 0:

            raise ValueError(
                "The video file is empty."
            )

        if size > MAX_SIZE:

            raise ValueError(
                "Video size must not exceed 10 MB."
            )


    # ======================================
    # CLEAR DECRYPTED RESULT
    # ======================================

    def clear_result(self):

        self.stop_video(
            update_status=False
        )

        self.decrypted_path = None

        self.clear_preview(
            self.decrypted_preview
        )

        self.decrypted_name.configure(
            text="No Restored Video"
        )

        self.decrypted_details.configure(
            text="Click Decrypt Video to restore"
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
    # CHOOSE ORIGINAL VIDEO
    # ======================================

    def choose_video(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Video",
            filetypes=VIDEO_TYPES
        )

        if not path:

            return

        try:

            self.validate_video(path)

            self.stop_video(
                update_status=False
            )

            frame, details = self.inspect_video(
                path
            )

            self.clear_encrypted()

            self.original_path = path

            self.display_frame(
                frame,
                self.original_preview
            )

            self.original_name.configure(
                text=Path(path).name
            )

            self.original_details.configure(
                text=details
            )

            self.original_playback.set_status(
                "Ready to play",
                "success"
            )

            self.original_play_button.configure(
                state="normal"
            )

            self.local_status.set_status(
                "Video selected successfully.",
                "success"
            )

            self.app.set_status(
                "Original video selected.",
                "success"
            )

        except (
            ValueError,
            OSError,
            cv2.error
        ) as error:

            messagebox.showerror(
                "Invalid Video",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # CHOOSE ENCRYPTED VIDEO
    # ======================================

    def choose_encrypted(self):

        path = filedialog.askopenfilename(
            parent=self.winfo_toplevel(),
            title="Choose Encrypted Video",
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
                and extension not in VIDEO_EXTENSIONS
            ):

                raise ValueError(
                    "The encrypted file does not have "
                    "a supported video extension."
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
                text="Click Decrypt Video to continue"
            )

            self.local_status.set_status(
                "Encrypted video selected.",
                "success"
            )

            self.app.set_status(
                "Encrypted video selected.",
                "success"
            )

        except (ValueError, OSError) as error:

            messagebox.showerror(
                "Invalid Encrypted File",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # ENCRYPT VIDEO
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
                "Video Required",
                "Choose a video first."
            )

            return

        self.stop_video(
            update_status=False
        )

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Encrypted Video",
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

            self.validate_video(
                self.original_path
            )

            self.clear_encrypted()

            original_hash = calculate_hash(
                self.original_path
            )

            self.local_status.set_status(
                "Encrypting video..."
            )

            self.app.set_status(
                "Encrypting video..."
            )

            self.update_idletasks()


            # Start encryption timer
            start_time = activity_log.start_timer()


            # Existing RSA video algorithm
            rsa_video.encrypt_video(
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

            self.encrypted_input.configure(
                text=output_info
            )

            self.decrypted_details.configure(
                text="Click Decrypt Video to restore"
            )

            self.encryption_time.set_duration(
                duration
            )

            original_size = (
                os.path.getsize(
                    self.original_path
                ) / 1024
            )

            activity_log.add_log(
                activity="Enkripsi Video",
                description=(
                    f"{Path(self.original_path).name} | "
                    f"{original_size:.2f} KiB"
                ),
                duration=duration,
                status="Berhasil"
            )

            self.local_status.set_status(
                "Video encrypted successfully.",
                "success"
            )

            self.app.set_status(
                f"Video encrypted | {duration:.6f} s",
                "success"
            )

            messagebox.showinfo(
                "Encryption Complete",
                f"Video encrypted successfully.\n\n"
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s",
                parent=self.winfo_toplevel()
            )

        except Exception as error:

            if (
                duration is None
                and start_time is not None
            ):

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Enkripsi Video",
                description="Video encryption failed",
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Video encryption failed.",
                "error"
            )

            self.app.set_status(
                "Video encryption failed.",
                "error"
            )

            messagebox.showerror(
                "Encryption Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # DECRYPT VIDEO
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
                "Choose an encrypted video first."
            )

            return

        self.stop_video(
            update_status=False
        )


        # Password verification
        key_page = self.app.pages["keys"]

        if not key_page.verify_password():

            self.local_status.set_status(
                "Decryption access not authorized.",
                "warning"
            )

            return


        # Determine original video extension
        name = Path(
            self.encrypted_path
        ).name[:-4]

        extension = (
            self.original_extension
            or Path(name).suffix.lower()
        )

        if extension not in VIDEO_EXTENSIONS:

            extension = ""

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Save Restored Video",
            initialfile=(
                Path(name).stem
                + "_restored"
                + extension
            ),
            defaultextension=extension,
            filetypes=VIDEO_TYPES
        )

        if not output_path:

            return

        start_time = None
        duration = None

        try:

            output_extension = Path(
                output_path
            ).suffix.lower()

            if output_extension not in VIDEO_EXTENSIONS:

                raise ValueError(
                    "Unsupported output video format."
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


            # Protect original video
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

            self.local_status.set_status(
                "Decrypting video..."
            )

            self.app.set_status(
                "Decrypting video..."
            )

            self.update_idletasks()


            # Start decryption timer
            start_time = activity_log.start_timer()


            # Existing RSA video algorithm
            rsa_video.decrypt_video(
                self.encrypted_path,
                output_path,
                self.app.private_key
            )


            # End decryption timer
            duration = activity_log.end_timer(
                start_time
            )

            self.validate_video(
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
            # UPDATE RESTORED VIDEO
            # ==================================

            self.decrypted_path = output_path

            self.decrypted_name.configure(
                text=Path(output_path).name
            )

            self.decryption_time.set_duration(
                duration
            )

            self.open_button.configure(
                state="normal"
            )


            # Preview validation is separate from RSA
            preview_error = None

            try:

                details = self.show_thumbnail(
                    output_path,
                    self.decrypted_preview
                )

                self.decrypted_details.configure(
                    text=details
                )

                self.decrypted_playback.set_status(
                    "Ready to play",
                    "success"
                )

                self.decrypted_play_button.configure(
                    state="normal"
                )

            except (
                ValueError,
                OSError,
                cv2.error
            ) as error:

                preview_error = str(error)

                self.decrypted_details.configure(
                    text="Video restored. Preview unavailable."
                )

                self.decrypted_playback.set_status(
                    "Try opening with an external player.",
                    "warning"
                )


            # ==================================
            # RECORD ACTIVITY
            # ==================================

            size = os.path.getsize(
                output_path
            ) / 1024

            description = (
                f"{Path(output_path).name} | "
                f"{size:.2f} KiB | "
                f"{integrity_result}"
            )

            if preview_error:

                description += " | Preview unavailable"

            activity_log.add_log(
                activity="Dekripsi Video",
                description=description,
                duration=duration,
                status="Berhasil"
            )

            if can_verify:

                self.local_status.set_status(
                    "Video decrypted and verified.",
                    "success"
                )

            else:

                self.local_status.set_status(
                    "Decryption completed. Integrity unverified.",
                    "warning"
                )

            self.app.set_status(
                f"Video decrypted | {duration:.6f} s",
                "success" if can_verify else "warning"
            )

            result_message = (
                f"Output: {Path(output_path).name}\n"
                f"Processing time: {duration:.6f} s\n\n"
                f"{integrity_result}"
            )

            if preview_error:

                result_message += (
                    "\n\nVideo restored, but the built-in "
                    "preview is unavailable."
                )

            messagebox.showinfo(
                "Decryption Complete",
                result_message,
                parent=self.winfo_toplevel()
            )

        except Exception as error:

            if (
                duration is None
                and start_time is not None
            ):

                duration = activity_log.end_timer(
                    start_time
                )

            activity_log.add_log(
                activity="Dekripsi Video",
                description=(
                    "Video decryption or "
                    "integrity verification failed"
                ),
                duration=duration,
                status="Gagal"
            )

            self.local_status.set_status(
                "Video decryption failed.",
                "error"
            )

            self.app.set_status(
                "Video decryption failed.",
                "error"
            )

            messagebox.showerror(
                "Decryption Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # OPEN RESTORED VIDEO
    # ======================================

    def open_video(self):

        if self.decrypted_path is None:

            messagebox.showwarning(
                "Video Required",
                "Decrypt a video first."
            )

            return

        try:

            self.stop_video(
                update_status=False
            )

            os.startfile(
                self.decrypted_path
            )

            self.app.set_status(
                "Restored video opened.",
                "success"
            )

        except OSError as error:

            messagebox.showerror(
                "Unable to Open Video",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # RESET WORKSPACE
    # ======================================

    def reset(self):

        self.stop_video(
            update_status=False
        )

        self.original_path = None

        self.clear_encrypted()

        self.clear_preview(
            self.original_preview
        )

        self.original_name.configure(
            text="No Video Selected"
        )

        self.original_details.configure(
            text="MP4, AVI, MOV or MKV"
        )

        self.original_playback.set_status(
            "Not playing"
        )

        self.original_play_button.configure(
            state="disabled"
        )

        self.local_status.set_status(
            "Video workspace reset."
        )

        self.app.set_status(
            "Video workspace reset."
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
    # STOP VIDEO WHEN LEAVING PAGE
    # ======================================

    def on_hide(self):

        self.stop_video(
            update_status=False
        )


    # ======================================
    # RELEASE VIDEO RESOURCES
    # ======================================

    def destroy(self):

        self.stop_video(
            update_status=False
        )

        super().destroy()
