from nonebot import on_request
from nonebot.adapters.onebot.v11 import Bot,FriendRequestEvent,GroupRequestEvent

frend = on_request()

@frend.handle()
async def friend(bot : Bot,event : FriendRequestEvent)->None:
    await bot.set_friend_add_request(
        flag=event.flag,
        approve=True
    )

group = on_request()
@group.handle()
async def _(bot: Bot, event: GroupRequestEvent):
    if event.sub_type == "invite":
        await bot.set_group_add_request(
            flag=event.flag,
            sub_type="invite",
            approve=True
        )
