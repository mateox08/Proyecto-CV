"""Panel de créditos: aparece sobre la ventana al pulsar "Créditos".

Es una tarjeta sólida con estética de placa orbital (acorde al tema plateado
de la ventana principal): astrolabio de fondo tras el logo quieto, marcas de
esquina, fichas con monograma para cada integrante y una ficha destacada para
la profesora. Se cierra con Esc, con el botón "Cerrar" o haciendo clic fuera
de la tarjeta (por eso hay una capa invisible del tamaño de la ventana que
solo recibe ese clic: no pinta nada).

Pensado para no trabar la animación de la esfera:
  - no se oscurece ni se desenfoca la ventana: solo se pinta la tarjeta;
  - el contenido va en un "cuerpo" opaco: si algo de adentro se repinta
    (el foco del botón, por ejemplo), Qt no redibuja lo que hay debajo;
  - al abrir y cerrar, la tarjeta se anima como una sola imagen (aparece y
    crece del 96 % al 100 %): cada cuadro pinta solo ese rectángulo.
"""

import math

from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
    QRegion,
)
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from viviani import __version__, tema
from viviani.animacion import Animacion, salida_suave
from viviani.tema import con_alfa
from viviani.ui.componentes import (
    TituloSeccion,
    degradado_acento,
    fuente,
)
from viviani.ui.logo import dibujar_logo

# --- Datos del grupo (orden alfabético por apellido) ----------------------
INTEGRANTES = [
    "Darlyn Acosta",
    "Juan Carrasco",
    "Juan Espinoza",
    "Mateo Saltos",
]
PROFESORA = "Dra. Soveny Solís"

DURACION_FUNDIDO_MS = 220
ANCHO_TARJETA, ALTO_TARJETA = 472, 552
RADIO = 24  # radio de las esquinas
MARGEN_CUERPO = 10  # el cuerpo opaco queda dentro de las esquinas redondeadas


def _iniciales(nombre):
    """Extrae dos iniciales (p. ej. 'Darlyn Acosta' -> 'DA')."""
    palabras = [
        p
        for p in nombre.replace(".", "").split()
        if p.lower() not in ("dra", "dr", "ing", "mg", "msc", "phd")
    ]
    if len(palabras) >= 2:
        return (palabras[0][0] + palabras[-1][0]).upper()
    return nombre[:2].upper()


class _Logo(QWidget):
    """El logo de la app, quieto."""

    def __init__(self, lado=74):
        super().__init__()
        self.setFixedSize(lado, lado)

    def paintEvent(self, _evento):
        pintor = QPainter(self)
        dibujar_logo(pintor, QRectF(self.rect()))
        pintor.end()


