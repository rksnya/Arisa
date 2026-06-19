from nonebot import on_command
from nonebot.adapters.onebot.v11 import Message,MessageEvent, Bot
from nonebot.params import CommandArg

from arisa.plugins.airsa_main.utils.data_manager import add_player_item, get_player_data, get_player_item_num, remove_player_item, set_player_data, get_global_data
from arisa.plugins.airsa_main.utils.tools import clear_player_items, get_nickname, parse_args, require_level

add = on_command("add", priority=1,permission=require_level(2))
remove = on_command("remove", aliases={"rm","sc"}, priority=1,permission=require_level(2))
clear = on_command("clear", priority=1,permission=require_level(2))
money = on_command("money", priority=1,permission=require_level(2))
ap = on_command("ap",priority=1,permission=require_level(2))
achieve = on_command("achieve",priority=1,permission=require_level(2))
board = on_command("board",priority=1,permission=require_level(2))

@add.handle()
async def handle_add(event : MessageEvent, args : Message = CommandArg())->None:
    if args and args[0].type == "at":
        userid = args[0].data["qq"]
    elif args and args[0].type == "text" and args.extract_plain_text().strip()[0][0] == '@':
        userid = args.extract_plain_text().strip()[0][1:]
    else:
        userid = event.get_user_id()
    if len(args.extract_plain_text().split()) == 2:
        item_name, item_num = args.extract_plain_text().split()
        if item_num.isdigit():
            add_player_item(str(userid), item_name, int(item_num))
            await add.finish(f"已经给{get_nickname( str(userid))}添加了{item_num}个{item_name}！")
        else:
            await add.finish("物品数量必须是数字哦！")
    else:
        await add.finish("不对！你写的我看不懂呢")

@remove.handle()
async def handle_remove(event : MessageEvent, args : Message = CommandArg())->None:
    if args and args[0].type == "at":
        userid = args[0].data["qq"]
    elif args and args[0].type == "text" and args.extract_plain_text().strip()[0][0] == '@':
        userid = args.extract_plain_text().strip()[0][1:]
    else:
        userid = event.get_user_id()
    if len(args.extract_plain_text().split()) == 2:
        item_name, item_num = args.extract_plain_text().split()
        if item_num.isdigit():
            if get_player_item_num(str(userid), item_name) < int(item_num):
                await remove.finish(f"{get_nickname( str(userid))}的背包里没有那么多{item_name}！")
            else:
                if not remove_player_item(str(userid), item_name, int(item_num), force=False):
                    await remove.finish(f"{get_nickname( str(userid))}的背包里没有那么多{item_name}了哦！")
                await remove.send(f"已经从{get_nickname( str(userid))}的背包里拿走了{item_num}个{item_name}！")
                if len(get_player_data(str(userid))["items"]) == 0:
                    await remove.finish(f"{get_nickname( str(userid))}的背包里已经没有东西了哦！")
                elif get_player_item_num(str(userid), item_name) > 0:
                    await remove.finish(f"{get_nickname( str(userid))}的背包里还有{get_player_item_num(str(userid), item_name)}个{item_name}！")
                
        else:
            await remove.finish("物品数量必须是数字哦！")
    else:
        await remove.finish("不对！你写的我看不懂呢")

@clear.handle()
async def handle_clear(event : MessageEvent, args : Message = CommandArg())->None:
    if args and args[0].type == "at":
        userid = args[0].data["qq"]
    else:
        userid = event.get_user_id()
    clear_player_items(str(userid))
    await clear.finish(f"{get_nickname( str(userid))}的背包空空了喵！")

@money.handle()
async def handle_money(event : MessageEvent, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    if len(args) == 2:
        userid = args[0][1]
        if userid[0] == "@":
            userid = userid[1:]
    elif len(args) == 1:
        userid = event.get_user_id()
        
    else:
        await money.finish("不对！你写的我看不懂呢")
    if args[1][0] == "text" and (args[1][1][0]=="+" or args[1][1][0]=="-") and args[1][1][1:].isdigit():
        item_num = int(args[1][1])
        if item_num < 0 and get_player_data(str(userid))["money"] < -item_num:
            await money.finish(f"{get_nickname( str(userid))}没有那么多钱了哦！")
        else:
            data = get_player_data(str(userid))
            data["money"] += item_num
            set_player_data(str(userid), data)
            if item_num >= 0:
                await money.finish(f"已经给{get_nickname( str(userid))}添加了{item_num}钱了喵！")
            else:
                await money.finish(f"已经从{get_nickname( str(userid))}的钱包里拿走了{-item_num}钱了喵！")
    else:
        await money.finish("钱的数量必须是数字，并且要以+或-开头喵！")

@ap.handle()
async def handle_ap(event : MessageEvent, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    userlist = []
    if len(args) == 2 and args[0][0] == "at":
        userlist.append(args[0][1])
    elif len(args) == 2 and args[0][1] == "players":
        userlist = get_global_data()["players"]
    elif len(args) == 1 and (args[0][1][0]=="+" or args[0][1][0]=="-"):
         userlist.append(event.get_user_id())
    else:
        await ap.finish("不对！你写的我看不懂呢")
    msg = []
    if args[1][0] == "text" and (args[1][1][0]=="+" or args[1][1][0]=="-") and args[1][1][1:].isdigit():
        num = int(args[1][1])
        for userid in userlist:
            if num < 0 and get_player_data(str(userid))["power"] < -num:
                msg.append(f"{get_nickname( str(userid))}没有那么多AP了喵！")
            else:
                data = get_player_data(str(userid))
                data["power"] += num
                if num >= 0:
                    msg.append(f"已经为{get_nickname( str(userid))}添加了{num}点AP了喵！")
                else:
                    msg.append(f"已经给{get_nickname( str(userid))}减少了{-num}点AP了喵！")
                limit = get_global_data()["ap_limit"]
                if data["power"] > limit:
                    data["power"] = limit
                    msg.append(f"发现{get_nickname( str(userid))}的AP大于上限{limit}！\n已经设置成{limit}了喵")
                set_player_data(str(userid), data)
        await ap.finish("\n".join(msg))
    else:
        await ap.finish("AP的数量必须是数字，并且要以+或-开头喵！")


@achieve.handle()
async def handle_achieve(event : MessageEvent, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    if len(args) < 3 or args[0][0] == "text" or args[1][0] == "at" or args[2][0] == "at":
        await achieve.finish("格式不对喵使用help achieve查看格式")
    userid = args[0][1]
    data = get_player_data(userid=userid)
    if args[1][1] == "del":
        achievement = args[2][1]
        if achievement in data["game_datas"]["achievement"]:
            del data["game_datas"]["achievement"][achievement]
            set_player_data(userid,data)
            await achieve.finish(f"删掉{get_nickname(userid=userid)}的{achievement}成就了喵！是打错了吗？")
        else:
            await achieve.finish("成就不存在喵！")
    else:
        achievement = args[1][1]
        description = args[2][1]
        data["game_datas"]["achievement"][achievement] = description
        set_player_data(userid,data)
        await achieve.finish(f"为{get_nickname(userid=userid)}添加{achievement}成就了喵！")

@board.handle()
async def handle_board(event : MessageEvent,bot : Bot, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    if len(args) < 1:
        await board.finish("格式不对喵使用help board查看格式")
    content = args[0][1]
    player_list = get_global_data()["players"]
    for uid in player_list:
        await bot.send_private_msg(
            user_id=uid,
            message=content
        )
    await board.finish(f"已向{len(player_list)}个玩家发送公告喵")
