from nonebot import on_notice, logger
from nonebot.adapters.onebot.v11 import GroupIncreaseNoticeEvent, Bot
from ..utils.tools import get_nickname

# 指定优先级，防止抢占其他插件
rename = on_notice(priority=10)

@rename.handle()
async def rename_handler(bot: Bot, event: GroupIncreaseNoticeEvent):
    user_id = event.user_id
    nickname = get_nickname(str(user_id))
    
    if nickname != "None":
        logger.info(f"为用户 {user_id} 设置群名片为 {nickname}")
        try:
            await bot.set_group_card(
                group_id=event.group_id,
                user_id=user_id,
                card=nickname
            )
        except Exception as e:
            logger.error(f"改名失败喵，可能是权限不足或网络问题：{e}")
    else:
        # 换成 send，不要用 finish，保持友好度
        await rename.send(f"欢迎新冒险者！[CQ:at,qq={user_id}] 你还没在数据库里注册呢喵，快私聊我注册吧！")