class _SeparadorPuntoDoble(QWidget):
    """Línea fina que se desvanece hacia los lados con el punto doble al centro."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(16)

    def paintEvent(self, _evento):
        c = tema.paleta()
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        centro = QPointF(self.width() / 2, self.height() / 2)
        for direccion in (-1, 1):
            degradado = QLinearGradient(
                centro.x() + direccion * 10,
                0,
                centro.x() + direccion * (self.width() * 0.44),
                0,
            )
            degradado.setColorAt(0.0, con_alfa(c["acento"], 0.42))
            degradado.setColorAt(1.0, con_alfa(c["borde"], 0.0))
            pintor.setPen(QPen(degradado, 1))
            pintor.drawLine(
                QPointF(centro.x() + direccion * 10, centro.y()),
                QPointF(centro.x() + direccion * (self.width() * 0.44), centro.y()),
            )
        # Halo y núcleo rojo del punto doble (guiño a la curva de Viviani)
        halo = QRadialGradient(centro, 7)
        halo.setColorAt(0.0, con_alfa(c["punto_doble"], 0.45))
        halo.setColorAt(1.0, con_alfa(c["punto_doble"], 0.0))
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(halo)
        pintor.drawEllipse(centro, 7, 7)
        pintor.setBrush(QColor(c["punto_doble"]))
        pintor.drawEllipse(centro, 2.3, 2.3)
        pintor.end()


class _FichaIntegrante(QWidget):
    """Tarjeta compacta con monograma circular y nombre del integrante."""

    def __init__(self, nombre):
        super().__init__()
        self.nombre = nombre
        self.iniciales = _iniciales(nombre)
        self.setFixedHeight(58)
        self.setAccessibleName(nombre)

    def paintEvent(self, _evento):
        c = tema.paleta()
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        caja = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        fondo = QLinearGradient(caja.topLeft(), caja.bottomLeft())
        fondo.setColorAt(0.0, con_alfa(c["superficie_2"], 0.96))
        fondo.setColorAt(1.0, con_alfa(c["fondo_2"], 0.96))
        borde = QLinearGradient(caja.topLeft(), caja.bottomLeft())
        borde.setColorAt(0.0, con_alfa(c["texto"], 0.14))
        borde.setColorAt(1.0, con_alfa(c["borde"], 0.75))
        pintor.setPen(QPen(borde, 1))
        pintor.setBrush(fondo)
        pintor.drawRoundedRect(caja, 14, 14)

        # Monograma circular con anillo plateado
        centro = QPointF(caja.left() + 28, caja.center().y())
        radio = 16
        anillo = QLinearGradient(
            centro.x() - radio,
            centro.y() - radio,
            centro.x() + radio,
            centro.y() + radio,
        )
        anillo.setColorAt(0.0, con_alfa(c["acento"], 0.65))
        anillo.setColorAt(1.0, con_alfa(c["acento_2"], 0.25))
        pintor.setBrush(QColor(c["superficie"]))
        pintor.setPen(QPen(anillo, 1.2))
        pintor.drawEllipse(centro, radio, radio)

        pintor.setFont(fuente(tema.FAMILIAS_MONO, 8.5, QFont.Weight.DemiBold, 0.6))
        pintor.setPen(QColor(c["acento"]))
        caja_ini = QRectF(centro.x() - radio, centro.y() - radio, 2 * radio, 2 * radio)
        pintor.drawText(caja_ini, Qt.AlignmentFlag.AlignCenter, self.iniciales)

        # Nombre
        pintor.setFont(fuente(tema.FAMILIAS_INTERFAZ, 10.5, QFont.Weight.Medium))
        pintor.setPen(QColor(c["texto"]))
        caja_nom = QRectF(
            centro.x() + radio + 11,
            caja.top(),
            caja.width() - (centro.x() + radio + 20),
            caja.height(),
        )
        pintor.drawText(
            caja_nom,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.nombre,
        )
        pintor.end()


class _FichaProfesora(QWidget):
    """Ficha destacada para la profesora, con barra lateral plateada."""

    def __init__(self, nombre, rol="Docente"):
        super().__init__()
        self.nombre = nombre
        self.rol = rol
        self.iniciales = _iniciales(nombre)
        self.setFixedHeight(64)
        self.setAccessibleName(f"{rol}: {nombre}")

    def paintEvent(self, _evento):
        c = tema.paleta()
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        caja = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)

        forma = QPainterPath()
        forma.addRoundedRect(caja, 15, 15)

        fondo = QLinearGradient(caja.topLeft(), caja.bottomRight())
        fondo.setColorAt(0.0, QColor(c["superficie_2"]))
        fondo.setColorAt(1.0, con_alfa(c["fondo_2"], 0.98))
        borde = QLinearGradient(caja.left(), 0, caja.right(), 0)
        borde.setColorAt(0.0, con_alfa(c["acento"], 0.45))
        borde.setColorAt(0.5, con_alfa(c["borde"], 0.85))
        borde.setColorAt(1.0, con_alfa(c["borde"], 0.65))
        pintor.setPen(QPen(borde, 1))
        pintor.setBrush(fondo)
        pintor.drawPath(forma)

        # Barra de acento vertical a la izquierda (recortada al borde redondeado)
        pintor.save()
        pintor.setClipPath(forma)
        barra = QLinearGradient(0, caja.top(), 0, caja.bottom())
        barra.setColorAt(0.0, con_alfa(c["acento"], 0.95))
        barra.setColorAt(1.0, con_alfa(c["acento_2"], 0.40))
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(barra)
        pintor.drawRoundedRect(
            QRectF(caja.left() + 0.5, caja.top() + 12, 3.0, caja.height() - 24),
            1.5,
            1.5,
        )
        pintor.restore()

        # Monograma con doble anillo fino
        centro = QPointF(caja.left() + 34, caja.center().y())
        radio = 18
        pintor.setBrush(QColor(c["superficie"]))
        pintor.setPen(
            QPen(degradado_acento(centro.x() - radio, centro.x() + radio), 1.4)
        )
        pintor.drawEllipse(centro, radio, radio)
        pintor.setFont(fuente(tema.FAMILIAS_MONO, 9, QFont.Weight.DemiBold, 0.8))
        pintor.setPen(QColor(c["acento"]))
        caja_ini = QRectF(centro.x() - radio, centro.y() - radio, 2 * radio, 2 * radio)
        pintor.drawText(caja_ini, Qt.AlignmentFlag.AlignCenter, self.iniciales)

        # Nombre
        pintor.setFont(fuente(tema.FAMILIAS_TITULO, 13, QFont.Weight.Medium))
        pintor.setPen(QColor(c["texto"]))
        caja_nom = QRectF(
            centro.x() + radio + 13,
            caja.top(),
            caja.width() - (centro.x() + radio + 106),
            caja.height(),
        )
        pintor.drawText(
            caja_nom,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.nombre,
        )

        # Rol a la derecha
        pintor.setFont(fuente(tema.FAMILIAS_MONO, 8, QFont.Weight.Normal, 1.0))
        pintor.setPen(QColor(c["etiqueta"]))
        caja_rol = QRectF(caja.right() - 92, caja.top(), 76, caja.height())
        pintor.drawText(
            caja_rol,
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            self.rol.upper(),
        )
        pintor.end()


class _Cuerpo(QWidget):
    """El interior de la tarjeta: superficie opaca con astrolabio y marcas finas.

    Al ser opaco, cuando algo de adentro se repinta, Qt no necesita volver a
    pintar la escena 3D que hay debajo.
    """

    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)

    def paintEvent(self, evento):
        c = tema.paleta()
        pintor = QPainter(self)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)
        pintor.setClipRect(evento.rect())
        rect = QRectF(self.rect())

        # Fondo base opaco con degradado vertical muy sutil
        base = QLinearGradient(0, 0, 0, self.height())
        base.setColorAt(0.0, QColor(c["fondo_2"]))
        base.setColorAt(0.45, QColor(c["superficie"]))
        base.setColorAt(1.0, QColor(c["superficie"]))
        pintor.fillRect(rect, base)

        # Aurora plateada centrada tras el logo
        centro_logo = QPointF(rect.center().x(), 70)
        aurora = QRadialGradient(centro_logo, 165)
        aurora.setColorAt(0.0, con_alfa(c["acento"], 0.13))
        aurora.setColorAt(0.45, con_alfa(c["acento_2"], 0.045))
        aurora.setColorAt(1.0, con_alfa(c["acento_2"], 0.0))
        pintor.setPen(Qt.PenStyle.NoPen)
        pintor.setBrush(aurora)
        pintor.drawRect(rect)

        # Anillos orbitales de instrumento (estáticos, guiño a la escena 3D)
        pintor.setBrush(Qt.BrushStyle.NoBrush)
        pluma_fino = QPen(con_alfa(c["acento"], 0.14), 1)
        pintor.setPen(pluma_fino)
        pintor.drawEllipse(centro_logo, 48, 48)
        pluma_punteado = QPen(con_alfa(c["acento_2"], 0.20), 1, Qt.PenStyle.DashLine)
        pluma_punteado.setDashPattern([3, 5])
        pintor.setPen(pluma_punteado)
        pintor.drawEllipse(centro_logo, 62, 62)

        # 8 marcas radiales suaves y 2 puntos satélite fijos
        pintor.setPen(QPen(con_alfa(c["acento"], 0.24), 1))
        for k in range(8):
            ang = math.pi * k / 4
            r0 = 50 if k % 2 == 0 else 52
            r1 = 58 if k % 2 == 0 else 56
            pintor.drawLine(
                centro_logo + QPointF(r0 * math.cos(ang), r0 * math.sin(ang)),
                centro_logo + QPointF(r1 * math.cos(ang), r1 * math.sin(ang)),
            )
        pintor.setPen(Qt.PenStyle.NoPen)
        for ang, color, tam in (
            (-math.radians(38), c["acento"], 2.2),
            (math.radians(152), c["acento_2"], 1.8),
        ):
            p = centro_logo + QPointF(62 * math.cos(ang), 62 * math.sin(ang))
            pintor.setBrush(con_alfa(color, 0.8))
            pintor.drawEllipse(p, tam, tam)

        # Escuadras de precisión en las cuatro esquinas interiores
        margen = 8
        largo = 12
        pintor.setPen(QPen(con_alfa(c["acento"], 0.22), 1))
        for x, dx in ((margen, 1), (self.width() - margen, -1)):
            for y, dy in ((margen, 1), (self.height() - margen, -1)):
                pintor.drawLine(QPointF(x, y), QPointF(x + dx * largo, y))
                pintor.drawLine(QPointF(x, y), QPointF(x, y + dy * largo))

        pintor.end()


class _Tarjeta(QWidget):
    """La tarjeta: esquinas redondeadas, borde con brillo y el cuerpo opaco.

    Durante el fundido (`foto` no es None) se pinta como una sola imagen con
    la opacidad y el tamaño de `nivel` (0 = invisible, 1 = normal).
    """

    def __init__(self):
        super().__init__()
        self.setFixedSize(ANCHO_TARJETA, ALTO_TARJETA)
        self.nivel = 0.0
        self.foto = None
        self.cuerpo = _Cuerpo()
        marco = QVBoxLayout(self)
        marco.setContentsMargins(*[MARGEN_CUERPO] * 4)
        marco.addWidget(self.cuerpo)

    def fotografiar(self):
        """La tarjeta completa (borde y contenido) como una imagen."""
        self.layout().activate()
        proporcion = self.devicePixelRatioF()
        foto = QPixmap(self.size() * proporcion)
        foto.setDevicePixelRatio(proporcion)
        foto.fill(Qt.GlobalColor.transparent)
        pintor = QPainter(foto)
        self._dibujar_fondo(pintor)
        pintor.end()
        self.cuerpo.render(
            foto,
            QPoint(MARGEN_CUERPO, MARGEN_CUERPO),
            QRegion(),
            QWidget.RenderFlag.DrawChildren,
        )
        return foto

    def paintEvent(self, _evento):
        pintor = QPainter(self)
        if self.foto is None:
            self._dibujar_fondo(pintor)
            pintor.end()
            return
        # Fundido: la foto entera, más transparente y más chica al principio
        pintor.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        centro = QRectF(self.rect()).center()
        escala = 0.96 + 0.04 * self.nivel
        pintor.setOpacity(self.nivel)
        pintor.translate(centro)
        pintor.scale(escala, escala)
        pintor.translate(-centro)
        pintor.drawPixmap(0, 0, self.foto)
        pintor.end()

    def _dibujar_fondo(self, pintor):
        """Superficie sólida con borde degradado y un destello en el canto superior."""
        c = tema.paleta()
        caja = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        pintor.setRenderHint(QPainter.RenderHint.Antialiasing)

        borde = QLinearGradient(caja.topLeft(), caja.bottomLeft())
        borde.setColorAt(0.0, con_alfa(c["acento"], 0.42))
        borde.setColorAt(0.35, con_alfa(c["borde"], 0.95))
        borde.setColorAt(1.0, con_alfa(c["borde"], 0.65))
        pintor.setPen(QPen(borde, 1))
        pintor.setBrush(QColor(c["superficie"]))
        pintor.drawRoundedRect(caja, RADIO, RADIO)

        # Destello centrado en el canto superior
        luz = QLinearGradient(caja.left() + 60, 0, caja.right() - 60, 0)
        luz.setColorAt(0.0, con_alfa(c["acento"], 0.0))
        luz.setColorAt(0.5, con_alfa(c["acento"], 0.85))
        luz.setColorAt(1.0, con_alfa(c["acento"], 0.0))
        pintor.setPen(QPen(luz, 1.5))
        pintor.drawLine(
            QPointF(caja.left() + 60, caja.top() + 0.5),
            QPointF(caja.right() - 60, caja.top() + 0.5),
        )


class PanelCreditos(QWidget):
    """Capa invisible sobre toda la ventana con la tarjeta en el centro."""

    def __init__(self, padre, sonidos, reducir_movimiento=False):
        super().__init__(padre)
        self._sonidos = sonidos
        self._quieto = reducir_movimiento
        self.hide()
        self.tarjeta = _Tarjeta()
        self.tarjeta.setParent(self)
        self._construir_cuerpo(self.tarjeta.cuerpo)
        self._desde = self._hasta = 0.0
        self._fundido = Animacion(self, self._al_fundir, self._al_terminar_fundido)

    def _construir_cuerpo(self, cuerpo):
        c = tema.paleta()
        diseno = QVBoxLayout(cuerpo)
        diseno.setContentsMargins(24, 34, 24, 22)
        diseno.setSpacing(0)
        centrado = Qt.AlignmentFlag.AlignHCenter

        # Logo dentro del anillo orbital pintado por _Cuerpo
        diseno.addWidget(_Logo(72), 0, centrado)
        diseno.addSpacing(22)

        titulo = QLabel("Ventana de Viviani")
        titulo.setFont(fuente(tema.FAMILIAS_TITULO, 20, QFont.Weight.Light))
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        diseno.addWidget(titulo)
        diseno.addSpacing(4)

        version = QLabel(f"VERSIÓN {__version__}")
        version.setFont(fuente(tema.FAMILIAS_MONO, 7.5, QFont.Weight.DemiBold, 2.0))
        version.setStyleSheet(f"color: {c['etiqueta']};")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        diseno.addWidget(version)
        diseno.addSpacing(10)

        diseno.addWidget(_SeparadorPuntoDoble())
        diseno.addSpacing(14)

        # Sección 01: Integrantes en cuadrícula 2x2
        diseno.addWidget(TituloSeccion("01", "Equipo"))
        diseno.addSpacing(8)
        rejilla = QGridLayout()
        rejilla.setHorizontalSpacing(10)
        rejilla.setVerticalSpacing(10)
        for idx, nombre in enumerate(INTEGRANTES):
            rejilla.addWidget(_FichaIntegrante(nombre), idx // 2, idx % 2)
        diseno.addLayout(rejilla)
        diseno.addSpacing(18)

        # Sección 02: Profesora destacada
        diseno.addWidget(TituloSeccion("02", "Cátedra"))
        diseno.addSpacing(8)
        diseno.addWidget(_FichaProfesora(PROFESORA))
        diseno.addStretch(1)

        # Pie: botón Cerrar estilo píldora y pista de teclado
        pie = QHBoxLayout()
        pie.addStretch(1)
        self.boton_cerrar = QPushButton("Cerrar")
        self.boton_cerrar.setObjectName("chip")
        self.boton_cerrar.setCursor(Qt.CursorShape.PointingHandCursor)
        self.boton_cerrar.setFont(fuente(tema.FAMILIAS_INTERFAZ, 9.5))
        self.boton_cerrar.setMinimumWidth(116)
        self.boton_cerrar.clicked.connect(self._sonidos.clic)
        self.boton_cerrar.clicked.connect(self.cerrar)
        pie.addWidget(self.boton_cerrar)
        pie.addStretch(1)
        diseno.addLayout(pie)
        diseno.addSpacing(10)

        pista = QLabel("Esc o clic afuera para cerrar")
        pista.setFont(fuente(tema.FAMILIAS_MONO, 7.5, QFont.Weight.Normal, 0.5))
        pista.setStyleSheet(f"color: {c['etiqueta']};")
        pista.setAlignment(Qt.AlignmentFlag.AlignCenter)
        diseno.addWidget(pista)

    # --- abrir y cerrar ---------------------------------------------------
    def abrir(self):
        self.setGeometry(self.parentWidget().rect())
        self._centrar_tarjeta()
        self.show()
        self.raise_()
        self._sonidos.creditos()
        if self._quieto:
            self.tarjeta.foto = None
            self.tarjeta.nivel = 1.0
            self.tarjeta.cuerpo.show()
            self.tarjeta.update()
            self.boton_cerrar.setFocus()
        else:
            self._fundir(0.0, 1.0)

    def cerrar(self):
        if self.isVisible() and (self._quieto or self._hasta > 0):
            if self._quieto:
                self._fundido.cancelar()
                self.tarjeta.foto = None
                self.hide()
            else:
                self._fundir(1.0, 0.0)

    def _fundir(self, desde, hasta):
        """Durante el fundido la tarjeta es una foto: se aclara y agranda
        entera de una vez, sin repintar cada etiqueta."""
        tarjeta = self.tarjeta
        tarjeta.cuerpo.show()  # para fotografiarla tiene que estar armada
        tarjeta.cuerpo.layout().activate()
        tarjeta.foto = tarjeta.fotografiar()
        tarjeta.cuerpo.hide()
        tarjeta.nivel = desde
        self._desde, self._hasta = desde, hasta
        self._fundido.cancelar()
        self._fundido.iniciar(DURACION_FUNDIDO_MS)

    def _al_fundir(self, ms):
        avance = salida_suave(ms / DURACION_FUNDIDO_MS)
        self.tarjeta.nivel = self._desde + (self._hasta - self._desde) * avance
        self.tarjeta.update()

    def _al_terminar_fundido(self):
        self.tarjeta.foto = None
        if self._hasta < 0.01:
            self.hide()
            return
        self.tarjeta.cuerpo.show()
        self.tarjeta.update()
        self.boton_cerrar.setFocus()

    def _centrar_tarjeta(self):
        self.tarjeta.move(
            (self.width() - ANCHO_TARJETA) // 2, (self.height() - ALTO_TARJETA) // 2
        )

    def resizeEvent(self, evento):
        self._centrar_tarjeta()
        super().resizeEvent(evento)

    def mousePressEvent(self, evento):
        # Clic fuera de la tarjeta: se cierra
        if not self.tarjeta.geometry().contains(evento.position().toPoint()):
            self.cerrar()
