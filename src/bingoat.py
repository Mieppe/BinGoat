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
        self.directory_selected = False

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
        self.list_box = tk.Listbox(
            self.frame_file_list,
            selectmode=tk.SINGLE,
            height=min(10, len(self.file_list)),
            width=50,
        )
        self.list_box.pack()
        button_create = tk.Button(
            self.frame_file_list,
            text="Create a new database.",
            command=self.create_database,
        )
        button_create.pack()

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

    # button callbacks

    def change_folder(self):
        logDebug(f"Changing folder.")
        # Cleaning frames
        self.frame_file_list.pack_forget()
        self.frame_database_creator.pack_forget()
        if self.list_box.get(0) != "":
            self.list_box.delete(0, tk.END)
        # Showing frame
        self.frame_file_list.pack()
        self.source_dir = filedialog.askdirectory()
        self.text_guide.set(
            "Here are the list of bingo databases in your directory ! You can also switch directory at any time."
        )
        self.text_select_folder.set("Change directory.")
        self.file_list = self.list_sources()
        for file_name in self.file_list:
            self.list_box.insert(tk.END, file_name)

    def create_database(self):
        self.frame_database_creator.pack()

    def confirm_database_name(self):
        new_file_name = self.text_newfile.get("1.0", "end-1c")
        label = tk.Label(
            self.frame_database_creator, text="BITE ! " + str(new_file_name)
        )
        label.pack()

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
