# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Walaxy <wlx0414@foxmail.com>
import copy
import json
import math
import os

try:
    import BigWorld
except ImportError:
    BigWorld = None

try:
    import GUI
except ImportError:
    GUI = None

try:
    from gambiter import g_guiFlash
    import gambiter.flash as gambiter_flash_module
    from gambiter.flash import COMPONENT_TYPE
    _GUIFLASH_IMPORT_ERROR = None
except Exception as exc:
    _GUIFLASH_IMPORT_ERROR = repr(exc)
    g_guiFlash = None
    gambiter_flash_module = None
    COMPONENT_TYPE = None

try:
    from Avatar import PlayerAvatar
except ImportError:
    class PlayerAvatar(object):
        pass

try:
    from AvatarInputHandler import AvatarInputHandler
except ImportError:
    AvatarInputHandler = None

try:
    from gui import InputHandler
except ImportError:
    InputHandler = None

try:
    from gui.shared import g_eventBus, EVENT_BUS_SCOPE, events
except ImportError:
    g_eventBus = None

try:
    import Keys
except ImportError:
    Keys = None

try:
    from debug_utils import LOG_CURRENT_EXCEPTION, LOG_WARNING
except ImportError:
    def LOG_WARNING(message):
        print(message)

    def LOG_CURRENT_EXCEPTION():
        import traceback
        traceback.print_exc()


def _import_dual_accuracy_getter():
    try:
        from items.vehicle_mechanics_types import VehicleMechanicKeys
        from vehicles.mechanics.mechanic_helpers import getPlayerVehicleMechanicComponent
        dual_acc_key = VehicleMechanicKeys.DUAL_ACCURACY
        return lambda: getPlayerVehicleMechanicComponent(dual_acc_key)
    except Exception:
        pass
    try:
        from DualAccuracyBase import getPlayerVehicleDualAccuracy
        if callable(getPlayerVehicleDualAccuracy):
            return getPlayerVehicleDualAccuracy
    except Exception:
        pass
    try:
        from DualAccuracy import getPlayerVehicleDualAccuracy
        if callable(getPlayerVehicleDualAccuracy):
            return getPlayerVehicleDualAccuracy
    except Exception:
        pass
    return None


_GET_DUAL_ACCURACY = _import_dual_accuracy_getter()


def _legacy_settings_api():
    try:
        from gui.modsSettingsApi import g_modsSettingsApi, templates
        return g_modsSettingsApi, templates
    except ImportError:
        return None, None


try:
    from gui.aslainMenu import g_modsSettingsApi, templates
    _using_aslain = True
except ImportError:
    g_modsSettingsApi, templates = _legacy_settings_api()
    _using_aslain = False

# WoT's UI APIs use UTF-8 strings on Python 2.7.
_LOCALIZATION = {
    'en': {
        'disable_dragging': 'Disable mouse dragging',
        'show_dispersion': 'Show current accuracy (dispersion line)',
        'show_aim_time': 'Show remaining aim time (seconds line)',
        'debug_aim_logging': 'Debug aim logging ([AIM_DEBUG] in python.log, throttled)',
        'debug_drag_logging': 'Debug drag logging ([DRAG_DEBUG] in python.log, throttled)',
        'font_size': 'Font size (text size)',
        'font_name': 'Font (game font preset)',
        'decimal_dispersion': 'Dispersion decimals (digits after dot)',
        'decimal_aim_time': 'Aim time decimals (digits after dot)',
        'line_spacing': 'Line spacing (gap between the 2 lines)',
        'display_update_interval': 'HUD update interval (seconds; 0 = every frame)',
        'text_color_hex': 'Text color',
        'text_alpha': 'Text alpha',
        'text_shadow': 'Draw text shadow',
        'text_shadow_alpha': 'Text shadow alpha',
        'sec_suffix': 's',
        'mod_desc': 'Shows realtime dispersion and aim time remaining near the crosshair.',
        'text_color_hex_tip': 'RGB color of the HUD text (use Text alpha for opacity).',
        'text_alpha_tip': 'Opacity ranges from 0 (invisible) to 1 (fully opaque).',
        'hud_style': 'HUD style (Gameface)',
        'hud_presets': 'Presets',
        'hud_preview': 'Preview',
        'text_shadow_tip': 'Draw a dark offset copy behind the text.',
        'text_shadow_alpha_tip': 'Shadow opacity ranges from 0 (invisible) to 1 (strongest).',
    },
    'zh_cn': {
        'disable_dragging': '锁定文字位置',
        'show_dispersion': '显示当前散布',
        'show_aim_time': '显示剩余缩圈时间',
        'debug_aim_logging': '记录瞄准调试日志（python.log 中的 [AIM_DEBUG]）',
        'debug_drag_logging': '记录拖动调试日志（python.log 中的 [DRAG_DEBUG]）',
        'font_size': '字号',
        'font_name': '字体（游戏预设）',
        'decimal_dispersion': '散布保留的小数位数',
        'decimal_aim_time': '缩圈时间保留的小数位数',
        'line_spacing': '行间距',
        'display_update_interval': '刷新间隔（秒，0 表示每帧刷新）',
        'text_color_hex': '文字颜色',
        'text_alpha': '文字不透明度',
        'text_shadow': '显示文字阴影',
        'text_shadow_alpha': '阴影不透明度',
        'sec_suffix': 's',
        'mod_desc': '在准星附近实时显示当前散布和剩余缩圈时间。',
        'text_color_hex_tip': '设置文字的 RGB 颜色。不透明度可单独调整。',
        'text_alpha_tip': '0 表示完全透明，1 表示完全不透明。',
        'hud_style': 'HUD 样式（Gameface）',
        'hud_presets': '外观预设',
        'hud_preview': '实时预览',
        'text_shadow_tip': '在文字后方绘制深色阴影。',
        'text_shadow_alpha_tip': '0 表示隐藏阴影，1 表示阴影最深。',
    },
    'zh_tw': {
        'disable_dragging': '鎖定文字位置',
        'show_dispersion': '顯示目前的擴散值',
        'show_aim_time': '顯示剩餘瞄準時間',
        'debug_aim_logging': '記錄瞄準偵錯訊息（python.log 中的 [AIM_DEBUG]）',
        'debug_drag_logging': '記錄拖曳偵錯訊息（python.log 中的 [DRAG_DEBUG]）',
        'font_size': '字型大小',
        'font_name': '字型（遊戲預設）',
        'decimal_dispersion': '擴散值的小數位數',
        'decimal_aim_time': '瞄準時間的小數位數',
        'line_spacing': '行距',
        'display_update_interval': '更新間隔（秒，0 表示每幀更新）',
        'text_color_hex': '文字顏色',
        'text_alpha': '文字不透明度',
        'text_shadow': '顯示文字陰影',
        'text_shadow_alpha': '陰影不透明度',
        'sec_suffix': 's',
        'mod_desc': '在準星附近即時顯示目前的擴散值和剩餘瞄準時間。',
        'text_color_hex_tip': '設定文字的 RGB 顏色。不透明度可單獨調整。',
        'text_alpha_tip': '0 表示完全透明，1 表示完全不透明。',
        'hud_style': 'HUD 樣式（Gameface）',
        'hud_presets': '外觀預設',
        'hud_preview': '即時預覽',
        'text_shadow_tip': '在文字後方繪製深色陰影。',
        'text_shadow_alpha_tip': '0 表示隱藏陰影，1 表示陰影最深。',
    },
    'ru': {
        'disable_dragging': 'Отключить перетаскивание мышью',
        'show_dispersion': 'Показывать текущую точность (строка разброса)',
        'show_aim_time': 'Показывать оставшееся время сведения (строка секунд)',
        'debug_aim_logging': 'Логирование сведения ([AIM_DEBUG] в python.log)',
        'debug_drag_logging': 'Логирование перетаскивания ([DRAG_DEBUG] в python.log)',
        'font_size': 'Размер шрифта',
        'font_name': 'Шрифт (пресет игры)',
        'decimal_dispersion': 'Число знаков после запятой для разброса',
        'decimal_aim_time': 'Число знаков после запятой для времени сведения',
        'line_spacing': 'Расстояние между строками',
        'display_update_interval': 'Интервал обновления HUD (0 = каждый кадр)',
        'text_color_hex': 'Цвет текста',
        'text_alpha': 'Непрозрачность текста',
        'text_shadow': 'Отображать тень текста',
        'text_shadow_alpha': 'Непрозрачность тени',
        'sec_suffix': ' сек',
        'mod_desc': 'Показывает разброс в реальном времени и оставшееся время сведения около прицела.',
        'text_color_hex_tip': 'Цвет текста в формате RGB. Непрозрачность настраивается отдельно.',
        'text_alpha_tip': 'От 0 (невидимый текст) до 1 (полностью непрозрачный).',
        'hud_style': 'Стиль интерфейса (Gameface)',
        'hud_presets': 'Наборы',
        'hud_preview': 'Предпросмотр',
        'text_shadow_tip': 'Добавляет тёмную тень за текстом.',
        'text_shadow_alpha_tip': 'От 0 (без тени) до 1 (максимальная непрозрачность).',
    },
    'uk': {
        'disable_dragging': 'Вимкнути перетягування мишею',
        'show_dispersion': 'Показувати поточну точність (рядок розкиду)',
        'show_aim_time': 'Показувати залишок часу зведення (рядок секунд)',
        'debug_aim_logging': 'Логування зведення ([AIM_DEBUG] у python.log)',
        'debug_drag_logging': 'Логування перетягування ([DRAG_DEBUG] у python.log)',
        'font_size': 'Розмір шрифту',
        'font_name': 'Шрифт (пресет гри)',
        'decimal_dispersion': 'Знаків після коми для розкиду',
        'decimal_aim_time': 'Знаків після коми для часу зведення',
        'line_spacing': 'Відстань між рядками',
        'display_update_interval': 'Інтервал оновлення HUD (0 = кожен кадр)',
        'text_color_hex': 'Колір тексту',
        'text_alpha': 'Непрозорість тексту',
        'text_shadow': 'Відображати тінь тексту',
        'text_shadow_alpha': 'Непрозорість тіні',
        'sec_suffix': ' с',
        'mod_desc': 'Показує розкид у реальному часі та залишок часу зведення біля прицілу.',
        'text_color_hex_tip': 'Колір тексту в RGB. Непрозорість налаштовується окремо.',
        'text_alpha_tip': 'Від 0 (невидимий текст) до 1 (повністю непрозорий).',
        'hud_style': 'Стиль інтерфейсу (Gameface)',
        'hud_presets': 'Набори',
        'hud_preview': 'Попередній перегляд',
        'text_shadow_tip': 'Додає темну тінь за текстом.',
        'text_shadow_alpha_tip': 'Від 0 (без тіні) до 1 (максимальна непрозорість).',
    },
    'de': {
        'disable_dragging': 'Verschieben mit der Maus deaktivieren',
        'show_dispersion': 'Aktuelle Genauigkeit anzeigen (Streuung)',
        'show_aim_time': 'Restliche Zielzeit anzeigen (Sekunden)',
        'debug_aim_logging': 'Ziel-Fehlerdiagnose ([AIM_DEBUG] in python.log)',
        'debug_drag_logging': 'Zieh-Fehlerdiagnose ([DRAG_DEBUG] in python.log)',
        'font_size': 'Schriftgröße',
        'font_name': 'Schriftart (Spielvoreinstellung)',
        'decimal_dispersion': 'Dezimalstellen für Streuung',
        'decimal_aim_time': 'Dezimalstellen für Zielzeit',
        'line_spacing': 'Zeilenabstand',
        'display_update_interval': 'HUD-Aktualisierungsintervall (0 = jeder Frame)',
        'text_color_hex': 'Textfarbe',
        'text_alpha': 'Textdeckkraft',
        'text_shadow': 'Textschatten anzeigen',
        'text_shadow_alpha': 'Schattendeckkraft',
        'sec_suffix': 's',
        'mod_desc': 'Zeigt die aktuelle Streuung und verbleibende Zielzeit am Fadenkreuz an.',
        'text_color_hex_tip': 'RGB-Textfarbe. Die Deckkraft wird separat eingestellt.',
        'text_alpha_tip': 'Von 0 (unsichtbar) bis 1 (vollständig deckend).',
        'hud_style': 'HUD-Stil (Gameface)',
        'hud_presets': 'Vorlagen',
        'hud_preview': 'Vorschau',
        'text_shadow_tip': 'Dunklen Schatten hinter dem Text anzeigen.',
        'text_shadow_alpha_tip': 'Von 0 (kein Schatten) bis 1 (maximale Deckkraft).',
    },
    'pl': {
        'disable_dragging': 'Wyłącz przeciąganie myszą',
        'show_dispersion': 'Pokaż aktualną celność (linia rozrzutu)',
        'show_aim_time': 'Pokaż pozostały czas celowania (linia sekund)',
        'debug_aim_logging': 'Logowanie celowania ([AIM_DEBUG] w python.log)',
        'debug_drag_logging': 'Logowanie przeciągania ([DRAG_DEBUG] w python.log)',
        'font_size': 'Rozmiar czcionki',
        'font_name': 'Czcionka (ustawienie gry)',
        'decimal_dispersion': 'Miejsca po przecinku dla rozrzutu',
        'decimal_aim_time': 'Miejsca po przecinku dla czasu celowania',
        'line_spacing': 'Odstęp między liniami',
        'display_update_interval': 'Interwał odświeżania HUD (0 = każda klatka)',
        'text_color_hex': 'Kolor tekstu',
        'text_alpha': 'Krycie tekstu',
        'text_shadow': 'Rysuj cień tekstu',
        'text_shadow_alpha': 'Krycie cienia',
        'sec_suffix': 's',
        'mod_desc': 'Pokazuje rozrzut w czasie rzeczywistym i pozostały czas celowania obok celownika.',
        'text_color_hex_tip': 'Kolor tekstu w formacie RGB. Krycie ustawia się osobno.',
        'text_alpha_tip': 'Od 0 (tekst niewidoczny) do 1 (pełne krycie).',
        'hud_style': 'Styl HUD (Gameface)',
        'hud_presets': 'Zestawy',
        'hud_preview': 'Podgląd',
        'text_shadow_tip': 'Dodaje ciemny cień za tekstem.',
        'text_shadow_alpha_tip': 'Od 0 (brak cienia) do 1 (pełne krycie).',
    },
    'fr': {
        'disable_dragging': 'Désactiver le déplacement à la souris',
        'show_dispersion': 'Afficher la précision actuelle (dispersion)',
        'show_aim_time': 'Afficher le temps de visée restant (secondes)',
        'debug_aim_logging': 'Journalisation de visée ([AIM_DEBUG] dans python.log)',
        'debug_drag_logging': 'Journalisation du glissement ([DRAG_DEBUG] dans python.log)',
        'font_size': 'Taille de police',
        'font_name': 'Police (préréglage du jeu)',
        'decimal_dispersion': 'Décimales pour la dispersion',
        'decimal_aim_time': 'Décimales pour le temps de visée',
        'line_spacing': 'Espacement des lignes',
        'display_update_interval': 'Intervalle de mise à jour du HUD (0 = chaque image)',
        'text_color_hex': 'Couleur du texte',
        'text_alpha': 'Opacité du texte',
        'text_shadow': 'Afficher l\'ombre du texte',
        'text_shadow_alpha': 'Opacité de l’ombre',
        'sec_suffix': 's',
        'mod_desc': 'Affiche la dispersion en temps réel et le temps de visée restant près du réticule.',
        'text_color_hex_tip': 'Couleur RVB du texte. L’opacité se règle séparément.',
        'text_alpha_tip': 'De 0 (invisible) à 1 (opaque).',
        'hud_style': 'Style du HUD (Gameface)',
        'hud_presets': 'Préréglages',
        'hud_preview': 'Aperçu',
        'text_shadow_tip': 'Ajoute une ombre sombre derrière le texte.',
        'text_shadow_alpha_tip': 'De 0 (sans ombre) à 1 (opacité maximale).',
    },
    'cs': {
        'disable_dragging': 'Zakázat tažení myší',
        'show_dispersion': 'Zobrazit aktuální přesnost (rozptyl)',
        'show_aim_time': 'Zobrazit zbývající čas zaměření (sekundy)',
        'debug_aim_logging': 'Logování zaměřování ([AIM_DEBUG] v python.log)',
        'debug_drag_logging': 'Logování tažení ([DRAG_DEBUG] v python.log)',
        'font_size': 'Velikost písma',
        'font_name': 'Písmo (předvolba hry)',
        'decimal_dispersion': 'Desetinná místa pro rozptyl',
        'decimal_aim_time': 'Desetinná místa pro čas zaměření',
        'line_spacing': 'Rozestup řádků',
        'display_update_interval': 'Interval aktualizace HUD (0 = každý snímek)',
        'text_color_hex': 'Barva textu',
        'text_alpha': 'Krytí textu',
        'text_shadow': 'Zobrazit stín textu',
        'text_shadow_alpha': 'Krytí stínu',
        'sec_suffix': 's',
        'mod_desc': 'Zobrazuje rozptyl v reálném čase a zbývající čas zaměření poblíž zaměřovače.',
        'text_color_hex_tip': 'Barva textu v RGB. Krytí se nastavuje samostatně.',
        'text_alpha_tip': 'Od 0 (neviditelný text) do 1 (plné krytí).',
        'hud_style': 'Styl HUD (Gameface)',
        'hud_presets': 'Předvolby',
        'hud_preview': 'Náhled',
        'text_shadow_tip': 'Přidá tmavý stín za text.',
        'text_shadow_alpha_tip': 'Od 0 (bez stínu) do 1 (plné krytí).',
    },
    'es': {
        'disable_dragging': 'Desactivar arrastre del ratón',
        'show_dispersion': 'Mostrar precisión actual (dispersión)',
        'show_aim_time': 'Mostrar tiempo de apuntado restante (segundos)',
        'debug_aim_logging': 'Depuración de apuntado ([AIM_DEBUG] en python.log)',
        'debug_drag_logging': 'Depuración de arrastre ([DRAG_DEBUG] en python.log)',
        'font_size': 'Tamaño de fuente',
        'font_name': 'Fuente (predeterminada del juego)',
        'decimal_dispersion': 'Decimales para dispersión',
        'decimal_aim_time': 'Decimales para tiempo de apuntado',
        'line_spacing': 'Espaciado de líneas',
        'display_update_interval': 'Intervalo de actualización de HUD (0 = cada cuadro)',
        'text_color_hex': 'Color de texto',
        'text_alpha': 'Opacidad del texto',
        'text_shadow': 'Dibujar sombra de texto',
        'text_shadow_alpha': 'Opacidad de la sombra',
        'sec_suffix': 's',
        'mod_desc': 'Muestra la dispersión en tiempo real y el tiempo de apuntado restante cerca de la retícula.',
        'text_color_hex_tip': 'Color RGB del texto. La opacidad se ajusta por separado.',
        'text_alpha_tip': 'De 0 (invisible) a 1 (opaco).',
        'hud_style': 'Estilo del HUD (Gameface)',
        'hud_presets': 'Ajustes',
        'hud_preview': 'Vista previa',
        'text_shadow_tip': 'Añade una sombra oscura detrás del texto.',
        'text_shadow_alpha_tip': 'De 0 (sin sombra) a 1 (opacidad máxima).',
    },
}


