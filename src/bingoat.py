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
        self.selected_file = None

        # Main frame init
        self.geometry("1280x720")
        self.title("BinGoat : Bingo grid generator")
        label_welcome = tk.Label(
            self, text="Welcome in BinGoat : Bingo grid generator !"
        )
        label_welcome.config(font=("Courier", 14))
        label_welcome.pack()

        self.text_guide = tk.StringVar()
        self.text_guide.set("Welcome ! You can start by selecting a folder :")
        label_guide = tk.Label(self, textvariable=self.text_guide)
        label_guide.pack()
        self.text_select_folder = tk.StringVar()
        self.text_select_folder.set("Click to select a folder.")
        button_folder = tk.Button(
            self,
            textvariable=self.text_select_folder,
            command=self.change_folder,
        )
        button_folder.pack()

        # File list frame init
        self.frame_file_list = tk.Frame()
        self.frame_file_list.columnconfigure(1, weight=1)
        self.list_box = tk.Listbox(
            self.frame_file_list,
            selectmode=tk.SINGLE,
            height=min(10, len(self.file_list)),
            width=50,
        )
        self.list_box.bind("<<ListboxSelect>>", self.on_select_file)
        self.button_create = tk.Button(
            self.frame_file_list,
            text="Create a new database.",
            command=self.create_database,
        )
        self.button_delete = tk.Button(
            self.frame_file_list,
            text="Delete database.",
            command=self.delete_database,
        )
        self.button_delete["state"] = "disabled"
        self.button_open = tk.Button(
            self.frame_file_list,
            text="Open database.",
            command=self.open_database,
        )
        self.button_open["state"] = "disabled"
        self.list_box.grid(row=0, columnspan=3)
        self.button_create.grid(row=1, column=0)
        self.button_delete.grid(row=1, column=1)
        self.button_open.grid(row=1, column=2)

        # Database creator frame init
        self.frame_database_creator = tk.Frame()
        label_create = tk.Label(
            self.frame_database_creator,
            text="Please give a name to your new database :",
        )
        label_create.pack()
        self.text_newfile = tk.Text(self.frame_database_creator, height=1)
        self.text_newfile.pack()
        button_validate = tk.Button(
            self.frame_database_creator,
            text="Create.",
            command=self.confirm_database_name,
        )
        button_validate.pack()

        # Database deletion frame init
        self.frame_database_deletion = tk.Frame()
        self.frame_database_deletion.columnconfigure(1, weight=1)
        self.text_delete_confirm = tk.StringVar()
        label_delete = tk.Label(
            self.frame_database_deletion,
            textvariable=self.text_delete_confirm,
            fg="red",
        )
        button_confirm = tk.Button(
            self.frame_database_deletion,
            text="Yes.",
            bg="red",
            command=self.confirm_delete_database,
        )
        button_unconfirm = tk.Button(
            self.frame_database_deletion,
            text="No.",
            command=self.unconfirm_delete_database,
        )
        label_delete.grid(row=0, columnspan=2)
        button_confirm.grid(row=1, column=0)
        button_unconfirm.grid(row=1, column=1)

    # callbacks

    def change_folder(self):
        logDebug(f"Changing folder.")
        self.source_dir = filedialog.askdirectory()
        # Cleaning frames
        self.unselect_file()
        self.text_newfile.delete(1.0, tk.END)
        self.frame_database_creator.pack_forget()
        self.reload_file_list()
        # Showing frame
        self.frame_file_list.pack()
        self.text_guide.set(
            "Here are the list of bingo databases in your directory ! You can also switch directory at any time."
        )
        self.text_select_folder.set("Change directory.")

    def create_database(self):
        self.frame_database_creator.pack()
        self.unselect_file()

    def confirm_database_name(self):
        new_file_name = self.text_newfile.get("1.0", "end-1c")
        self.text_newfile.delete(1.0, tk.END)
        try:
            self.open_file = open(
                self.source_dir + "/" + new_file_name + ".csv", "x"
            )
        except Exception as e:
            logError(f"File name invalid. {e}")
            label = tk.Label(
                self.frame_database_creator,
                text="File name "
                + str(new_file_name)
                + " already exists or is invalid. Please choose another name.",
            )
            label.pack()
            return
        self.reload_file_list()

    def delete_database(self):
        self.text_newfile.delete(1.0, tk.END)
        self.frame_database_creator.pack_forget()
        self.text_delete_confirm.set(
            "Are you sure you want to delete database "
            + str(self.selected_file)
            + " ?"
        )
        self.frame_database_deletion.pack()
        logDebug(f"Delete database.")

    def open_database(self):
        self.text_newfile.delete(1.0, tk.END)
        self.frame_database_creator.pack_forget()
        self.unselect_file()
        logDebug(f"Open database.")

    def on_select_file(self, event):
        self.text_newfile.delete(1.0, tk.END)
        self.frame_database_creator.pack_forget()
        list_box = event.widget
        selection = list_box.curselection()
        if not selection:
            return
        idx = int(selection[0])
        self.selected_file = list_box.get(idx)
        self.button_delete["state"] = "normal"
        self.button_open["state"] = "normal"
        logDebug(self.selected_file)

    def unselect_file(self):
        self.selected_file = None
        self.button_delete["state"] = "disabled"
        self.button_open["state"] = "disabled"

    def confirm_delete_database(self):
        if os.path.exists(str(self.source_dir) + "/" + str(self.selected_file)):
            logDebug(f"Removing file {self.source_dir}/{self.selected_file}.")
            os.remove(str(self.source_dir) + "/" + str(self.selected_file))
        else:
            logError(f"The file {self.selected_file} does not exist")
        self.unselect_file()
        self.reload_file_list()
        self.frame_database_deletion.pack_forget()

    def unconfirm_delete_database(self):
        self.frame_database_deletion.pack_forget()

    # helpers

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
        if self.list_box.get(0) != "":
            self.list_box.delete(0, tk.END)
        self.file_list = self.list_sources()
        for file_name in self.file_list:
            self.list_box.insert(tk.END, file_name)

    def create_new_database(self, name) -> None:
        pass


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
