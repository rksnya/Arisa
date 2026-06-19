from nonebot import on_keyword

tafei = on_keyword(keywords={"塔菲","tafei"}, priority=1)

@tafei.handle()
async def handle_tafei()->None:
    await tafei.send("关注塔菲喵")
    await tafei.finish("关注塔菲谢谢喵")