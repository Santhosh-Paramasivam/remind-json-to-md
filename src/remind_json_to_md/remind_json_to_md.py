from enum import Enum
from typing import cast
from pathlib import Path
from datetime import datetime

import click
from json import loads

CONFIG_PATH = Path.home() / ".config" / "remind_json_to_md.json"


def get_md_file_path(md_folder_path: Path) -> Path:
    current_date = datetime.now().date()
    return md_folder_path / (str(current_date) + ".md")


def load_config() -> Path | None:
    if not CONFIG_PATH.exists():
        return None
    with open(CONFIG_PATH, "r") as config:
        config_values = cast(dict[str, str], loads("".join(config.readlines())))
        md_folder_path = Path(config_values["md_folder_path"])
        return md_folder_path


class MarkdownElement(Enum):
    HEADING_1 = 0
    HEADING_2 = 1
    HEADING_3 = 2
    HEADING_4 = 3
    HEADING_5 = 4
    HEADING_6 = 5
    CHECKBOX = 6


def filename_to_heading(input: str) -> str:
    path = Path(input)
    return path.stem.upper()


def format_into_md(element: MarkdownElement, input: str) -> str:
    match element:
        case MarkdownElement.HEADING_2:
            return f"\n## {input}\n"
        case MarkdownElement.HEADING_3:
            return f"\n### {input}\n\n"
        case MarkdownElement.CHECKBOX:
            return f"- [ ] {input}\n"

        case _:
            raise ValueError("Unhandled MarkdownElement type in format_into_md")


@click.command
@click.argument("json", help="The json input to be converted to markdown")
@click.option(
    "--daily",
    "-d",
    is_flag=True,
    help=f"Write the output markdown into an obsidian dailies file specified in the {CONFIG_PATH}",
)
def remind_json_to_md(json: str, daily: bool):
    md_folder_path = load_config()
    if not md_folder_path:
        click.echo(f"Config does not exist at {CONFIG_PATH}")
        return

    json_dict = cast(list[dict[str, str]], loads(json))
    md_list = []
    previous_heading = None
    for entry_dict in json_dict:
        if "banner" in entry_dict:
            md_list.append(
                format_into_md(MarkdownElement.HEADING_2, entry_dict["banner"])
            )
            continue

        heading_name = filename_to_heading(entry_dict["filename"])
        if heading_name != previous_heading:
            previous_heading = heading_name
            md_list.append(format_into_md(MarkdownElement.HEADING_3, previous_heading))
        md_list.append(
            format_into_md(MarkdownElement.CHECKBOX, entry_dict["body"].strip('"'))
        )

    click.echo(md_list)
    if daily:
        with open(get_md_file_path(md_folder_path), "a") as outfile:
            outfile.writelines(md_list)
