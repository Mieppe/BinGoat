# import pandas as pd
from argparse import ArgumentParser
import os
from pathlib import Path
import tkinter as tk
from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)


class BingoElem:
    def __init__(self, level: int, content: str) -> None:
        self.level = level
        self.content = content


class BingoGrid:
    def __init__(self, size: int, level: int, type: int) -> None:
        self.size = size
        self.level = level
        self.type = type


class BinGoat:

    def __init__(self, source_dir: str) -> None:
        self.source_dir = source_dir

    def list_sources(self) -> list[str] | None:
        file_list = []
        path = Path(self.source_dir)
        if path.exists() and path.is_dir():
            logDebug("Given dir exist.")
        else:
            logCritical(f"Given dir does not exist or is not a directory.")
            return
        for file in os.listdir(self.source_dir):
            if file.endswith(".csv"):
                file_list.append(file)
        return file_list

    def create_new_database(self, name) -> None:
        pass

    def run(self):
        file_list = self.list_sources()
        logInfo(f"files list : {file_list}")

    def hello_world(self):
        logInfo("Hello les bitches")


def main():
    parser = ArgumentParser()
    parser.add_argument("source_dir")  # positional argument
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
    service = BinGoat(args.source_dir)
    service.run()

    window = tk.Tk()
    window.title("BinGoat : Bingo grid générator !")

    bouton = tk.Button(
        window, text="Create a grid", command=service.hello_world
    )
    bouton.pack(padx=20, pady=20)

    window.mainloop()


if __name__ == "__main__":
    main()
