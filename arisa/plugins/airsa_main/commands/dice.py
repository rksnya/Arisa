from nonebot import on_command
from nonebot.params import CommandArg
from nonebot.adapters.onebot.v11 import MessageEvent,Message

from random import randint

import re

from ..utils.tools import require_level, parse_args, get_nickname

r = on_command("r",priority=1,permission=require_level(1))
ra = on_command("ra",priority=1,permission=require_level(1))

def roll_dice(num : int, size: int)->tuple:
    res = []
    res_num=0
    for _ in range(num):
        t=randint(1,size)
        res_num+=t
        res.append(t)
    return (res,res_num)

@r.handle()
async def handle_r(event : MessageEvent,rawargs : Message = CommandArg()):
    args=parse_args(rawargs)
    if not args:
        await r.finish("唔..你要骰多少呢喵？没有告诉我呢")
    comm_list = re.findall(r"([+-]?)\s*(\d+)(?:d(\d+))?",args[0][1])
    res=0
    msg=f"{get_nickname(event.get_user_id())}骰出了\n"
    for com in comm_list:
        op = com[0]
        if op == "":
            op="+"
        if op != "+" and op != "-":
            await r.finish("格式不正确喵！")
        if com[2] == "":
            res += int(com[1]) if op == "+" else -int(com[1])
            msg += f"{op}{com[1]}"
        else:
            roll = roll_dice(int(com[1]),int(com[2]))
            res += roll[1] if op == "+" else -roll[1]
            msg += f"{op}{com[1]}d{com[2]}["+"+".join(str(x) for x in roll[0])+"]"
    msg += f" = {res}"
    await r.finish(msg[1:] if msg[0]=="+" else msg)

@ra.handle()
async def handle_ra(event : MessageEvent, rawargs : Message = CommandArg()):
    args = parse_args(rawargs)
    if len(args) < 2:
        await ra.finish("唔..你要鉴定什么喵？没有告诉我呢\n要记得在ra后面加上技能名和难度值喵！（别忘了空格！）")
    if '1d100' == args[0][1] or 'd100' == args[0][1]:
        await ra.finish("格式错了喵！请用 `.ra 技能名 难度值`，比如 `.ra 侦查 50`\n不要自己加 1d100 喵，喵会帮你掷的！")
    name = args[0][1]
    base = int(args[1][1])
    d100 = int(roll_dice(1,100)[1])
    msg = f"{get_nickname(event.get_user_id())}的\"{name}\"鉴定为D100 = {d100}/{base}\n"
    if d100 == 1 or (base >= 50 and d100 <= 5):
        msg += "是大成功喵！"
    elif d100 <= base/5:
        msg += "是极难成功喵！"
    elif d100 <= base/2:
        msg += "是困难成功喵！"
    elif d100 <= base:
        msg += "成功喵！"
    elif d100 == 100 or (base < 50 and d100 >= 96):
        msg += "大失败喵..呜呜"
    else:
        msg += "失败喵.."
    await ra.finish(msg)