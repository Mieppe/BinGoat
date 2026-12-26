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
import numpy as np
import time
import copy
import random

# todo : dans load il faut que je vire le \n après le load pour pas avoir une sorte de fleche vers le bas
# todo : et idk pk j'ai toujours 0 en fifficulty il doit y avoir un truc pas connecté quelque part


class BingoFrame:
    def __init__(self, master):
        self.frame = tk.Frame(master)
        self.sub_frames = {}
        self.widgets = {}


class BingoElem:
    def __init__(self, level: int, content: str, id: int | None) -> None:
        self.level = level
        self.content = content
        self.id = id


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
        self.open_file_name = None
        self.delete_file_name = None
        self.selected_file = None
        self.selected_elem_index = None
        # self.diff = 0
        self.bingo_elem_list = []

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
        # static define
        self.main_frame.widgets["button_back"].pack(anchor="nw")

        # define SUBFRAME : bingo frame

        bingo_frame = BingoFrame(main_frame.frame)
        bingo_frame.widgets["stringvar_open_file_name"] = tk.StringVar()
        bingo_frame.widgets["label_open_file_name"] = tk.Label(
            bingo_frame.frame,
            textvariable=bingo_frame.widgets["stringvar_open_file_name"],
            font=("Courier", 14),
        )
        self.main_frame.sub_frames["frame_bingo"] = bingo_frame
        # static define
        bingo_frame.frame.pack(side="left", expand=True, fill="both")

        # define SUBFRAME : right drawer frame

        right_drawer_frame = BingoFrame(bingo_frame.frame)
        bingo_frame.sub_frames["frame_right_drawer"] = right_drawer_frame
        # static define
        right_drawer_frame.frame.pack(side="right", fill="y")

        # define SUBFRAME : database manager frame

        database_manager_frame = BingoFrame(right_drawer_frame.frame)
        database_manager_frame.frame.columnconfigure(0, weight=1)
        database_manager_frame.frame.columnconfigure(1, weight=1)
        database_manager_frame.widgets["stringvar_database_manager"] = (
            tk.StringVar()
        )
        database_manager_frame.widgets["label_database_manager"] = tk.Label(
            database_manager_frame.frame,
            textvariable=database_manager_frame.widgets[
                "stringvar_database_manager"
            ],
            font=("Courier", 14),
        )
        database_manager_frame.widgets["listbox_elem"] = tk.Listbox(
            database_manager_frame.frame,
            selectmode="single",
            height=10,
            width=60,
        )
        database_manager_frame.widgets["listbox_elem"].bind(
            "<<ListboxSelect>>", self.on_select_elem
        )
        database_manager_frame.widgets["button_add_elem"] = tk.Button(
            database_manager_frame.frame,
            text="Add Item.",
            command=self.add_elem,
        )
        database_manager_frame.widgets["button_delete_elem"] = tk.Button(
            database_manager_frame.frame,
            text="Delete Item.",
            command=self.delete_elem,
        )
        right_drawer_frame.sub_frames["frame_database_manager"] = (
            database_manager_frame
        )
        # static define
        database_manager_frame.widgets["label_database_manager"].grid(
            row=0, columnspan=2
        )
        database_manager_frame.widgets["listbox_elem"].grid(row=1, columnspan=2)
        database_manager_frame.widgets["button_add_elem"].grid(
            row=2, column=0, sticky="ew"
        )
        database_manager_frame.widgets["button_delete_elem"].grid(
            row=2, column=1, sticky="ew"
        )
        # static define
        database_manager_frame.frame.pack(side="top")

        # define SUBFRAME : control panel frame

        control_panel_frame = BingoFrame(right_drawer_frame.frame)
        control_panel_frame.frame.columnconfigure(0, weight=1)
        control_panel_frame.frame.columnconfigure(1, weight=1)
        control_panel_frame.widgets["label_control_panel_title"] = tk.Label(
            control_panel_frame.frame,
            text="Control Panel",
            font=("Courier", 14),
        )
        control_panel_frame.widgets["label_difficulty_choice"] = tk.Label(
            control_panel_frame.frame, text="Choose a bingo difficulty :"
        )
        control_panel_frame.widgets["intvar_grid_diff"] = tk.IntVar()
        control_panel_frame.widgets["radiobutton_grid_diff_1"] = tk.Radiobutton(
            control_panel_frame.frame,
            text="Very easy",
            variable=control_panel_frame.widgets["intvar_grid_diff"],
            value=1,
        )
        control_panel_frame.widgets["radiobutton_grid_diff_2"] = tk.Radiobutton(
            control_panel_frame.frame,
            text="Easy",
            variable=control_panel_frame.widgets["intvar_grid_diff"],
            value=2,
        )
        control_panel_frame.widgets["radiobutton_grid_diff_3"] = tk.Radiobutton(
            control_panel_frame.frame,
            text="Medium",
            variable=control_panel_frame.widgets["intvar_grid_diff"],
            value=3,
        )
        control_panel_frame.widgets["radiobutton_grid_diff_4"] = tk.Radiobutton(
            control_panel_frame.frame,
            text="Hard",
            variable=control_panel_frame.widgets["intvar_grid_diff"],
            value=4,
        )
        control_panel_frame.widgets["radiobutton_grid_diff_5"] = tk.Radiobutton(
            control_panel_frame.frame,
            text="Very hard",
            variable=control_panel_frame.widgets["intvar_grid_diff"],
            value=5,
        )
        control_panel_frame.widgets["button_generate_grid"] = tk.Button(
            control_panel_frame.frame,
            text="Generate.",
            command=self.generate_grid,
        )
        right_drawer_frame.sub_frames["frame_control_panel"] = (
            control_panel_frame
        )
        # static define
        control_panel_frame.widgets["label_control_panel_title"].grid(
            row=0, columnspan=2
        )
        control_panel_frame.widgets["label_difficulty_choice"].grid(
            row=2, column=0, sticky="w"
        )
        control_panel_frame.widgets["radiobutton_grid_diff_1"].grid(
            row=3, column=0, sticky="w"
        )
        control_panel_frame.widgets["radiobutton_grid_diff_2"].grid(
            row=4, column=0, sticky="w"
        )
        control_panel_frame.widgets["radiobutton_grid_diff_3"].grid(
            row=5, column=0, sticky="w"
        )
        control_panel_frame.widgets["radiobutton_grid_diff_4"].grid(
            row=6, column=0, sticky="w"
        )
        control_panel_frame.widgets["radiobutton_grid_diff_5"].grid(
            row=7, column=0, sticky="w"
        )
        control_panel_frame.widgets["button_generate_grid"].grid(
            row=2, column=1
        )
        control_panel_frame.frame.pack(side="bottom")

        # define SUBFRAME : new elem frame

        new_elem_frame = BingoFrame(database_manager_frame.frame)
        new_elem_frame.frame.columnconfigure(0, weight=1)
        new_elem_frame.frame.columnconfigure(1, weight=1)
        new_elem_frame.frame.columnconfigure(2, weight=1)
        new_elem_frame.widgets["label_difficulty"] = tk.Label(
            new_elem_frame.frame, text="New item difficulty :"
        )
        new_elem_frame.widgets["intvar_difficulty"] = tk.IntVar()
        new_elem_frame.widgets["radiobutton_difficulty_1"] = tk.Radiobutton(
            new_elem_frame.frame,
            text="1",
            variable=new_elem_frame.widgets["intvar_difficulty"],
            value=1,
            # command=self.on_diff_choice,
        )
        new_elem_frame.widgets["radiobutton_difficulty_2"] = tk.Radiobutton(
            new_elem_frame.frame,
            text="2",
            variable=new_elem_frame.widgets["intvar_difficulty"],
            value=2,
            # command=self.on_diff_choice,
        )
        new_elem_frame.widgets["radiobutton_difficulty_3"] = tk.Radiobutton(
            new_elem_frame.frame,
            text="3",
            variable=new_elem_frame.widgets["intvar_difficulty"],
            value=3,
            # command=self.on_diff_choice,
        )
        new_elem_frame.widgets["label_description"] = tk.Label(
            new_elem_frame.frame, text="New item description :"
        )
        new_elem_frame.widgets["text_description"] = tk.Text(
            new_elem_frame.frame, height=5, width=60
        )
        database_manager_frame.sub_frames["frame_new_elem"] = new_elem_frame
        # static define
        new_elem_frame.widgets["label_difficulty"].grid(
            row=0, columnspan=3, sticky="w"
        )
        new_elem_frame.widgets["radiobutton_difficulty_1"].grid(
            row=1, column=0, sticky="ew"
        )
        new_elem_frame.widgets["radiobutton_difficulty_2"].grid(
            row=1, column=1, sticky="ew"
        )
        new_elem_frame.widgets["radiobutton_difficulty_3"].grid(
            row=1, column=2, sticky="ew"
        )
        new_elem_frame.widgets["label_description"].grid(
            row=2, columnspan=3, sticky="w"
        )
        new_elem_frame.widgets["text_description"].grid(row=3, columnspan=3)
        new_elem_frame.frame.grid(row=3, columnspan=2, sticky="ew")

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
        self.main_frame.frame.pack(expand=True, fill="both")
        # TODO show all frames inside main frame that are not static
        # TODO stabilize parts of frames that never changes, should not be packed and forget each time, coul be set once and for all in init function (subparts of each section)
        self.unselect_elem()

    def hide_main_frame(self):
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

    def unselect_elem(self):
        self.selected_elem_index = None
        self.main_frame.sub_frames["frame_bingo"].sub_frames[
            "frame_right_drawer"
        ].sub_frames["frame_database_manager"].widgets["button_delete_elem"][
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

    def reload_item_list(self) -> None:
        listbox_item_list = (
            self.main_frame.sub_frames["frame_bingo"]
            .sub_frames["frame_right_drawer"]
            .sub_frames["frame_database_manager"]
            .widgets["listbox_elem"]
        )
        if listbox_item_list.get(0) != "":
            listbox_item_list.delete(0, tk.END)
        for item in self.bingo_elem_list:
            listbox_item_list.insert(
                tk.END, f"Diff {item.level} | {item.content}"
            )

    def get_new_id(self) -> int:
        used_id_list = []
        for item in self.bingo_elem_list:
            used_id_list.append(item.id)
        new_id = 0
        while new_id in used_id_list:
            new_id += 1
        return new_id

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
            with open(
                self.source_dir + "/" + new_file_name + ".csv", "x"
            ) as file:
                logDebug(f"Create new file {file}")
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

    def on_select_elem(self, event) -> None:
        list_box = event.widget
        selection = list_box.curselection()
        if not selection:
            return
        idx = int(selection[0])
        self.selected_elem_index = idx
        self.main_frame.sub_frames["frame_bingo"].sub_frames[
            "frame_right_drawer"
        ].sub_frames["frame_database_manager"].widgets["button_delete_elem"][
            "state"
        ] = "normal"
        # TODO : harmonize with on_select file + deselect when doing other stuff

    def delete_database(self):
        self.delete_file_name = self.selected_file
        self.show_database_deletion_frame()
        logDebug(f"Delete database.")

    def open_database(self):
        self.open_file_name = self.selected_file
        self.hide_database_creation_frame()
        self.hide_database_selection_frame()
        self.hide_welcome_frame()
        with open(self.source_dir + "/" + self.open_file_name, "r") as file:
            for line in file:
                line_parts = line.split(";")
                line_parts[2] = line_parts[2].replace("\n", "")
                self.bingo_elem_list.append(
                    BingoElem(
                        int(line_parts[1]),
                        str(line_parts[2]),
                        int(line_parts[0]),
                    )
                )
        logDebug(f"Open database {self.open_file_name}.")
        self.show_main_frame()
        self.reload_item_list()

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
        self.unselect_elem()
        self.bingo_elem_list = []

    def add_elem(self):
        logDebug(f"Add elem")
        self.unselect_elem()
        new_elem_frame = (
            self.main_frame.sub_frames["frame_bingo"]
            .sub_frames["frame_right_drawer"]
            .sub_frames["frame_database_manager"]
            .sub_frames["frame_new_elem"]
        )
        difficulty = new_elem_frame.widgets["intvar_difficulty"].get()
        description = new_elem_frame.widgets["text_description"].get(
            "1.0", "end-1c"
        )
        description = description.replace("\n", " ")
        new_elem_frame.widgets["text_description"].delete(1.0, tk.END)
        new_id = self.get_new_id()
        logDebug(f"New elem : {new_id=} / {difficulty=} / {description=}")
        self.bingo_elem_list.append(BingoElem(difficulty, description, new_id))
        with open(self.source_dir + "/" + self.open_file_name, "a") as file:
            file.write(
                str(new_id)
                + ";"
                + str(difficulty)
                + ";"
                + str(description)
                + "\n"
            )
        self.reload_item_list()

    def delete_elem(self):
        line_to_delete = self.selected_elem_index
        logDebug(f"Deleting line nb {line_to_delete}")
        deleted_item = self.bingo_elem_list.pop(line_to_delete)
        logDebug(
            f"Deleted elem from list {deleted_item.id=}, {deleted_item.level=}, {deleted_item.content=}"
        )
        self.unselect_elem()
        lines = None
        with open(self.source_dir + "/" + self.open_file_name, "r") as file:
            lines = file.readlines()
        with open(self.source_dir + "/" + self.open_file_name, "w") as file_new:
            line_counter = 0
            for line in lines:
                if line_counter != line_to_delete:
                    file_new.write(line)
                else:
                    logDebug(f"Deleted elem from file {line=}")
                line_counter += 1
        self.reload_item_list()

    """
    
    moy 9, +-1

    11313
    23121
    32012
    23211
    11233

    
    """

    def generate_grid(self):
        # ? stub
        grid_diff = [
            [1, 1, 3, 1, 3],
            [2, 3, 1, 2, 1],
            [3, 2, 0, 1, 2],
            [2, 3, 2, 1, 1],
            [1, 1, 2, 3, 3],
        ]
        # ? stub
        diff_1_dispo = []
        diff_2_dispo = []
        diff_3_dispo = []
        for item in self.bingo_elem_list:
            logWarning(item.level)
            if item.level == 1:
                logError(f"{item.level=}")
                diff_1_dispo.append(copy.deepcopy(item))
            elif item.level == 2:
                logError(f"{item.level=}")
                diff_2_dispo.append(copy.deepcopy(item))
            else:
                logError(f"{item.level=}")
                diff_3_dispo.append(copy.deepcopy(item))
        logWarning(f"{diff_1_dispo=}")
        logWarning(f"{diff_2_dispo=}")
        logWarning(f"{diff_3_dispo=}")
        grid = copy.deepcopy(grid_diff)
        grid_1D_list = []
        for item in np.nditer(np.array(grid)):
            logInfo(item)
            if item == 1:
                if len(diff_1_dispo):
                    bingo_elem = random.choice(diff_1_dispo)
                    diff_1_dispo.remove(bingo_elem)
                    grid_1D_list.append(copy.deepcopy(bingo_elem.content))
                else:
                    logError("No more elem to choose with difficulty 1...")
                    grid_1D_list.append("JOKER")
            elif item == 2:
                if len(diff_2_dispo):
                    bingo_elem = random.choice(diff_2_dispo)
                    diff_2_dispo.remove(bingo_elem)
                    grid_1D_list.append(copy.deepcopy(bingo_elem.content))
                else:
                    logError("No more elem to choose with difficulty 2...")
                    grid_1D_list.append("JOKER")
            elif item == 3:
                if len(diff_3_dispo):
                    bingo_elem = random.choice(diff_3_dispo)
                    diff_3_dispo.remove(bingo_elem)
                    grid_1D_list.append(copy.deepcopy(bingo_elem.content))
                else:
                    logError("No more elem to choose with difficulty 3...")
                    grid_1D_list.append("JOKER")
            else:
                grid_1D_list.append("JOKER")
            logDebug(f"Pioche : {diff_1_dispo=}")
            logDebug(f"Pioche : {diff_2_dispo=}")
            logDebug(f"Pioche : {diff_3_dispo=}")
        counter_1D = 0
        for i in range(len(grid)):
            logWarning(i)
            for j in range(len(grid[i])):
                grid[i][j] = grid_1D_list[counter_1D]
                counter_1D += 1
        logInfo(f"Bingo Grid : ")
        for i in range(len(grid)):
            logInfo(f"{grid[i]}")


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
