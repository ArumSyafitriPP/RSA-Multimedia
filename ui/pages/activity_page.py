
import customtkinter as ctk
import tkinter as tk

from tkinter import ttk, filedialog, messagebox
from datetime import datetime

import csv

import activity_log

from ui.theme import Colors, Fonts

from ui.components import (
    PageHeader,
    Card,
    SectionTitle,
    PrimaryButton,
    SecondaryButton,
    DangerButton,
    InfoCard,
    StatusMessage,
    Divider
)


# ==========================================
# ACTIVITY LOG PAGE
# ==========================================

class ActivityPage(ctk.CTkScrollableFrame):

    def __init__(self, master, app):

        super().__init__(
            master,
            fg_color=Colors.BACKGROUND,
            corner_radius=0
        )

        self.app = app

        self.search_var = tk.StringVar(
            master=self,
            value=""
        )

        self.status_var = tk.StringVar(
            master=self,
            value="All Status"
        )

        self.columnconfigure(0, weight=1)

        self.configure_table_style()

        self.build_page()

        self.search_var.trace_add(
            "write",
            self.on_search
        )

        self.refresh()


    # ======================================
    # TABLE STYLE
    # ======================================

    def configure_table_style(self):

        style = ttk.Style(
            self.winfo_toplevel()
        )

        style.theme_use("clam")

        style.configure(
            "Activity.Treeview",
            background=Colors.SURFACE,
            foreground=Colors.TEXT_PRIMARY,
            fieldbackground=Colors.SURFACE,
            borderwidth=0,
            relief="flat",
            rowheight=38,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Activity.Treeview.Heading",
            background=Colors.SURFACE_HOVER,
            foreground=Colors.TEXT_SECONDARY,
            borderwidth=0,
            relief="flat",
            padding=10,
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "Activity.Treeview",
            background=[
                ("selected", Colors.PRIMARY_LIGHT)
            ],
            foreground=[
                ("selected", Colors.TEXT_PRIMARY)
            ]
        )

        style.map(
            "Activity.Treeview.Heading",
            background=[
                ("active", Colors.BORDER)
            ]
        )


    # ======================================
    # BUILD PAGE
    # ======================================

    def build_page(self):

        PageHeader(
            self,
            title="Activity Log",
            subtitle=(
                "Monitor cryptographic operations "
                "and application activities."
            )
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=24,
            pady=(24, 20)
        )


        # ==================================
        # STATISTICS
        # ==================================

        statistics = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        statistics.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        for column in range(3):

            statistics.columnconfigure(
                column,
                weight=1,
                uniform="statistics"
            )


        # Total activities
        self.total_card = InfoCard(
            statistics,
            title="Total Activities",
            value="0",
            description="Recorded operations"
        )

        self.total_card.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 8)
        )

        self.total_card.value_label.configure(
            text_color=Colors.PRIMARY
        )


        # Successful activities
        self.success_card = InfoCard(
            statistics,
            title="Successful",
            value="0",
            description="Completed successfully"
        )

        self.success_card.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=8
        )

        self.success_card.value_label.configure(
            text_color=Colors.SUCCESS
        )


        # Failed activities
        self.failed_card = InfoCard(
            statistics,
            title="Failed",
            value="0",
            description="Unsuccessful operations"
        )

        self.failed_card.grid(
            row=0,
            column=2,
            sticky="nsew",
            padx=(8, 0)
        )

        self.failed_card.value_label.configure(
            text_color=Colors.ERROR
        )


        # ==================================
        # ACTIVITY HISTORY CARD
        # ==================================

        history_card = Card(self)

        history_card.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        SectionTitle(
            history_card,
            text="Activity History"
        ).pack(
            fill="x",
            padx=20,
            pady=(20, 6)
        )

        ctk.CTkLabel(
            history_card,
            text=(
                "View, search and export recorded "
                "cryptographic activities."
            ),
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # ==================================
        # SEARCH AND FILTER
        # ==================================

        toolbar = ctk.CTkFrame(
            history_card,
            fg_color="transparent"
        )

        toolbar.pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )

        toolbar.columnconfigure(
            0,
            weight=1
        )

        self.search_entry = ctk.CTkEntry(
            toolbar,
            textvariable=self.search_var,
            height=40,
            fg_color=Colors.INPUT_BG,
            border_color=Colors.INPUT_BORDER,
            text_color=Colors.TEXT_PRIMARY,
            font=Fonts.BODY,
            corner_radius=8
        )

        self.search_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 10)
        )

        self.status_filter = ctk.CTkOptionMenu(
            toolbar,
            variable=self.status_var,
            values=[
                "All Status",
                "Berhasil",
                "Gagal"
            ],
            height=40,
            width=150,
            corner_radius=8,
            fg_color=Colors.PRIMARY,
            button_color=Colors.PRIMARY_HOVER,
            button_hover_color=Colors.PRIMARY,
            text_color=Colors.TEXT_WHITE,
            font=Fonts.BODY,
            dropdown_fg_color=Colors.SURFACE,
            dropdown_text_color=Colors.TEXT_PRIMARY,
            dropdown_hover_color=Colors.SURFACE_HOVER,
            command=self.on_filter
        )

        self.status_filter.grid(
            row=0,
            column=1
        )

        ctk.CTkLabel(
            history_card,
            text=(
                "Search by date, activity, "
                "description or duration."
            ),
            font=Fonts.CAPTION,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )


        # ==================================
        # ACTIVITY TABLE
        # ==================================

        table_container = ctk.CTkFrame(
            history_card,
            fg_color=Colors.SURFACE,
            corner_radius=8,
            border_width=1,
            border_color=Colors.BORDER
        )

        table_container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 12)
        )

        table_container.columnconfigure(
            0,
            weight=1
        )

        table_container.rowconfigure(
            0,
            weight=1
        )

        columns = (
            "time",
            "activity",
            "description",
            "duration",
            "status"
        )

        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            height=10,
            style="Activity.Treeview",
            selectmode="browse"
        )

        self.tree.heading(
            "time",
            text="Date / Time"
        )

        self.tree.heading(
            "activity",
            text="Activity"
        )

        self.tree.heading(
            "description",
            text="Description"
        )

        self.tree.heading(
            "duration",
            text="Duration"
        )

        self.tree.heading(
            "status",
            text="Status"
        )


        # Table column widths
        self.tree.column(
            "time",
            width=155,
            minwidth=140,
            anchor="w",
            stretch=False
        )

        self.tree.column(
            "activity",
            width=155,
            minwidth=130,
            anchor="w",
            stretch=False
        )

        self.tree.column(
            "description",
            width=250,
            minwidth=150,
            anchor="w",
            stretch=True
        )

        self.tree.column(
            "duration",
            width=110,
            minwidth=100,
            anchor="center",
            stretch=False
        )

        self.tree.column(
            "status",
            width=90,
            minwidth=80,
            anchor="center",
            stretch=False
        )

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(2, 0),
            pady=(2, 0)
        )


        # Vertical scrollbar
        vertical_scroll = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.tree.yview
        )

        vertical_scroll.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 2)
        )


        # Horizontal scrollbar
        horizontal_scroll = ttk.Scrollbar(
            table_container,
            orient="horizontal",
            command=self.tree.xview
        )

        horizontal_scroll.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 2)
        )

        self.tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )


        # Status colors
        self.tree.tag_configure(
            "success_even",
            foreground=Colors.SUCCESS,
            background=Colors.SURFACE
        )

        self.tree.tag_configure(
            "success_odd",
            foreground=Colors.SUCCESS,
            background=Colors.BACKGROUND
        )

        self.tree.tag_configure(
            "failed_even",
            foreground=Colors.ERROR,
            background=Colors.SURFACE
        )

        self.tree.tag_configure(
            "failed_odd",
            foreground=Colors.ERROR,
            background=Colors.BACKGROUND
        )

        self.tree.tag_configure(
            "default_even",
            foreground=Colors.TEXT_PRIMARY,
            background=Colors.SURFACE
        )

        self.tree.tag_configure(
            "default_odd",
            foreground=Colors.TEXT_PRIMARY,
            background=Colors.BACKGROUND
        )


        # Double-click to view activity details
        self.tree.bind(
            "<Double-1>",
            self.show_activity_details
        )


        # ==================================
        # TABLE INFORMATION
        # ==================================

        self.table_info = ctk.CTkLabel(
            history_card,
            text="Showing 0 of 0 activities",
            font=Fonts.SMALL,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        )

        self.table_info.pack(
            fill="x",
            padx=20,
            pady=(0, 10)
        )

        ctk.CTkLabel(
            history_card,
            text=(
                "Double-click an activity to view "
                "its complete details."
            ),
            font=Fonts.CAPTION,
            text_color=Colors.TEXT_MUTED,
            anchor="w"
        ).pack(
            fill="x",
            padx=20,
            pady=(0, 12)
        )

        Divider(history_card).pack(
            fill="x",
            padx=20,
            pady=(0, 16)
        )


        # ==================================
        # ACTION BUTTONS
        # ==================================

        actions = ctk.CTkFrame(
            history_card,
            fg_color="transparent"
        )

        actions.pack(
            fill="x",
            padx=20,
            pady=(0, 20)
        )

        SecondaryButton(
            actions,
            text="Refresh Log",
            width=120,
            command=self.refresh_log
        ).pack(
            side="left",
            padx=(0, 8)
        )

        SecondaryButton(
            actions,
            text="Reset Filter",
            width=120,
            command=self.reset_filter
        ).pack(
            side="left"
        )

        DangerButton(
            actions,
            text="Clear Log",
            width=110,
            command=self.clear_log
        ).pack(
            side="right"
        )

        PrimaryButton(
            actions,
            text="Export CSV",
            width=120,
            command=self.export_log
        ).pack(
            side="right",
            padx=(0, 8)
        )


        # ==================================
        # SESSION INFORMATION
        # ==================================

        information_card = Card(
            self,
            fg_color=Colors.INFO_LIGHT,
            border_color="#BAE6FD"
        )

        information_card.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 16)
        )

        ctk.CTkLabel(
            information_card,
            text="Session Activity",
            font=Fonts.BODY_BOLD,
            text_color=Colors.INFO,
            anchor="w"
        ).pack(
            fill="x",
            padx=16,
            pady=(12, 4)
        )

        ctk.CTkLabel(
            information_card,
            text=(
                "Activities are recorded during the "
                "current application session. "
                "Export your logs before closing "
                "the application to keep a copy."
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
            row=4,
            column=0,
            sticky="ew",
            padx=24,
            pady=(0, 24)
        )

        self.local_status = StatusMessage(
            footer,
            text="Activity monitoring ready."
        )

        self.local_status.pack(
            side="left"
        )


    # ======================================
    # GET ALL ACTIVITIES
    # ======================================

    def get_activities(self):

        return list(
            activity_log.activity_data
        )


    # ======================================
    # UPDATE STATISTICS
    # ======================================

    def update_statistics(self):

        activities = self.get_activities()

        total = len(activities)

        successful = sum(
            1
            for activity in activities
            if str(activity[4]).strip().lower()
            == "berhasil"
        )

        failed = sum(
            1
            for activity in activities
            if str(activity[4]).strip().lower()
            == "gagal"
        )

        self.total_card.set_value(
            str(total)
        )

        self.success_card.set_value(
            str(successful)
        )

        self.failed_card.set_value(
            str(failed)
        )


    # ======================================
    # SEARCH AND FILTER ACTIVITIES
    # ======================================

    def get_filtered_activities(self):

        activities = self.get_activities()

        keyword = self.search_var.get().strip().lower()

        selected_status = self.status_var.get()

        results = []

        for activity in activities:

            status = str(activity[4]).strip()

            if selected_status != "All Status":

                if status.lower() != selected_status.lower():

                    continue

            if keyword:

                searchable_text = " ".join(
                    str(value)
                    for value in activity
                ).lower()

                if keyword not in searchable_text:

                    continue

            results.append(activity)

        return results


    # ======================================
    # UPDATE ACTIVITY TABLE
    # ======================================

    def update_table(self):

        for item in self.tree.get_children():

            self.tree.delete(item)

        activities = self.get_filtered_activities()

        # Newest activities appear first
        activities = list(
            reversed(activities)
        )

        for index, activity in enumerate(activities):

            status = str(
                activity[4]
            ).strip().lower()

            if status == "berhasil":

                tag_prefix = "success"

            elif status == "gagal":

                tag_prefix = "failed"

            else:

                tag_prefix = "default"

            row_type = (
                "even"
                if index % 2 == 0
                else "odd"
            )

            tag = f"{tag_prefix}_{row_type}"

            self.tree.insert(
                "",
                "end",
                values=activity,
                tags=(tag,)
            )

        total = len(
            activity_log.activity_data
        )

        self.table_info.configure(
            text=(
                f"Showing {len(activities)} "
                f"of {total} activities"
            )
        )

        if not activities:

            self.local_status.set_status(
                "No matching activities."
            )

        else:

            self.local_status.set_status(
                f"{len(activities)} activities displayed.",
                "success"
            )


    # ======================================
    # SEARCH CALLBACK
    # ======================================

    def on_search(self, *args):

        self.update_table()


    # ======================================
    # FILTER CALLBACK
    # ======================================

    def on_filter(self, selected_status):

        self.update_table()


    # ======================================
    # RESET FILTER
    # ======================================

    def reset_filter(self):

        self.search_var.set("")

        self.status_var.set(
            "All Status"
        )

        self.update_table()

        self.app.set_status(
            "Activity filters reset."
        )


    # ======================================
    # REFRESH ACTIVITY LOG
    # ======================================

    def refresh(self):

        self.update_statistics()

        self.update_table()


    def refresh_log(self):

        self.refresh()

        self.app.set_status(
            "Activity log refreshed.",
            "success"
        )


    # ======================================
    # SHOW ACTIVITY DETAILS
    # ======================================

    def show_activity_details(self, event):

        item_id = self.tree.identify_row(
            event.y
        )

        if not item_id:

            return

        values = self.tree.item(
            item_id,
            "values"
        )

        if len(values) != 5:

            return

        (
            date_time,
            activity,
            description,
            duration,
            status
        ) = values

        details_window = ctk.CTkToplevel(
            self
        )

        details_window.title(
            "Activity Details"
        )

        details_window.geometry(
            "560x460"
        )

        details_window.minsize(
            480,
            400
        )

        details_window.configure(
            fg_color=Colors.BACKGROUND
        )

        details_window.transient(
            self.winfo_toplevel()
        )

        details_window.grab_set()

        details_window.columnconfigure(
            0,
            weight=1
        )

        details_window.rowconfigure(
            1,
            weight=1
        )

        PageHeader(
            details_window,
            title="Activity Details",
            subtitle="Complete operation information"
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(20, 12)
        )

        detail_card = Card(
            details_window
        )

        detail_card.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=20,
            pady=(0, 12)
        )

        detail_text = ctk.CTkTextbox(
            detail_card,
            fg_color=Colors.SURFACE,
            text_color=Colors.TEXT_PRIMARY,
            font=Fonts.BODY,
            wrap="word",
            border_width=0
        )

        detail_text.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        detail_text.insert(
            "1.0",
            f"Date / Time\n{date_time}\n\n"
            f"Activity\n{activity}\n\n"
            f"Description\n{description}\n\n"
            f"Duration\n{duration}\n\n"
            f"Status\n{status}"
        )

        detail_text.configure(
            state="disabled"
        )

        PrimaryButton(
            details_window,
            text="Close",
            width=110,
            command=details_window.destroy
        ).grid(
            row=2,
            column=0,
            sticky="e",
            padx=20,
            pady=(0, 20)
        )

        details_window.focus_set()


    # ======================================
    # CSV CELL SAFETY
    # ======================================

    def safe_csv_value(self, value):

        text = str(value)

        if text.lstrip().startswith(
            ("=", "+", "-", "@")
        ):

            if text != "-":

                return "'" + text

        return text


    # ======================================
    # EXPORT ACTIVITY LOG
    # ======================================

    def export_log(self):

        activities = self.get_activities()

        if not activities:

            messagebox.showwarning(
                "No Activities",
                "There are no activities to export.",
                parent=self.winfo_toplevel()
            )

            return

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        output_path = filedialog.asksaveasfilename(
            parent=self.winfo_toplevel(),
            title="Export Activity Log",
            initialfile=(
                f"RSA_Activity_Log_{timestamp}.csv"
            ),
            defaultextension=".csv",
            filetypes=[
                ("CSV File", "*.csv")
            ]
        )

        if not output_path:

            return

        try:

            with open(
                output_path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Date / Time",
                    "Activity",
                    "Description",
                    "Duration",
                    "Status"
                ])

                for activity in activities:

                    writer.writerow([
                        self.safe_csv_value(value)
                        for value in activity
                    ])

            self.local_status.set_status(
                "Activity log exported successfully.",
                "success"
            )

            self.app.set_status(
                "Activity log exported successfully.",
                "success"
            )

            messagebox.showinfo(
                "Export Complete",
                f"{len(activities)} activities exported.\n\n"
                f"Saved to:\n{output_path}",
                parent=self.winfo_toplevel()
            )

        except (
            OSError,
            csv.Error
        ) as error:

            self.local_status.set_status(
                "Unable to export activity log.",
                "error"
            )

            self.app.set_status(
                "Activity log export failed.",
                "error"
            )

            messagebox.showerror(
                "Export Failed",
                str(error),
                parent=self.winfo_toplevel()
            )


    # ======================================
    # CLEAR ACTIVITY LOG
    # ======================================

    def clear_log(self):

        if not activity_log.activity_data:

            messagebox.showinfo(
                "Activity Log",
                "There are no activities to clear.",
                parent=self.winfo_toplevel()
            )

            return

        confirmation = messagebox.askyesno(
            "Clear Activity Log",
            "Are you sure you want to clear all activities?\n\n"
            "This action cannot be undone.\n"
            "Export the log first if you need a copy.",
            icon="warning",
            parent=self.winfo_toplevel()
        )

        if not confirmation:

            return

        activity_log.activity_data.clear()

        self.search_var.set("")

        self.status_var.set(
            "All Status"
        )

        self.refresh()

        self.local_status.set_status(
            "Activity log cleared successfully.",
            "success"
        )

        self.app.set_status(
            "Activity log cleared.",
            "success"
        )
