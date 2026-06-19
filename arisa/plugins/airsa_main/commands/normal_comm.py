import random
import re

from nonebot import on_command
from nonebot.adapters.onebot.v11 import Message, Bot
from nonebot.params import CommandArg
from nonebot.adapters.onebot.v11 import GroupMessageEvent, MessageEvent, MessageSegment

from arisa.plugins.airsa_main.utils.data_manager import add_suggestion, set_global_data, set_player_data, get_global_data, get_player_data, get_jokes, add_jokes, get_html_dir
from arisa.plugins.airsa_main.utils.tools import get_nickname, get_player_level, parse_args

from nonebot_plugin_htmlrender import template_to_pic

nn = on_command("nn", aliases={"nickname"}, priority=1)
iden = on_command("iden", aliases={"身份","sf"}, priority=1)
whoami = on_command("whoami", priority=1)
sug = on_command("sug", aliases={"jy"}, priority=1)
players = on_command("players", priority=1)
joke = on_command("joke",aliases={"xh"},priority=1)
state = on_command("state", priority=1)


@nn.handle()
async def handle_nn(bot: Bot,event : MessageEvent, args : Message = CommandArg())->None:
    if args["at"] and get_player_level(str(event.get_user_id())) >= 2:
        userid = args["at"][0].data["qq"]
    elif args["at"] and get_player_level(str(event.get_user_id())) < 2:
        await nn.finish("只有管理员和KP可以给别人改昵称哦！")
    else:
        userid = event.get_user_id()
    if len(args.extract_plain_text().split())==1:
        nickname = args.extract_plain_text()
        set_player_data(str(userid), {"nickname": nickname})
        await nn.finish(f"唔..{nickname}?记住了！")
    elif not args:
        if not get_nickname( str(userid)):
            set_player_data(str(userid), {"nickname": event.sender.nickname})
            await nn.finish(f"唔..不认识你呢，叫你{event.sender.nickname}好了！")
        else:
            set_player_data(str(userid), {"nickname": event.sender.nickname})
            await nn.finish(f"要我叫你{event.sender.nickname}吗？记住了！")
    else:
        await nn.finish("不对！你写的我看不懂呢")

@iden.handle()
async def handle_iden(event : MessageEvent, rawargs : Message = CommandArg()) -> None:
    iden_list = get_global_data()["roles"]
    args = parse_args(rawargs)
    userid = str(event.get_user_id())
    if len(args) == 1:
        if args[0][1] in iden_list:
            old_iden = get_player_data(userid)["identity"]
            new_iden = args[0][1]
            player_list = get_global_data()["players"]
            if old_iden == new_iden:
                await iden.finish(f"你已经是{new_iden}了喵！")
            elif new_iden == "PL":
                player_list.append(userid)
                set_player_data(userid, {"identity": new_iden})
                set_global_data({"players": player_list})
                set_global_data({"num_players": len(player_list)})
                await iden.finish(f"你现在是{new_iden}了喵！")
            elif new_iden == "OB":
                player_list.remove(userid)
                set_player_data(userid, {"identity": new_iden})
                set_global_data({"players": player_list})
                set_global_data({"num_players": len(player_list)})
                await iden.finish(f"你现在是{new_iden}了喵！")
            else:
                await iden.finish("PL以上身份不能自己获得喵！")
        else:
            await iden.finish("不认识这个身份喵！")
    elif len(args) == 0:
        await iden.finish("你想改成什么身份呢？")
    elif len(args) == 2:
        userid=args[0][1]
        new_iden=args[1][1]
        if new_iden in iden_list:
            if get_player_level(userid) >= get_player_level(str(event.get_user_id())):
                await iden.finish("你没有权限修改别人的身份喵！")
            else:
                old_iden = get_player_data(userid)["identity"]
                player_list = get_global_data()["players"]
                if old_iden == new_iden:
                    await iden.finish(f"{get_nickname( userid)}已经是{new_iden}了喵！")
                elif new_iden == "PL":
                    player_list.append(userid)
                    set_global_data({"players": player_list})
                elif old_iden == "PL":
                    player_list.remove(userid)
                    set_global_data({"players": player_list})
                set_player_data(userid, {"identity": new_iden})
                await iden.finish(f"{get_nickname( userid)}现在是{new_iden}了喵！")
                
        else:
            await iden.finish("不认识这个身份喵！")
    else:
        await iden.finish("不对！你写的我看不懂呢")

