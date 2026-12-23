from enum import Enum
from typing import cast
from pathlib import Path
from datetime import datetime

import click
import json as j

# config_path = Path.home() / ".config" / "remind_json_to_md.json"


def get_md_file_path(md_folder_path: Path) -> Path:
    """
    Accepts path of folder with markdown files and returns the path of the markdown file to be created

    Raises:
        FileNotFoundError: Directory not found
    """
    if not md_folder_path.exists():
        raise FileNotFoundError(f"Directory not found: {md_folder_path}")

    current_date = datetime.now().date()
    return md_folder_path / (str(current_date) + ".md")


def get_config(config: str) -> Path:
    """
    Accepts the path of the config and returns the only config value: md_folder_path

    Raises:
        FileNotFoundError: Config file not found
        ValueError: Invalid JSON in config file
        ValueError: Missing option md_folder_path in config file
    """
    config_path = Path(config)
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path, "r") as config_file:
        try:
            config_values = cast(dict[str, str], j.loads("".join(config_file.readlines())))
        except j.JSONDecodeError:
            raise ValueError("Invalid JSON in config file")
        try:
            md_folder_path = Path(config_values["md_folder_path"])
        except KeyError:
            raise ValueError("Missing option md_folder_path in config file")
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
    '''Convert a reminder ".rem" file to heading name by removing extension and making it upper-case'''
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
    help="Write the output markdown into an obsidian dailies file specified in the config file",
)
@click.option(
    "--config",
    "-c",
    help="Specify the non-default path of a config file",
    required=True,
)
def remind_json_to_md(json: str, daily: bool, config: str):
    try:
        md_folder_path = get_config(config)
    except FileNotFoundError as e:
        raise click.ClickException(str(e))

    json_dict = cast(list[dict[str, str]], j.loads(json))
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
