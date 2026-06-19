from nonebot import on_command
from nonebot.adapters import Event
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, Message, MessageEvent
from nonebot.params import CommandArg

import random

from arisa.plugins.airsa_main.utils.data_manager import del_suggestions, get_global_data, get_suggestions, set_global_data, set_player_data, add_shop_item, remove_shop_item, get_player_data, get_yaml, reset_player_game
from arisa.plugins.airsa_main.utils.tools import get_nickname, get_player_level, parse_args, require_level

from nonebot.matcher import Matcher

ban = on_command("ban", priority=1,permission=require_level(3))
sugs = on_command("sugs", aliases={"建议列表"}, priority=1,permission=require_level(4))
map = on_command("map", priority=1,permission=require_level(3))
title = on_command("title",priority=1,permission=require_level(4))
quit = on_command("quit",priority=1,permission=require_level(4))
where = on_command("where",priority=1,permission=require_level(4))
shop = on_command("shop",priority=1,permission=require_level(3))
game = on_command("game",priority=1,permission=require_level(3))


@ban.handle()
async def handle_ban(bot : Bot, event : GroupMessageEvent, args : Message = CommandArg())->None:
    if len(args.extract_plain_text().split()) == 1 and args[0].type == "at":
        userid = args[0].data["qq"]
        time = args.extract_plain_text().split()[0]
        if userid == event.get_user_id():
            await ban.finish("不能封禁自己的账号喵！")
        elif get_player_level(str(userid)) >= get_player_level(str(event.get_user_id())):
            await ban.finish("不能封禁比你身份相同或者更高的人的账号喵！")
        else:
            if int(time) % 60 != 0:
                await ban.finish("封禁时间必须是60的倍数哦！")
            await bot.set_group_ban(group_id=event.group_id, user_id=int(userid), duration=int(time))
            await ban.finish(f"已经把{get_nickname( str(userid))}封禁了{time}秒了喵！")
    else:
        await ban.finish("不对！你写的我看不懂呢")

