from nonebot import on_command, logger
from nonebot.adapters.onebot.v11 import Bot, GroupMessageEvent, Message,MessageEvent, MessageSegment
from nonebot.params import CommandArg

import re

from ..utils.data_manager import add_player_item, get_global_data, get_player_data, remove_player_item, set_player_data, get_shop,get_html_dir
from ..utils.tools import get_nickname, get_player_level, parse_args, require_level, get_location

from nonebot_plugin_htmlrender import template_to_pic

bag = on_command("bag", priority=1,permission=require_level(1))
give = on_command("give", priority=1,permission=require_level(1))
mv = on_command("mv", aliases={"goto","tp"}, priority=1,permission=require_level(1))
shop = on_command("shop", priority=5,permission=require_level(1))
buy = on_command("buy",priority=1,permission=require_level(1))
pay = on_command("pay", priority=1,permission=require_level(1))

@give.handle()
async def handle_give(event : MessageEvent, msg : Message = CommandArg())->None:
    if get_global_data()["game_status"] == "pause":
        await give.finish("当前游戏处于暂停状态，请等待游戏恢复喵！")
    args = parse_args(msg)
    if len(args) >= 3 and args[0][0] == "at":
        if args[1][0] == "at" and len(args) == 4:
            if get_player_level(event.get_user_id()) < 2:
                await give.finish("你没有权限给别人转移物品喵！")
            fromuid = args[0][1]
            touid = args[1][1]
            item_name = args[2][1]
            item_num = args[3][1]
        elif args[1][0] == "text" and len(args) == 3:
            fromuid = str(event.get_user_id())
            touid = args[0][1]
            item_name = args[1][1]
            item_num = args[2][1]
        else:
            await give.finish("格式不对喵！")
        if not remove_player_item(str(fromuid), item_name, int(item_num), force=False):
            await give.finish(f"{get_nickname( str(fromuid))}的背包里没有那么多{item_name}了哦！")
        add_player_item(str(touid), item_name, int(item_num))
        logger.info(f"raw args: {args}")
        logger.info(f"{get_nickname( str(fromuid))} gave {item_num} {item_name} to {get_nickname( str(touid))}")
        await give.finish(f"已经把{item_num}个{item_name}从{get_nickname( str(fromuid))}的背包里转移到了{get_nickname( str(touid))}的背包里了喵！")
    else:
        await give.finish("不对！使用help give获得命令格式喵！")


@bag.handle()
async def handle_bag(event: MessageEvent, raw_args: Message = CommandArg()):
    args = parse_args(raw_args)
    if len(args) == 0:
        userid = str(event.get_user_id())
    elif len(args) == 1 and args[0][0] == "at":
        if get_player_level(event.get_user_id()) < 2:
            await bag.finish("你没有权限查看别人的背包喵！")
        else:
            userid = args[0][1]
    else:
        await bag.finish("格式不对喵！")

    items = get_player_data(userid).get("items", {})
    nickname = get_nickname( userid)
    avatar_url = f"http://q.qlogo.cn/headimg_dl?dst_uin={userid}&spec=100"
    match = re.search(r"\[([^\]]+)\](.*)", nickname)
    if match == None:
        name = nickname
        title = ""
    else:
        name = match.group(2)
        title = match.group(1)
    pic = await template_to_pic(
        template_path=str(get_html_dir()),
        template_name="player_bag.html",
        templates={
            "avatar":avatar_url,
            "name": name,
            "title": title,
            "items": items
        }
    )
    await bag.finish(MessageSegment.image(pic))

