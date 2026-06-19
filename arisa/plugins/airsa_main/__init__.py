from nonebot import get_plugin_config
from nonebot.plugin import PluginMetadata
from .commands import main
from .event import auto_acc
from .event import keywords
from .event import rename

from .config import Config

__plugin_meta__ = PluginMetadata(
    name="Airsa-main",
    description="The main plugin of Airsa",
    usage="",
    config=Config,
)

config = get_plugin_config(Config)

