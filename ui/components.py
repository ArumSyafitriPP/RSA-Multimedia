
import customtkinter as ctk

from ui.theme import Colors, Fonts, Sizes, Spacing


# ==========================================
# PAGE HEADER
# ==========================================

class PageHeader(ctk.CTkFrame):

    def __init__(self, master, title, subtitle="", **kwargs):

        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        ctk.CTkLabel(
            self,
            text=title,
            font=Fonts.PAGE_TITLE,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x"
        )

        if subtitle:

            ctk.CTkLabel(
                self,
                text=subtitle,
                font=Fonts.BODY,
                text_color=Colors.TEXT_MUTED,
                anchor="w",
                justify="left",
                wraplength=700
            ).pack(
                fill="x",
                pady=(4, 0)
            )


# ==========================================
# CARD CONTAINER
# ==========================================

class Card(ctk.CTkFrame):

    def __init__(self, master, **kwargs):

        options = {
            "fg_color": Colors.SURFACE,
            "corner_radius": Sizes.CARD_RADIUS,
            "border_width": Sizes.BORDER_WIDTH,
            "border_color": Colors.BORDER
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )


# ==========================================
# SECTION TITLE
# ==========================================

class SectionTitle(ctk.CTkLabel):

    def __init__(self, master, text, **kwargs):

        options = {
            "text": text,
            "font": Fonts.SECTION_TITLE,
            "text_color": Colors.TEXT_PRIMARY,
            "anchor": "w"
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )


# ==========================================
# PRIMARY BUTTON
# ==========================================

class PrimaryButton(ctk.CTkButton):

    def __init__(self, master, text, command=None, **kwargs):

        options = {
            "text": text,
            "command": command,
            "height": Sizes.BUTTON_HEIGHT,
            "corner_radius": Sizes.BUTTON_RADIUS,
            "fg_color": Colors.PRIMARY,
            "hover_color": Colors.PRIMARY_HOVER,
            "text_color": Colors.TEXT_WHITE,
            "font": Fonts.BUTTON
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )


# ==========================================
# SECONDARY BUTTON
# ==========================================

class SecondaryButton(ctk.CTkButton):

    def __init__(self, master, text, command=None, **kwargs):

        options = {
            "text": text,
            "command": command,
            "height": Sizes.BUTTON_HEIGHT,
            "corner_radius": Sizes.BUTTON_RADIUS,
            "fg_color": Colors.SECONDARY,
            "hover_color": Colors.SECONDARY_HOVER,
            "text_color": Colors.TEXT_WHITE,
            "font": Fonts.BUTTON
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )


# ==========================================
# SUCCESS BUTTON
# ==========================================

class SuccessButton(ctk.CTkButton):

    def __init__(self, master, text, command=None, **kwargs):

        options = {
            "text": text,
            "command": command,
            "height": Sizes.BUTTON_HEIGHT,
            "corner_radius": Sizes.BUTTON_RADIUS,
            "fg_color": Colors.SUCCESS,
            "hover_color": Colors.SUCCESS_HOVER,
            "text_color": Colors.TEXT_WHITE,
            "font": Fonts.BUTTON
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )


# ==========================================
# DANGER BUTTON
# ==========================================

class DangerButton(ctk.CTkButton):

    def __init__(self, master, text, command=None, **kwargs):

        options = {
            "text": text,
            "command": command,
            "height": Sizes.BUTTON_HEIGHT,
            "corner_radius": Sizes.BUTTON_RADIUS,
            "fg_color": Colors.ERROR,
            "hover_color": Colors.ERROR_HOVER,
            "text_color": Colors.TEXT_WHITE,
            "font": Fonts.BUTTON
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )


# ==========================================
# INPUT FIELD
# ==========================================

class InputField(ctk.CTkFrame):

    def __init__(
        self,
        master,
        label,
        placeholder="",
        show="",
        **kwargs
    ):

        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        ctk.CTkLabel(
            self,
            text=label,
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x",
            pady=(0, 6)
        )

        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            show=show,
            height=Sizes.INPUT_HEIGHT,
            corner_radius=Sizes.INPUT_RADIUS,
            fg_color=Colors.INPUT_BG,
            border_color=Colors.INPUT_BORDER,
            border_width=1,
            text_color=Colors.TEXT_PRIMARY,
            placeholder_text_color=Colors.PLACEHOLDER,
            font=Fonts.BODY
        )

        self.entry.pack(
            fill="x"
        )

    def get(self):

        return self.entry.get()

    def set(self, value):

        self.entry.delete(0, "end")
        self.entry.insert(0, str(value))

    def clear(self):

        self.entry.delete(0, "end")


# ==========================================
# PASSWORD FIELD
# ==========================================