try:
    STRING_TYPES = (basestring,)
except NameError:
    STRING_TYPES = (str,)

try:
    INTEGER_TYPES = (int, long)
except NameError:
    INTEGER_TYPES = (int,)


_APPEARANCE_LANGUAGES = ('en', 'zh_cn', 'zh_tw', 'ru', 'uk', 'de', 'pl', 'fr', 'cs', 'es')
_LANGUAGE_CODES = ('auto',) + _APPEARANCE_LANGUAGES
_LANGUAGE_NATIVE_NAMES = {
    'en': 'English',
    'zh_cn': '简体中文',
    'zh_tw': '繁體中文',
    'ru': 'Русский',
    'uk': 'Українська',
    'de': 'Deutsch',
    'pl': 'Polski',
    'fr': 'Français',
    'cs': 'Čeština',
    'es': 'Español',
}
_APPEARANCE_LABELS = {
    'mod_name': 'Realtime Dispersion & Aim Time Remaining|实时散布与剩余缩圈时间|即時擴散與剩餘瞄準時間|Текущий разброс и оставшееся время сведения|Поточний розкид і час до зведення|Aktuelle Streuung und verbleibende Zielzeit|Aktualny rozrzut i czas do skupienia|Dispersion actuelle et temps de visée restant|Aktuální rozptyl a zbývající čas zaměření|Dispersión actual y tiempo de apuntamiento restante',
    'language': 'Language|界面语言|介面語言|Язык интерфейса|Мова інтерфейсу|Sprache|Język|Langue|Jazyk|Idioma',
    'language_auto': 'Auto (Game Client)|自动（跟随客户端）|自動（跟隨用戶端）|Авто (язык клиента)|Авто (мова клієнта)|Automatisch (Spielclient)|Automatyczny (klient gry)|Auto (client du jeu)|Automaticky (klient hry)|Automático (cliente)',
    'language_tip': 'Choose UI language (Auto follows the WoT client language). Reopen settings after changing.|手动选择界面语言（自动则跟随游戏客户端语言）。更改后重新打开设置即可生效。|手動選擇介面語言（自動則跟隨遊戲用戶端語言）。變更後重新開啟設定即可生效。|Выбор языка интерфейса (Авто — язык клиента WoT). После смены откройте настройки заново.|Вибір мови інтерфейсу (Авто — мова клієнта WoT). Після зміни відкрийте налаштування знову.|UI-Sprache wählen (Automatisch folgt dem Spielclient). Einstellungen nach Änderung neu öffnen.|Wybierz język interfejsu (Automatyczny podąża za klientem WoT). Po zmianie otwórz ustawienia ponownie.|Choisissez la langue de l’interface (Auto suit le client WoT). Rouvrez les paramètres après modification.|Zvolte jazyk rozhraní (Automaticky podle klienta WoT). Po změně znovu otevřete nastavení.|Elige el idioma de la interfaz (Automático sigue al cliente de WoT). Vuelve a abrir los ajustes tras cambiarlo.',
    'minimal_labels': 'Show DISP / AIM labels|显示 DISP / AIM 标签|顯示 DISP / AIM 標籤|Показывать подписи DISP / AIM|Показувати підписи DISP / AIM|DISP / AIM anzeigen|Pokaż etykiety DISP / AIM|Afficher les libellés DISP / AIM|Zobrazit popisky DISP / AIM|Mostrar etiquetas DISP / AIM',
    'type_tab': 'Typography|文字|文字|Текст|Текст|Schrift|Tekst|Texte|Písmo|Texto',
    'layout_tab': 'Layout|布局|版面|Размещение|Розміщення|Layout|Układ|Disposition|Rozvržení|Diseño',
    'color_tab': 'Colors|配色|配色|Цвета|Кольори|Farben|Kolory|Couleurs|Barvy|Colores',
    'profiles_tab': 'Profiles|预设与视角|預設與視角|Профили|Профілі|Profile|Profile|Profils|Profily|Perfiles',
    'general_tab': 'General|通用|一般|Общие|Загальні|Allgemein|Ogólne|Général|Obecné|General',
    'font_family': 'Typeface|字体|字型|Шрифт|Шрифт|Schriftart|Krój pisma|Police|Písmo|Fuente',
    'font_weight': 'Weight|字重|字重|Насыщенность|Насиченість|Schriftstärke|Grubość|Graisse|Tloušťka|Grosor',
    'label_size': 'Label size|标签字号|標籤字號|Размер подписей|Розмір підписів|Etikettengröße|Rozmiar etykiet|Taille des libellés|Velikost popisků|Tamaño de etiquetas',
    'split_time': 'Separate time appearance|独立设置时间文字|獨立設定時間文字|Отдельный вид времени|Окремий вигляд часу|Zeit separat gestalten|Osobny wygląd czasu|Style du temps distinct|Samostatný styl času|Estilo del tiempo aparte',
    'time_size': 'Time size|时间字号|時間字號|Размер времени|Розмір часу|Zeit: Größe|Rozmiar czasu|Taille du temps|Velikost času|Tamaño del tiempo',
    'time_weight': 'Time weight|时间字重|時間字重|Толщина времени|Товщина часу|Zeit: Stärke|Grubość czasu|Graisse du temps|Tloušťka času|Grosor del tiempo',
    'time_color': 'Time color|时间颜色|時間顏色|Цвет времени|Колір часу|Zeit: Farbe|Kolor czasu|Couleur du temps|Barva času|Color del tiempo',
    'time_alpha': 'Time opacity|时间不透明度|時間不透明度|Плотность времени|Непрозорість часу|Zeit: Deckkraft|Krycie czasu|Opacité du temps|Krytí času|Opacidad del tiempo',
    'show_seconds': 'Seconds unit|显示秒数单位|顯示秒數單位|Единица секунд|Одиниця секунд|Sekundeneinheit|Jednostka sekund|Unité des secondes|Jednotka sekund|Unidad de segundos',
    'show_meters': 'Dispersion unit (m)|显示散布单位 (m)|顯示擴散單位 (m)|Единица разброса (м)|Одиниця розкиду (м)|Streuung in m|Rozrzut w m|Dispersion en m|Rozptyl v m|Dispersión en m',
    'outline_color': 'Outline color|描边颜色|描邊顏色|Цвет обводки|Колір обведення|Konturfarbe|Kolor obrysu|Contour|Barva obrysu|Color del borde',
    'outline_width': 'Outline width|描边粗细|描邊粗細|Толщина обводки|Товщина обведення|Konturstärke|Grubość obrysu|Épaisseur du contour|Tloušťka obrysu|Grosor del borde',
    'outline_alpha': 'Outline opacity|描边不透明度|描邊不透明度|Плотность обводки|Непрозорість обведення|Konturdeckkraft|Krycie obrysu|Opacité du contour|Krytí obrysu|Opacidad del borde',
    'animations': 'Smooth transitions|平滑过渡|平滑過渡|Плавные переходы|Плавні переходи|Übergänge|Płynne przejścia|Transitions|Přechody|Transiciones',
    'state_colors': 'Override text and rail by state|按状态覆盖文字和指示条配色|依狀態覆蓋文字和指示條配色|Цвет по состоянию|Колір за станом|Statusfarben verwenden|Kolor według stanu|Couleurs selon l’état|Barvy podle stavu|Colores por estado',
    'ready_color': 'At zero|归零颜色|歸零顏色|При нуле|На нулі|Bei Null|Przy zerze|À zéro|Při nule|En cero',
    'moving_color': 'Counting down|倒计时颜色|倒數顏色|При отсчёте|Під час відліку|Beim Countdown|Odliczanie|Décompte|Odpočet|Cuenta atrás',
    'accent_color': 'Indicator color|指示条颜色|指示條顏色|Цвет индикатора|Колір індикатора|Anzeigefarbe|Kolor wskaźnika|Couleur de la jauge|Barva ukazatele|Color del indicador',
    'hud_layout': 'Arrangement|排列方向|排列方向|Направление|Напрямок|Ausrichtung|Kierunek|Orientation|Orientace|Orientación',
    'reverse_order': 'Time first|时间在前|時間在前|Сначала время|Спочатку час|Zeit zuerst|Najpierw czas|Temps en premier|Nejdřív čas|Tiempo primero',
    'label_gap': 'Label gap (px)|标签间距 (px)|標籤間距 (px)|Отступ (px)|Відступ (px)|Abstand (px)|Odstęp (px)|Écart (px)|Mezera (px)|Espacio (px)',
    'reset_position': 'Center all views now|立即重置所有视角的位置|立即重設所有視角位置|Все виды в центр|Усі види в центр|Alle zentrieren|Wyśrodkuj wszystkie|Tout recentrer|Vycentrovat vše|Centrar todas las vistas',
    'preview_demo': 'Loop sample|循环演示|循環展示|Демонстрация|Демонстрація|Demo|Animacja|Démo|Ukázka|Demostración',
    'slot': 'Personal slot|个人预设槽|個人預設欄|Слот|Слот|Speicherplatz|Miejsce|Emplacement|Pozice|Ranura',
    'save': 'Store|保存|儲存|Запись|Запис|Sichern|Zapisz|Stocker|Uložit|Guardar',
    'load': 'Recall|读取|讀取|Загрузить|Читати|Laden|Wczytaj|Charger|Načíst|Cargar',
    'io': 'Share JSON|分享 JSON|分享 JSON|Файл JSON|Файл JSON|JSON-Datei|Plik JSON|Fichier JSON|Soubor JSON|Archivo JSON',
    'import': 'Import|导入|匯入|Импорт|Імпорт|Import|Import|Importer|Import|Importar',
    'export': 'Export|导出|匯出|Экспорт|Експорт|Export|Eksport|Exporter|Export|Exportar',
    'sniper': 'Sniper appearance|狙击外观|狙擊外觀|Снайперский вид|Снайперський вид|Zielfernrohr|Widok snajperski|Vue sniper|Odstřelovač|Vista francotirador',
    'capture': 'Capture|设为狙击|設為狙擊|Снять|Зняти|Kopieren|Kopiuj|Capturer|Převzít|Capturar',
    'link': 'Link|跟随街机|跟隨街機|Связать|Зв’язати|Koppeln|Połącz|Lier|Spojit|Vincular',
    'stored': 'Saved|已保存|已儲存|Сохранено|Збережено|Gespeichert|Zapisano|Enregistré|Uloženo|Guardado',
    'empty': 'Empty or invalid|为空或格式不正确|空白或格式錯誤|Пусто или ошибка|Порожньо або помилка|Leer oder ungültig|Puste lub błędne|Vide ou invalide|Prázdné nebo chybné|Vacío o no válido',
    'immediate': 'Store, export, center and sniper actions take effect immediately.|保存预设、导出、重置位置和狙击操作立即生效。|儲存預設、匯出、重設位置和狙擊操作立即生效。|Запись, экспорт, центр и прицел действуют сразу.|Запис, експорт, центр і приціл діють одразу.|Speichern, Export, Zentrieren und Visier gelten sofort.|Zapis, eksport, środek i celownik działają od razu.|Stockage, export, centrage et vue sniper sont immédiats.|Uložení, export, střed a zaměřovač platí ihned.|Guardar, exportar, centrar y configurar la mira son inmediatos.',
}
for _key, _labels in _APPEARANCE_LABELS.items():
    for _lang, _translation in zip(_APPEARANCE_LANGUAGES, _labels.split('|')):
        _LOCALIZATION[_lang][_key] = _translation
del _APPEARANCE_LABELS, _key, _labels, _lang, _translation

def _normalize_language_code(raw_code):
    if not isinstance(raw_code, STRING_TYPES):
        return 'auto'
    code = raw_code.strip().lower().replace('-', '_')
    if not code or code == 'auto':
        return 'auto'
    language, _, variant = code.partition('_')
    if language == 'zh':
        # An explicit script takes precedence over the region, as in zh-Hans-HK.
        traditional = variant.partition('_')[0] in ('hant', 'tw', 'hk', 'mo')
        return 'zh_tw' if traditional else 'zh_cn'
    if language == 'ua':
        return 'uk'
    if code in _LOCALIZATION:
        return code
    if language in _LOCALIZATION:
        return language
    return 'auto'


