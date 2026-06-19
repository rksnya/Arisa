from nonebot import on_command
from nonebot.adapters.onebot.v11 import Message, MessageEvent, MessageSegment
from nonebot.params import CommandArg

from ..utils.data_manager import get_yaml, get_html_dir
from ..utils.tools import parse_args

from nonebot_plugin_htmlrender import template_to_pic

menu = on_command("menu", priority=1)
help  = on_command("help",  priority=1)


LEVEL_STYLES = {
    0: {"label": "全员",   "bg": "#F3F4F6", "text": "#374151"},
    1: {"label": "PL",     "bg": "#E1F5EE", "text": "#0F6E56"},
    2: {"label": "KP",     "bg": "#EEEDFE", "text": "#3C3489"},
    3: {"label": "BKP", "bg": "#FAEEDA", "text": "#633806"},
    4: {"label": "主人",   "bg": "#FAEEDA", "text": "#633806"},
}


def _parse_menu_level(level_num: int, text: str) -> dict:
    style = LEVEL_STYLES.get(level_num, LEVEL_STYLES[0])
    commands = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split(None, 1)
        commands.append({
            "name":  parts[0],
            "brief": parts[1] if len(parts) > 1 else "",
        })
    return {**style, "level_num": level_num, "commands": commands}


@menu.handle()
async def handle_menu(event: MessageEvent, rawargs: Message = CommandArg()) -> None:
    args       = parse_args(rawargs)
    data       = get_yaml("menu")["menu"]

    if not args:
        valid_levels = sorted([lvl for lvl in data.keys() if isinstance(lvl, int)])
        groups = [
            _parse_menu_level(lvl, data[lvl])
            for lvl in valid_levels
            if data.get(lvl)
        ]
        level = "none"
    else:
        try:
            lvl = int(args[0][1])
        except (ValueError, IndexError):
            await menu.finish("参数不对喵，请输入等级数字")
            return
        if lvl not in data or not isinstance(lvl, int):
            await menu.finish("没有这个等级喵！")
            return

        groups = [_parse_menu_level(lvl, data[lvl])]
        level  = str(lvl)
    
    pic = await template_to_pic(
        template_path=str(get_html_dir()),
        template_name="menu.html",
        templates={"groups": groups, "level": level},
        pages={"viewport": {"width": 490, "height": 10}},
    )
    await menu.finish(MessageSegment.image(pic))


@help.handle()
async def handle_help(event: MessageEvent, rawargs: Message = CommandArg()) -> None:
    args = parse_args(rawargs)
    data = get_yaml("help")["help"]

    if not args:
        await help.finish(data.get("none", "help <Command>"))
        return

    cmd_name = args[0][1].lower()

    if cmd_name not in data:
        await help.finish("唔...不认识这个命令喵")
        return

    usage_text = data[cmd_name]["usage"]
    usage_lines = [line for line in usage_text.strip().splitlines() if line.strip()]

    cmd_description = "<br>".join(data[cmd_name]["description"].splitlines())
    menu_data = get_yaml("menu")["menu"]
    level_num = 0
    for lvl in sorted(k for k in menu_data.keys() if isinstance(k, int)):
        for line in menu_data[lvl].strip().splitlines():
            if line.strip().split()[0] == cmd_name:
                level_num = lvl
                break
    style = LEVEL_STYLES.get(level_num, LEVEL_STYLES[0])

    pic = await template_to_pic(
        template_path=str(get_html_dir()),
        template_name="help.html",
        templates={
            "mode":        "command",
            "name":        cmd_name,
            "aliases":     [],
            "level_label": style["label"],
            "level_bg":    style["bg"],
            "level_text":  style["text"],
            "description": cmd_description,
            "usage_lines": usage_lines,
            "examples":    [],
        },
        pages={"viewport": {"width": 450, "height": 10}},
    )
    await help.finish(MessageSegment.image(pic))