@mv.handle()
async def handle_mv(bot : Bot, event : GroupMessageEvent, rawargs : Message = CommandArg())->None:
    if get_global_data()["game_status"] == "pause":
        await mv.finish("当前游戏处于暂停状态，请等待游戏恢复喵！")
    args = parse_args(rawargs)
    maps = get_global_data()["map"]
    if len(args) == 1:
        items = get_player_data(str(event.get_user_id())).get("items",{})
        if args[0][1] == "list":
            msg = "我想想，我记得的位置有"
            for k in maps.keys():
                if k != "黑市":
                    msg += f"\n{k}"
            await mv.finish(msg.strip())
        location = args[0][1]
        if location not in maps.keys() or (location == "黑市" and "黑市地图" not in items):
            await mv.finish("呜呜...不认识这个地方呢，迷路了喵")
        else:
            userid = str(event.get_user_id())
            target_map_id = maps[location]
            if target_map_id == event.group_id:
                await mv.finish("转圈圈喵")
            else:
                try:
                    power = get_player_data(userid).get("power", 5)
                    if power <= 0:
                        await mv.finish("你的体力不足了喵，休息一下吧！")
                    else:
                        data = get_player_data(userid)
                        data["power"] = power - 1
                        set_player_data(userid, data)
                    await bot.send_private_msg(
                        user_id=int(userid),
                        message=f"[CQ:contact,type=group,id={target_map_id}]",
                        auto_escape=False
                    )
                    await bot.set_group_kick(
                        group_id=int(event.group_id),
                        user_id=int(userid),
                        reject_add_request=False
                    )
                    await mv.send(f"{get_nickname(userid)}离开了喵")
                    pass
                except Exception as e:
                    if "好友" in str(e):
                        await mv.finish(f"传送失败了喵，{get_nickname( userid)}没有好友喵！")
                    # else:
                    #     await mv.finish(f"传送失败了喵，{get_nickname( userid)}迷路了喵\n如果你看到这句话说明发生了很恐怖的bug喵\n{e}")
    elif len(args) >= 2:
        if args[1][0] == "text":
            if args[0][0] == "at":
                userid = args[0][1]
            elif args[0][1][0] == "@":
                userid = args[0][1][1:]
            else:
                await mv.finish("格式不正确喵，请使用help mv")
            location = args[1][1]
            if location not in maps.keys():
                await mv.finish(f"唉?不认识{location}这个地方呢喵")
            target_map_id = maps[location]
            try:
                if len(args) == 2 or args[2][1] != "-no-kick":
                    await bot.set_group_kick(
                        group_id=int(event.group_id),
                        user_id=int(userid),
                        reject_add_request=False
                    )
                    await mv.send(f"{get_nickname(userid)}离开了喵")
                await bot.send_private_msg(
                    user_id=int(userid),
                    message=f"[CQ:contact,type=group,id={target_map_id}]",
                    auto_escape=False
                )
                pass
            except Exception as e:
                if "好友" in str(e):
                    await mv.finish(f"传送失败了喵，{get_nickname( userid)}迷路了喵，没有好友呢喵")
                else:
                    await mv.finish(f"传送失败了喵，{get_nickname( userid)}迷路了喵\n如果你看到这句话说明发生了很恐怖的bug喵T^T")
        else:
            await mv.finish("格式不对喵！")
    else:
        await mv.finish("你要去哪里呢喵？")