def _detect_client_language_code():
    raw = None
    try:
        from helpers import getLanguageCode
        raw = getLanguageCode()
    except (ImportError, AttributeError, TypeError):
        try:
            from helpers import getClientLanguage
            raw = getClientLanguage()
        except (ImportError, AttributeError, TypeError):
            return 'en'
    if not raw or not isinstance(raw, STRING_TYPES):
        return 'en'
    code = _normalize_language_code(raw)
    return code if code in _LOCALIZATION else 'en'


def _resolve_language_code(requested_lang='auto'):
    code = _normalize_language_code(requested_lang)
    if code == 'auto':
        return _detect_client_language_code()
    return code if code in _LOCALIZATION else 'en'


def _client_text(requested_lang='auto'):
    return _LOCALIZATION.get(_resolve_language_code(requested_lang), _LOCALIZATION['en'])


def _language_option_labels():
    labels = [_TEXT['language_auto']]
    for code in _LANGUAGE_CODES[1:]:
        labels.append('%s (%s)' % (_LANGUAGE_NATIVE_NAMES.get(code, code), code))
    return labels


_TEXT = _client_text()


def _caphhh_to_positive_float(value):
    if value is None:
        return None
    try:
        fv = float(value)
        if fv > 0.0:
            return fv
    except Exception:
        pass
    return None


def _caphhh_get_dispersion_info(avatar):
    """Read _PlayerAvatar__dispersionInfo (list of >= 1 element)."""
    if avatar is None:
        return None
    try:
        di = getattr(avatar, '_PlayerAvatar__dispersionInfo', None)
        if di is not None and hasattr(di, '__len__') and len(di) >= 1:
            return di
    except Exception:
        pass
    return None


def _caphhh_get_vehicle_descriptor(avatar):
    """
    Read the active vehicle descriptor matching Avatar.py's
    __getDetailedVehicleDescriptor() so siege-mode state changes are reflected.
    """
    if avatar is None:
        return None
    for method_name in ('_PlayerAvatar__getDetailedVehicleDescriptor', 'getVehicleDescriptor'):
        getter = getattr(avatar, method_name, None)
        if callable(getter):
            try:
                descr = getter()
                if descr is not None:
                    return descr
            except Exception:
                pass
    try:
        return getattr(avatar, 'vehicleTypeDescriptor', None)
    except Exception:
        return None


def _caphhh_get_dual_accuracy_factor():
    getter = _GET_DUAL_ACCURACY
    if not callable(getter):
        return 1.0
    try:
        dual_accuracy = getter()
        if dual_accuracy is None:
            return 1.0
        factor_getter = getattr(dual_accuracy, 'getCurrentDualAccuracyFactor', None)
        if callable(factor_getter):
            factor = _caphhh_to_positive_float(factor_getter())
            if factor is not None:
                return factor
    except Exception:
        pass
    return 1.0


def _caphhh_detect_aiming_time_index(di, aiming_time):
    """
    Detect whether __dispersionInfo stores aimingTime at index [5] (WG 2.4.x)
    or index [4] (Lesta / older clients) when unambiguous.
    """
    if di is None or aiming_time is None:
        return None
    matches = []
    for idx in (5, 4):
        if len(di) > idx:
            val = _caphhh_to_positive_float(di[idx])
            if val is not None and abs(val - aiming_time) <= 1e-6:
                matches.append(idx)
    if len(matches) == 1:
        return matches[0]
    return None


def _caphhh_resolve_aiming_time_seconds(avatar):
    """
    Fallback aimingTime lookup from __dispersionInfo or gun descriptor.
    WG 2.4.x packs aimingTime at index [5] (afterShot at [4]);
    Lesta / older clients pack aimingTime at index [4] (afterShot at [5]).
    """
    di = _caphhh_get_dispersion_info(avatar)
    if di is not None:
        detected_idx = AIMING_RUNTIME.get('aiming_time_index')
        indices = (detected_idx,) if detected_idx in (4, 5) else (5, 4)
        for idx in indices:
            if len(di) > idx:
                v = _caphhh_to_positive_float(di[idx])
                if v is not None:
                    return v

    descr = _caphhh_get_vehicle_descriptor(avatar)
    if descr is not None:
        try:
            gun = getattr(descr, 'gun', None)
            if gun is not None:
                for key in ('aimingTime', 'aimTime'):
                    v = _caphhh_get_value(gun, key)
                    fv = _caphhh_to_positive_float(v)
                    if fv is not None:
                        return fv
        except Exception:
            pass
    return 0.0


def _caphhh_ideal_dispersion(avatar):
    """
    Stationary ideal dispersion angle matching Avatar.py:
      detailedDescriptor.gun.shotDispersionAngle * dispersionInfo[0] * currentDualAccuracyFactor
    """
    if avatar is None:
        return None
    try:
        descr = _caphhh_get_vehicle_descriptor(avatar)
        if descr is None:
            return None
        gun = getattr(descr, 'gun', None)
        if gun is None:
            return None
        base = _caphhh_to_positive_float(_caphhh_get_value(gun, 'shotDispersionAngle'))
        if base is None:
            return None
    except Exception:
        return None

    mult = None
    di = _caphhh_get_dispersion_info(avatar)
    if di is not None and len(di) > 0:
        mult = _caphhh_to_positive_float(di[0])
    if mult is None:
        vehicle_id = getattr(avatar, 'playerVehicleID', None)
        if AIMING_RUNTIME.get('vehicle_id') == vehicle_id:
            mult = _caphhh_to_positive_float(AIMING_RUNTIME.get('mult_factor'))
    if mult is None:
        mult = 1.0

    return base * mult * _caphhh_get_dual_accuracy_factor()


def _caphhh_get_value(obj, key):
    # WoT gun descriptors expose attributes but may reject legacy get() calls.
    if isinstance(obj, dict):
        return obj.get(key)
    return getattr(obj, key, None)


def _caphhh_compute_aim_time(aiming_time, current_angle, ideal_angle):
    """Exact inverse of Avatar.py exponential decay: aimingTime * ln(current / ideal)."""
    if aiming_time <= 0.0 or ideal_angle is None or ideal_angle <= 1e-12:
        return 0.0
    try:
        cur = float(current_angle)
    except Exception:
        return 0.0
    if cur <= ideal_angle * 1.000000001:
        return 0.0
    return max(aiming_time * math.log(cur / ideal_angle), 0.0)


def reset_floor_tracker():
    pass


AIMING_RUNTIME = {
    'vehicle_id': None,
    'ideal_dispersion': None,
    'mult_factor': None,
    'aiming_time': 0.0,
    'aiming_time_index': None,
}
_AIMING_DEBUG_LAST_TIME = -9999.0
_DRAG_DEBUG_LAST_TIME = -9999.0

# Minimum spacing between HUD refreshes; actual value is SETTINGS['display_update_interval'].
_last_display_update_time = None

# Last values shown on HUD (for repositioning during Ctrl+drag without a fresh dispersion sample).
_last_hud_dispersion = 0.0
_last_hud_aim_time = 0.0


def _now_display_clock():
    if BigWorld is not None:
        try:
            return BigWorld.time()
        except Exception:
            pass
    import time
    return time.time()


def _reset_aiming_runtime():
    global _last_display_update_time
    AIMING_RUNTIME['vehicle_id'] = None
    AIMING_RUNTIME['ideal_dispersion'] = None
    AIMING_RUNTIME['mult_factor'] = None
    AIMING_RUNTIME['aiming_time'] = 0.0
    AIMING_RUNTIME['aiming_time_index'] = None
    _last_display_update_time = None


def _aiming_debug_log(message):
    if not SETTINGS.get('debug_aim_logging', False):
        return
    global _AIMING_DEBUG_LAST_TIME
    try:
        now = BigWorld.time() if BigWorld is not None else 0.0
    except Exception:
        now = 0.0
    if now - _AIMING_DEBUG_LAST_TIME < 1.0:
        return
    _AIMING_DEBUG_LAST_TIME = now
    log('[AIM_DEBUG] %s' % message)


def _drag_debug_log(message, force=False):
    if not SETTINGS.get('debug_drag_logging', False):
        return
    global _DRAG_DEBUG_LAST_TIME
    try:
        now = BigWorld.time() if BigWorld is not None else 0.0
    except Exception:
        now = 0.0
    if not force and now - _DRAG_DEBUG_LAST_TIME < 0.25:
        return
    _DRAG_DEBUG_LAST_TIME = now
    log('[DRAG_DEBUG] %s' % message)


MOD_ID = 'caphhh.realtimeDispersionAimTimeRemaining'
MOD_NAME = _LOCALIZATION['en']['mod_name']
MOD_VERSION = '2.0.2'
CONFIG_FOLDER_NAME = 'RealtimeDispersion&AimTimeRemaining'
CONFIG_RELATIVE_PATH = os.path.join('mods', 'configs', CONFIG_FOLDER_NAME, 'config.json')
LEGACY_CONFIG_RELATIVE_PATHS = (
    os.path.join('mods', 'configs', 'currentAccAndAimTime', 'config.json'),
    os.path.join('mods', 'configs', 'caphhh.current_acc_and_aim_time', 'config.json'),
)
DEFAULT_FONT_CHOICES = (
    'default_small.font',
    'default_medium.font',
    'default_large.font',
)

# Seconds between HUD text updates; 0 = no throttle (every getOwnVehicleShotDispersionAngle call).
DEFAULT_DISPLAY_UPDATE_INTERVAL = 0.033

DEFAULT_SETTINGS = {
    'enabled': True,
    'language': 'auto',
    'disable_dragging': False,
    'show_dispersion': True,
    'show_aim_time': True,
    'debug_aim_logging': False,
    'debug_drag_logging': False,
    'font_size': 24.0,
    'hud_style': 'Minimal',
    'minimal_labels': True,
    'label_size': 14,
    'font_family': 'Sans',
    'font_weight': 600,
    'split_time': False,
    'time_size': 24,
    'time_weight': 600,
    'time_color': 'EBF8FF',
    'time_alpha': 1,
    'show_seconds': True,
    'show_meters': False,
    'outline_color': '10181C',
    'outline_width': 3,
    'outline_alpha': 1,
    'animations': True,
    'state_colors': False,
    'ready_color': 'A1FFCF',
    'moving_color': 'FFDA88',
    'accent_color': 'A1FFCF',
    'hud_layout': 'Auto',
    'reverse_order': False,
    'label_gap': 6,
    'preview_demo': True,
    'slot': 1,
    'sniper_profile': None,
    'font_name': DEFAULT_FONT_CHOICES[1],
    'decimal_dispersion': 3,
    'decimal_aim_time': 2,
    'offset_x': 0.0,
    'offset_y': 0.0,
    'offset_x_arcade': 0.0,
    'offset_y_arcade': 0.0,
    'offset_x_sniper': 0.0,
    'offset_y_sniper': 0.0,
    'offset_x_arty': 0.0,
    'offset_y_arty': 0.0,
    'line_spacing': 0.02,
    'display_update_interval': DEFAULT_DISPLAY_UPDATE_INTERVAL,
    'color': [235, 248, 255, 255],
    # Mirrors DistanceMarker-style ModsSettingsAPI: ColorChoice + alpha slider + shadow checkbox.
    'text_color_hex': 'EBF8FF',
    'text_alpha': 1.0,
    'text_shadow': False,
    'text_shadow_alpha': 0.45,
}
_ARCADE_OFFSETS = ('offset_x_arcade', 'offset_y_arcade')
_SNIPER_OFFSETS = ('offset_x_sniper', 'offset_y_sniper')
_ARTY_OFFSETS = ('offset_x_arty', 'offset_y_arty')
_LEGACY_OFFSETS = ('offset_x', 'offset_y')
POSITION_SETTING_KEYS = _LEGACY_OFFSETS + _ARCADE_OFFSETS + _SNIPER_OFFSETS + _ARTY_OFFSETS
_OFFSET_AXES = tuple(zip(_LEGACY_OFFSETS, _ARCADE_OFFSETS, _SNIPER_OFFSETS, _ARTY_OFFSETS))


def _build_float_range(start, stop, step):
    values = []
    current = int(round(start / step))
    finish = int(round(stop / step))
    while current <= finish:
        values.append(round(current * step, 3))
        current += 1
    return values


SETTING_OPTIONS = {
    'language': _LANGUAGE_CODES,
    'hud_style': ('Minimal', 'Classic', 'Arc', 'Bracket', 'Ribbon'),
    'font_family': ('Sans', 'Condensed', 'Mono'),
    'font_weight': (400, 500, 600, 700),
    'time_weight': (400, 500, 600, 700),
    'label_size': list(range(8, 37)),
    'time_size': list(range(8, 49)),
    'hud_layout': ('Auto', 'Vertical', 'Horizontal'),
    'slot': (1, 2, 3),
    'font_size': [float(value) for value in range(8, 49)],
    'font_name': list(DEFAULT_FONT_CHOICES),
    'decimal_dispersion': [value for value in range(0, 7)],
    'decimal_aim_time': [value for value in range(0, 5)],
    'offset_x': _build_float_range(-0.30, 0.30, 0.01),
    'offset_y': _build_float_range(-0.30, 0.30, 0.01),
    'offset_x_arcade': _build_float_range(-0.30, 0.30, 0.01),
    'offset_y_arcade': _build_float_range(-0.30, 0.30, 0.01),
    'offset_x_sniper': _build_float_range(-0.30, 0.30, 0.01),
    'offset_y_sniper': _build_float_range(-0.30, 0.30, 0.01),
    'line_spacing': _build_float_range(0.00, 0.20, 0.005),
    'display_update_interval': (
        0.0,
        1.0 / 120.0,
        1.0 / 60.0,
        1.0 / 30.0,
        DEFAULT_DISPLAY_UPDATE_INTERVAL,
        0.25,
        0.5,
        1.0,
        2.0,
    ),
}

SETTINGS = copy.deepcopy(DEFAULT_SETTINGS)
SETTINGS_TEMPLATE = None
HOOKS_INSTALLED = False
MOD_INITIALIZED = False


def _apply_language_setting():
    global _TEXT
    _TEXT = _client_text(SETTINGS.get('language', 'auto'))
    return _TEXT


def _sanitize_language(value):
    if isinstance(value, INTEGER_TYPES) and not isinstance(value, bool):
        idx = int(value)
        if 0 <= idx < len(_LANGUAGE_CODES):
            return _LANGUAGE_CODES[idx]
        return 'auto'
    return _normalize_language_code(value)


def log(message):
    LOG_WARNING('[%s] %s' % (MOD_NAME, message))


def _clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def _to_bool(value, default):
    if isinstance(value, bool):
        return value
    if value in (0, 1):
        return bool(value)
    return default


def _to_float(value, default):
    try:
        number = float(value)
        return default if math.isnan(number) or math.isinf(number) else number
    except (TypeError, ValueError, OverflowError):
        return default


def _to_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return default


def _normalize_color(value):
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        return list(DEFAULT_SETTINGS['color'])
    result = []
    for channel in value:
        result.append(int(_clamp(_to_int(channel, 255), 0, 255)))
    return result


def _rgb_tuple_to_hex_upper(rgb):
    try:
        return '%02X%02X%02X' % (
            int(_clamp(_to_int(rgb[0], 255), 0, 255)),
            int(_clamp(_to_int(rgb[1], 255), 0, 255)),
            int(_clamp(_to_int(rgb[2], 255), 0, 255)),
        )
    except Exception:
        return DEFAULT_SETTINGS['text_color_hex']


def _hex_string_to_rgb_three(value):
    if value is None:
        return None
    if isinstance(value, STRING_TYPES):
        s = value.strip().lstrip('#').upper()
        if len(s) >= 6:
            s = s[:6]
            try:
                return (
                    int(s[0:2], 16),
                    int(s[2:4], 16),
                    int(s[4:6], 16),
                )
            except Exception:
                return None
    return None


