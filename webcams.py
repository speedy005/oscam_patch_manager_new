# -*- coding: utf-8 -*-
# speedy005 - weather webcam module
from __future__ import absolute_import
import os, json, tempfile, threading, time
try:
    from urllib.request import urlopen, Request
    from queue import Queue, Empty
except ImportError:
    from urllib2 import urlopen, Request
    from Queue import Queue, Empty
from Screens.Screen import Screen
from Screens.MessageBox import MessageBox
from Components.MenuList import MenuList
from Components.MultiContent import MultiContentEntryText
from .plugin import VERSION, _canvasScale, _desktopSize, _getConfiguredCanvasSize, _nativeScreen, _LIST_TEXT_FLAGS
from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Pixmap import Pixmap
from enigma import eTimer, ePicLoad, gFont, eListboxPythonMultiContent, RT_HALIGN_LEFT

def countries(tr):
    from Components.Language import language
    lang = language.getLanguage()[:2]
    lang = 'uk' if lang == 'ua' else lang
    names = _COUNTRY_NAMES.get(lang, _COUNTRY_NAMES['en'])
    result = {key: tr(key) for key in names}
    for key in names:
        if result[key] == key:
            result[key] = names[key]
    result['Test'] = tr('Live stream test')
    return result

_COUNTRY_NAMES = {'ar': {'Andorra': 'أندورا',
        'Australia': 'أستراليا',
        'Austria': 'النمسا',
        'Bulgaria': 'بلغاريا',
        'Canada': 'كندا',
        'Cayman Islands': 'جزر كايمان',
        'Croatia': 'كرواتيا',
        'Czech Republic': 'التشيك',
        'Dominican Republic': 'جمهورية الدومينيكان',
        'France': 'فرنسا',
        'French Polynesia': 'بولينيزيا الفرنسية',
        'Germany': 'ألمانيا',
        'Greece': 'اليونان',
        'Honduras': 'هندوراس',
        'Hungary': 'هنغاريا',
        'Indonesia': 'إندونيسيا',
        'Italy': 'إيطاليا',
        'Malta': 'مالطا',
        'Mexico': 'المكسيك',
        'Montenegro': 'الجبل الأسود',
        'Netherlands': 'هولندا',
        'New Zealand': 'نيوزيلندا',
        'Norway': 'النرويج',
        'Poland': 'بولندا',
        'Portugal': 'البرتغال',
        'Slovenia': 'سلوفينيا',
        'Spain': 'إسبانيا',
        'Thailand': 'تايلاند',
        'Turkey': 'تركيا',
        'United Kingdom': 'المملكة المتحدة',
        'United States': 'الولايات المتحدة'},
 'cs': {'Andorra': 'Andorra',
        'Australia': 'Austrálie',
        'Austria': 'Rakousko',
        'Bulgaria': 'Bulharsko',
        'Canada': 'Kanada',
        'Cayman Islands': 'Kajmanské ostrovy',
        'Croatia': 'Chorvatsko',
        'Czech Republic': 'Česko',
        'Dominican Republic': 'Dominikánská republika',
        'France': 'Francie',
        'French Polynesia': 'Francouzská Polynésie',
        'Germany': 'Německo',
        'Greece': 'Řecko',
        'Honduras': 'Honduras',
        'Hungary': 'Maďarsko',
        'Indonesia': 'Indonésie',
        'Italy': 'Itálie',
        'Malta': 'Malta',
        'Mexico': 'Mexiko',
        'Montenegro': 'Černá Hora',
        'Netherlands': 'Nizozemsko',
        'New Zealand': 'Nový Zéland',
        'Norway': 'Norsko',
        'Poland': 'Polsko',
        'Portugal': 'Portugalsko',
        'Slovenia': 'Slovinsko',
        'Spain': 'Španělsko',
        'Thailand': 'Thajsko',
        'Turkey': 'Turecko',
        'United Kingdom': 'Spojené království',
        'United States': 'Spojené státy'},
 'de': {'Andorra': 'Andorra',
        'Australia': 'Australien',
        'Austria': 'Österreich',
        'Bulgaria': 'Bulgarien',
        'Canada': 'Kanada',
        'Cayman Islands': 'Kaimaninseln',
        'Croatia': 'Kroatien',
        'Czech Republic': 'Tschechien',
        'Dominican Republic': 'Dominikanische Republik',
        'France': 'Frankreich',
        'French Polynesia': 'Französisch-Polynesien',
        'Germany': 'Deutschland',
        'Greece': 'Griechenland',
        'Honduras': 'Honduras',
        'Hungary': 'Ungarn',
        'Indonesia': 'Indonesien',
        'Italy': 'Italien',
        'Malta': 'Malta',
        'Mexico': 'Mexiko',
        'Montenegro': 'Montenegro',
        'Netherlands': 'Niederlande',
        'New Zealand': 'Neuseeland',
        'Norway': 'Norwegen',
        'Poland': 'Polen',
        'Portugal': 'Portugal',
        'Slovenia': 'Slowenien',
        'Spain': 'Spanien',
        'Thailand': 'Thailand',
        'Turkey': 'Türkei',
        'United Kingdom': 'Vereinigtes Königreich',
        'United States': 'Vereinigte Staaten'},
 'el': {'Andorra': 'Ανδόρα',
        'Australia': 'Αυστραλία',
        'Austria': 'Αυστρία',
        'Bulgaria': 'Βουλγαρία',
        'Canada': 'Καναδάς',
        'Cayman Islands': 'Νήσοι Κέιμαν',
        'Croatia': 'Κροατία',
        'Czech Republic': 'Τσεχία',
        'Dominican Republic': 'Δομινικανή Δημοκρατία',
        'France': 'Γαλλία',
        'French Polynesia': 'Γαλλική Πολυνησία',
        'Germany': 'Γερμανία',
        'Greece': 'Ελλάδα',
        'Honduras': 'Ονδούρα',
        'Hungary': 'Ουγγαρία',
        'Indonesia': 'Ινδονησία',
        'Italy': 'Ιταλία',
        'Malta': 'Μάλτα',
        'Mexico': 'Μεξικό',
        'Montenegro': 'Μαυροβούνιο',
        'Netherlands': 'Κάτω Χώρες',
        'New Zealand': 'Νέα Ζηλανδία',
        'Norway': 'Νορβηγία',
        'Poland': 'Πολωνία',
        'Portugal': 'Πορτογαλία',
        'Slovenia': 'Σλοβενία',
        'Spain': 'Ισπανία',
        'Thailand': 'Ταϊλάνδη',
        'Turkey': 'Τουρκία',
        'United Kingdom': 'Ηνωμένο Βασίλειο',
        'United States': 'Ηνωμένες Πολιτείες'},
 'en': {'Andorra': 'Andorra',
        'Australia': 'Australia',
        'Austria': 'Austria',
        'Bulgaria': 'Bulgaria',
        'Canada': 'Canada',
        'Cayman Islands': 'Cayman Islands',
        'Croatia': 'Croatia',
        'Czech Republic': 'Czech Republic',
        'Dominican Republic': 'Dominican Republic',
        'France': 'France',
        'French Polynesia': 'French Polynesia',
        'Germany': 'Germany',
        'Greece': 'Greece',
        'Honduras': 'Honduras',
        'Hungary': 'Hungary',
        'Indonesia': 'Indonesia',
        'Italy': 'Italy',
        'Malta': 'Malta',
        'Mexico': 'Mexico',
        'Montenegro': 'Montenegro',
        'Netherlands': 'Netherlands',
        'New Zealand': 'New Zealand',
        'Norway': 'Norway',
        'Poland': 'Poland',
        'Portugal': 'Portugal',
        'Slovenia': 'Slovenia',
        'Spain': 'Spain',
        'Thailand': 'Thailand',
        'Turkey': 'Türkiye',
        'United Kingdom': 'United Kingdom',
        'United States': 'United States'},
 'fi': {'Andorra': 'Andorra',
        'Australia': 'Australia',
        'Austria': 'Itävalta',
        'Bulgaria': 'Bulgaria',
        'Canada': 'Kanada',
        'Cayman Islands': 'Caymansaaret',
        'Croatia': 'Kroatia',
        'Czech Republic': 'Tšekki',
        'Dominican Republic': 'Dominikaaninen tasavalta',
        'France': 'Ranska',
        'French Polynesia': 'Ranskan Polynesia',
        'Germany': 'Saksa',
        'Greece': 'Kreikka',
        'Honduras': 'Honduras',
        'Hungary': 'Unkari',
        'Indonesia': 'Indonesia',
        'Italy': 'Italia',
        'Malta': 'Malta',
        'Mexico': 'Meksiko',
        'Montenegro': 'Montenegro',
        'Netherlands': 'Alankomaat',
        'New Zealand': 'Uusi-Seelanti',
        'Norway': 'Norja',
        'Poland': 'Puola',
        'Portugal': 'Portugali',
        'Slovenia': 'Slovenia',
        'Spain': 'Espanja',
        'Thailand': 'Thaimaa',
        'Turkey': 'Turkki',
        'United Kingdom': 'Iso-Britannia',
        'United States': 'Yhdysvallat'},
 'fr': {'Andorra': 'Andorre',
        'Australia': 'Australie',
        'Austria': 'Autriche',
        'Bulgaria': 'Bulgarie',
        'Canada': 'Canada',
        'Cayman Islands': 'Îles Caïmans',
        'Croatia': 'Croatie',
        'Czech Republic': 'Tchéquie',
        'Dominican Republic': 'République dominicaine',
        'France': 'France',
        'French Polynesia': 'Polynésie française',
        'Germany': 'Allemagne',
        'Greece': 'Grèce',
        'Honduras': 'Honduras',
        'Hungary': 'Hongrie',
        'Indonesia': 'Indonésie',
        'Italy': 'Italie',
        'Malta': 'Malte',
        'Mexico': 'Mexique',
        'Montenegro': 'Monténégro',
        'Netherlands': 'Pays-Bas',
        'New Zealand': 'Nouvelle-Zélande',
        'Norway': 'Norvège',
        'Poland': 'Pologne',
        'Portugal': 'Portugal',
        'Slovenia': 'Slovénie',
        'Spain': 'Espagne',
        'Thailand': 'Thaïlande',
        'Turkey': 'Turquie',
        'United Kingdom': 'Royaume-Uni',
        'United States': 'États-Unis'},
 'hu': {'Andorra': 'Andorra',
        'Australia': 'Ausztrália',
        'Austria': 'Ausztria',
        'Bulgaria': 'Bulgária',
        'Canada': 'Kanada',
        'Cayman Islands': 'Kajmán-szigetek',
        'Croatia': 'Horvátország',
        'Czech Republic': 'Csehország',
        'Dominican Republic': 'Dominikai Köztársaság',
        'France': 'Franciaország',
        'French Polynesia': 'Francia Polinézia',
        'Germany': 'Németország',
        'Greece': 'Görögország',
        'Honduras': 'Honduras',
        'Hungary': 'Magyarország',
        'Indonesia': 'Indonézia',
        'Italy': 'Olaszország',
        'Malta': 'Málta',
        'Mexico': 'Mexikó',
        'Montenegro': 'Montenegró',
        'Netherlands': 'Hollandia',
        'New Zealand': 'Új-Zéland',
        'Norway': 'Norvégia',
        'Poland': 'Lengyelország',
        'Portugal': 'Portugália',
        'Slovenia': 'Szlovénia',
        'Spain': 'Spanyolország',
        'Thailand': 'Thaiföld',
        'Turkey': 'Törökország',
        'United Kingdom': 'Egyesült Királyság',
        'United States': 'Egyesült Államok'},
 'it': {'Andorra': 'Andorra',
        'Australia': 'Australia',
        'Austria': 'Austria',
        'Bulgaria': 'Bulgaria',
        'Canada': 'Canada',
        'Cayman Islands': 'Isole Cayman',
        'Croatia': 'Croazia',
        'Czech Republic': 'Cechia',
        'Dominican Republic': 'Repubblica Dominicana',
        'France': 'Francia',
        'French Polynesia': 'Polinesia Francese',
        'Germany': 'Germania',
        'Greece': 'Grecia',
        'Honduras': 'Honduras',
        'Hungary': 'Ungheria',
        'Indonesia': 'Indonesia',
        'Italy': 'Italia',
        'Malta': 'Malta',
        'Mexico': 'Messico',
        'Montenegro': 'Montenegro',
        'Netherlands': 'Paesi Bassi',
        'New Zealand': 'Nuova Zelanda',
        'Norway': 'Norvegia',
        'Poland': 'Polonia',
        'Portugal': 'Portogallo',
        'Slovenia': 'Slovenia',
        'Spain': 'Spagna',
        'Thailand': 'Thailandia',
        'Turkey': 'Turchia',
        'United Kingdom': 'Regno Unito',
        'United States': 'Stati Uniti'},
 'nl': {'Andorra': 'Andorra',
        'Australia': 'Australië',
        'Austria': 'Oostenrijk',
        'Bulgaria': 'Bulgarije',
        'Canada': 'Canada',
        'Cayman Islands': 'Kaaimaneilanden',
        'Croatia': 'Kroatië',
        'Czech Republic': 'Tsjechië',
        'Dominican Republic': 'Dominicaanse Republiek',
        'France': 'Frankrijk',
        'French Polynesia': 'Frans-Polynesië',
        'Germany': 'Duitsland',
        'Greece': 'Griekenland',
        'Honduras': 'Honduras',
        'Hungary': 'Hongarije',
        'Indonesia': 'Indonesië',
        'Italy': 'Italië',
        'Malta': 'Malta',
        'Mexico': 'Mexico',
        'Montenegro': 'Montenegro',
        'Netherlands': 'Nederland',
        'New Zealand': 'Nieuw-Zeeland',
        'Norway': 'Noorwegen',
        'Poland': 'Polen',
        'Portugal': 'Portugal',
        'Slovenia': 'Slovenië',
        'Spain': 'Spanje',
        'Thailand': 'Thailand',
        'Turkey': 'Turkije',
        'United Kingdom': 'Verenigd Koninkrijk',
        'United States': 'Verenigde Staten'},
 'pl': {'Andorra': 'Andora',
        'Australia': 'Australia',
        'Austria': 'Austria',
        'Bulgaria': 'Bułgaria',
        'Canada': 'Kanada',
        'Cayman Islands': 'Kajmany',
        'Croatia': 'Chorwacja',
        'Czech Republic': 'Czechy',
        'Dominican Republic': 'Dominikana',
        'France': 'Francja',
        'French Polynesia': 'Polinezja Francuska',
        'Germany': 'Niemcy',
        'Greece': 'Grecja',
        'Honduras': 'Honduras',
        'Hungary': 'Węgry',
        'Indonesia': 'Indonezja',
        'Italy': 'Włochy',
        'Malta': 'Malta',
        'Mexico': 'Meksyk',
        'Montenegro': 'Czarnogóra',
        'Netherlands': 'Holandia',
        'New Zealand': 'Nowa Zelandia',
        'Norway': 'Norwegia',
        'Poland': 'Polska',
        'Portugal': 'Portugalia',
        'Slovenia': 'Słowenia',
        'Spain': 'Hiszpania',
        'Thailand': 'Tajlandia',
        'Turkey': 'Turcja',
        'United Kingdom': 'Wielka Brytania',
        'United States': 'Stany Zjednoczone'},
 'ru': {'Andorra': 'Андорра',
        'Australia': 'Австралия',
        'Austria': 'Австрия',
        'Bulgaria': 'Болгария',
        'Canada': 'Канада',
        'Cayman Islands': 'о-ва Кайман',
        'Croatia': 'Хорватия',
        'Czech Republic': 'Чехия',
        'Dominican Republic': 'Доминиканская Республика',
        'France': 'Франция',
        'French Polynesia': 'Французская Полинезия',
        'Germany': 'Германия',
        'Greece': 'Греция',
        'Honduras': 'Гондурас',
        'Hungary': 'Венгрия',
        'Indonesia': 'Индонезия',
        'Italy': 'Италия',
        'Malta': 'Мальта',
        'Mexico': 'Мексика',
        'Montenegro': 'Черногория',
        'Netherlands': 'Нидерланды',
        'New Zealand': 'Новая Зеландия',
        'Norway': 'Норвегия',
        'Poland': 'Польша',
        'Portugal': 'Португалия',
        'Slovenia': 'Словения',
        'Spain': 'Испания',
        'Thailand': 'Таиланд',
        'Turkey': 'Турция',
        'United Kingdom': 'Великобритания',
        'United States': 'Соединенные Штаты'},
 'sk': {'Andorra': 'Andorra',
        'Australia': 'Austrália',
        'Austria': 'Rakúsko',
        'Bulgaria': 'Bulharsko',
        'Canada': 'Kanada',
        'Cayman Islands': 'Kajmanie ostrovy',
        'Croatia': 'Chorvátsko',
        'Czech Republic': 'Česko',
        'Dominican Republic': 'Dominikánska republika',
        'France': 'Francúzsko',
        'French Polynesia': 'Francúzska Polynézia',
        'Germany': 'Nemecko',
        'Greece': 'Grécko',
        'Honduras': 'Honduras',
        'Hungary': 'Maďarsko',
        'Indonesia': 'Indonézia',
        'Italy': 'Taliansko',
        'Malta': 'Malta',
        'Mexico': 'Mexiko',
        'Montenegro': 'Čierna Hora',
        'Netherlands': 'Holandsko',
        'New Zealand': 'Nový Zéland',
        'Norway': 'Nórsko',
        'Poland': 'Poľsko',
        'Portugal': 'Portugalsko',
        'Slovenia': 'Slovinsko',
        'Spain': 'Španielsko',
        'Thailand': 'Thajsko',
        'Turkey': 'Turecko',
        'United Kingdom': 'Spojené kráľovstvo',
        'United States': 'Spojené štáty'},
 'uk': {'Andorra': 'Андорра',
        'Australia': 'Австралія',
        'Austria': 'Австрія',
        'Bulgaria': 'Болгарія',
        'Canada': 'Канада',
        'Cayman Islands': 'Кайманові Острови',
        'Croatia': 'Хорватія',
        'Czech Republic': 'Чехія',
        'Dominican Republic': 'Домініканська Республіка',
        'France': 'Франція',
        'French Polynesia': 'Французька Полінезія',
        'Germany': 'Німеччина',
        'Greece': 'Греція',
        'Honduras': 'Гондурас',
        'Hungary': 'Угорщина',
        'Indonesia': 'Індонезія',
        'Italy': 'Італія',
        'Malta': 'Мальта',
        'Mexico': 'Мексика',
        'Montenegro': 'Чорногорія',
        'Netherlands': 'Нідерланди',
        'New Zealand': 'Нова Зеландія',
        'Norway': 'Норвегія',
        'Poland': 'Польща',
        'Portugal': 'Португалія',
        'Slovenia': 'Словенія',
        'Spain': 'Іспанія',
        'Thailand': 'Таїланд',
        'Turkey': 'Туреччина',
        'United Kingdom': 'Велика Британія',
        'United States': 'Сполучені Штати'},
 'zh': {'Andorra': '安道尔',
        'Australia': '澳大利亚',
        'Austria': '奥地利',
        'Bulgaria': '保加利亚',
        'Canada': '加拿大',
        'Cayman Islands': '开曼群岛',
        'Croatia': '克罗地亚',
        'Czech Republic': '捷克',
        'Dominican Republic': '多米尼加共和国',
        'France': '法国',
        'French Polynesia': '法属波利尼西亚',
        'Germany': '德国',
        'Greece': '希腊',
        'Honduras': '洪都拉斯',
        'Hungary': '匈牙利',
        'Indonesia': '印度尼西亚',
        'Italy': '意大利',
        'Malta': '马耳他',
        'Mexico': '墨西哥',
        'Montenegro': '黑山',
        'Netherlands': '荷兰',
        'New Zealand': '新西兰',
        'Norway': '挪威',
        'Poland': '波兰',
        'Portugal': '葡萄牙',
        'Slovenia': '斯洛文尼亚',
        'Spain': '西班牙',
        'Thailand': '泰国',
        'Turkey': '土耳其',
        'United Kingdom': '英国',
        'United States': '美国'}}

