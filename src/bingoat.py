# import pandas as pd
from argparse import ArgumentParser
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)
import time


class BingoFrame:
    def __init__(self, master):
        self.frame = tk.Frame(master)
        self.sub_frames = {}
        self.widgets = {}


class BingoElem:
    def __init__(self, level: int, content: str) -> None:
        self.level = level
        self.content = content


class BingoGrid:
    def __init__(self, size: int, level: int, type: int) -> None:
        self.size = size
        self.level = level
        self.type = type


class BinGoat(tk.Tk):

    def __init__(
        self,
    ) -> None:
        super().__init__()

        # Logic init
        self.source_dir = None
        self.file_list = []
        self.open_file = None
        self.open_file_name = None
        self.delete_file_name = None
        self.selected_file = None
        self.selected_elem = None
        self.diff = 0

        self.geometry("1280x720")
        self.title("BinGoat : Bingo grid generator")
        label_welcome = tk.Label(
            self, text="Welcome in BinGoat : Bingo grid generator !"
        )
        label_welcome.config(font=("Courier", 14))
        label_welcome.pack()
        self.init_frames()
        self.show_welcome_frame()

        return

    # init functions

    def init_frames(self):

        # define MAIN FRAME : welcome frame
        welcome_frame = BingoFrame(self)
        welcome_frame.widgets["text_guide"] = tk.StringVar()
        welcome_frame.widgets["label_guide"] = tk.Label(
            welcome_frame.frame,
            textvariable=welcome_frame.widgets["text_guide"],
        )
        welcome_frame.widgets["stringvar_select_folder"] = tk.StringVar()
        welcome_frame.widgets["button_select_folder"] = tk.Button(
            welcome_frame.frame,
            textvariable=welcome_frame.widgets["stringvar_select_folder"],
            command=self.change_folder,
        )
        self.welcome_frame = welcome_frame

        # define SUBFRAME : database selection frame
        database_selection_frame = BingoFrame(welcome_frame.frame)
        database_selection_frame.frame.columnconfigure(0, weight=1)
        database_selection_frame.frame.columnconfigure(1, weight=0)
        database_selection_frame.frame.columnconfigure(2, weight=0)
        database_selection_frame.frame.columnconfigure(3, weight=0)
        database_selection_frame.frame.columnconfigure(4, weight=1)
        database_selection_frame.widgets["listbox_file_list"] = tk.Listbox(
            database_selection_frame.frame,
            selectmode="single",
            height=min(10, len(self.file_list)),
            width=50,
        )
        database_selection_frame.widgets["listbox_file_list"].bind(
            "<<ListboxSelect>>", self.on_select_file
        )
        database_selection_frame.widgets["button_create_database"] = tk.Button(
            database_selection_frame.frame,
            text="Create a new database",
            command=self.create_database,
        )
        database_selection_frame.widgets["button_delete_database"] = tk.Button(
            database_selection_frame.frame,
            text="Delete database",
            command=self.delete_database,
        )
        database_selection_frame.widgets["button_open_database"] = tk.Button(
            database_selection_frame.frame,
            text="Open database",
            command=self.open_database,
        )
        welcome_frame.sub_frames["frame_database_selection"] = (
            database_selection_frame
        )

        # define SUBFRAME : database creation frame
        database_creation_frame = BingoFrame(database_selection_frame.frame)
        database_creation_frame.widgets["stringvar_database_creation_guide"] = (
            tk.StringVar()
        )
        database_creation_frame.widgets["label_database_creation_guide"] = (
            tk.Label(
                database_creation_frame.frame,
                textvariable=database_creation_frame.widgets[
                    "stringvar_database_creation_guide"
                ],
            )
        )
        database_creation_frame.widgets["text_new_database_name"] = tk.Text(
            database_creation_frame.frame, height=1
        )
        database_creation_frame.widgets["button_validate_database_creation"] = (
            tk.Button(
                database_creation_frame.frame,
                text="Create.",
                command=self.confirm_database_name,
            )
        )
        database_selection_frame.sub_frames["frame_database_creation"] = (
            database_creation_frame
        )

        # define SUBFRAME : database deletion frame
        database_deletion_frame = BingoFrame(database_selection_frame.frame)
        database_deletion_frame.frame.columnconfigure(0, weight=1)
        database_deletion_frame.frame.columnconfigure(1, weight=1)
        database_deletion_frame.widgets["stringvar_delete_confirmation"] = (
            tk.StringVar()
        )
        database_deletion_frame.widgets["label_delete_confirmation"] = tk.Label(
            database_deletion_frame.frame,
            textvariable=database_deletion_frame.widgets[
                "stringvar_delete_confirmation"
            ],
            fg="red",
        )
        database_deletion_frame.widgets["button_unconfirm_deletion"] = (
            tk.Button(
                database_deletion_frame.frame,
                text="No.",
                command=self.unconfirm_delete_database,
            )
        )
        database_deletion_frame.widgets["button_confirm_deletion"] = tk.Button(
            database_deletion_frame.frame,
            text="Yes.",
            bg="red",
            command=self.confirm_delete_database,
        )
        database_selection_frame.sub_frames["frame_database_deletion"] = (
            database_deletion_frame
        )

        # define MAIN FRAME : main app frame

        main_frame = BingoFrame(self)
        main_frame.widgets["button_back"] = tk.Button(
            main_frame.frame, text="<-- GO BACK", command=self.go_back
        )
        self.main_frame = main_frame

        # Main app frame
        # self.frame_main_app = tk.Frame()
        # button_back = tk.Button(
        #     self.frame_main_app,
        #     text="<-- GO BACK",
        #     command=self.go_back,
        # )
        # button_back.pack(
        #     anchor=tk.NW,
        # )
        # frame_bingo = tk.Frame(self.frame_main_app)
        # frame_bingo.pack(side="left", expand=True, fill="both")
        # frame_righ_drawer = tk.Frame(self.frame_main_app)
        # frame_righ_drawer.columnconfigure(1, weight=1)
        # frame_righ_drawer.pack(side="right", fill="y")
        # frame_database_manager = tk.Frame(frame_righ_drawer)
        # frame_database_manager.pack(side="top")
        # frame_control_panel = tk.Frame(frame_righ_drawer)
        # frame_control_panel.columnconfigure(1, weight=1)
        # frame_control_panel.pack(side="bottom")
        # self.text_open_file_name = tk.StringVar()
        # label_bingo = tk.Label(
        #     frame_bingo, textvariable=self.text_open_file_name
        # )
        # label_bingo.config(font=("Courier", 14))
        # label_bingo.pack()
        # label_database_manager = tk.Label(
        #     frame_database_manager, text="Database Manager"
        # )
        # label_database_manager.config(font=("Courier", 14))
        # label_database_manager.grid(
        #     row=0,
        # )
        # label_control_panel = tk.Label(
        #     frame_control_panel, text="Control Panel"
        # )
        # label_control_panel.config(font=("Courier", 14))
        # label_control_panel.grid(row=0)
        # self.list_box_elem = tk.Listbox(
        #     frame_database_manager,
        #     selectmode=tk.SINGLE,
        #     height=15,
        #     width=60,
        # )
        # self.button_add_elem = tk.Button(
        #     frame_database_manager,
        #     text="Add Item.",
        #     command=self.add_elem,
        # )
        # self.button_delete_elem = tk.Button(
        #     frame_database_manager,
        #     text="Delete Item",
        #     command=self.delete_elem,
        # )
        # self.list_box_elem.bind("<<ListboxSelect>>", self.on_select_elem)
        # self.list_box_elem.grid(row=1, columnspan=2)
        # self.button_add_elem.grid(row=2, column=0)
        # self.button_delete_elem.grid(row=2, column=1)
        # self.button_add_elem["state"] = "disabled"
        # self.button_delete_elem["state"] = "disabled"
        # frame_new_elem = tk.Frame(frame_database_manager)
        # frame_new_elem.columnconfigure(0, weight=1)
        # frame_new_elem.columnconfigure(1, weight=1)
        # frame_new_elem.columnconfigure(2, weight=1)
        # label_difficulty = tk.Label(
        #     frame_new_elem, text="New item difficulty :"
        # )
        # self.radio_1 = tk.Radiobutton(
        #     frame_new_elem,
        #     text="1",
        #     variable=self.diff,
        #     value=1,
        #     command=self.on_diff_choice,
        # )
        # self.radio_2 = tk.Radiobutton(
        #     frame_new_elem,
        #     text="2",
        #     variable=self.diff,
        #     value=2,
        #     command=self.on_diff_choice,
        # )
        # self.radio_3 = tk.Radiobutton(
        #     frame_new_elem,
        #     text="3",
        #     variable=self.diff,
        #     value=3,
        #     command=self.on_diff_choice,
        # )
        # label_difficulty.grid(row=0, columnspan=3, sticky="w")
        # self.radio_1.grid(row=1, column=0, sticky="ew")
        # self.radio_2.grid(row=1, column=1, sticky="ew")
        # self.radio_3.grid(row=1, column=2, sticky="ew")
        # label_description = tk.Label(
        #     frame_new_elem, text="New item description : "
        # )
        # self.text_description = tk.Text(frame_new_elem, height=5, width=60)
        # label_description.grid(row=2, columnspan=3, sticky="w")
        # self.text_description.grid(row=3, columnspan=3)
        # frame_new_elem.grid(row=3, columnspan=2, sticky="ew")

    # helpers : hide/show frames

    def show_welcome_frame(self):
        self.welcome_frame.widgets["label_guide"].pack()
        self.welcome_frame.widgets["text_guide"].set(
            "Welcome ! You can start by selecting a folder :"
        )
        self.welcome_frame.widgets["button_select_folder"].pack()
        self.welcome_frame.widgets["stringvar_select_folder"].set(
            "Click to select a folder."
        )
        self.welcome_frame.frame.pack()

    def hide_welcome_frame(self):
        self.unselect_file()
        self.welcome_frame.widgets["label_guide"].pack_forget()
        self.welcome_frame.widgets["button_select_folder"].pack_forget()
        self.welcome_frame.frame.pack_forget()

    def show_database_selection_frame(self):
        self.hide_database_selection_frame()
        database_selection_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ]
        database_selection_frame.widgets["listbox_file_list"].grid(
            row=0, column=1, columnspan=3
        )
        database_selection_frame.widgets["button_create_database"].grid(
            row=1,
            column=1,
        )
        database_selection_frame.widgets["button_delete_database"].grid(
            row=1, column=2
        )
        database_selection_frame.widgets["button_open_database"].grid(
            row=1, column=3
        )
        database_selection_frame.frame.pack()

    def hide_database_selection_frame(self):
        self.unselect_file()
        database_selection_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ]
        database_selection_frame.frame.pack_forget()

    def show_database_creation_frame(self):
        self.hide_database_creation_frame()
        database_creation_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].sub_frames["frame_database_creation"]
        database_creation_frame.widgets[
            "stringvar_database_creation_guide"
        ].set("Please give a name to your new database :")
        database_creation_frame.widgets["label_database_creation_guide"].pack()
        database_creation_frame.widgets["text_new_database_name"].pack()
        database_creation_frame.widgets[
            "button_validate_database_creation"
        ].pack()
        database_creation_frame.frame.grid(row=2, column=0, columnspan=5)

    def hide_database_creation_frame(self):
        self.unselect_file()
        database_creation_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].sub_frames["frame_database_creation"]
        database_creation_frame.widgets["text_new_database_name"].delete(
            1.0, tk.END
        )
        database_creation_frame.widgets[
            "label_database_creation_guide"
        ].pack_forget()
        database_creation_frame.widgets["text_new_database_name"].pack_forget()
        database_creation_frame.widgets[
            "button_validate_database_creation"
        ].pack_forget()
        database_creation_frame.frame.grid_forget()

    def show_database_deletion_frame(self):
        self.hide_database_deletion_frame()
        database_deletion_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].sub_frames["frame_database_deletion"]
        database_deletion_frame.widgets["stringvar_delete_confirmation"].set(
            "Are you sure you want to delete database "
            + str(self.delete_file_name)
            + " ?"
        )
        database_deletion_frame.widgets["label_delete_confirmation"].grid(
            row=0, columnspan=2
        )
        database_deletion_frame.widgets["button_unconfirm_deletion"].grid(
            row=1, column=0, sticky="ew"
        )
        database_deletion_frame.widgets["button_confirm_deletion"].grid(
            row=1, column=1, sticky="ew"
        )
        database_deletion_frame.frame.grid(row=2, column=0, columnspan=5)

    def hide_database_deletion_frame(self):
        self.unselect_file()
        database_deletion_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].sub_frames["frame_database_deletion"]
        database_deletion_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].sub_frames["frame_database_deletion"]
        database_deletion_frame.widgets[
            "label_delete_confirmation"
        ].grid_forget()
        database_deletion_frame.widgets[
            "button_unconfirm_deletion"
        ].grid_forget()
        database_deletion_frame.widgets["button_confirm_deletion"].grid_forget()
        database_deletion_frame.frame.grid_forget()

    def show_main_frame(self):
        self.main_frame.widgets["button_back"].pack(anchor="nw")
        self.main_frame.frame.pack(expand=True, fill="both")

    def hide_main_frame(self):
        self.main_frame.widgets["button_back"].pack_forget()
        self.main_frame.frame.pack_forget()

    # Helpers : tools

    def unselect_file(self):
        self.selected_file = None
        database_selection_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ]
        database_selection_frame.widgets["button_delete_database"][
            "state"
        ] = "disabled"
        database_selection_frame.widgets["button_open_database"][
            "state"
        ] = "disabled"

    def list_sources(self) -> list[str] | None:
        file_list = []
        path = Path(self.source_dir)
        if path.exists() and path.is_dir():
            logDebug(f"Given dir {self.source_dir} exist.")
        else:
            logCritical(
                f"Given dir {self.source_dir} does not exist or is not a directory."
            )
            return
        for file in os.listdir(self.source_dir):
            if file.endswith(".csv"):
                file_list.append(file)
                logDebug(f"{file_list=}")
        return file_list

    def reload_file_list(self) -> None:
        listbox_file_list = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].widgets["listbox_file_list"]
        if listbox_file_list.get(0) != "":
            listbox_file_list.delete(0, tk.END)
        self.file_list = self.list_sources()
        for file_name in self.file_list:
            listbox_file_list.insert(tk.END, file_name)

    # callbacks

    def change_folder(self):
        logDebug(f"Changing folder.")
        self.source_dir = filedialog.askdirectory()
        # Cleaning frames
        self.unselect_file()
        self.hide_database_creation_frame()
        self.reload_file_list()
        # Showing frame
        self.show_database_selection_frame()
        self.welcome_frame.widgets["text_guide"].set(
            "Here are the list of bingo databases in your directory ! You can also switch directory at any time."
        )
        self.welcome_frame.widgets["stringvar_select_folder"].set(
            "Change directory."
        )

    def create_database(self):
        logDebug("Clicked on create database button")
        self.show_database_creation_frame()

    def confirm_database_name(self):
        frame_database_creation = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ].sub_frames["frame_database_creation"]
        text_new_database_name = frame_database_creation.widgets[
            "text_new_database_name"
        ]
        new_file_name = text_new_database_name.get("1.0", "end-1c")
        text_new_database_name.delete(1.0, tk.END)
        try:
            self.open_file = open(
                self.source_dir + "/" + new_file_name + ".csv", "x"
            )
        except Exception as e:
            logError(f"File name invalid. {e}")
            frame_database_creation.widgets[
                "stringvar_database_creation_guide"
            ].set(
                "File name "
                + str(new_file_name)
                + " already exists or is invalid. Please choose another name."
            )
            frame_database_creation.widgets[
                "label_database_creation_guide"
            ].config(fg="red")
            return
        self.reload_file_list()

    def on_select_file(self, event):
        self.hide_database_creation_frame()
        list_box = event.widget
        selection = list_box.curselection()
        if not selection:
            return
        idx = int(selection[0])
        self.selected_file = list_box.get(idx)
        database_selection_frame = self.welcome_frame.sub_frames[
            "frame_database_selection"
        ]
        database_selection_frame.widgets["button_delete_database"][
            "state"
        ] = "normal"
        database_selection_frame.widgets["button_open_database"][
            "state"
        ] = "normal"
        logDebug(self.selected_file)

    def delete_database(self):
        self.delete_file_name = self.selected_file
        self.show_database_deletion_frame()
        logDebug(f"Delete database.")

    def open_database(self):
        self.open_file_name = self.selected_file
        self.hide_database_creation_frame()
        self.hide_database_selection_frame()
        self.hide_welcome_frame()
        logDebug(f"Open database.")
        self.show_main_frame()

    def confirm_delete_database(self):
        if os.path.exists(
            str(self.source_dir) + "/" + str(self.delete_file_name)
        ):
            logDebug(
                f"Removing file {self.source_dir}/{self.delete_file_name}."
            )
            os.remove(str(self.source_dir) + "/" + str(self.delete_file_name))
        else:
            logError(f"The file {self.delete_file_name} does not exist")
        self.hide_database_deletion_frame()
        self.reload_file_list()

    def unconfirm_delete_database(self):
        self.hide_database_deletion_frame()

    def go_back(self) -> None:
        self.hide_main_frame()
        self.show_welcome_frame()

    def on_select_elem(self, event) -> None:
        list_box = event.widget
        selection = list_box.curselection()
        if not selection:
            return
        idx = int(selection[0])
        self.selected_elem = list_box.get(idx)
        self.button_delete_elem["state"] = "normal"

    def add_elem(self):
        pass

    def delete_elem(self):
        pass

    def on_diff_choice(self):
        if self.diff == 1:
            self.radio_2.deselect()
            self.radio_3.deselect()
        elif self.diff == 2:
            self.radio_1.deselect()
            self.radio_3.deselect()
        elif self.diff == 3:
            self.radio_1.deselect()
            self.radio_2.deselect()


def main():
    parser = ArgumentParser()
    # parser.add_argument("source_dir")  # positional argument
    parser.add_argument(
        "-c",
        "--log-console-level",
        dest="log_console_level",
        default="info",
        choices=["debug", "info", "warning", "error", "critical"],
    )
    parser.add_argument(
        "-f",
        "--log-file-level",
        dest="log_file_level",
        default="debug",
        choices=["debug", "info", "warning", "error", "critical"],
    )
    args = parser.parse_args()

    configure_logger(
        "BinGoat", ".bingoat_logs", args.log_console_level, args.log_file_level
    )
    logInfo("Test.")
    service = BinGoat()
    service.mainloop()
    # service.run()


if __name__ == "__main__":
    main()