@whoami.handle()
async def handle_whoami(event : MessageEvent)->None:
    ident = get_player_data(str(event.get_user_id()))["identity"]
    if ident == "NONE" and event.get_user_id() != "321374585":
        await whoami.finish(f"你叫{get_nickname( str(event.get_user_id()))}，好像没有身份呢")
    elif event.get_user_id() != "321374585":
        await whoami.finish(f"你叫{get_nickname( str(event.get_user_id()))}，你的身份是{ident}！")
    elif event.get_user_id() == "321374585":
        await whoami.finish(f"是主人{get_nickname( str(event.get_user_id()))}！")
    else:
        await whoami.finish("呜呜呜，如果你看到这句话请添加sug，奇奇怪怪的bug+1T^T")

@sug.handle()
async def handle_add_sug(event : MessageEvent, args : Message = CommandArg())->None:
    if len(args.extract_plain_text().split()) >= 1:
        add_suggestion(str(event.get_user_id()), args.extract_plain_text(), event)
        await sug.finish("工作量+1喵呜呜T^T")
    else:
        await sug.finish("建议呢?")

@players.handle()
async def handle_players(bot:Bot ,event : GroupMessageEvent, rawargs : Message = CommandArg())->None:
    args = parse_args(rawargs)
    if get_global_data()["num_players"] == 0:
        await players.finish("还没有玩家加入呢！")
    else:
        exits_players=0
        member_list = await bot.get_group_member_list(group_id=event.group_id)
        user_ids = [str(m['user_id']) for m in member_list if m['user_id'] != int(bot.self_id)]
        msg = f"当前有{get_global_data()['num_players']}个玩家加入了游戏：\n"
        for userid in get_global_data()["players"]:
            msg += f"{get_nickname( userid)}"
            if userid in user_ids:
                if len(args) == 1 and args[0][1] == "-at":
                    msg += MessageSegment.at(userid)+"\n"
                else:
                    msg += "\n"
                exits_players+=1
            else:
                msg += "（未到喵）\n"
        await players.finish(msg+"\n"+f"当前有{exits_players}/{get_global_data()['num_players']}个玩家在群内喵！")

@joke.handle()
async def handle_joke(event : MessageEvent,args : Message = CommandArg())->None:
    if args:
        add_jokes(args.extract_plain_text().strip())
        await joke.finish("喵喵")
    else:
        list=get_jokes()["jokes"]
        await joke.finish(str(random.sample(list,1)[0]))
    
@state.handle()
async def handle_state(event : MessageEvent)->None:
    userid = str(event.get_user_id())
    data = get_player_data(userid)
    global_data = get_global_data()
    nickname = get_nickname( userid)
    avatar_url = f"http://q.qlogo.cn/headimg_dl?dst_uin={userid}&spec=100"
    if userid in global_data["players"] and global_data["game_status"] != "waiting":
        if isinstance(event,GroupMessageEvent):
            await state.finish("请不要在群聊使用这条命令喵！")
        faction = data.get("faction", "")
        if faction == "dwarf":
            faction = "矮人"
        elif faction == "gnome":
            faction = "侏儒"
        elif faction == "mid":
            faction = "中立"
        else:
            faction ="没有身份"

        money = data.get("money", 0)
        role = data.get("role", "")
        power = data.get("power", 5)
        pic = await template_to_pic(
            template_path=str(get_html_dir()),
            template_name="game_status_ingame.html",
            templates={
                "avatar":avatar_url,
                "nick_name":nickname,
                "faction":faction,
                "role":role,
                "money":money,
                "power":power,
                "limit":global_data["ap_limit"],
                "persent": (power / global_data["ap_limit"]) * 100
            },
                pages={
                    "viewport": {"width": 500, "height": 10} 
                }
        )
    else:
        rounds=data["game_datas"]["round"]
        won=data["game_datas"]["won"]
        achieve = data["game_datas"]["achievement"]
        if rounds==0:
            win_rate="没玩过呢喵"
        else:
            win_rate=f"{won/rounds*100:.1f}%"
        match = re.search(r"\[([^\]]+)\](.*)", nickname)
        if match == None:
            name = nickname
            title = ""
        else:
            name = match.group(2)
            title = match.group(1)
        pic = await template_to_pic(
            template_path=str(get_html_dir()),
            template_name="game_status_outgame.html",
            templates={
                "avatar":avatar_url,
                "nick_name":name,
                "rounds":rounds,
                "won":won,
                "won_rate":win_rate,
                "achieve":achieve,
                "title":title
            },
                pages={
                    "viewport": {"width": 420, "height": 10} 
                }
        )
    await state.finish(MessageSegment.image(pic))