class WebcamPreferences(object):
    def __init__(self):
        self.path = '/etc/enigma2/speedy_weather_webcams.json'
        self.favorites = []
        self.interval = 60
        try:
            with open(self.path) as f: data = json.load(f)
            self.favorites = [x for x in data.get('favorites', []) if isinstance(x, type(u'')) or isinstance(x, str)]
            if data.get('interval') in (15, 30, 60): self.interval = data['interval']
        except Exception: pass
    def save(self):
        fd, path = tempfile.mkstemp(prefix='.speedycam-', dir=os.path.dirname(self.path))
        try:
            with os.fdopen(fd, 'w') as f:
                json.dump({'favorites': self.favorites, 'interval': self.interval}, f)
            os.rename(path, self.path)
        finally:
            if os.path.exists(path): os.unlink(path)

def color_footer(items, x, y, width, height, font):
    parts = []
    colors = {'red': '#00ff3333', 'green': '#0000ff00', 'yellow': '#00ffff00', 'blue': '#006699ff'}
    cell = width // len(items)
    icon = min(height, font)
    gap = max(4, font // 3)
    for i, (color, label) in enumerate(items):
        left = x + i * cell
        parts.append('<ePixmap pixmap="skin_default/buttons/%s.png" position="%d,%d" size="%d,%d" scale="1" alphatest="blend"/>' % (color, left, y+(height-icon)//2, icon, icon))
        parts.append('<widget name="key_%s" position="%d,%d" size="%d,%d" font="Bold;%d" foregroundColor="%s" transparent="1" valign="center"/>' % (color, left+icon+gap, y, cell-icon-2*gap, height, font, colors[color]))
    return ''.join(parts)

class WebcamSelection(Screen):
    def __init__(self, session, title, entries, callback, show_flags=False, extra_actions=None, help_items=None):
        desktop = _desktopSize()
        scale = _canvasScale(_getConfiguredCanvasSize(desktop))
        w = int(1500*scale)
        h = int(850*scale)
        margin = max(10, int(35*scale))
        self._menu_font = max(10, int(26*scale))
        self._menu_row = max(20, int(42*scale))
        footer = max(30, int(44*scale)) if help_items else 0
        title_h = max(40, int(56*scale))
        self.skin = ('<screen name="SpeedyWebcamSelection" position="center,center" size="%d,%d" flags="wfNoBorder" backgroundColor="#00151515">'
                     '<widget name="heading" position="%d,0" size="%d,%d" font="Regular;%d" foregroundColor="#00ffffff" backgroundColor="#00101010" transparent="0" valign="center"/>' 
                     '<widget name="list" position="%d,%d" size="%d,%d" scrollbarMode="showOnDemand" backgroundColor="#00151515" transparent="0"/>'
                     '%s</screen>') % (w,h,margin,w-2*margin,title_h,max(20,int(32*scale)),margin,title_h+margin//2,w-2*margin,h-title_h-margin//2-margin-footer, color_footer(help_items, margin, h-margin-footer, w-2*margin, footer, self._menu_font) if help_items else '')
        Screen.__init__(self, session)
        self.skin = _nativeScreen(self.skin, desktop)
        self.setTitle(title)
        self['heading'] = Label(title)
        # Screen.callback belongs to the Enigma2 session.
        self._webcam_select_callback = callback
        self._webcam_closing = False
        self.onClose.append(self._clear_selection_callback)
        self.entries = entries
        rows = []
        for entry in entries:
            row = [entry[0]]
            x = 10
            if show_flags:
                x = max(10, int(70*scale))
                try:
                    from Components.MultiContent import MultiContentEntryPixmapAlphaTest
                    from Tools.LoadPixmap import LoadPixmap
                    from enigma import BT_SCALE
                    path = os.path.join(os.path.dirname(__file__), 'webcam_flags', entry[1] + '.png')
                    if os.path.isfile(path):
                        pix = LoadPixmap(path=path)
                        if pix is not None:
                            fw = max(12, int(42*scale))
                            fh = max(8, int(28*scale))
                            row.append(MultiContentEntryPixmapAlphaTest(pos=(10, (self._menu_row-fh)//2), size=(fw, fh), png=pix, flags=BT_SCALE))
                except Exception:
                    pass
            row.append(MultiContentEntryText(pos=(x, 0), size=(w-2*margin-x-10, self._menu_row), font=0, flags=RT_HALIGN_LEFT | _LIST_TEXT_FLAGS, text=entry[0]))
            rows.append(row)
        self['list'] = MenuList(rows, True, eListboxPythonMultiContent)
        self.apply_menu_font()
        self.onLayoutFinish.append(self.apply_menu_font)
        actions = {'ok': self.choose, 'green': self.choose, 'cancel': self.cancel_selection, 'red': self.cancel_selection}
        if extra_actions: actions.update(extra_actions)
        if help_items:
            for color, label in help_items: self['key_'+color] = Label(label)
        self['actions'] = ActionMap(['OkCancelActions', 'ColorActions'], actions, -2)

    def apply_menu_font(self):
        try:
            self['list'].l.setFont(0, gFont("Bold", self._menu_font))
        except Exception:
            self['list'].l.setFont(0, gFont("Regular", self._menu_font))
        self['list'].l.setItemHeight(self._menu_row)

    def _clear_selection_callback(self):
        self._webcam_closing = True
        self._webcam_select_callback = None

    def cancel_selection(self):
        if not getattr(self, '_webcam_closing', True):
            self._clear_selection_callback()
            self.close()

    def choose(self):
        callback = getattr(self, '_webcam_select_callback', None)
        if not callable(callback) or not getattr(self, 'execing', False):
            return
        index = self['list'].getSelectedIndex()
        if index is not None and 0 <= index < len(self.entries):
            callback(self.entries[index][1])

class WebcamCountries(WebcamSelection):
    def __init__(self, session, tr):
        self.tr = tr
        self.prefs = WebcamPreferences()
        with open(os.path.join(os.path.dirname(__file__), 'webcams.json')) as f:
            self.cams = json.load(f)
        names = countries(tr)
        entries = [(names.get(c,c),c) for c in sorted(set(x['country'] for x in self.cams))]
        WebcamSelection.__init__(self, session, tr('Select country'), entries, self.select_country, show_flags=True, extra_actions={'green': self.show_favorites, 'blue': self.choose_interval}, help_items=[('green', tr('Favorites')), ('blue', tr('Refresh interval'))])

    def select_country(self, country):
        self.open_cams([x for x in self.cams if x['country']==country])

    def show_favorites(self):
        cams = [x for x in self.cams if x['url'] in self.prefs.favorites]
        if not cams:
            self.session.open(MessageBox, self.tr('No favorites yet'), type=MessageBox.TYPE_INFO)
            return
        self.open_cams(cams)

    def open_cams(self, cams):
        self.session.open(WebcamSelection, self.tr('Select webcam'), [(x['name'] + ({'hls': ' [LIVE]', 'mp4': ' [VIDEO]'}.get(x.get('type'), ' [FOTO]')), x) for x in cams], lambda cam: self.open_camera(cam, cams))

    def open_camera(self, cam, cams):
        if cam.get("type") in ("hls", "mp4"):
            self.session.open(WebcamLiveViewer, cam, self.tr, self.prefs)
        else:
            self.session.open(WebcamViewer, cam, self.tr, self.prefs, [x for x in cams if x.get("type") not in ("hls", "mp4")])

    def choose_interval(self):
        self.session.open(WebcamSelection, self.tr('Refresh interval'), [(str(x)+' s',x) for x in (15,30,60)], self.set_interval)

    def set_interval(self, value):
        old = self.prefs.interval
        self.prefs.interval = value
        try: self.prefs.save()
        except Exception:
            self.prefs.interval = old
            self.session.open(MessageBox, self.tr('Cannot save webcam settings'), type=MessageBox.TYPE_ERROR)

class WebcamViewer(Screen):
    def __init__(self, session, cam, tr, prefs, cams):
        self.cam, self.tr = cam, tr
        self.prefs, self.cams = prefs, cams
        self.slideshow = False
        desktop = _desktopSize()
        w, h = _getConfiguredCanvasSize(desktop)
        scale = _canvasScale((w, h))
        margin = max(10, int(30*scale))
        top = max(40, int(70*scale))
        line = max(28, int(48*scale))
        iw = min(w-2*margin, (h-top-3*line-margin)*16//9)
        iw -= iw%16; ih = iw*9//16
        help_items = [('red', tr('Favorite')), ('green', tr('Refresh')), ('yellow', tr('Slideshow')), ('blue', tr('Interval'))]
        self.skin = ('<screen name="SpeedyWebcam" position="center,center" size="%d,%d" flags="wfNoBorder" backgroundColor="#00000000">'
                     '<widget name="picture" position="%d,%d" size="%d,%d"/>'
                     '<widget name="heading" position="%d,0" size="%d,%d" font="Bold;%d" backgroundColor="#00000000" foregroundColor="#00ffffff" transparent="0" valign="center"/>'
                     '<widget name="status" position="%d,%d" size="%d,%d" font="Bold;%d" backgroundColor="#00000000" foregroundColor="#00ffffff" transparent="0" valign="center"/>'
                     '<widget name="source" position="%d,%d" size="%d,%d" font="Bold;%d" backgroundColor="#00000000" foregroundColor="#00ffffff" transparent="0" valign="center"/>%s</screen>') % (
                         w,h,(w-iw)//2,top,iw,ih,margin,w-2*margin,top,max(24,int(48*scale)),
                         margin,top+ih,w-2*margin,line,max(18,int(34*scale)),
                         margin,top+ih+line,w-2*margin,line,max(16,int(30*scale)), color_footer(help_items, margin, top+ih+2*line, w-2*margin, line, max(14,int(24*scale))))
        Screen.__init__(self,session)
        self.skin = _nativeScreen(self.skin, desktop)
        self['picture']=Pixmap(); self['heading']=Label(cam['name']); self['status']=Label(''); self['source']=Label(tr('Source')+': '+cam['source'])
        for color, label in help_items: self['key_'+color] = Label(label)
        self['actions']=ActionMap(['OkCancelActions','ColorActions'], {'cancel':self.close,'red':self.toggle_favorite,'ok':self.fetch,'green':self.fetch,'yellow':self.toggle_slideshow,'blue':self.choose_interval},-2)
        self.q=Queue(); self.closed=False; self.busy=False; self.path=None; self.loader=ePicLoad(); self.conn=None
        try: self.loader.PictureData.get().append(self.decoded)
        except AttributeError: self.conn=self.loader.PictureData.connect(self.decoded)
        self.timer=eTimer(); self.timerconn=None
        try: self.timer.callback.append(self.poll)
        except AttributeError: self.timerconn=self.timer.timeout.connect(self.poll)
        self.next=0; self.onLayoutFinish.append(self.start); self.onClose.append(self.cleanup)
    def toggle_favorite(self):
        old = list(self.prefs.favorites)
        url = self.cam['url']
        if url in old:
            self.prefs.favorites.remove(url)
            msg = 'Favorite removed'
        else:
            self.prefs.favorites.append(url)
            msg = 'Favorite added'
        try: self.prefs.save()
        except Exception:
            self.prefs.favorites = old
            msg = 'Cannot save webcam settings'
        self['status'].setText(self.tr(msg))
    def toggle_slideshow(self):
        self.slideshow = not self.slideshow
        self.next = time.time()+self.prefs.interval
        self['status'].setText(self.tr('Slideshow on' if self.slideshow else 'Slideshow off'))
    def choose_interval(self):
        self.session.open(WebcamSelection, self.tr('Refresh interval'), [(str(x)+' s',x) for x in (15,30,60)], self.set_interval)
    def set_interval(self, value):
        old = self.prefs.interval
        self.prefs.interval = value
        try: self.prefs.save()
        except Exception:
            self.prefs.interval = old
            self['status'].setText(self.tr('Cannot save webcam settings'))
        self.next = time.time()+self.prefs.interval
    def advance(self):
        if self.slideshow and len(self.cams)>1:
            self.cam = self.cams[(self.cams.index(self.cam)+1)%len(self.cams)]
            self['heading'].setText(self.cam['name'])
            self['source'].setText(self.tr('Source')+': '+self.cam['source'])
            self['picture'].hide()
        self.fetch()
    def start(self):
        self.timer.start(500,False); self.fetch()
    def fetch(self):
        if self.closed or self.busy: return
        self.busy=True; self['status'].setText(self.tr('Loading webcam...'))
        t=threading.Thread(target=self.worker); t.daemon=True; t.start()
    def worker(self):
        try:
            response=urlopen(Request(self.cam['url'],headers={'User-Agent':'speedy_TheWeather/%s' % VERSION}),timeout=12)
            try: data=response.read(2*1024*1024+1)
            finally: response.close()
            if len(data)>2*1024*1024 or not data.startswith(b'\xff\xd8'): raise ValueError('JPEG')
            self.q.put(data)
        except Exception: self.q.put(None)
    def poll(self):
        if self.closed: return
        try: data=self.q.get_nowait()
        except Empty:
            if not self.busy and time.time()>=self.next: self.advance()
            return
        if data is None: self.failed(); return
        try:
            fd,self.path=tempfile.mkstemp(suffix='.jpg',prefix='speedycam-')
            with os.fdopen(fd,'wb') as f: f.write(data)
            size=self['picture'].instance.size()
            self.loader.setPara((size.width(),size.height(),1,1,False,1,'#00000000'))
            if self.loader.startDecode(self.path): self.failed()
        except Exception: self.failed()
    def remove(self):
        if self.path:
            try: os.unlink(self.path)
            except OSError: pass
            self.path=None
    def failed(self):
        self.remove(); self.busy=False; self.next=time.time()+self.prefs.interval
        self['status'].setText(self.tr('Webcam unavailable'))
    def decoded(self,*args):
        if self.closed: return
        ptr=self.loader.getData()
        if ptr is None: self.failed(); return
        self['picture'].instance.setPixmap(ptr); self['picture'].show(); self.remove(); self.busy=False; self.next=time.time()+self.prefs.interval
        self['status'].setText(self.tr('Last updated')+': '+time.strftime('%H:%M:%S'))
    def cleanup(self):
        self.closed=True; self.timer.stop(); self.remove()
        try: self.loader.PictureData.get().remove(self.decoded)
        except Exception: pass
        self.conn=None; self.timerconn=None


class WebcamLiveViewer(Screen):
    def __init__(self, session, cam, tr, prefs):
        desktop = _desktopSize()
        w, h = _getConfiguredCanvasSize(desktop)
        scale = _canvasScale((w, h))
        font = max(14, int(24*scale))
        height = max(90, int(120*scale))
        self.skin = ('<screen name="SpeedyWebcamLive" position="center,%d" size="%d,%d" flags="wfNoBorder" backgroundColor="#000000">'
                     '<widget name="heading" position="20,0" size="%d,%d" font="Bold;%d"/>'
                     '<widget name="status" position="20,%d" size="%d,%d" font="Bold;%d"/>%s</screen>') % (desktop[1]-height,w,height,w-40,height//3,font,height//3,w-40,height//3,font,color_footer([('red',tr('Favorite')),('green',tr('Refresh'))],20,2*height//3,w-40,height//3,font))
        Screen.__init__(self, session)
        self.skin = _nativeScreen(self.skin, desktop)
        self.cam, self.tr, self.prefs = cam, tr, prefs
        self.previous = session.nav.getCurrentlyPlayingServiceReference()
        self.stream_ref = None
        self['heading'] = Label(cam['name']+(' [VIDEO] - ' if cam.get('type') == 'mp4' else ' [LIVE] - ')+tr('Source')+': '+cam['source'])
        self['status'] = Label('')
        self['key_red'] = Label(tr('Favorite'))
        self['key_green'] = Label(tr('Refresh'))
        self['actions'] = ActionMap(['OkCancelActions','ColorActions'], {'cancel':self.close,'ok':self.play,'green':self.play,'red':self.toggle_favorite},-2)
        self.onLayoutFinish.append(self.play)
        self.onClose.append(self.restore)
    def play(self):
        try:
            from enigma import eServiceReference
            ref = eServiceReference(4097, 0, self.cam['url'])
            ref.setName(self.cam['name'])
            restarting = self.stream_ref is not None
            self.stream_ref = ref
            # OpenATV ignores a repeated service reference unless restart is explicit.
            result = self.session.nav.playService(ref, forceRestart=restarting)
            self['status'].setText(self.tr('Video requested' if self.cam.get('type') == 'mp4' else 'Live stream requested') if not result else self.tr('Webcam unavailable'))
        except Exception:
            self['status'].setText(self.tr('Webcam unavailable'))
    def restore(self):
        if self.stream_ref is not None:
            try:
                self.session.nav.stopService()
                if self.previous is not None:
                    self.session.nav.playService(self.previous)
            except Exception as exc:
                print('[speedy webcam] restore: %s' % exc)
    def toggle_favorite(self):
        WebcamViewer.toggle_favorite(self)