_APPEARANCE_FLAGS = ('split_time', 'show_seconds', 'show_meters', 'animations', 'state_colors', 'reverse_order',
                     'minimal_labels')
_APPEARANCE_COLORS = ('time_color', 'outline_color', 'ready_color', 'moving_color', 'accent_color')
_APPEARANCE_OPTIONS = ('hud_style', 'font_family', 'font_weight', 'time_weight', 'hud_layout')
_APPEARANCE_SLIDERS = {'time_alpha': 1, 'outline_width': 8, 'outline_alpha': 1, 'label_gap': 32}
_APPEARANCE_KEYS = (_APPEARANCE_FLAGS + _APPEARANCE_COLORS + _APPEARANCE_OPTIONS +
                    tuple(_APPEARANCE_SLIDERS) + ('font_size', 'label_size', 'time_size', 'text_color_hex', 'text_alpha',
                    'text_shadow', 'text_shadow_alpha', 'line_spacing', 'decimal_dispersion',
                    'decimal_aim_time', 'show_dispersion', 'show_aim_time'))


def _appearance(settings):
    return {key: settings[key] for key in _APPEARANCE_KEYS}


def _profile(raw):
    # Profiles never include offsets, other profiles, or global controls.
    if not isinstance(raw, dict) or not any(key in raw for key in _APPEARANCE_KEYS):
        return None
    clean = sanitize_settings({key: raw[key] for key in _APPEARANCE_KEYS if key in raw})
    return _appearance(clean)


def sanitize_settings(raw_settings):
    data = copy.deepcopy(DEFAULT_SETTINGS)
    raw_keys = set(raw_settings.keys()) if isinstance(raw_settings, dict) else set()
    if isinstance(raw_settings, dict):
        data.update(raw_settings)
        data.pop('preview_scene', None)

    data['enabled'] = _to_bool(data.get('enabled'), DEFAULT_SETTINGS['enabled'])
    data['language'] = _sanitize_language(data.get('language', DEFAULT_SETTINGS['language']))
    data['disable_dragging'] = _to_bool(data.get('disable_dragging'), DEFAULT_SETTINGS['disable_dragging'])
    data['show_dispersion'] = _to_bool(data.get('show_dispersion'), DEFAULT_SETTINGS['show_dispersion'])
    data['show_aim_time'] = _to_bool(data.get('show_aim_time'), DEFAULT_SETTINGS['show_aim_time'])
    data['debug_aim_logging'] = _to_bool(data.get('debug_aim_logging'), DEFAULT_SETTINGS['debug_aim_logging'])
    data['debug_drag_logging'] = _to_bool(data.get('debug_drag_logging'), DEFAULT_SETTINGS['debug_drag_logging'])
    data['font_size'] = _clamp(_to_float(data.get('font_size'), DEFAULT_SETTINGS['font_size']), 8.0, 48.0)
    for key in _APPEARANCE_FLAGS + ('preview_demo',):
        data[key] = _to_bool(data[key], DEFAULT_SETTINGS[key])
    for key in _APPEARANCE_OPTIONS + ('slot',):
        if data[key] not in SETTING_OPTIONS[key]:
            data[key] = DEFAULT_SETTINGS[key]
    for key in _APPEARANCE_COLORS:
        rgb = _hex_string_to_rgb_three(data[key])
        data[key] = _rgb_tuple_to_hex_upper(rgb) if rgb else DEFAULT_SETTINGS[key]
    for key, maximum in _APPEARANCE_SLIDERS.items():
        value = _to_float(data[key], DEFAULT_SETTINGS[key])
        data[key] = _clamp(value, 0, maximum)
    data['label_size'] = _clamp(_to_int(data.get('label_size'), DEFAULT_SETTINGS['label_size']), 8, 36)
    data['time_size'] = _clamp(_to_int(data['time_size'], DEFAULT_SETTINGS['time_size']), 8, 48)
    data['sniper_profile'] = _profile(data['sniper_profile'])
    data['font_name'] = data.get('font_name')
    if data['font_name'] not in DEFAULT_FONT_CHOICES:
        data['font_name'] = DEFAULT_SETTINGS['font_name']
    data['decimal_dispersion'] = _clamp(_to_int(data.get('decimal_dispersion'), DEFAULT_SETTINGS['decimal_dispersion']), 0, 6)
    data['decimal_aim_time'] = _clamp(_to_int(data.get('decimal_aim_time'), DEFAULT_SETTINGS['decimal_aim_time']), 0, 4)
    for legacy, arcade, sniper, arty in _OFFSET_AXES:
        fallback = _clamp(_to_float(data[legacy], 0.0), -0.5, 0.5)
        data[arcade] = _clamp(_to_float(data[arcade], fallback), -0.5, 0.5) if arcade in raw_keys else fallback
        data[legacy] = data[arcade]
        data[sniper] = _clamp(_to_float(data[sniper], fallback), -0.5, 0.5)
        # Before artillery had its own position, both SPG cameras used Arcade.
        data[arty] = _clamp(_to_float(data[arty], data[arcade]), -0.5, 0.5) if arty in raw_keys else data[arcade]
    data['line_spacing'] = _clamp(_to_float(data.get('line_spacing'), DEFAULT_SETTINGS['line_spacing']), 0.0, 0.2)
    interval = _to_float(data.get('display_update_interval'), DEFAULT_SETTINGS['display_update_interval'])
    if interval <= 0.0:
        data['display_update_interval'] = 0.0
    else:
        data['display_update_interval'] = _clamp(interval, 1.0 / 360.0, 10.0)
    data['color'] = _normalize_color(data.get('color'))

    if 'text_alpha' not in raw_keys:
        data['text_alpha'] = _clamp(float(data['color'][3]) / 255.0, 0.0, 1.0)
    else:
        data['text_alpha'] = _clamp(_to_float(data.get('text_alpha'), DEFAULT_SETTINGS['text_alpha']), 0.0, 1.0)
    data['text_shadow'] = _to_bool(data.get('text_shadow'), DEFAULT_SETTINGS['text_shadow'])
    data['text_shadow_alpha'] = _clamp(_to_float(data.get('text_shadow_alpha'), DEFAULT_SETTINGS['text_shadow_alpha']), 0.0, 1.0)
    try:
        data['color'][3] = int(round(data['text_alpha'] * 255.0))
    except Exception:
        data['color'][3] = int(round(DEFAULT_SETTINGS['text_alpha'] * 255.0))

    if 'text_color_hex' in raw_keys:
        hex_in = data.get('text_color_hex', '')
        if isinstance(hex_in, STRING_TYPES):
            rgb = _hex_string_to_rgb_three(hex_in)
            if rgb is not None:
                data['color'][0], data['color'][1], data['color'][2] = rgb
    data['text_color_hex'] = _rgb_tuple_to_hex_upper(data['color'])

    return data


def _without_position_settings(raw_settings):
    if not isinstance(raw_settings, dict):
        return {}
    filtered = copy.deepcopy(raw_settings)
    for key in POSITION_SETTING_KEYS:
        filtered.pop(key, None)
    return filtered


def _get_ctrl_mode_name():
    if BigWorld is None:
        return ''
    try:
        avatar = BigWorld.player()
    except Exception:
        return ''
    if avatar is None:
        return ''
    try:
        handler = getattr(avatar, 'inputHandler', None)
        mode_name = getattr(handler, 'ctrlModeName', '') if handler is not None else ''
        return str(mode_name or '').lower()
    except Exception:
        return ''


def _get_active_offset_keys():
    mode_name = _get_ctrl_mode_name()
    if mode_name in ('strategic', 'arty'):
        return _ARTY_OFFSETS
    # Dual- and twin-gun vehicles enter dedicated control modes when zooming in.
    if 'sniper' in mode_name or mode_name in ('dualgun', 'twingun'):
        return _SNIPER_OFFSETS
    return _ARCADE_OFFSETS


def _active_profile(keys=None):
    sniper = SETTINGS['sniper_profile']
    if sniper and (keys or _get_active_offset_keys()) == _SNIPER_OFFSETS:
        return sniper
    return SETTINGS


def _get_active_offsets():
    x_key, y_key = _get_active_offset_keys()
    return (
        _clamp(_to_float(SETTINGS.get(x_key, SETTINGS.get('offset_x', DEFAULT_SETTINGS['offset_x'])), DEFAULT_SETTINGS['offset_x']), -0.5, 0.5),
        _clamp(_to_float(SETTINGS.get(y_key, SETTINGS.get('offset_y', DEFAULT_SETTINGS['offset_y'])), DEFAULT_SETTINGS['offset_y']), -0.5, 0.5),
    )


def _set_offsets_for_keys(x_key, y_key, offset_x, offset_y):
    SETTINGS[x_key] = _clamp(_to_float(offset_x, SETTINGS.get(x_key, 0.0)), -0.5, 0.5)
    SETTINGS[y_key] = _clamp(_to_float(offset_y, SETTINGS.get(y_key, 0.0)), -0.5, 0.5)
    SETTINGS['offset_x'] = SETTINGS['offset_x_arcade']
    SETTINGS['offset_y'] = SETTINGS['offset_y_arcade']


def _set_active_offsets(offset_x, offset_y):
    x_key, y_key = _get_active_offset_keys()
    _set_offsets_for_keys(x_key, y_key, offset_x, offset_y)


def get_config_path():
    return CONFIG_RELATIVE_PATH


def ensure_config_directory():
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    if config_dir and not os.path.isdir(config_dir):
        os.makedirs(config_dir)


def load_config():
    global SETTINGS
    config_path = get_config_path()
    source_path = config_path
    if not os.path.isfile(config_path):
        source_path = None
        for legacy_path in LEGACY_CONFIG_RELATIVE_PATHS:
            if os.path.isfile(legacy_path):
                source_path = legacy_path
                break
        if source_path is None:
            SETTINGS = sanitize_settings(DEFAULT_SETTINGS)
            _apply_language_setting()
            save_config()
            return

    try:
        config_file = open(source_path, 'r')
        try:
            SETTINGS = sanitize_settings(json.load(config_file))
        finally:
            config_file.close()
        if source_path != config_path:
            save_config()
    except Exception:
        LOG_CURRENT_EXCEPTION()
        SETTINGS = sanitize_settings(DEFAULT_SETTINGS)
    _apply_language_setting()


def save_config():
    config_path = get_config_path()
    try:
        ensure_config_directory()
        config_file = open(config_path, 'w')
        try:
            json.dump(SETTINGS, config_file, indent=4, sort_keys=True)
        finally:
            config_file.close()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def detour(original, hook):
    def wrapper(*args, **kwargs):
        return hook(original, *args, **kwargs)

    wrapper._caphhh_wrapped = True
    wrapper._caphhh_original = original
    return wrapper


def install_hook(target, attribute_name, hook):
    original = getattr(target, attribute_name, None)
    if not callable(original):
        log('Skipped missing hook target %s.%s' % (target.__name__, attribute_name))
        return False
    if getattr(original, '_caphhh_wrapped', False):
        return True
    setattr(target, attribute_name, detour(original, hook))
    return True