class PasswordField(ctk.CTkFrame):

    def __init__(
        self,
        master,
        label="Password",
        placeholder="Enter password",
        **kwargs
    ):

        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        self.visible = False

        ctk.CTkLabel(
            self,
            text=label,
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x",
            pady=(0, 6)
        )

        container = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        container.pack(fill="x")

        self.entry = ctk.CTkEntry(
            container,
            placeholder_text=placeholder,
            show="*",
            height=Sizes.INPUT_HEIGHT,
            corner_radius=Sizes.INPUT_RADIUS,
            fg_color=Colors.INPUT_BG,
            border_color=Colors.INPUT_BORDER,
            text_color=Colors.TEXT_PRIMARY,
            font=Fonts.BODY
        )

        self.entry.pack(
            side="left",
            fill="x",
            expand=True
        )

        self.toggle_button = ctk.CTkButton(
            container,
            text="Show",
            width=65,
            height=Sizes.INPUT_HEIGHT,
            fg_color=Colors.SURFACE_HOVER,
            hover_color=Colors.BORDER,
            text_color=Colors.TEXT_SECONDARY,
            font=Fonts.SMALL,
            command=self.toggle_password
        )

        self.toggle_button.pack(
            side="right",
            padx=(8, 0)
        )

    def toggle_password(self):

        self.visible = not self.visible

        if self.visible:

            self.entry.configure(show="")
            self.toggle_button.configure(text="Hide")

        else:

            self.entry.configure(show="*")
            self.toggle_button.configure(text="Show")

    def get(self):

        return self.entry.get()

    def clear(self):

        self.entry.delete(0, "end")
        self.visible = False
        self.entry.configure(show="*")
        self.toggle_button.configure(text="Show")


# ==========================================
# TEXT AREA
# ==========================================

class TextArea(ctk.CTkFrame):

    def __init__(
        self,
        master,
        label,
        height=120,
        readonly=False,
        **kwargs
    ):

        super().__init__(
            master,
            fg_color="transparent",
            **kwargs
        )

        self.readonly = readonly

        ctk.CTkLabel(
            self,
            text=label,
            font=Fonts.BODY_BOLD,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(
            fill="x",
            pady=(0, 6)
        )

        self.textbox = ctk.CTkTextbox(
            self,
            height=height,
            corner_radius=Sizes.INPUT_RADIUS,
            fg_color=Colors.INPUT_BG,
            border_width=1,
            border_color=Colors.INPUT_BORDER,
            text_color=Colors.TEXT_PRIMARY,
            font=Fonts.CODE,
            wrap="word"
        )

        self.textbox.pack(
            fill="both",
            expand=True
        )

        if readonly:

            self.textbox.configure(state="disabled")

    def get(self):

        return self.textbox.get(
            "1.0",
            "end-1c"
        )

    def set(self, value):

        self.textbox.configure(state="normal")

        self.textbox.delete(
            "1.0",
            "end"
        )

        self.textbox.insert(
            "1.0",
            str(value)
        )

        if self.readonly:

            self.textbox.configure(state="disabled")

    def clear(self):

        self.set("")


# ==========================================
# INFORMATION CARD
# ==========================================

class InfoCard(Card):

    def __init__(
        self,
        master,
        title,
        value="-",
        description="",
        **kwargs
    ):

        super().__init__(
            master,
            **kwargs
        )

        ctk.CTkLabel(
            self,
            text=title,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=Spacing.CARD_PADDING,
            pady=(16, 4)
        )

        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=Fonts.STATISTIC,
            text_color=Colors.TEXT_PRIMARY,
            anchor="w",
            wraplength=350
        )

        self.value_label.pack(
            fill="x",
            padx=Spacing.CARD_PADDING,
            pady=4
        )

        self.description_label = ctk.CTkLabel(
            self,
            text=description,
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w",
            wraplength=350
        )

        self.description_label.pack(
            fill="x",
            padx=Spacing.CARD_PADDING,
            pady=(0, 16)
        )

    def set_value(self, value):

        self.value_label.configure(
            text=str(value)
        )

    def set_description(self, description):

        self.description_label.configure(
            text=description
        )


# ==========================================
# STATUS MESSAGE
# ==========================================

class StatusMessage(ctk.CTkLabel):

    def __init__(self, master, text="Ready", **kwargs):

        options = {
            "text": text,
            "font": Fonts.SMALL,
            "text_color": Colors.TEXT_MUTED,
            "anchor": "w"
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )

    def set_status(self, message, status="info"):

        color_map = {
            "success": Colors.SUCCESS,
            "error": Colors.ERROR,
            "warning": Colors.WARNING,
            "info": Colors.TEXT_MUTED
        }

        self.configure(
            text=message,
            text_color=color_map.get(
                status,
                Colors.TEXT_MUTED
            )
        )


# ==========================================
# PROCESSING TIME
# ==========================================

class DurationLabel(ctk.CTkLabel):

    def __init__(
        self,
        master,
        prefix="Processing time",
        **kwargs
    ):

        self.prefix = prefix

        options = {
            "text": f"{prefix}: -",
            "font": Fonts.SMALL,
            "text_color": Colors.TEXT_MUTED,
            "anchor": "w"
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )

    def set_duration(self, duration):

        self.configure(
            text=f"{self.prefix}: {duration:.6f} s",
            text_color=Colors.SUCCESS
        )

    def reset(self):

        self.configure(
            text=f"{self.prefix}: -",
            text_color=Colors.TEXT_MUTED
        )


# ==========================================
# DIVIDER
# ==========================================

class Divider(ctk.CTkFrame):

    def __init__(self, master, **kwargs):

        options = {
            "height": 1,
            "fg_color": Colors.DIVIDER,
            "corner_radius": 0
        }

        options.update(kwargs)

        super().__init__(
            master,
            **options
        )
