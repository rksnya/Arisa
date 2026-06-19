import yaml
import json
from pathlib import Path
from nonebot.adapters.onebot.v11 import MessageEvent


BASE_DIR = Path(__file__).parent.parent.parent.parent.parent/"data"
BASE_DIR.mkdir(exist_ok=True)
(BASE_DIR/"players").mkdir(exist_ok=True)

HTML_DIR = Path(__file__).parent.parent/"html"

def get_file(userid : str) -> Path:
    return BASE_DIR/"players"/f"{userid}.json"

def get_player_data(userid : str) -> dict:
    file = get_file(userid)
    if file.exists():
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}

    data.setdefault("userid", userid)
    data.setdefault("identity", "NONE")
    data.setdefault("money", 0)
    data.setdefault("status", "小资历")
    data.setdefault("nickname", "NONE")
    data.setdefault("power", 10)
    data.setdefault("title","none")
    data.setdefault("items",{})
    data.setdefault("game_datas",{})
    data.setdefault("faction","")
    data.setdefault("role","")
    game_datas:dict=data["game_datas"]
    game_datas.setdefault("round",0)
    game_datas.setdefault("won",0)
    game_datas.setdefault("achievement",{})
    return data

def reset_player_game(userid: str) -> None:
    """
    重置玩家游戏状态：
    - 重置 money、power、faction、role、items、game_datas
    - 保留其他字段（nickname, title, status, identity 等）
    """
    data = get_player_data(userid)


    data["money"] = 200
    data["power"] = 10
    data["faction"] = "无"
    data["role"] = "没有喵"
    data["items"] = {} 

    set_player_data(userid,data)

def get_shop() -> dict:
    file = BASE_DIR/"shop.json"
    if file.exists():
        with open(file,"r",encoding="utf-8") as f:
            data=json.load(f)
    else: 
        data={}
    return data

def add_shop_item(location : str, shopname:str, item : str, price : int, description : str)->None:
    file = BASE_DIR/"shop.json"
    data = get_shop()
    if location not in data:
        data[location] = []
    shops = data[location]
    for shop in shops:
        if shop.get("name") == shopname:
            break
    else:
        shop = {"name": shopname, "items": []}
        shops.append(shop)
    
    shop["items"].append({
        "name":item,
        "price":price,
        "description":description
    })

    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_html_dir()->Path:
    return HTML_DIR

def remove_shop_item(location: str, shopname: str, item: str) -> int:
    """
    删除指定地点商店中的商品
    返回值：
    0 - 删除成功
    1 - 商品不存在
    2 - 商店不存在
    3 - 地点不存在
    """
    file = BASE_DIR / "shop.json"
    data = get_shop()

    if location not in data:
        return 3

    shops = data[location]

    for shop in shops:
        if shop.get("name") == shopname:
            break
    else:
        return 2
    for item_data in shop["items"]:
        if item_data.get("name") == item:
            shop["items"].remove(item_data)
            if not len(shop["items"]):
                shops.remove(shop)
            with open(file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return 0
    else:
        return 1

def get_global_data() -> dict:
    file = BASE_DIR/"global.json"
    if file.exists():
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}

    data.setdefault("game_status", "waiting")
    data.setdefault("players", [])
    data.setdefault("num_players", 0)
    data.setdefault("ap_limit",20)
    data.setdefault("map", {})
    data.setdefault("pool",[])
    return data

def set_global_data(new_data : dict) -> None:
    data = get_global_data()
    data.update(new_data)
    with open(BASE_DIR/"global.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def set_player_data(userid : str, new_data : dict) -> None:
    data = get_player_data(userid)
    data.update(new_data)
    with open(get_file(userid), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def update_player_statistical(userid : str, new_data:dict)->None:
    data=get_player_data(userid)["game_datas"]
    data.update(new_data)
    set_player_data(userid,{"game_datas":data})

def add_player_item(userid : str, item_name : str, item_num : int) -> None:
    data = get_player_data(userid)
    items = data.setdefault("items", {})
    items[item_name] = items.get(item_name, 0) + item_num
    set_player_data(userid, {"items": items})

def remove_player_item(userid : str, item_name : str, item_num : int,force : bool) -> bool:
    data = get_player_data(userid)
    items = data.setdefault("items", {})
    if (item_name not in items or items[item_name] < item_num) and not force:
        return False
    items[item_name] -= item_num
    if items[item_name] <= 0:
        del items[item_name]
    set_player_data(userid, {"items": items})
    return True

def get_player_item_num(userid : str, item_name : str) -> int:
    items = get_player_data(userid).setdefault("items", {})
    return items.get(item_name, 0)

def add_player_money(userid : str, amount : int) -> None:
    data = get_player_data(userid)
    money = data.setdefault("money", 0) + amount
    set_player_data(userid, {"money": money})

def remove_player_money(userid : str, amount : int,force : bool = False) -> bool:
    data = get_player_data(userid)
    money = data.setdefault("money", 0)
    if money >= amount:
        data["money"] = money - amount
        set_player_data(userid, {"money": data["money"]})
        return True
    else:
        if force:
            data["money"] = 0
            set_player_data(userid, {"money": data["money"]})
            return True
        return False

def get_suggestions() -> dict:
    file = BASE_DIR/"suggestions.json"
    if file.exists():
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}
    data.setdefault("suggestions", [])
    return data

def add_suggestion(userid : str, suggestion : str, event : MessageEvent) -> None:
    from arisa.plugins.airsa_main.utils.tools import get_nickname
    data = get_suggestions()
    data["suggestions"].append(f"{get_nickname(userid)}: {suggestion}")
    with open(BASE_DIR/"suggestions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def del_suggestions(id : int) -> None:
    data = get_suggestions()
    del data["suggestions"][id]
    with open(BASE_DIR/"suggestions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def get_yaml(file_name : str) -> dict:
    with open(BASE_DIR/f"{file_name}.yaml", "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data

def get_jokes() -> dict:
    with open(BASE_DIR/"jokes.json","r",encoding="utf-8") as f:
        data = json.load(f)
    return data

def add_jokes(joke : str) -> bool:
    jokes = get_jokes()
    if joke in jokes["jokes"]:
        return False
    jokes["jokes"].append(joke)
    with open(BASE_DIR/"jokes.json","w",encoding="utf-8") as f:
        json.dump(jokes, f, ensure_ascii=False, indent=4)
    return True