@map.handle()
async def handle_map(event : GroupMessageEvent, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    if len(args) == 0:
        await map.finish("至少起个名字嘛喵")
    elif len(args) == 1:
        mapname= args[0][1]
        data = get_global_data()
        if mapname == "del":
            current_group = event.group_id
            found = next((name for name, gid in data["map"].items() if gid == current_group), None)
            if found:
                del data["map"][found]
                set_global_data(data)
                await map.finish(f"已经忘记{found}了喵")
            else:
                await map.finish("这里没有登记过喵")
        data["map"][mapname] = event.group_id
        set_global_data(data)
        await map.finish(f"原来这里是{mapname}，不会迷路了喵！")
    elif len(args) == 2:
        group = args[0][1]
        mapname = args[1][1]
        data = get_global_data()
        data["map"][mapname] = group
        set_global_data(data)
        await map.finish(f"记住了一个叫{mapname}的地方，地图上标记了喵！")


@sugs.handle()
async def handle_sugs(event : Event, args : Message = CommandArg())->None:
    if args:
        if args.extract_plain_text().split()[0] == "view":
            data = get_suggestions()
            if not data["suggestions"]:
                await sugs.finish("没有人提交过建议呢！")
            else:
                msg = "建议列表：\n"
                for i in range(len(data["suggestions"])):
                    msg += f"{i}. {data['suggestions'][i]}\n"
                await sugs.finish(msg)
        elif args.extract_plain_text().split()[0] == "del":
            del_suggestions(int(args.extract_plain_text().split()[1]))
            await sugs.finish(f"已经删除建议第{args.extract_plain_text().split()[1]}个了喵！")
        else:
            await sugs.finish("不对！你写的我看不懂呢")
    else:
        await sugs.finish("没有参数呢喵！")

@title.handle()
async def handle_title(event : MessageEvent, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    if len(args)==2 and args[0][0]=="at" and args[1][0]=="text":
        set_player_data(str(args[0][1]),{"title":str(args[1][1])})
        await title.send(f"为{get_nickname(str(args[0][1]))}设置头衔为{str(args[1][1])}啦喵")
    else:
        await title.finish("欸，看不懂呢喵")

quit_token = 0
@quit.handle()
async def handle_quit(bot : Bot,event : GroupMessageEvent, rawargs : Message = CommandArg())->None:
    global quit_token
    args = parse_args(rawargs)
    if not args:
        quit_token = random.randint(10000,99999)
        await quit.finish(f"唔？要我离开嘛...输入quit {quit_token}确定喵")
    elif len(args) == 1 and args[0][0] == "text":
        if args[0][1] == str(quit_token):
            await quit.send("唔..这样嘛，再见了喵")
            await bot.set_group_leave(
                group_id=event.group_id,
                is_dismiss=True
            )
        else:
            await quit.finish("欸，token不对的说")
    
    else:
        await quit.finish("欸欸，参数太多了看不过来了喵")

@where.handle()
async def handle_where(bot : Bot, event : GroupMessageEvent, rawargs : Message = CommandArg())->None:
    args=parse_args(rawargs)
    map=get_global_data()["map"]
    if len(args) == 1:
        await bot.send_group_msg(
            group_id=int(map[str(args[0][1])]),
            message=f"{args[0][1]}在这里喵"
        )
        await where.finish(f"已经在{args[0][1]}叫你了喵！")
    elif not args:
        group=event.group_id
        for name,id in map.items():
            if id == group:
                await where.finish(f"这里是{name}喵")
        await where.finish("不认识这里是哪里喵，迷路了呜呜")
    else:
        await where.finish("欸？你说什么")

@shop.handle()
async def handle_shop(matcher : Matcher,event : GroupMessageEvent, rawargs : Message = CommandArg())->None:
    args=parse_args(rawargs)
    if len(args) < 5 and args[0][1] != "del":
        return 
    if args[0][1] != "del":
        matcher.stop_propagation()
        location = args[0][1]
        map=get_global_data()["map"]
        if location not in map:
            await shop.finish(f"不认识这个叫{location}的地方呢..")
        name = args[1][1]
        item = args[2][1]
        price = args[3][1]
        description = args[4][1]
        add_shop_item(
            location=location,
            shopname=name,
            item=item,
            price=int(price),
            description=description
        )
        await shop.finish(f"正在{location}的{name}卖{item}啦")
    else:
        if len(args) < 4:
            return 
        matcher.stop_propagation()
        location = args[1][1]
        name = args[2][1]
        item = args[3][1]
        res = remove_shop_item(
            location=location,
            shopname=name,
            item=item
        )
        if res == 3:
            await shop.finish(f"不认识这个叫{location}的地方呢..")
        elif res == 2:
            await shop.finish(f"唔...{location}没有叫{name}的商店呢喵")
        elif res == 1:
            await shop.finish(f"唔...{name}没有在卖{item}喵")
        else:
            await shop.finish(f"喵喵！已经把{item}从{name}下架啦")

@game.handle()
async def handle_game(bot :Bot,event : GroupMessageEvent, rawargs : Message = CommandArg()):
    args = parse_args(rawargs)
    if not args:
        await game.finish("没有参数呢喵！使用help game命令获得正确的格式！")
    if args[0][0] == "text" and args[0][1] == "start":
        if get_global_data()["game_status"] == "pause":
            set_global_data({"game_status":"started"})
            await game.finish("游戏已经取消暂停了喵！")
        elif get_global_data()["game_status"] == "started":
            await game.finish("游戏已经开始了喵！")
        players = get_global_data()["players"]
        player_num = len(players)
        playerset = get_yaml("playerset")
        if player_num not in playerset["player_count"]:
            await game.finish(f"唔..当前人数是{player_num}喵,不支持这个人数呢")
        dwarf = playerset["player_count"][player_num]["dwarf"]
        mid = playerset["player_count"][player_num]["mid"]
        gnome = playerset["player_count"][player_num]["gnome"]
        faction_list=[]
        for _ in range(dwarf):
            faction_list.append("dwarf")
        for _ in range(mid):
            faction_list.append("mid")
        for _ in range(gnome):
            faction_list.append("gnome")
        random.shuffle(faction_list)
        kps = []
        gnome_list = []
        mid_list = []
        dwarf_list = []
        for i in range(player_num):
            uid = players[i]
            player_data = get_player_data(uid)     # 先获取真正的玩家 dict
            if player_data["identity"] in ("KP", "BKP"):
                kps.append(uid)
            reset_player_game(uid)
            set_player_data(uid, {"faction": faction_list[i], "role": "被删掉了喵"})
            if faction_list[i] == "dwarf":
                dwarf_list.append(players[i])
            elif faction_list[i] == "mid":
                mid_list.append(players[i])
            else:
                gnome_list.append(players[i])
        for kp_id in kps:
            await bot.send_private_msg(
                user_id=kp_id,
                message=f"矮人列表为{dwarf_list}，中立列表为{mid_list}，精灵列表为{gnome_list}"
            )
        set_global_data({"game_status":"started"})
        await game.finish("游戏已经开始了喵！角色分配完毕！\n私聊我发送state命令获得喵！\n提示：请所有玩家在开始行动前添加bot好友喵！")
    elif args[0][0] == "text" and args[0][1] == "pause":
        set_global_data({"game_status":"pause"})
        await game.finish("游戏已经暂停了喵！")
    elif args[0][0] == "text" and args[0][1] == "stop" and len(args) == 2 and args[1][0] == "text":
        winner = args[1][1]
        if winner not in {"dwarf", "mid", "gnome", "none"}:
            await game.finish(f"不认识{winner}这个阵营喵")
        global_data = get_global_data()
        if global_data["game_status"] == "waiting":
            await game.finish("当前没有进行中的游戏喵！")
        players = global_data["players"]
        for userid in players:
            player_data = get_player_data(userid)
            
            game_datas = player_data.setdefault("game_datas", {})
            game_datas["round"] = game_datas.get("round", 0) + 1
            if player_data.get("faction") == winner:
                game_datas["won"] = game_datas.get("won", 0) + 1
            reset_player_game(userid)
        set_global_data({"game_status": "waiting"})
        if winner != "none":
            await game.finish(f"游戏已经结束了喵！{winner} 阵营获胜！")
        else:
            await game.finish("游戏已经结束了喵！平局喵！")
    else:
        await game.finish("不对！你写的我看不懂呢")
