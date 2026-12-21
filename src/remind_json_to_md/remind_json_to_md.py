from enum import Enum
from typing import cast

import click
from json import loads

class MarkdownElement(Enum):
    HEADING_1 = 0
    HEADING_2 = 1
    HEADING_3 = 2
    HEADING_4 = 3
    HEADING_5 = 4
    HEADING_6 = 5
    CHECKBOX = 6

def format_into_md(element: MarkdownElement, input: str):
    match element:
        case MarkdownElement.HEADING_2:
            return f'\n## {input}\n'
        case MarkdownElement.HEADING_3:
            return f'\n### {input}\n\n'
        case MarkdownElement.CHECKBOX:
            return f'- [ ] {input}\n'

        case _:
            raise ValueError("Unhandled MarkdownElement type in format_into_md")


@click.command
@click.argument("json")
def remind_json_to_md(json: str):
    json_dict = cast(list[dict[str,str]], loads(json))
    md_list = []
    previous_heading = None
    for entry_dict in json_dict:
        if 'banner' in entry_dict:
            md_list.append(format_into_md(MarkdownElement.HEADING_2, entry_dict['banner']))
            continue
        
        if entry_dict['filename'] != previous_heading:
            previous_heading = entry_dict['filename']
            md_list.append(format_into_md(MarkdownElement.HEADING_3, previous_heading))
        md_list.append(format_into_md(MarkdownElement.CHECKBOX, entry_dict['body'].strip('\"')))

    click.echo(md_list)
    with open('output.md', 'a+') as outfile:
        outfile.writelines(md_list)