class CrosshairTextRenderer(object):
    def __init__(self):
        self._dispersion_label = None
        self._aim_time_label = None
        self._guiflash_created = set()
        self._backend_logged = False
        self._first_update_logged = False
        self._guiflash_failure_logged = False
        self._label_aliases = {
            'dispersion': 'caphhhCurrentDispersionLabel',
            'aim_time': 'caphhhAimTimeLabel',
        }

    def _is_guiflash_ready(self):
        return g_guiFlash is not None and COMPONENT_TYPE is not None

    def _log_backend_once(self):
        if self._backend_logged:
            return
        self._backend_logged = True
        screen_width = 1920
        screen_height = 1080
        if BigWorld is not None:
            try:
                screen_width = max(1, int(BigWorld.screenWidth()))
                screen_height = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass
        offset_x, offset_y = _get_active_offsets()
        backend = 'gambiter.guiflash' if self._is_guiflash_ready() else 'GUI.Text'
        guiflash_ui = None
        guiflash_cache_size = None
        if gambiter_flash_module is not None:
            try:
                guiflash_ui = getattr(getattr(gambiter_flash_module, 'g_guiViews', None), 'ui', None) is not None
            except Exception:
                guiflash_ui = None
            try:
                cache = getattr(gambiter_flash_module, 'g_guiCache', None)
                if cache is not None and hasattr(cache, 'getKeys'):
                    guiflash_cache_size = len(cache.getKeys())
            except Exception:
                guiflash_cache_size = None
        log('Renderer backend=%s gui=%r guiflash=%r component_type=%r import_error=%r screen=%dx%d offsets=(%.4f, %.4f) line_spacing=%.4f' % (
            backend,
            GUI is not None,
            g_guiFlash is not None,
            COMPONENT_TYPE is not None,
            _GUIFLASH_IMPORT_ERROR,
            screen_width,
            screen_height,
            offset_x,
            offset_y,
            float(SETTINGS.get('line_spacing', 0.0)),
        ))
        log('Renderer backend state guiflash_ui=%r guiflash_cache_size=%r' % (
            guiflash_ui,
            guiflash_cache_size,
        ))

    def _log_first_update_once(self, visible_texts):
        if self._first_update_logged:
            return
        self._first_update_logged = True
        positions = []
        line_index = 0
        for kind, _text in visible_texts:
            if self._is_guiflash_ready():
                positions.append((kind, self._pixel_position_for_line(line_index)))
            else:
                screen_width = 1920
                screen_height = 1080
                if BigWorld is not None:
                    try:
                        screen_width = max(1, int(BigWorld.screenWidth()))
                        screen_height = max(1, int(BigWorld.screenHeight()))
                    except Exception:
                        pass
                offset_x, offset_y = _get_active_offsets()
                positions.append((kind, (
                    int((screen_width * 0.5) + (offset_x * screen_width)),
                    int((screen_height * 0.5) + (offset_y * screen_height) + (SETTINGS['line_spacing'] * screen_height * line_index)),
                )))
            line_index += 1
        log('Renderer first update backend=%s texts=%r positions=%r' % (
            'gambiter.guiflash' if self._is_guiflash_ready() else 'GUI.Text',
            [kind for kind, _text in visible_texts],
            positions,
        ))

    def _color_to_html(self):
        color = SETTINGS['color']
        return '#%02X%02X%02X' % (color[0], color[1], color[2])

    def _make_html_text(self, text):
        return "<font size='%d' color='%s'>%s</font>" % (
            int(round(SETTINGS['font_size'])),
            self._color_to_html(),
            text,
        )

    def _make_html_shadow_layer(self, text):
        return "<font size='%d' color='#000000'>%s</font>" % (
            int(round(SETTINGS['font_size'])),
            text,
        )

    def _guiflash_base_props(self, html, x_position, y_position, alpha_override=None, z_index=None):
        # Gambiter LabelEx applies a default DropShadowFilter on the TextField (gray, blurred),
        # which reads as a colored halo around white text. Passing shadow=None clears filters.
        props = {
            'text': html,
            'x': x_position,
            'y': y_position,
            'alignX': 'center',
            'alignY': 'center',
            'visible': True,
            'shadow': None,
        }
        if z_index is not None:
            props['index'] = int(z_index)
        try:
            if alpha_override is None:
                alpha = _clamp(_to_float(SETTINGS.get('text_alpha', 1.0), 1.0), 0.0, 1.0)
            else:
                alpha = _clamp(_to_float(alpha_override, 1.0), 0.0, 1.0)
            props['alpha'] = alpha
        except Exception:
            pass
        return props

    def _pixel_position_for_line(self, line_index):
        screen_width = 1920
        screen_height = 1080
        if BigWorld is not None:
            try:
                screen_width = max(1, int(BigWorld.screenWidth()))
                screen_height = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass
        offset_x, offset_y = _get_active_offsets()
        x_position = int(offset_x * screen_width)
        y_position = int((offset_y * screen_height) + (SETTINGS['line_spacing'] * screen_height * line_index))
        return x_position, y_position

    def _put_guiflash_component(self, alias, props):
        if not self._is_guiflash_ready():
            return
        if alias in self._guiflash_created:
            try:
                g_guiFlash.updateComponent(alias, props, None)
                return
            except Exception:
                if not self._guiflash_failure_logged:
                    self._guiflash_failure_logged = True
                    log('GUIFlash updateComponent failed alias=%s props=%r' % (alias, props))
                    LOG_CURRENT_EXCEPTION()
                try:
                    g_guiFlash.deleteComponent(alias)
                except Exception:
                    pass
                self._guiflash_created.discard(alias)
        try:
            g_guiFlash.createComponent(alias, COMPONENT_TYPE.LABEL, props)
            self._guiflash_created.add(alias)
        except Exception:
            if not self._guiflash_failure_logged:
                self._guiflash_failure_logged = True
                log('GUIFlash createComponent failed alias=%s props=%r' % (alias, props))
                LOG_CURRENT_EXCEPTION()

    def _delete_guiflash_one(self, alias):
        if not self._is_guiflash_ready():
            return
        if alias not in self._guiflash_created:
            return
        try:
            g_guiFlash.deleteComponent(alias)
        except Exception:
            pass
        self._guiflash_created.discard(alias)

    def _create_or_update_guiflash_label(self, alias, text, line_index):
        if not self._is_guiflash_ready():
            return

        x_position, y_position = self._pixel_position_for_line(line_index)
        shadow_dx = 2
        shadow_dy = 2
        base_index = 300 + (line_index * 10)

        if SETTINGS.get('text_shadow', True):
            shadow_alias = alias + '_shadow'
            shadow_alpha = _clamp(
                _to_float(SETTINGS.get('text_alpha', 1.0), 1.0) * _to_float(SETTINGS.get('text_shadow_alpha', 0.45), 0.45),
                0.0, 1.0
            )
            shadow_props = self._guiflash_base_props(
                self._make_html_shadow_layer(text),
                x_position + shadow_dx,
                y_position + shadow_dy,
                alpha_override=shadow_alpha,
                z_index=base_index,
            )
            self._put_guiflash_component(shadow_alias, shadow_props)
        else:
            self._delete_guiflash_one(alias + '_shadow')

        main_props = self._guiflash_base_props(
            self._make_html_text(text),
            x_position,
            y_position,
            z_index=base_index + 1,
        )
        self._put_guiflash_component(alias, main_props)

    def _delete_guiflash_label(self, alias):
        self._delete_guiflash_one(alias)
        self._delete_guiflash_one(alias + '_shadow')

    def _create_label(self):
        if self._is_guiflash_ready():
            return True
        if GUI is None:
            return None
        try:
            label = GUI.Text('')
        except Exception:
            LOG_CURRENT_EXCEPTION()
            return None

        self._safe_set(label, 'visible', False)
        self._safe_set(label, 'horizontalAnchor', 'CENTER')
        self._safe_set(label, 'verticalAnchor', 'CENTER')
        self._safe_set(label, 'horizontalPositionMode', 'PIXEL')
        self._safe_set(label, 'verticalPositionMode', 'PIXEL')
        self._safe_set(label, 'colourFormatting', True)
        self._safe_set(label, 'explicitSize', (400, 40))
        self._safe_set(label, 'text', '')
        self._safe_set(label, 'font', SETTINGS['font_name'])
        self._safe_set(label, 'scale', SETTINGS['font_size'] / 16.0)
        self._safe_set(label, 'position', (0, 0, 0.75))
        self._safe_set(label, 'colour', tuple(SETTINGS['color']))
        self._safe_set(label, 'shadow', SETTINGS.get('text_shadow', True))

        try:
            GUI.addRoot(label)
        except Exception:
            LOG_CURRENT_EXCEPTION()
            return None
        return label

    def _safe_set(self, target, attribute_name, value):
        try:
            setattr(target, attribute_name, value)
        except Exception:
            pass

    def _remove_label(self, label):
        if self._is_guiflash_ready():
            return
        if label is None or GUI is None:
            return
        try:
            GUI.delRoot(label)
        except Exception:
            pass

    def ensure(self):
        self._log_backend_once()
        if self._is_guiflash_ready():
            return
        if self._dispersion_label is None:
            self._dispersion_label = self._create_label()
        if self._aim_time_label is None:
            self._aim_time_label = self._create_label()

    def destroy(self):
        for alias in self._label_aliases.values():
            self._delete_guiflash_label(alias)
        self._remove_label(self._dispersion_label)
        self._remove_label(self._aim_time_label)
        self._dispersion_label = None
        self._aim_time_label = None

    def apply_settings(self):
        if self._is_guiflash_ready():
            return
        for label in (self._dispersion_label, self._aim_time_label):
            if label is None:
                continue
            self._safe_set(label, 'font', SETTINGS['font_name'])
            self._safe_set(label, 'scale', SETTINGS['font_size'] / 16.0)
            self._safe_set(label, 'colour', tuple(SETTINGS['color']))
            self._safe_set(label, 'shadow', SETTINGS.get('text_shadow', True))

    def _hud_label_centers_pixels(self):
        """Screen pixel centers for each visible line (matches update() layout)."""
        sw = 1920
        sh = 1080
        if BigWorld is not None:
            try:
                sw = max(1, int(BigWorld.screenWidth()))
                sh = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass
        centers = []
        line_index = 0
        offset_x, offset_y = _get_active_offsets()
        if SETTINGS.get('show_dispersion', True):
            # Mouse position from GUI.mcursor() is in absolute screen pixels.
            # Guiflash LabelEx with alignX/alignY='center' also ends up centered on screen with
            # x/y used as offsets, so hit-test centers must be absolute (center + offset).
            cx = int((sw * 0.5) + (offset_x * sw))
            cy = int((sh * 0.5) + (offset_y * sh) + (SETTINGS['line_spacing'] * sh * line_index))
            centers.append((cx, cy))
            line_index += 1
        if SETTINGS.get('show_aim_time', True):
            cx = int((sw * 0.5) + (offset_x * sw))
            cy = int((sh * 0.5) + (offset_y * sh) + (SETTINGS['line_spacing'] * sh * line_index))
            centers.append((cx, cy))
        return centers

    def is_point_over_hud(self, mx, my):
        if not SETTINGS.get('enabled', True):
            return False
        centers = self._hud_label_centers_pixels()
        if not centers:
            return False
        fs = float(SETTINGS.get('font_size', 28))
        # Generous box: HTML label width varies; guiflash shadow layer extends past main text.
        half_w = max(120.0, fs * 6.5)
        half_h = max(18.0, fs * 0.9)
        if self._is_guiflash_ready():
            half_w *= 1.4
            half_h *= 1.4
        ys = [c[1] for c in centers]
        cx = centers[0][0]
        top = min(ys) - half_h
        bottom = max(ys) + half_h
        left = cx - half_w
        right = cx + half_w
        return left <= mx <= right and top <= my <= bottom

    def _set_label_state(self, label, text, line_index):
        if label is None:
            return

        screen_width = 1920
        screen_height = 1080
        if BigWorld is not None:
            try:
                screen_width = max(1, int(BigWorld.screenWidth()))
                screen_height = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass

        offset_x, offset_y = _get_active_offsets()
        x_position = int((screen_width * 0.5) + (offset_x * screen_width))
        y_position = int((screen_height * 0.5) + (offset_y * screen_height) + (SETTINGS['line_spacing'] * screen_height * line_index))

        self._safe_set(label, 'text', text)
        self._safe_set(label, 'position', (x_position, y_position, 0.75))
        self._safe_set(label, 'visible', True)

    def hide(self):
        if self._is_guiflash_ready():
            for alias in self._label_aliases.values():
                self._delete_guiflash_label(alias)
            return
        for label in (self._dispersion_label, self._aim_time_label):
            if label is not None:
                self._safe_set(label, 'visible', False)

    def update(self, dispersion, aim_time_remaining):
        if GUI is None and not self._is_guiflash_ready():
            return

        self.ensure()
        self.apply_settings()

        if not SETTINGS['enabled']:
            self.hide()
            return

        profile = _active_profile()
        first, second = _hud_sample(profile, dispersion, aim_time_remaining)
        visible_texts = []
        if first:
            visible_texts.append(('dispersion', first))
        if second:
            visible_texts.append(('aim_time', second))
        if profile['reverse_order']:
            visible_texts.reverse()

        if not visible_texts:
            self.hide()
            return

        self._log_first_update_once(visible_texts)

        shown_kinds = set()
        line_index = 0
        for kind, text in visible_texts:
            shown_kinds.add(kind)
            if self._is_guiflash_ready():
                self._create_or_update_guiflash_label(self._label_aliases[kind], text, line_index)
            elif kind == 'dispersion':
                self._set_label_state(self._dispersion_label, text, line_index)
            elif kind == 'aim_time':
                self._set_label_state(self._aim_time_label, text, line_index)
            line_index += 1

        for kind in ('dispersion', 'aim_time'):
            if kind in shown_kinds:
                continue
            if self._is_guiflash_ready():
                self._delete_guiflash_label(self._label_aliases[kind])
            elif kind == 'dispersion' and self._dispersion_label is not None:
                self._safe_set(self._dispersion_label, 'visible', False)
            elif kind == 'aim_time' and self._aim_time_label is not None:
                self._safe_set(self._aim_time_label, 'visible', False)


def _canvas_settings(s):
    return dict(style=s['hud_style'], size=s['font_size'], spacing=s['line_spacing'],
                color='#' + s['text_color_hex'], alpha=s['text_alpha'], shadow=s['text_shadow'],
                shadowAlpha=s['text_shadow_alpha'], font=s['font_family'], weight=s['font_weight'],
                outline='#' + s['outline_color'], outlineWidth=s['outline_width'], outlineAlpha=s['outline_alpha'],
                layout=s['hud_layout'], reverse=s['reverse_order'], labelGap=s['label_gap'],
                minimalLabels=s['minimal_labels'], labelSize=s['label_size'],
                animations=s['animations'], stateColors=s['state_colors'], readyColor='#' + s['ready_color'],
                movingColor='#' + s['moving_color'], accent='#' + s['accent_color'], split=s['split_time'],
                timeSize=s['time_size'], timeColor='#' + s['time_color'], timeWeight=s['time_weight'],
                timeAlpha=s['time_alpha'])


def _hud_sample(s, dispersion, remaining):
    dispersion_text = ''
    time_text = ''
    if s['show_dispersion']:
        dispersion_text = '%.*f' % (s['decimal_dispersion'], dispersion)
        if s['show_meters']:
            dispersion_text += ' m'
    if s['show_aim_time']:
        time_text = '%.*f' % (s['decimal_aim_time'], remaining)
        if s['show_seconds']:
            time_text += _TEXT['sec_suffix']
    return dispersion_text, time_text


class _GamefaceHud(object):
    """One independent Wulf window per vehicle. Bind only after entering battle."""

    def __init__(self, owner):
        from frameworks.wulf import ViewModel, ViewSettings, WindowFlags, WindowLayer, WindowStatus
        from gui.impl.gen import R
        from gui.impl.pub import ViewImpl, WindowImpl
        from helpers import dependency
        from skeletons.account_helpers.settings_core import ISettingsCore

        class HudModel(ViewModel):
            __slots__ = ('onFrame',)

            def _initialize(self):
                super(HudModel, self)._initialize()
                self._addStringProperty('layout')
                self._addStringProperty('sample')
                self.onFrame = self._addCommand('onFrame')

            def publish(self, layout, sample):
                with self.transaction():
                    if layout is not None:
                        self._setString(0, json.dumps(layout, separators=(',', ':')))
                    self._setString(1, json.dumps(sample, separators=(',', ':')))

        layout_id = R.mods.caphhhHud.views.DispersionHud()
        if not layout_id:
            raise ValueError('DispersionHud layout unavailable')
        self.owner = owner
        self.scale = dependency.instance(ISettingsCore).interfaceScale
        self.model = HudModel(properties=2, commands=1)
        content = ViewImpl(ViewSettings(layout_id, model=self.model))
        self.window = WindowImpl(WindowFlags.WINDOW | WindowFlags.WINDOW_FULLSCREEN,
                                 content=content, layer=WindowLayer.MARKER, name='CaphhhDispersionHud')
        self.destroying = WindowStatus.DESTROYING
        self.model.onFrame += self._frame
        self.window.onStatusChanged += self._status
        self.last_layout = None
        self.last_sample = None
        self.bounds = None
        self.deadline = _now_display_clock() + 5.0

    def _frame(self, args):
        if self.owner is None or self.last_sample is None:
            return
        if args.get('failed'):
            self.owner.fallback('Canvas draw failed')
            return
        if self.bounds is None:
            self.owner.hide_legacy()
            log('Renderer backend=Gameface')
        self.bounds = (args['left'], args['top'], args['right'], args['bottom'])
        self.deadline = None

    def _status(self, status):
        if self.owner is not None and status == self.destroying:
            self.window = None
            self.owner.fallback('window closed')

    def close(self):
        self.owner = None
        if self.window is not None:
            self.window.onStatusChanged -= self._status
            self.model.onFrame -= self._frame
            self.window.destroy()
            self.window = None

    def update(self, dispersion, remaining):
        if self.deadline is not None and _now_display_clock() >= self.deadline:
            self.owner.fallback('first frame timed out')
            return False
        keys = _get_active_offset_keys()
        x_key, y_key = keys
        s = _active_profile(keys)
        # Settings callbacks replace the dictionary. Only offsets mutate during a drag.
        layout = (BigWorld.screenWidth(), BigWorld.screenHeight(), self.scale.get(), SETTINGS[x_key], SETTINGS[y_key], id(s))
        sample = _hud_sample(s, dispersion, remaining)
        if s['state_colors'] and not s['show_aim_time']:
            sample += (int(round(remaining, s['decimal_aim_time']) > 0),)
        if layout != self.last_layout or sample != self.last_sample:
            change = None
            if layout != self.last_layout:
                change = _canvas_settings(s)
                change.update(width=layout[0], height=layout[1], scale=layout[2], x=layout[3], y=layout[4])
            self.last_layout, self.last_sample = layout, sample
            self.model.publish(change, sample)
        return self.bounds is not None


class _BattleHud(CrosshairTextRenderer):
    def __init__(self):
        super(_BattleHud, self).__init__()
        self.native = None
        self.failed = False
        self.visible = True
        self.last_values = None

    def _close_native(self):
        native, self.native = self.native, None
        if native is not None:
            try:
                native.close()
            except Exception:
                LOG_CURRENT_EXCEPTION()

    def fallback(self, reason):
        self.failed = True
        self._close_native()
        log('Gameface unavailable (%s), using legacy HUD.' % reason)
        if self.visible and self.last_values is not None:
            super(_BattleHud, self).update(*self.last_values)

    def hide_legacy(self):
        super(_BattleHud, self).destroy()

    def hide(self):
        self.last_values = None
        self._close_native()
        super(_BattleHud, self).hide()

    def destroy(self):
        self.last_values = None
        self._close_native()
        self.failed = False
        self.hide_legacy()

    def on_visibility(self, event):
        global _last_display_update_time
        self.visible = event.ctx['visible']
        _last_display_update_time = None
        if not self.visible:
            _HUD_DRAG.end_drag(save=True)
            if self.native is not None and self.native.bounds is not None:
                self.native.model.publish(None, None)
                self.native.last_sample = None
                self.last_values = None
            else:
                self.hide()

    def is_point_over_hud(self, mx, my):
        if not self.visible:
            return False
        if self.native is not None and self.native.bounds is not None:
            left, top, right, bottom = self.native.bounds
            return left - 6 <= mx <= right + 6 and top - 6 <= my <= bottom + 6
        return super(_BattleHud, self).is_point_over_hud(mx, my)

    def update(self, dispersion, aim_time_remaining):
        profile = _active_profile()
        if not self.visible or not SETTINGS['enabled'] or not (profile['show_dispersion'] or profile['show_aim_time']):
            if self.last_values is not None:
                self.hide()
            return
        self.last_values = (dispersion, aim_time_remaining)
        if not self.failed and BigWorld is not None:
            try:
                if self.native is None:
                    self.native = _GamefaceHud(self)
                    self.native.window.load()
                if self.native is None:
                    return  # Closed synchronously by the client during load.
                if self.native.update(dispersion, aim_time_remaining) or self.failed:
                    return
            except Exception as error:
                self.fallback(repr(error))
                return
        super(_BattleHud, self).update(dispersion, aim_time_remaining)


