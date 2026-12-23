"""Pruebas del programador con publishers falsos (sin llamar a Meta ni TikTok)."""
from datetime import datetime, timedelta, timezone

from app.core.security import cifrar
from app.models import Cuenta, Estado, Medio, Publicacion, Red
from app.publishers.base import ErrorPublicacion, Publisher
from app.workers.logica import pendientes, procesar

AHORA = datetime(2026, 12, 8, 13, 0, tzinfo=timezone.utc)


class PublisherOk(Publisher):
    def __init__(self):
        self.trabajos = []

    def publicar(self, t):
        self.trabajos.append(t)
        return "id-123"


class PublisherQueFalla(Publisher):
    def publicar(self, t):
        raise ErrorPublicacion("Meta caído")


def _pub(db, aprobado=True, cuando=AHORA):
    cuenta = Cuenta(red=Red.instagram, nombre="c", id_externo="ig1", token_cifrado=cifrar("tok"))
    medio = Medio(url="https://x/v.mp4", aprobado=aprobado)
    pub = Publicacion(medio=medio, cuenta=cuenta, texto="hola", programada_para=cuando)
    db.add(pub)
    db.commit()
    return pub


def test_solo_toma_las_que_ya_tocan_y_estan_aprobadas(db):
    lista = _pub(db)
    _pub(db, aprobado=False)
    _pub(db, cuando=AHORA + timedelta(hours=1))
    assert [p.id for p in pendientes(db, AHORA)] == [lista.id]


def test_publica_y_descifra_el_token(db):
    pub, fake = _pub(db), PublisherOk()
    assert procesar(db, pub, {Red.instagram: fake}, AHORA) == Estado.publicada
    assert pub.id_publicado == "id-123"
    assert fake.trabajos[0].token == "tok"


def test_reintenta_y_luego_falla(db):
    pub, falla = _pub(db), {Red.instagram: PublisherQueFalla()}

    assert procesar(db, pub, falla, AHORA) == Estado.programada
    assert pub.intentos == 1 and pub.programada_para == AHORA + timedelta(minutes=1)

    assert procesar(db, pub, falla, AHORA) == Estado.programada
    assert pub.programada_para == AHORA + timedelta(minutes=5)

    assert procesar(db, pub, falla, AHORA) == Estado.fallida
    assert pub.intentos == 3 and "Meta caído" in pub.error