@shop.handle()
async def handle_shop(event : GroupMessageEvent, rawargs : Message = CommandArg()):
    args = parse_args(rawargs)
    group_id = event.group_id
    location = get_location(group_id)
    if len(args) > 2:
        await shop.finish("欸？你说的不对喵用help shop指令查看格式喵！")
    if location == "none":
        await shop.finish("欸..这是哪里？我不记得这个地方呢")
    elif location not in get_shop():
        await shop.finish("这里没有商店呢")
    shops = get_shop()[location]
    show_pic = True
    if len(args) >= 1 and args[0][1] == "-tex":
        show_pic = False
        args = args[1:]
    if not args and len(shops) > 1:
        msg = "欸要看商店嘛，我看看...这里的商店有"
        for shop_data in shops:
            shop_name = shop_data["name"]
            msg += f"\n{shop_name}"
        msg += "\n你要去哪一家呢喵"
        if show_pic:
            pic = await template_to_pic(
                template_path=str(get_html_dir()),
                template_name="shop-list.html",
                templates={
                    "location": location,
                    "shops": shops
                },
                pages={
                    "viewport": {"width": 640, "height": 10} 
                }
            )
            await shop.finish(MessageSegment.image(pic))
        else:
            await shop.finish(msg)
    else:
        com = ""
        if len(args) == 1:
            if len(shops) == 1:
                com = args[0][1]
                target = shops[0]["name"]
            else:
                target = args[0][1]
        elif len(args) == 2:
            target = args[0][1]
            com = args[1][1]
        else:
            target = shops[0]["name"]
        shop_data = next((s for s in shops if s["name"] == target), None)
        if shop_data is None:
            await shop.finish(f"没有叫{target}的商店呢喵")
        shop_name = shop_data["name"]
        items = shop_data["items"]
        if com == "" and show_pic:
            pic = await template_to_pic(
                template_path=str(get_html_dir()),
                template_name="shop.html",
                templates={
                    "shop_name": shop_name,
                    "items": sorted(items, key=lambda x: x["price"])
                },
                pages={
                    "viewport": {"width": 900, "height": 10} 
                }
            )
            await shop.finish(MessageSegment.image(pic))
        elif com == "-tex":
            msg_lines = [f"欢迎来到 {shop_name} 喵！\n"]
            for idx, item in enumerate(items, 1):
                name = item["name"]
                price = item["price"]
                desc = item["description"]
                msg_lines.append(f"{idx}. {name} - {price}金币\n   {desc}")
            msg_lines.append("\n使用 buy命令购买呢喵")
            msg = "\n".join(msg_lines)
            await shop.finish(msg)
        else:
            await shop.finish("欸？用help shop指令查看格式喵！")
    

@buy.handle()
async def handle_buy(event : GroupMessageEvent, rawargs : Message = CommandArg()) -> None:
    if get_global_data()["game_status"] == "pause":
        await buy.finish("当前游戏处于暂停状态，请等待游戏恢复喵！")
    args = parse_args(rawargs)
    if len(args) < 2:
        await buy.finish("使用help buy来获得命令格式哦喵！")
    groupid = event.group_id
    location = get_location(groupid=groupid)
    shop_list = get_shop()[location]
    money = get_player_data(userid=event.get_user_id())["money"]
    if location == "None":
        await buy.finish("你在哪里？我在地图上看不到你喵")
    shop = args[0][1]
    item = args[1][1]
    num = 1
    if len(args) == 3:
        num = int(args[2][1])
    shop_data = None
    for s in shop_list:
        if s["name"] == shop:
            shop_data = s
            break
    if shop_data is None:
        await buy.finish(f"唔...不记得这里有叫{shop}的商店呢")
    price=0
    for i in shop_data["items"]:
        if i["name"] == item:
            price=i["price"]
            break

    if price == 0:
        await buy.finish(f"{shop}里没有{item}呢")
    
    if price * num > money:
        await buy.finish("钱包不够用了呜呜")
    money -= price * num
    add_player_item(
        userid=str(event.get_user_id()),
        item_name=item,
        item_num=num
    )
    set_player_data(
        userid=str(event.get_user_id()),
        new_data={"money":money}
    )
    await buy.finish(f"把{num}个{item}添加到背包啦！")

@pay.handle()
async def handle_pay(event : GroupMessageEvent, rawargs : Message = CommandArg()) -> None:
    args = parse_args(rawargs)
    if len(args) < 2:
        await pay.finish("格式不对喵！\n需要at对方并加上金额喵！")
    target = args[0][1]
    money = args[1][1]
    userid = event.get_user_id()
    if money > get_player_data(userid)["money"]:
        await pay.finish(f"{get_nickname(str(userid))}没有那么多钱喵")
    elif money == 0:
        await pay.finish("唔..0块钱就不要转了嘛喵")
    elif money <0:
        await pay.finish("怎么还偷钱呢喵")
    set_player_data(str(userid),{"money": get_player_data(userid)["money"] - money})
    set_player_data(str(target),{"money": get_player_data(str(target))["money"] + money})
    await pay.finish(f"已经把{money}金币从{get_nickname(str(userid))}转移到了{get_nickname(str(target))}的账户了喵！")

