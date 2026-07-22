# import pandas as pd
from argparse import ArgumentParser
import os
from pathlib import Path
from logs import (
    logDebug,
    logInfo,
    logWarning,
    logError,
    logCritical,
    configure_logger,
)


class BinGoat:

    def __init__(self, source_dir):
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

    def run(self):
        file_list = self.list_sources()
        logInfo(f"files list : {file_list}")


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


if __name__ == "__main__":
    main()
