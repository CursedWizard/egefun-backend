from typing import Mapping
from utils.init_template import TemplateName, availabel_templates


def html_inject(map: Mapping[str, str], template: TemplateName):
    """Inject into html specified dictionary of values"""
    final_html = "<script>"

    for key in map.keys():
        final_html += f"window.frostgem_{key} = \"{map[key]}\";"
    
    return final_html + "</script>" + availabel_templates[template]