RENDERER = _BattleHud()


class _HudDragController(object):
    """Battle-only HUD drag: Ctrl + left mouse on text, same idea as DistanceMarker."""

    def __init__(self):
        self._dragging = False
        self._left_down = False
        self._keys_registered = False
        self._drag_start_px = None
        self._drag_start_py = None
        self._drag_start_offset_x = 0.0
        self._drag_start_offset_y = 0.0
        self._drag_offset_x_key = 'offset_x_arcade'
        self._drag_offset_y_key = 'offset_y_arcade'

    def install(self):
        if InputHandler is None or Keys is None or GUI is None:
            return
        if self._keys_registered:
            return
        try:
            InputHandler.g_instance.onKeyDown += self._on_key_down
            InputHandler.g_instance.onKeyUp += self._on_key_up
            self._keys_registered = True
        except Exception:
            pass

    def uninstall(self):
        self._left_down = False
        self.end_drag(save=True)
        if not self._keys_registered:
            return
        try:
            InputHandler.g_instance.onKeyDown -= self._on_key_down
            InputHandler.g_instance.onKeyUp -= self._on_key_up
        except Exception:
            pass
        self._keys_registered = False

    @staticmethod
    def _is_left_mouse(event):
        try:
            return event.isMouseButton() and event.key == Keys.KEY_LEFTMOUSE
        except Exception:
            return False

    @staticmethod
    def _is_key_down(key_code):
        if BigWorld is None or key_code is None:
            return False
        try:
            return bool(BigWorld.isKeyDown(key_code))
        except Exception:
            return False

    def _is_ctrl_pressed(self):
        left = getattr(Keys, 'KEY_LCONTROL', None)
        right = getattr(Keys, 'KEY_RCONTROL', None)
        generic = getattr(Keys, 'KEY_CONTROL', None)
        return self._is_key_down(left) or self._is_key_down(right) or self._is_key_down(generic)

    def _is_left_pressed(self):
        return self._is_key_down(getattr(Keys, 'KEY_LEFTMOUSE', None))

    def _try_begin_drag(self, reason):
        if SETTINGS['disable_dragging']:
            return
        # Scaleform may own focus even when the cursor is inside the battle window.
        try:
            cursor = GUI.mcursor()
            if not cursor.inWindow:
                return
            mx, my = cursor.position
        except Exception:
            return
        px, py = self._cursor_to_screen_pixels(mx, my)
        if not RENDERER.is_point_over_hud(px, py):
            _drag_debug_log('%s miss: raw=(%.2f, %.2f) px=(%.1f, %.1f)' % (reason, mx, my, px, py))
            return
        self._drag_start_px = px
        self._drag_start_py = py
        self._drag_offset_x_key, self._drag_offset_y_key = _get_active_offset_keys()
        self._drag_start_offset_x = _clamp(
            _to_float(SETTINGS.get(self._drag_offset_x_key, SETTINGS.get('offset_x', DEFAULT_SETTINGS['offset_x'])),
                     DEFAULT_SETTINGS['offset_x']),
            -0.5, 0.5
        )
        self._drag_start_offset_y = _clamp(
            _to_float(SETTINGS.get(self._drag_offset_y_key, SETTINGS.get('offset_y', DEFAULT_SETTINGS['offset_y'])),
                     DEFAULT_SETTINGS['offset_y']),
            -0.5, 0.5
        )
        self._dragging = True
        _drag_debug_log(
            'drag start by %s raw=(%.2f, %.2f) px=(%.1f, %.1f) mode_keys=(%s,%s) start_offset=(%.4f,%.4f)' % (
                reason, mx, my, px, py,
                self._drag_offset_x_key, self._drag_offset_y_key,
                self._drag_start_offset_x, self._drag_start_offset_y
            ),
            force=True
        )

    @staticmethod
    def _cursor_to_screen_pixels(mx, my):
        """
        Normalize GUI.mcursor() position to absolute screen pixels.
        Some clients return clip-space (-1..1), others return pixel coords.
        """
        if BigWorld is None:
            return float(mx), float(my)
        try:
            sw = max(1.0, float(BigWorld.screenWidth()))
            sh = max(1.0, float(BigWorld.screenHeight()))
        except Exception:
            return float(mx), float(my)

        fx = float(mx)
        fy = float(my)
        if -1.5 <= fx <= 1.5 and -1.5 <= fy <= 1.5:
            px = (fx + 1.0) * 0.5 * sw
            # GUI.mcursor normalized Y is client-dependent; on CN client it behaves as +Y up.
            # Convert to screen pixels where +Y is down.
            py = (1.0 - fy) * 0.5 * sh
            return px, py
        return fx, fy

    def _on_key_down(self, event):
        if self._left_down or not self._is_left_mouse(event):
            return
        # A miss consumes this press too, even if the pointer later crosses the HUD.
        self._left_down = True
        if SETTINGS.get('enabled', True) and event.isCtrlDown():
            self._try_begin_drag('keydown')

    def _on_key_up(self, event):
        if self._is_left_mouse(event):
            self._left_down = False
            self.end_drag(save=True)
            return
        if not self._dragging:
            return
        try:
            if not event.isCtrlDown():
                _drag_debug_log('drag end by keyup(ctrl)', force=True)
                self.end_drag(save=True)
        except Exception:
            pass

    def end_drag(self, save=True):
        if not self._dragging:
            return
        self._dragging = False
        _drag_debug_log('drag end save=%r offset=(%.4f, %.4f)' % (
            save, SETTINGS[self._drag_offset_x_key], SETTINGS[self._drag_offset_y_key]
        ), force=True)
        if save:
            try:
                save_config()
            except Exception:
                LOG_CURRENT_EXCEPTION()
            # Do not call apply_runtime_settings() here: it invokes RENDERER.hide(), which deletes
            # guiflash labels; update_display may be throttled so the HUD stays gone until the next
            # unthrottled tick — looks like drag broke and blocks further drags.
            global _last_display_update_time
            _last_display_update_time = None
            try:
                RENDERER.apply_settings()
                RENDERER.update(_last_hud_dispersion, _last_hud_aim_time)
            except Exception:
                LOG_CURRENT_EXCEPTION()
        self._drag_start_px = None
        self._drag_start_py = None

    def on_mouse_delta(self, dx, dy):
        if self._dragging and (SETTINGS['disable_dragging'] or not SETTINGS['enabled']):
            self.end_drag(save=False)
        if not self._is_left_pressed():
            self._left_down = False
            if self._dragging:
                self.end_drag(save=True)
            return
        # Some clients omit onKeyDown. Only the first observed sample can start a drag.
        if not self._left_down:
            self._left_down = True
            if SETTINGS.get('enabled', True) and self._is_ctrl_pressed():
                self._try_begin_drag('delta')
            return
        if not self._dragging:
            return
        try:
            cursor = GUI.mcursor()
        except Exception:
            _drag_debug_log('delta skipped: GUI.mcursor unavailable')
            return
        if not cursor.inWindow:
            _drag_debug_log('delta skipped: cursor not in window')
            return

        try:
            sw = max(1, int(BigWorld.screenWidth()))
            sh = max(1, int(BigWorld.screenHeight()))
        except Exception:
            return
        try:
            mx_now, my_now = cursor.position
            px_now, py_now = self._cursor_to_screen_pixels(mx_now, my_now)
            if self._drag_start_px is None or self._drag_start_py is None:
                self._drag_start_px = px_now
                self._drag_start_py = py_now
            delta_px = px_now - self._drag_start_px
            delta_py = py_now - self._drag_start_py
            new_x = self._drag_start_offset_x + (delta_px / float(sw))
            new_y = self._drag_start_offset_y + (delta_py / float(sh))
        except Exception:
            # Fallback to delta integration when cursor absolute position is unavailable.
            new_x = _to_float(SETTINGS.get(self._drag_offset_x_key, SETTINGS.get('offset_x', 0.0)), 0.0) + (float(dx) / float(sw))
            new_y = _to_float(SETTINGS.get(self._drag_offset_y_key, SETTINGS.get('offset_y', 0.0)), 0.0) + (float(dy) / float(sh))
        _set_offsets_for_keys(self._drag_offset_x_key, self._drag_offset_y_key, new_x, new_y)
        _drag_debug_log('delta move dx=%.3f dy=%.3f -> offset=(%.4f, %.4f)' % (
            dx, dy, SETTINGS.get(self._drag_offset_x_key, 0.0), SETTINGS.get(self._drag_offset_y_key, 0.0)
        ))
        try:
            RENDERER.update(_last_hud_dispersion, _last_hud_aim_time)
        except Exception:
            LOG_CURRENT_EXCEPTION()


_HUD_DRAG = _HudDragController()


def apply_runtime_settings():
    global _last_display_update_time
    try:
        _last_display_update_time = None
        if SETTINGS['disable_dragging'] or not SETTINGS['enabled']:
            _HUD_DRAG.end_drag(save=False)
        RENDERER.apply_settings()
        if not _HUD_DRAG._dragging:
            RENDERER.hide()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _try_get_player():
    if BigWorld is None:
        return None
    try:
        return BigWorld.player()
    except Exception:
        return None


def _get_bigworld_entity(entity_id):
    if BigWorld is None or entity_id is None:
        return None
    try:
        entity_getter = getattr(BigWorld, 'entity', None)
        if callable(entity_getter):
            return entity_getter(entity_id)
    except Exception:
        pass
    try:
        entities = getattr(BigWorld, 'entities', None)
        if entities is not None:
            return entities.get(entity_id)
    except Exception:
        pass
    return None


def _is_avatar_vehicle_alive(avatar):
    if avatar is None:
        return False
    try:
        alive = getattr(avatar, 'isVehicleAlive', None)
        if alive is not None:
            if callable(alive):
                return bool(alive())
            return bool(alive)
    except Exception:
        pass
    try:
        vehicle = _get_bigworld_entity(getattr(avatar, 'playerVehicleID', None))
        if vehicle is not None:
            is_alive = getattr(vehicle, 'isAlive', None)
            if callable(is_alive):
                return bool(is_alive())
            health = getattr(vehicle, 'health', None)
            if health is not None:
                return float(health) > 0.0
    except Exception:
        pass
    return True


def _health_update_means_dead(health, is_crew_active):
    try:
        if float(health) <= 0.0:
            return True
    except Exception:
        pass
    return is_crew_active in (False, 0)


def _is_player_vehicle_update(avatar, vehicle_id):
    try:
        return vehicle_id == getattr(avatar, 'playerVehicleID', None)
    except Exception:
        return False


def _clear_own_vehicle_hud():
    try:
        _HUD_DRAG.end_drag(save=True)
        _reset_aiming_runtime()
        reset_floor_tracker()
        RENDERER.destroy()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def calculate_aim_time_remaining(avatar, dispersion_result, turret_rotation_speed, with_shot):
    """
    Remaining time to converge from current reticle dispersion (result[0]) to
    stationary ideal dispersion:
      ideal = detailedDescriptor.gun.shotDispersionAngle * dispersionInfo[0] * currentDualAccuracyFactor
      time  = aimingTime * ln(result[0] / ideal)
    """
    if BigWorld is None or avatar is None or dispersion_result is None:
        return 0.0

    try:
        if not hasattr(dispersion_result, '__len__') or len(dispersion_result) < 1:
            return 0.0

        vehicle_id = getattr(avatar, 'playerVehicleID', None)
        same_vehicle = (AIMING_RUNTIME['vehicle_id'] == vehicle_id)
        aiming_time = AIMING_RUNTIME['aiming_time'] if same_vehicle else 0.0
        if aiming_time <= 0.0:
            aiming_time = _caphhh_resolve_aiming_time_seconds(avatar)
        if aiming_time <= 0.0:
            _aiming_debug_log('aiming_time<=0 di=%r runtime=%r' % (_caphhh_get_dispersion_info(avatar), AIMING_RUNTIME))
            return 0.0

        ideal = _caphhh_ideal_dispersion(avatar)
        if (ideal is None or ideal <= 0.0) and same_vehicle:
            ideal = AIMING_RUNTIME['ideal_dispersion']
        if ideal is None or ideal <= 0.0:
            _aiming_debug_log('ideal<=0 di=%r runtime=%r' % (_caphhh_get_dispersion_info(avatar), AIMING_RUNTIME))
            return 0.0

        current_angle = float(dispersion_result[0])
        aim_remaining = _caphhh_compute_aim_time(aiming_time, current_angle, ideal)
        _aiming_debug_log('di=%r ideal=%r aiming_time=%r current=%r remain=%r turret=%r with_shot=%r runtime=%r' % (
            _caphhh_get_dispersion_info(avatar),
            ideal,
            aiming_time,
            current_angle,
            aim_remaining,
            turret_rotation_speed,
            with_shot,
            AIMING_RUNTIME
        ))
        return aim_remaining
    except Exception:
        LOG_CURRENT_EXCEPTION()
        return 0.0


def update_display(avatar, dispersion, aim_time_remaining):
    if avatar is None:
        return

    player = _try_get_player()
    if player is not None and avatar is not player:
        return
    if not _is_avatar_vehicle_alive(avatar):
        _clear_own_vehicle_hud()
        return

    interval = SETTINGS.get('display_update_interval', DEFAULT_SETTINGS['display_update_interval'])
    if interval <= 0.0:
        RENDERER.update(dispersion, aim_time_remaining)
        return

    global _last_display_update_time
    now = _now_display_clock()
    if _last_display_update_time is not None:
        if now - _last_display_update_time < interval:
            return
    _last_display_update_time = now

    RENDERER.update(dispersion, aim_time_remaining)


def _caphhh_positional(args, kwargs, index, name, default=None):
    """Read a client call argument by position, falling back to its keyword name."""
    if len(args) > index:
        return args[index]
    return kwargs.get(name, default)


