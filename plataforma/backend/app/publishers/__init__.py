from app.core.config import settings
from app.models import Red
from app.publishers.base import Publisher
from app.publishers.facebook import FacebookPublisher
from app.publishers.instagram import InstagramPublisher
from app.publishers.simulado import SimuladoPublisher
from app.publishers.tiktok import TikTokPublisher


def publishers_por_defecto() -> dict[Red, Publisher]:
    """Según PUBLISHER_MODO: 'simulado' (demo) o 'real' (Meta y TikTok)."""
    if settings.publisher_modo == "real":
        return {
            Red.instagram: InstagramPublisher(),
            Red.facebook: FacebookPublisher(),
            Red.tiktok: TikTokPublisher(),
        }
    return {red: SimuladoPublisher(red.value) for red in Red}
