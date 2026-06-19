from nonebot.adapters.onebot.v11 import MessageEvent, Message
from nonebot.permission import Permission

from arisa.plugins.airsa_main.utils.data_manager import add_player_item, get_global_data, remove_player_item, get_player_data, set_player_data

def get_nickname(userid : str)->str:
    nickname = get_player_data(userid)["nickname"]
    title = get_player_data(userid)["title"]
    if nickname != "NONE":
        if title != "none":
            return f"[{title}]{nickname}"
        return nickname
    else:
        return f"唔...{userid}?不认识呢"
    
def transform_item(fromuid : str, touid : str, item_name : str, item_num : int)->bool:
    if not remove_player_item(fromuid, item_name, item_num, force=False):
        return False
    add_player_item(touid, item_name, item_num)
    return True

def get_player_level(userid : str)->int:
    identity = get_player_data(userid)["identity"]
    if(userid == "321374585"):
        return 4
    else:
        return get_global_data()["roles"].get(identity, -1)

def get_identity_level(identity : str)->int:
    return get_global_data()["roles"].get(identity, -1)

def require_level(min_level : int) -> Permission:
    async def _check(event: MessageEvent) -> bool:
        return get_player_level(str(event.get_user_id())) >= min_level
    return Permission(_check)

def clear_player_items(userid : str)->None:
    data = get_player_data(userid)
    data["items"] = {}
    set_player_data(userid, data)

def parse_args(msg: Message):
    result = []

    for seg in msg:
        if seg.type == "at":
            result.append(("at", seg.data["qq"]))

        elif seg.type == "text":
            for word in seg.data["text"].split():
                result.append(("text", word))

    return result

def get_location(groupid : int)->str:
    location="none"
    map = get_global_data()["map"]
    for name,id in map.items():
        if id == groupid:
            location = name
    return location