def hook_get_own_vehicle_shot_dispersion_angle(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        turret_rotation_speed = _caphhh_positional(args, kwargs, 0, 'turretRotationSpeed', 0.0)
        with_shot = _caphhh_positional(args, kwargs, 1, 'withShot', 0)
        if not _is_avatar_vehicle_alive(self):
            _clear_own_vehicle_hud()
            return result
        current_dispersion = float(result[0]) * 100.0
        aim_time_remaining = calculate_aim_time_remaining(self, result, turret_rotation_speed, with_shot)
        global _last_hud_dispersion, _last_hud_aim_time
        _last_hud_dispersion = current_dispersion
        _last_hud_aim_time = aim_time_remaining
        update_display(self, current_dispersion, aim_time_remaining)
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def hook_update_vehicle_health(original, self, *args, **kwargs):
    try:
        vehicle_id = _caphhh_positional(args, kwargs, 0, 'vehicleID')
        health = _caphhh_positional(args, kwargs, 1, 'health')
        is_crew_active = _caphhh_positional(args, kwargs, 3, 'isCrewActive')
        if _is_player_vehicle_update(self, vehicle_id) and _health_update_means_dead(health, is_crew_active):
            _clear_own_vehicle_hud()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return original(self, *args, **kwargs)


def hook_update_targeting_info(original, self, *args, **kwargs):
    # Argument order:
    #   WG 2.4.x (wot-eu / wot-cn Avatar.py:1421):
    #     entityId, turretYaw, gunPitch, maxTurretRotationSpeed, maxGunRotationSpeed,
    #     shotDispMultiplierFactor, gunShotDispersionFactorsTurretRotation,
    #     chassisShotDispersionFactorsMovement, chassisShotDispersionFactorsRotation,
    #     gunShotDispersionFactorsAfterShot, aimingTime
    #   Lesta (mt-ru Avatar.py:1347):
    #     entityId, turretYaw, gunPitch, maxTurretRotationSpeed, maxGunRotationSpeed,
    #     shotDispMultiplierFactor, gunShotDispersionFactorsAfterShot,
    #     gunShotDispersionFactorsTurretRotation, chassisShotDispersionFactorsMovement,
    #     chassisShotDispersionFactorsRotation, aimingTime
    # In both clients, entityId is [0], shotDispMultiplierFactor is [5], aimingTime is [10].
    result = original(self, *args, **kwargs)
    try:
        entityId = _caphhh_positional(args, kwargs, 0, 'entityId')
        shotDispMultiplierFactor = _caphhh_positional(args, kwargs, 5, 'shotDispMultiplierFactor')
        aimingTime = _caphhh_positional(args, kwargs, 10, 'aimingTime')
        if entityId != getattr(self, 'playerVehicleID', None):
            return result

        di = _caphhh_get_dispersion_info(self)
        atime = _caphhh_to_positive_float(aimingTime)
        detected_idx = _caphhh_detect_aiming_time_index(di, atime)
        if detected_idx is not None:
            AIMING_RUNTIME['aiming_time_index'] = detected_idx

        if atime is None and di is not None:
            cached_idx = AIMING_RUNTIME.get('aiming_time_index')
            indices = (detected_idx,) if detected_idx in (4, 5) else (
                (cached_idx,) if cached_idx in (4, 5) else (5, 4)
            )
            for idx in indices:
                if len(di) > idx:
                    candidate = _caphhh_to_positive_float(di[idx])
                    if candidate is not None:
                        atime = candidate
                        break

        mult = _caphhh_to_positive_float(shotDispMultiplierFactor)
        if mult is None and di is not None and len(di) > 0:
            mult = _caphhh_to_positive_float(di[0])

        descr = _caphhh_get_vehicle_descriptor(self)
        gun = getattr(descr, 'gun', None) if descr is not None else None
        base = _caphhh_to_positive_float(_caphhh_get_value(gun, 'shotDispersionAngle')) if gun is not None else None

        if AIMING_RUNTIME['vehicle_id'] != entityId:
            AIMING_RUNTIME['vehicle_id'] = entityId
            AIMING_RUNTIME['ideal_dispersion'] = None
            AIMING_RUNTIME['mult_factor'] = None
            AIMING_RUNTIME['aiming_time'] = 0.0
        if atime is not None:
            AIMING_RUNTIME['aiming_time'] = atime
        if mult is not None:
            AIMING_RUNTIME['mult_factor'] = mult
        if base is not None and mult is not None:
            AIMING_RUNTIME['ideal_dispersion'] = base * mult

        _aiming_debug_log('updateTargetingInfo di=%r base=%r arg_mult=%r arg_aim=%r cached_mult=%r cached_aim=%r runtime=%r' % (
            di,
            base,
            shotDispMultiplierFactor,
            aimingTime,
            mult,
            atime,
            AIMING_RUNTIME
        ))
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def hook_on_become_player(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        _reset_aiming_runtime()
        reset_floor_tracker()
        RENDERER.destroy()
        RENDERER.visible = True
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def hook_on_become_non_player(original, self, *args, **kwargs):
    try:
        _clear_own_vehicle_hud()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return original(self, *args, **kwargs)


def hook_destroy(original, self, *args, **kwargs):
    try:
        player = _try_get_player()
        if self is player:
            _clear_own_vehicle_hud()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return original(self, *args, **kwargs)


def _caphhh_mouse_deltas(args, kwargs):
    """
    Mouse deltas from an AvatarInputHandler.handleMouseEvent call.

    Client <= 2.3.1: handleMouseEvent(self, dx, dy, dz)
    Client >= 2.4.0: handleMouseEvent(self, event), deltas on event.dx/.dy/.dz
                     (wot-src sources/res/scripts/client/AvatarInputHandler/__init__.py:387)
    """
    if len(args) >= 3:
        raw = args[0], args[1], args[2]
    elif args or 'event' in kwargs:
        event = args[0] if args else kwargs['event']
        raw = (
            getattr(event, 'dx', None),
            getattr(event, 'dy', None),
            getattr(event, 'dz', None),
        )
    else:
        raw = kwargs.get('dx'), kwargs.get('dy'), kwargs.get('dz')

    if raw[0] is None and raw[1] is None and raw[2] is None:
        return None
    try:
        return tuple(0.0 if value is None else float(value) for value in raw)
    except (TypeError, ValueError):
        return None


def hook_avatar_handle_mouse_event(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        deltas = _caphhh_mouse_deltas(args, kwargs)
        if deltas is None:
            _drag_debug_log('handleMouseEvent unknown signature args=%r kwargs=%r' % (args, kwargs))
            return result
        dx, dy, dz = deltas
        _drag_debug_log('handleMouseEvent dx=%.3f dy=%.3f dz=%.3f dragging=%r ctrl=%r lmb=%r' % (
            dx, dy, dz, _HUD_DRAG._dragging, _HUD_DRAG._is_ctrl_pressed(), _HUD_DRAG._is_left_pressed()
        ))
        _HUD_DRAG.on_mouse_delta(dx, dy)
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def make_checkbox(title, variable_name, default_value, tooltip=''):
    if templates is None:
        return None
    try:
        return templates.createCheckbox(title, variable_name, default_value, tooltip=tooltip)
    except Exception:
        return None


def make_dropdown(title, variable_name, options, default_value, tooltip=''):
    if templates is None:
        return None
    try:
        return templates.createDropdown(title, variable_name, options, default_value, tooltip=tooltip)
    except Exception:
        return None


def _try_template_calls(method_name, variants, kwargs=None):
    if templates is None or not hasattr(templates, method_name):
        return None
    method = getattr(templates, method_name)
    kwargs = kwargs or {}
    for args in variants:
        try:
            return method(*args, **kwargs)
        except Exception:
            continue
    return None


def make_slider(title, variable_name, default_value, minimum, maximum, step, tooltip=''):
    format_string = '%.2f' if step < 1 else '%d'
    variants = (
        (title, variable_name, minimum, maximum, default_value, step),
        (title, variable_name, default_value, minimum, maximum, step),
        (title, variable_name, minimum, maximum, step, default_value),
        (title, variable_name, minimum, maximum, default_value),
    )
    return _try_template_calls(
        'createSlider',
        variants,
        {'format': format_string, 'tooltip': tooltip}
    )


def _make_option_label(value):
    if isinstance(value, float):
        if abs(value) < 0.0005:
            value = 0.0
        if abs(value - int(round(value))) < 0.0005:
            return str(int(round(value)))
        return ('%.3f' % value).rstrip('0').rstrip('.')
    return str(value)


def _find_option_index(options, current_value):
    for index, option in enumerate(options):
        if isinstance(option, float):
            if abs(option - float(current_value)) < 0.0005:
                return index
        elif option == current_value:
            return index
    return 0


def make_option_dropdown(title, variable_name, current_value, tooltip=''):
    options = SETTING_OPTIONS.get(variable_name, [])
    labels = _language_option_labels() if variable_name == 'language' else [_make_option_label(value) for value in options]
    default_index = _find_option_index(options, current_value)
    return make_dropdown(title, variable_name, labels, default_index, tooltip=tooltip)


def make_mods_color_choice(title, variable_name, default_hex, tooltip=''):
    return {
        'type': 'ColorChoice',
        'text': title,
        'varName': variable_name,
        'value': default_hex,
        'tooltip': tooltip,
    }


def make_mods_slider_dict(title, variable_name, default_value, minimum, maximum, step, tooltip=''):
    return {
        'type': 'Slider',
        'text': title,
        'varName': variable_name,
        'value': default_value,
        'minimum': minimum,
        'maximum': maximum,
        'snapInterval': step,
        'format': '{{value}}',
        'tooltip': tooltip,
    }


def make_mods_checkbox_dict(title, variable_name, default_value, tooltip=''):
    return {
        'type': 'CheckBox',
        'text': title,
        'varName': variable_name,
        'value': default_value,
        'tooltip': tooltip,
    }


def make_stepper(title, variable_name, default_value, minimum, maximum, step, tooltip=''):
    variants = (
        (title, variable_name, default_value, minimum, maximum, step),
        (title, variable_name, minimum, maximum, default_value, step),
        (title, variable_name, range(minimum, maximum + 1, step), default_value),
    )
    control = _try_template_calls('createStepper', variants, {'tooltip': tooltip})
    if control is None:
        options = [str(value) for value in range(minimum, maximum + 1, step)]
        default_index = int(_clamp(default_value - minimum, 0, len(options) - 1))
        control = make_dropdown(title, variable_name, options, default_index, tooltip=tooltip)
    return control


# Aslain holds a draft until Apply. Only explicit file/position actions write immediately.
_HUD_PRESETS = (('Minimal', 24, 'EBF8FF'), ('Classic', 30, 'FFDA88'), ('Arc', 26, '90F4DE'),
                ('Bracket', 26, 'C5F5FF'), ('Ribbon', 24, 'FFE6BB'))
_PROFILE_VERSION = 1


def _profile_path(slot=None):
    filename = 'appearance.json' if slot is None else 'profile-%d.json' % slot
    return os.path.join(os.path.dirname(get_config_path()), filename)


def _write_profile(settings, slot=None):
    ensure_config_directory()
    with open(_profile_path(slot), 'w') as stream:
        json.dump({'version': _PROFILE_VERSION, 'appearance': _appearance(settings)}, stream, indent=4, sort_keys=True)


def _read_profile(slot=None):
    with open(_profile_path(slot), 'r') as stream:
        source = stream.read(65537)
    if len(source) > 65536:
        return None
    payload = json.loads(source)
    if not isinstance(payload, dict) or payload.get('version') != _PROFILE_VERSION:
        return None
    appearance = payload.get('appearance')
    if not isinstance(appearance, dict) or not all(k in appearance for k in _APPEARANCE_KEYS):
        return None
    for key in _APPEARANCE_KEYS:
        if isinstance(appearance[key], bool) != isinstance(DEFAULT_SETTINGS[key], bool):
            return None
    cleaned = _profile(appearance)
    if cleaned is None or any(cleaned[k] != appearance[k] for k in _APPEARANCE_KEYS):
        return None
    return cleaned


def _preview_model():
    from frameworks.wulf import ViewSettings, ViewModel
    from gui.impl.gen import R
    from gui.impl.pub import ViewImpl
    from helpers import dependency
    from skeletons.gui.impl import IGuiLoader
    from openwg_gameface import gf_mod_inject

    class PreviewModel(ViewModel):
        def _initialize(self):
            super(PreviewModel, self)._initialize()
            self._addStringProperty('hudDraft')
            base = 'coui://gui/gameface/mods/caphhhHud/'
            gf_mod_inject(self, 'CaphHudPreview', scripts=[base + 'draw.js', base + 'menu.js'])

        def show(self, data):
            with self.transaction():
                self._setString(0, json.dumps(data, separators=(',', ':')))

    manager = dependency.instance(IGuiLoader).windowsManager
    host = manager.getViewByLayoutID(R.views.mods.aslain.ModMenu())
    if host is None:
        return None
    key = R.mods.caphhhHud.views.Preview()
    child = host.getChildView(key)
    if child is None:
        child = ViewImpl(ViewSettings(key, model=PreviewModel(properties=2)))
        host.setChildView(key, child)
    return child.getViewModel()


def _actions(key, names, tab=None):
    buttons = [dict(name=name, text=_TEXT.get(name, name), width=80, height=28) for name in names]
    row = dict(type='Button', varName=key, text=_TEXT[key], buttons=buttons)
    if tab:
        row['tab'] = tab
    return row


class _MenuPreview(object):
    def __init__(self, api):
        self.api = api
        self.model = None
        self.pending = None
        self.draft = None
        self.message = ''

    def controls(self):
        # Reserve a native, responsive image frame. The child view paints inside it.
        image = dict(type='Image', varName='hud_preview', width=380, height=180,
                     containerWidth=380, containerHeight=180, align='center', valign='center',
                     source='coui://gui/gameface/mods/caphhhHud/preview.png',
                     label=_TEXT['hud_preview'], labelAlign='center')
        rows = []
        for key, group in (('hud_presets', _HUD_PRESETS[:3]), ('hud_presets_more', _HUD_PRESETS[3:])):
            row = _actions('hud_presets', [style for style, _, _ in group])
            row['varName'] = key
            if key == 'hud_presets_more':
                row['text'] = ''
            for button, (style, size, color) in zip(row['buttons'], group):
                button.update(width=64, tooltip='%s · %d · #%s' % (style, size, color))
            rows.append(row)
        return image, rows

    def refresh(self):
        self.closed()
        self.draft = SETTINGS.copy()
        self.message = ''
        # onWindowOpened can precede Wulf registering the parent view.
        self.pending = BigWorld.callback(0.1, self._mount)

    def _mount(self):
        self.pending = None
        try:
            self.model = _preview_model()
            if self.model is not None:
                self._render()
            else:
                log('No Aslain window found for preview.')
        except Exception:
            LOG_CURRENT_EXCEPTION()

    def closed(self):
        if self.pending is not None:
            BigWorld.cancelCallback(self.pending)
            self.pending = None
        self.model = None
        self.draft = None

    def _render(self):
        if self.model is None or self.draft is None:
            return
        s = self.draft
        preview_text = _client_text(s.get('language', 'auto'))
        data = _canvas_settings(s)
        data.update(x=0, y=0, demo=s['preview_demo'],
                    dispersionDigits=s['decimal_dispersion'], timeDigits=s['decimal_aim_time'],
                    showDispersion=s['show_dispersion'], showTime=s['show_aim_time'],
                    meters=' m' if s['show_meters'] else '', secondsUnit=preview_text['sec_suffix'] if s['show_seconds'] else '',
                    referenceHeight=BigWorld.screenHeight(), status=self.message)
        self.model.show(data)

    def changed(self, linkage, settings):
        if linkage != MOD_ID or self.draft is None:
            return
        source = self.draft.copy()
        source.update(normalize_settings_payload(settings))
        self.draft = sanitize_settings(source)
        self.message = ''
        self._render()

    def _apply(self, appearance):
        if not appearance:
            self.message = _TEXT['empty']
            return
        for key, value in appearance.items():
            if value == self.draft[key]:
                continue
            if key in SETTING_OPTIONS:
                value = _find_option_index(SETTING_OPTIONS[key], value)
            self.api.setControlValue(MOD_ID, key, value)

    def preset(self, linkage, varName, value, name=None):
        if linkage != MOD_ID or self.draft is None:
            return
        self.message = ''
        try:
            if varName in ('hud_presets', 'hud_presets_more'):
                for style, size, color in _HUD_PRESETS:
                    if name == style:
                        self._apply(dict(hud_style=style, font_size=size, text_color_hex=color))
                        break
            elif varName == 'reset_position':
                for key in POSITION_SETTING_KEYS:
                    SETTINGS[key] = 0.0
                save_config()
                self.message = _TEXT['stored']
            elif varName == 'sniper':
                if name == 'load':
                    self._apply(SETTINGS['sniper_profile'])
                elif name in ('capture', 'link'):
                    SETTINGS['sniper_profile'] = _appearance(self.draft) if name == 'capture' else None
                    save_config()
                    self.message = _TEXT['sniper'] + ': ' + (_TEXT['stored'] if name == 'capture' else _TEXT['link'])
            elif varName in ('slot_actions', 'io'):
                slot = self.draft['slot'] if varName == 'slot_actions' else None
                if name in ('save', 'export'):
                    _write_profile(self.draft, slot)
                    self.message = _TEXT['stored'] + ': ' + os.path.basename(_profile_path(slot))
                elif name in ('load', 'import'):
                    self._apply(_read_profile(slot))
        except (IOError, OSError, ValueError, TypeError, OverflowError, RuntimeError) as error:
            log('Profile operation failed: %r' % error)
            self.message = _TEXT['empty']
        self._render()

    def attach(self):
        self.api.registerLiveSettingsChange(MOD_ID, self.changed, fullsettings=True)
        self.api.onWindowOpened += self.refresh
        self.api.onWindowClosed += self.closed

    def detach(self):
        self.closed()
        self.api.onWindowOpened -= self.refresh
        self.api.onWindowClosed -= self.closed
        self.api.unregisterLiveSettingsChange(MOD_ID, self.changed)


def _create_menu_preview(api):
    if all(hasattr(api, name) for name in ('setControlValue', 'onWindowOpened', 'onWindowClosed',
                                           'registerLiveSettingsChange', 'unregisterLiveSettingsChange')):
        return _MenuPreview(api)
    return None


_MENU_PREVIEW = None


def _appearance_panel(controls):
    by_key = {control['varName']: control for control in controls}
    for key in _APPEARANCE_FLAGS + ('preview_demo',):
        by_key[key] = make_mods_checkbox_dict(_TEXT[key], key, SETTINGS[key])
    for key in _APPEARANCE_COLORS:
        by_key[key] = make_mods_color_choice(_TEXT[key], key, SETTINGS[key])
    for key, maximum in _APPEARANCE_SLIDERS.items():
        step = 0.01 if maximum == 1 else 1
        by_key[key] = make_mods_slider_dict(_TEXT[key], key, SETTINGS[key], 0, maximum, step)
    for key in ('hud_style', 'font_size', 'label_size', 'time_size', 'hud_layout', 'font_family', 'font_weight',
                'time_weight', 'slot'):
        options = SETTING_OPTIONS[key]
        slider = key in ('font_size', 'label_size', 'time_size')
        kind = 'StepSlider' if slider else ('Dropdown' if key == 'hud_style' else 'RadioButtonGroup')
        by_key[key] = dict(type=kind, varName=key, text=_TEXT[key], inline=True,
                           options=[dict(label=_make_option_label(v)) for v in options],
                           value=_find_option_index(options, SETTINGS[key]))
    by_key['language'] = dict(
        type='Dropdown',
        varName='language',
        text=_TEXT['language'],
        tooltip=_TEXT['language_tip'],
        options=[dict(label=label) for label in _language_option_labels()],
        value=_find_option_index(_LANGUAGE_CODES, SETTINGS['language']),
    )
    by_key['text_color_hex']['presets'] = [color for _, _, color in _HUD_PRESETS]
    image, appearance = _MENU_PREVIEW.controls()
    appearance.extend(by_key[key] for key in ('hud_style', 'minimal_labels', 'font_size', 'text_color_hex'))
    for key in _APPEARANCE_COLORS + ('text_color_hex',):
        by_key[key]['float'] = 'inline'
    primary, secondary = [], []
    for section, keys in (
            ('general_tab', ('show_dispersion', 'show_aim_time', 'animations', 'disable_dragging',
                             'decimal_dispersion', 'decimal_aim_time', 'show_seconds', 'language',
                             'show_meters', 'display_update_interval', 'font_name',
                             'debug_aim_logging', 'debug_drag_logging')),
            ('type_tab', ('font_family', 'font_weight', 'text_alpha', 'label_size', 'split_time', 'time_size',
                          'time_weight', 'time_color', 'time_alpha')),
            ('color_tab', ('accent_color', 'state_colors', 'ready_color', 'moving_color',
                           'outline_color', 'outline_width', 'outline_alpha', 'text_shadow', 'text_shadow_alpha')),
            ('layout_tab', ('hud_layout', 'reverse_order', 'line_spacing', 'label_gap')),
            ('profiles_tab', ('slot',))):
        split = (len(keys) + 1) // 2
        for index, key in enumerate(keys):
            if key in by_key:
                control = by_key[key]
                control['tab'] = _TEXT[section]
                column = primary if index < split else secondary
                column.append(control)
    tab = _TEXT['profiles_tab']
    slots = _actions('slot', ('save', 'load'), tab)
    slots['varName'] = 'slot_actions'
    reset = _actions('reset_position', ('reset_position',), tab)
    reset['text'] = ''
    reset['buttons'][0]['width'] = 252
    sniper = _actions('sniper', ('capture', 'load', 'link'), tab)
    sniper['text'] = ''
    primary.extend([slots, _actions('io', ('export', 'import'), tab)])
    secondary.extend([dict(type='Label', tab=tab, text=_TEXT['sniper']), sniper, reset,
                      dict(type='Label', tab=tab, text=_TEXT['immediate'])])
    # Aslain folds columns 3 and 4 under 1 and 2 in narrow windows.
    return [image, by_key['preview_demo']], appearance, primary, secondary


def build_settings_template():
    controls = []
    for key in ('disable_dragging', 'show_dispersion', 'show_aim_time', 'minimal_labels', 'debug_aim_logging', 'debug_drag_logging'):
        controls.append(make_checkbox(_TEXT[key], key, SETTINGS[key]))
    controls.append(make_option_dropdown(
        _TEXT['language'], 'language', SETTINGS['language'], tooltip=_TEXT['language_tip'],
    ))
    for key in ('hud_style', 'font_size', 'label_size', 'font_name', 'decimal_dispersion', 'decimal_aim_time', 'line_spacing', 'display_update_interval'):
        controls.append(make_option_dropdown(_TEXT[key], key, SETTINGS[key]))
    controls.append(make_mods_color_choice(
        _TEXT['text_color_hex'], 'text_color_hex', SETTINGS['text_color_hex'], tooltip=_TEXT['text_color_hex_tip'],
    ))
    controls.append(make_mods_slider_dict(
        _TEXT['text_alpha'], 'text_alpha', SETTINGS['text_alpha'], 0.0, 1.0, 0.01, tooltip=_TEXT['text_alpha_tip'],
    ))
    controls.append(make_mods_checkbox_dict(
        _TEXT['text_shadow'], 'text_shadow', SETTINGS['text_shadow'], tooltip=_TEXT['text_shadow_tip'],
    ))
    controls.append(make_mods_slider_dict(
        _TEXT['text_shadow_alpha'], 'text_shadow_alpha', SETTINGS['text_shadow_alpha'],
        0.0, 1.0, 0.01, tooltip=_TEXT['text_shadow_alpha_tip'],
    ))

    filtered_controls = [control for control in controls if control is not None]
    mid = (len(filtered_controls) + 1) // 2
    template = {
        'modDisplayName': _TEXT['mod_name'],
        'enabled': SETTINGS['enabled'],
        'column1': filtered_controls[:mid],
        'column2': filtered_controls[mid:],
    }
    if _MENU_PREVIEW is not None:
        for index, column in enumerate(_appearance_panel(filtered_controls), 1):
            template['column%d' % index] = column
    if _using_aslain:
        template.update(
            modAuthor='Caph-dev',
            modVersion=MOD_VERSION,
            modUrl='https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining',
        )
    return template


def _resolve_font_name(new_settings):
    font_value = new_settings.get('font_name', SETTINGS['font_name'])
    if isinstance(font_value, INTEGER_TYPES):
        font_index = int(_clamp(font_value, 0, len(DEFAULT_FONT_CHOICES) - 1))
        return DEFAULT_FONT_CHOICES[font_index]
    if isinstance(font_value, STRING_TYPES) and font_value in DEFAULT_FONT_CHOICES:
        return font_value
    return SETTINGS['font_name']


def normalize_settings_payload(raw_settings):
    normalized = copy.deepcopy(raw_settings) if isinstance(raw_settings, dict) else {}
    for variable_name, options in SETTING_OPTIONS.items():
        if variable_name not in normalized:
            continue
        raw_value = normalized[variable_name]
        if variable_name == 'language':
            normalized['language'] = _sanitize_language(raw_value)
            continue
        if variable_name == 'font_name':
            normalized['font_name'] = _resolve_font_name(normalized)
            continue
        if isinstance(raw_value, INTEGER_TYPES) and not isinstance(raw_value, bool):
            option_index = int(_clamp(raw_value, 0, len(options) - 1))
            normalized[variable_name] = options[option_index]
    if 'font_name' in normalized:
        normalized['font_name'] = _resolve_font_name(normalized)
    if 'text_color_hex' in normalized:
        v = normalized['text_color_hex']
        if isinstance(v, STRING_TYPES):
            if _hex_string_to_rgb_three(v) is None:
                del normalized['text_color_hex']
        elif isinstance(v, INTEGER_TYPES):
            del normalized['text_color_hex']
    if 'text_alpha' in normalized:
        try:
            normalized['text_alpha'] = float(normalized['text_alpha'])
        except Exception:
            del normalized['text_alpha']
    if 'text_shadow_alpha' in normalized:
        try:
            normalized['text_shadow_alpha'] = float(normalized['text_shadow_alpha'])
        except Exception:
            del normalized['text_shadow_alpha']
    if 'text_shadow' in normalized:
        normalized['text_shadow'] = _to_bool(normalized['text_shadow'], DEFAULT_SETTINGS['text_shadow'])
    return normalized


def _reregister_settings_template():
    global SETTINGS_TEMPLATE
    if g_modsSettingsApi is None or not hasattr(g_modsSettingsApi, 'setModTemplate'):
        return
    try:
        SETTINGS_TEMPLATE = build_settings_template()
        if _MENU_PREVIEW is not None:
            g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed, _MENU_PREVIEW.preset)
        else:
            g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed)
    except Exception:
        LOG_CURRENT_EXCEPTION()


def on_settings_changed(linkage, new_settings):
    global SETTINGS
    if linkage != MOD_ID or not isinstance(new_settings, dict):
        return

    prev_lang = SETTINGS.get('language', 'auto')
    patched_settings = copy.deepcopy(SETTINGS)
    changes = _without_position_settings(normalize_settings_payload(new_settings))
    patched_settings.update((key, value) for key, value in changes.items()
                            if key in DEFAULT_SETTINGS and key != 'sniper_profile')
    SETTINGS = sanitize_settings(patched_settings)
    _apply_language_setting()
    save_config()
    apply_runtime_settings()
    if SETTINGS['language'] != prev_lang:
        _reregister_settings_template()


def register_mod_settings():
    global SETTINGS_TEMPLATE, g_modsSettingsApi, templates, _using_aslain, _MENU_PREVIEW
    if _using_aslain:
        try:
            can_open = getattr(g_modsSettingsApi, 'canOpenWindow', None)
            if can_open is None or can_open():
                _MENU_PREVIEW = _create_menu_preview(g_modsSettingsApi)
                SETTINGS_TEMPLATE = build_settings_template()
                if _MENU_PREVIEW is not None:
                    saved_settings = g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed,
                                                                     _MENU_PREVIEW.preset)
                    _MENU_PREVIEW.attach()
                else:
                    saved_settings = g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed)
                if saved_settings:
                    on_settings_changed(MOD_ID, saved_settings)
                log('Aslain Mod Menu registered.')
                return
        except Exception:
            LOG_CURRENT_EXCEPTION()

        _MENU_PREVIEW = None
        # Aslain can also own the compatibility import. Do not retry the same provider.
        native_api = g_modsSettingsApi
        g_modsSettingsApi, templates = _legacy_settings_api()
        _using_aslain = False
        if g_modsSettingsApi is native_api:
            g_modsSettingsApi, templates = None, None

    if g_modsSettingsApi is None or templates is None:
        return

    SETTINGS_TEMPLATE = build_settings_template()
    try:
        saved_settings = g_modsSettingsApi.getModSettings(MOD_ID, SETTINGS_TEMPLATE)
    except Exception:
        saved_settings = None

    if saved_settings:
        on_settings_changed(MOD_ID, saved_settings)
        try:
            g_modsSettingsApi.registerCallback(MOD_ID, on_settings_changed)
        except Exception:
            pass
        log('ModSettingsAPI settings loaded.')
        return

    try:
        api_settings = g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed)
        if api_settings:
            on_settings_changed(MOD_ID, api_settings)
        log('ModSettingsAPI template registered.')
    except Exception:
        LOG_CURRENT_EXCEPTION()


