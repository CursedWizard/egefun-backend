import logging
from pathlib import Path
from typing import Literal

TemplateName = Literal["main"]

availabel_templates: dict[TemplateName, str] = {
    "main": "",
}

def init_templates():
    for key in availabel_templates.keys():
        html_path = Path(f"./api/templates/{key}")
        if not html_path.is_dir():
            logging.error(f"Directory not found: \"{html_path}\" ")
            continue
        with open(html_path / "index.html", "r") as input:
            availabel_templates[key] = input.read()

init_templates()