def show_mod_settings_window():
    try:
        from helpers import dependency
        from gui.modsSettingsApi.skeleton import IModsSettingsApiInternal
        from gui.modsSettingsApi.view import loadView
        loadView(dependency.instance(IModsSettingsApiInternal))
    except Exception:
        LOG_CURRENT_EXCEPTION()


def register_mods_list():
    try:
        from gui.modsListApi import g_modsListApi
    except ImportError:
        return

    try:
        g_modsListApi.addModification(
            id=MOD_ID,
            name=_TEXT['mod_name'],
            description=_TEXT['mod_desc'],
            icon='',
            enabled=True,
            login=False,
            lobby=True,
            callback=show_mod_settings_window,
        )
    except Exception:
        LOG_CURRENT_EXCEPTION()
        return
    log('ModsListAPI registered.')


def install_hooks():
    global HOOKS_INSTALLED
    if HOOKS_INSTALLED:
        return

    install_hook(PlayerAvatar, 'getOwnVehicleShotDispersionAngle', hook_get_own_vehicle_shot_dispersion_angle)
    install_hook(PlayerAvatar, 'updateTargetingInfo', hook_update_targeting_info)
    install_hook(PlayerAvatar, 'updateVehicleHealth', hook_update_vehicle_health)
    install_hook(PlayerAvatar, 'onBecomePlayer', hook_on_become_player)
    install_hook(PlayerAvatar, 'onBecomeNonPlayer', hook_on_become_non_player)
    install_hook(PlayerAvatar, 'destroy', hook_destroy)
    if AvatarInputHandler is not None:
        install_hook(AvatarInputHandler, 'handleMouseEvent', hook_avatar_handle_mouse_event)
    HOOKS_INSTALLED = True


def init():
    # The game imports this module and then calls init(), so the module level
    # init() call below would otherwise run the whole setup twice.
    global MOD_INITIALIZED
    if MOD_INITIALIZED:
        return
    MOD_INITIALIZED = True

    load_config()
    install_hooks()
    _HUD_DRAG.install()
    if g_eventBus is not None:
        g_eventBus.addListener(events.GameEvent.GUI_VISIBILITY, RENDERER.on_visibility, scope=EVENT_BUS_SCOPE.BATTLE)
    register_mod_settings()
    # Aslain lists the template itself. The Mods List callback opens the legacy window.
    if not _using_aslain and g_modsSettingsApi is not None:
        register_mods_list()
    apply_runtime_settings()
    log('Loaded successfully.')


def fini():
    global MOD_INITIALIZED, _MENU_PREVIEW
    if not MOD_INITIALIZED:
        return
    MOD_INITIALIZED = False

    try:
        if _MENU_PREVIEW is not None:
            _MENU_PREVIEW.detach()
            _MENU_PREVIEW = None
        if g_eventBus is not None:
            g_eventBus.removeListener(events.GameEvent.GUI_VISIBILITY, RENDERER.on_visibility, scope=EVENT_BUS_SCOPE.BATTLE)
        _HUD_DRAG.uninstall()
        _reset_aiming_runtime()
        RENDERER.destroy()
    finally:
        log('Unloaded.')


init()
