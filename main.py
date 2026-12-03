# -*- coding: utf-8 -*-﻿
"""﻿
NEON AIR HOCKEY  -  Pydroid 3 icin pygame hava hokeyi﻿
------------------------------------------------------﻿
* Acilista animasyonlu DIL SECIMI (20 dil), tum oyun yazilari secilen dile uyar﻿
* Animasyonlu menu, 3 zorluk seviyesi (EASY / MEDIUM / HARD) ve bot rakip﻿
* Parmagini surukleyerek raketi kontrol et (dikey/portre onerilir)﻿
* Ilk 7 golu atan kazanir, sol ustteki || tusuyla duraklat﻿
* Sadece pygame gerekir (Pydroid 3 Pip "pygame")﻿
"""﻿
import math﻿
import random﻿
import sys﻿
import os﻿
import array﻿
import colorsys﻿
import unicodedata﻿
from collections import deque﻿

import pygame﻿

pygame.init()﻿

SOUND_OK = False﻿
try:﻿
    pygame.mixer.init(22050, -16, 1, 512)﻿
    SOUND_OK = True﻿
except Exception:﻿
    SOUND_OK = False﻿

IS_ANDROID = ('ANDROID_ARGUMENT' in os.environ) or \﻿
             ('ANDROID_ROOT' in os.environ and 'ANDROID_DATA' in os.environ)﻿

# --------------------------------------------------------------------------﻿
#  Ekran kurulumu: mantiksal cozunurluk W x H, gercek ekrana olceklenir﻿
# --------------------------------------------------------------------------﻿
SCALED_MODE = False﻿
try:﻿
    _info = pygame.display.Info()﻿
    SW, SH = _info.current_w, _info.current_h﻿
    if SW <= 0 or SH <= 0:﻿
        SW, SH = 540, 960﻿
except Exception:﻿
    SW, SH = 540, 960﻿
W = 540﻿
H = int(max(800, min(1200, W * SH / float(max(1, SW)))))﻿
screen = None﻿
try:﻿
    if IS_ANDROID:﻿
        # GPU ile olceklenen mantiksal ekran: cok daha hizli﻿
        screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)﻿
        SCALED_MODE = True﻿
except Exception:﻿
    screen = None﻿
if screen is None:﻿
    try:﻿
        if IS_ANDROID:﻿
            screen = pygame.display.set_mode((0, 0))﻿
            SW, SH = screen.get_size()﻿
            H = int(max(800, min(1200, W * SH / float(max(1, SW)))))﻿
        else:﻿
            screen = pygame.display.set_mode((540, 960), pygame.RESIZABLE)﻿
            H = 960﻿
    except Exception:﻿
        screen = pygame.display.set_mode((540, 960))﻿
        H = 960﻿
pygame.display.set_caption("Neon Air Hockey")﻿
canvas = screen if SCALED_MODE else pygame.Surface((W, H))﻿

# Saha olculeri﻿
RX0, RX1 = 24, W - 24﻿
RY0, RY1 = 92, H - 40﻿
CX = W / 2.0﻿
MID = (RY0 + RY1) / 2.0﻿
GOAL_W = 210﻿
PR = 40            # raket yaricapi﻿
BR = 22            # puk yaricapi﻿
WIN_SCORE = 7﻿
FRICTION = 0.80    # saniyede korunan hiz orani﻿
REST = 0.88        # raket carpma esnekligi﻿
MAXV = 1700.0﻿
PSPEED = 2700.0    # oyuncu raketi maksimum hiz﻿
TOUCH_OFFSET = 70 if IS_ANDROID else 0   # parmak raketi kapatmasin﻿

# Renkler﻿
CYAN = (60, 230, 255)﻿
MAG = (255, 60, 200)﻿
VIO = (160, 110, 255)﻿
RED = (255, 70, 90)﻿
GREEN = (80, 255, 150)﻿
AMBER = (255, 200, 60)﻿
WHITE = (240, 246, 255)﻿

DIFFS = {﻿
    'easy':   dict(color=GREEN, speed=330, react=0.30, err=55, atk=330,﻿
                   predict=False, aim=False, home=95),﻿
    'medium': dict(color=AMBER, speed=620, react=0.15, err=24, atk=650,﻿
                   predict=True, aim=False, home=95),﻿
    'hard':   dict(color=RED, speed=1050, react=0.055, err=6, atk=950,﻿
                   predict=True, aim=True, home=80),﻿
}﻿

# --------------------------------------------------------------------------﻿
#  DILLER  (20 dil: Latin / Kiril / Yunan alfabesi - varsayilan font destekler)﻿
# --------------------------------------------------------------------------﻿
KEYS = ('play', 'language', 'first_to', 'select_diff', 'easy', 'medium',﻿
        'hard', 'back', 'you', 'bot', 'goal', 'win', 'lose', 'rematch',﻿
        'menu', 'go', 'resume')﻿

LANG_ORDER = ['tr', 'en', 'de', 'fr', 'es', 'it', 'pt', 'nl', 'pl', 'ru',﻿
              'uk', 'el', 'cs', 'sv', 'ro', 'hu', 'fi', 'da', 'no', 'hr']﻿

LANGS = {﻿
    'tr': (u'T\u00fcrk\u00e7e', (﻿
        u'OYNA', u'D\u0130L', u'\u0130lk {n} gol\u00fc atan kazan\u0131r',﻿
        u'ZORLUK SE\u00c7', u'KOLAY', u'ORTA', u'ZOR', u'GER\u0130',﻿
        u'SEN', u'BOT', u'GOL!', u'KAZANDIN!', u'KAYBETT\u0130N',﻿
        u'TEKRAR', u'MEN\u00dc', u'BA\u015eLA!', u'DEVAM')),﻿
    'en': (u'English', (﻿
        u'PLAY', u'LANGUAGE', u'First to {n} goals wins',﻿
        u'SELECT DIFFICULTY', u'EASY', u'MEDIUM', u'HARD', u'BACK',﻿
        u'YOU', u'BOT', u'GOAL!', u'YOU WIN!', u'YOU LOSE', u'REMATCH',﻿
        u'MENU', u'GO!', u'RESUME')),﻿
    'de': (u'Deutsch', (﻿
        u'SPIELEN', u'SPRACHE', u'Wer zuerst {n} Tore erzielt, gewinnt',﻿
        u'SCHWIERIGKEIT', u'LEICHT', u'MITTEL', u'SCHWER', u'ZUR\u00dcCK',﻿
        u'DU', u'BOT', u'TOR!', u'GEWONNEN!', u'VERLOREN', u'NOCHMAL',﻿
        u'MEN\u00dc', u'LOS!', u'WEITER')),﻿
    'fr': (u'Fran\u00e7ais', (﻿
        u'JOUER', u'LANGUE', u'Premier \u00e0 {n} buts gagne',﻿
        u'DIFFICULT\u00c9', u'FACILE', u'MOYEN', u'DIFFICILE', u'RETOUR',﻿
        u'TOI', u'BOT', u'BUT !', u'VICTOIRE !', u'D\u00c9FAITE',﻿
        u'REJOUER', u'MENU', u'GO !', u'REPRENDRE')),﻿
    'es': (u'Espa\u00f1ol', (﻿
        u'JUGAR', u'IDIOMA', u'Gana el primero en marcar {n} goles',﻿
        u'DIFICULTAD', u'F\u00c1CIL', u'MEDIO', u'DIF\u00cdCIL', u'ATR\u00c1S',﻿
        u'T\u00da', u'BOT', u'\u00a1GOL!', u'\u00a1GANASTE!', u'PERDISTE',﻿
        u'REVANCHA', u'MEN\u00da', u'\u00a1YA!', u'CONTINUAR')),﻿
    'it': (u'Italiano', (﻿
        u'GIOCA', u'LINGUA', u'Vince chi segna {n} gol per primo',﻿
        u'DIFFICOLT\u00c0', u'FACILE', u'MEDIO', u'DIFFICILE', u'INDIETRO',﻿
        u'TU', u'BOT', u'GOL!', u'HAI VINTO!', u'HAI PERSO', u'RIVINCITA',﻿
        u'MENU', u'VIA!', u'RIPRENDI')),﻿
    'pt': (u'Portugu\u00eas', (﻿
        u'JOGAR', u'IDIOMA', u'Vence quem fizer {n} gols primeiro',﻿
        u'DIFICULDADE', u'F\u00c1CIL', u'M\u00c9DIO', u'DIF\u00cdCIL', u'VOLTAR',﻿
        u'VOC\u00ca', u'BOT', u'GOL!', u'VOC\u00ca VENCEU!', u'VOC\u00ca PERDEU',﻿
        u'REVANCHE', u'MENU', u'VAI!', u'CONTINUAR')),﻿
    'nl': (u'Nederlands', (﻿
        u'SPELEN', u'TAAL', u'Wie het eerst {n} goals scoort, wint',﻿
        u'MOEILIJKHEID', u'MAKKELIJK', u'GEMIDDELD', u'MOEILIJK', u'TERUG',﻿
        u'JIJ', u'BOT', u'DOELPUNT!', u'GEWONNEN!', u'VERLOREN', u'OPNIEUW',﻿
        u'MENU', u'START!', u'DOORGAAN')),﻿
    'pl': (u'Polski', (﻿
        u'GRAJ', u'J\u0118ZYK', u'Wygrywa pierwszy do {n} goli',﻿
        u'POZIOM TRUDNO\u015aCI', u'\u0141ATWY', u'\u015aREDNI', u'TRUDNY',﻿
        u'WR\u00d3\u0106', u'TY', u'BOT', u'GOL!', u'WYGRA\u0141E\u015a!',﻿
        u'PRZEGRA\u0141E\u015a', u'REWAN\u017b', u'MENU', u'START!',﻿
        u'WZN\u00d3W')),﻿
    'ru': (u'\u0420\u0443\u0441\u0441\u043a\u0438\u0439', (﻿
        u'\u0418\u0413\u0420\u0410\u0422\u042c', u'\u042f\u0417\u042b\u041a',﻿
        u'\u0418\u0433\u0440\u0430\u0435\u043c \u0434\u043e {n} \u0433\u043e\u043b\u043e\u0432',﻿
        u'\u0421\u041b\u041e\u0416\u041d\u041e\u0421\u0422\u042c',﻿
        u'\u041b\u0401\u0413\u041a\u0418\u0419', u'\u0421\u0420\u0415\u0414\u041d\u0418\u0419',﻿
        u'\u0421\u041b\u041e\u0416\u041d\u042b\u0419', u'\u041d\u0410\u0417\u0410\u0414',﻿
        u'\u0422\u042b', u'\u0411\u041e\u0422', u'\u0413\u041e\u041b!',﻿
        u'\u0422\u042b \u041f\u041e\u0411\u0415\u0414\u0418\u041b!',﻿
        u'\u0422\u042b \u041f\u0420\u041e\u0418\u0413\u0420\u0410\u041b',﻿
        u'\u0420\u0415\u0412\u0410\u041d\u0428', u'\u041c\u0415\u041d\u042e',﻿
        u'\u0421\u0422\u0410\u0420\u0422!',﻿
        u'\u041f\u0420\u041e\u0414\u041e\u041b\u0416\u0418\u0422\u042c')),﻿
    'uk': (u'\u0423\u043a\u0440\u0430\u0457\u043d\u0441\u044c\u043a\u0430', (﻿
        u'\u0413\u0420\u0410\u0422\u0418', u'\u041c\u041e\u0412\u0410',﻿
        u'\u0413\u0440\u0430\u0454\u043c\u043e \u0434\u043e {n} \u0433\u043e\u043b\u0456\u0432',﻿
        u'\u0421\u041a\u041b\u0410\u0414\u041d\u0406\u0421\u0422\u042c',﻿
        u'\u041b\u0415\u0413\u041a\u041e', u'\u0421\u0415\u0420\u0415\u0414\u041d\u042c\u041e',﻿
        u'\u0412\u0410\u0416\u041a\u041e', u'\u041d\u0410\u0417\u0410\u0414',﻿
        u'\u0422\u0418', u'\u0411\u041e\u0422', u'\u0413\u041e\u041b!',﻿
        u'\u0422\u0418 \u041f\u0415\u0420\u0415\u041c\u0406\u0413!',﻿
        u'\u0422\u0418 \u041f\u0420\u041e\u0413\u0420\u0410\u0412',﻿
        u'\u0420\u0415\u0412\u0410\u041d\u0428', u'\u041c\u0415\u041d\u042e',﻿
        u'\u0421\u0422\u0410\u0420\u0422!',﻿
        u'\u041f\u0420\u041e\u0414\u041e\u0412\u0416\u0418\u0422\u0418')),﻿
    'el': (u'\u0395\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u03ac', (﻿
        u'\u03a0\u0391\u0399\u039e\u0395', u'\u0393\u039b\u03a9\u03a3\u03a3\u0391',﻿
        u'\u03a0\u03b1\u03b9\u03c7\u03bd\u03af\u03b4\u03b9 \u03bc\u03ad\u03c7\u03c1\u03b9 {n} \u03b3\u03ba\u03bf\u03bb',﻿
        u'\u0394\u03a5\u03a3\u039a\u039f\u039b\u0399\u0391',﻿
        u'\u0395\u03a5\u039a\u039f\u039b\u039f', u'\u039c\u0395\u03a4\u03a1\u0399\u039f',﻿
        u'\u0394\u03a5\u03a3\u039a\u039f\u039b\u039f', u'\u03a0\u0399\u03a3\u03a9',﻿
        u'\u0395\u03a3\u03a5', u'\u039c\u03a0\u039f\u03a4', u'\u0393\u039a\u039f\u039b!',﻿
        u'\u039d\u0399\u039a\u0397\u03a3\u0395\u03a3!', u'\u0395\u03a7\u0391\u03a3\u0395\u03a3',﻿
        u'\u039e\u0391\u039d\u0391', u'\u039c\u0395\u039d\u039f\u03a5',﻿
        u'\u039e\u0395\u039a\u0399\u039d\u0391!',﻿
        u'\u03a3\u03a5\u039d\u0395\u03a7\u0395\u0399\u0391')),﻿
    'cs': (u'\u010ce\u0161tina', (﻿
        u'HR\u00c1T', u'JAZYK', u'Hraje se do {n} g\u00f3l\u016f',﻿
        u'OBT\u00cd\u017dNOST', u'LEHK\u00c1', u'ST\u0158EDN\u00cd', u'T\u011a\u017dK\u00c1',﻿
        u'ZP\u011aT', u'TY', u'BOT', u'G\u00d3L!', u'VYHR\u00c1L JSI!',﻿
        u'PROHR\u00c1L JSI', u'REVAN\u0160', u'MENU', u'START!',﻿
        u'POKRA\u010cOVAT')),﻿
    'sv': (u'Svenska', (﻿
        u'SPELA', u'SPR\u00c5K', u'F\u00f6rst till {n} m\u00e5l vinner',﻿
        u'SV\u00c5RIGHET', u'L\u00c4TT', u'MEDEL', u'SV\u00c5R', u'TILLBAKA',﻿
        u'DU', u'BOT', u'M\u00c5L!', u'DU VANN!', u'DU F\u00d6RLORADE',﻿
        u'REVANSCH', u'MENY', u'K\u00d6R!', u'FORTS\u00c4TT')),﻿
    'ro': (u'Rom\u00e2n\u0103', (﻿
        u'JOAC\u0102', u'LIMB\u0102', u'Primul la {n} goluri c\u00e2\u015ftig\u0103',﻿
        u'DIFICULTATE', u'U\u015eOR', u'MEDIU', u'GREU', u'\u00ceNAPOI',﻿
        u'TU', u'BOT', u'GOL!', u'AI C\u00ce\u015eTIGAT!', u'AI PIERDUT',﻿
        u'REVAN\u015e\u0102', u'MENIU', u'START!', u'CONTINU\u0102')),﻿
    'hu': (u'Magyar', (﻿
        u'J\u00c1T\u00c9K', u'NYELV', u'Az nyer, aki el\u0151bb l\u0151 {n} g\u00f3lt',﻿
        u'NEH\u00c9ZS\u00c9G', u'K\u00d6NNY\u0170', u'K\u00d6ZEPES', u'NEH\u00c9Z',﻿
        u'VISSZA', u'TE', u'BOT', u'G\u00d3L!', u'NYERT\u00c9L!',﻿
        u'VESZTETT\u00c9L', u'\u00daJRA', u'MEN\u00dc', u'RAJT!',﻿
        u'FOLYTAT\u00c1S')),﻿
    'fi': (u'Suomi', (﻿
        u'PELAA', u'KIELI', u'Ensin {n} maalia tehnyt voittaa',﻿
        u'VAIKEUSTASO', u'HELPPO', u'NORMAALI', u'VAIKEA', u'TAKAISIN',﻿
        u'SIN\u00c4', u'BOTTI', u'MAALI!', u'VOITIT!', u'H\u00c4VISIT',﻿
        u'UUSINTA', u'VALIKKO', u'ALOITA!', u'JATKA')),﻿
    'da': (u'Dansk', (﻿
        u'SPIL', u'SPROG', u'F\u00f8rst til {n} m\u00e5l vinder',﻿
        u'SV\u00c6RHEDSGRAD', u'LET', u'MEDIUM', u'SV\u00c6R', u'TILBAGE',﻿
        u'DU', u'BOT', u'M\u00c5L!', u'DU VANDT!', u'DU TABTE',﻿
        u'REVANCHE', u'MENU', u'K\u00d8R!', u'FORTS\u00c6T')),﻿
    'no': (u'Norsk', (﻿
        u'SPILL', u'SPR\u00c5K', u'F\u00f8rst til {n} m\u00e5l vinner',﻿
        u'VANSKELIGHETSGRAD', u'LETT', u'MIDDELS', u'VANSKELIG',﻿
        u'TILBAKE', u'DU', u'BOT', u'M\u00c5L!', u'DU VANT!', u'DU TAPTE',﻿
        u'REVANSJ', u'MENY', u'KJ\u00d8R!', u'FORTSETT')),﻿
    'hr': (u'Hrvatski', (﻿
        u'IGRAJ', u'JEZIK', u'Pobje\u0111uje prvi do {n} golova',﻿
        u'TE\u017dINA', u'LAKO', u'SREDNJE', u'TE\u0160KO', u'NAZAD',﻿
        u'TI', u'BOT', u'GOL!', u'POBIJEDIO SI!', u'IZGUBIO SI',﻿
        u'REVAN\u0160', u'IZBORNIK', u'KRENI!', u'NASTAVI')),﻿
}﻿


def up(s, code):﻿
    """Dile uygun buyuk harf (Turkce i/I ve Yunanca aksan ozel durum)."""﻿
    if code == 'tr':﻿
        s = s.replace(u'i', u'\u0130').replace(u'\u0131', u'I')﻿
    elif code == 'el':﻿
        s = unicodedata.normalize('NFC', u''.join(﻿
            c for c in unicodedata.normalize('NFD', s)﻿
            if unicodedata.category(c) != 'Mn'))﻿
    return s.upper()﻿


T = {}﻿
CUR = 'en'﻿


def set_lang(code):﻿
    global T, CUR﻿
    CUR = code﻿
    vals = LANGS[code][1]﻿
    nt = {}﻿
    for k, v in zip(KEYS, vals):﻿
        nt[k] = up(v.replace(u'{n}', str(WIN_SCORE)), code)﻿
    T = nt﻿


def tr(key):﻿
    return T[key]﻿


LANG_WORDS = [up(LANGS[c][1][1], c) for c in LANG_ORDER]﻿


# --------------------------------------------------------------------------﻿
#  Yardimcilar﻿
# --------------------------------------------------------------------------﻿
def clamp(v, lo, hi):﻿
    return lo if v < lo else hi if v hi else v﻿


def shade(c, k):﻿
    return (min(255, max(0, int(c[0] * k))),﻿
            min(255, max(0, int(c[1] * k))),﻿
            min(255, max(0, int(c[2] * k))))﻿


def hsv(h, s=0.7, v=1.0):﻿
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)﻿
    return (int(r * 255), int(g * 255), int(b * 255))﻿


def ease_out_cubic(x):﻿
    return 1 - (1 - x) ** 3﻿


def ease_out_back(x, c=1.70158):﻿
    x -= 1﻿
    return 1 + (c + 1) * x ** 3 + c * x * x﻿


def ease_out_bounce(x):﻿
    n1, d1 = 7.5625, 2.75﻿
    if x < 1 / d1:﻿
        return n1 * x * x﻿
    elif x < 2 / d1:﻿
        x -= 1.5 / d1﻿
        return n1 * x * x + 0.75﻿
    elif x < 2.5 / d1:﻿
        x -= 2.25 / d1﻿
        return n1 * x * x + 0.9375﻿
    x -= 2.625 / d1﻿
    return n1 * x * x + 0.984375﻿


def vgradient(size, top, bot):﻿
    surf = pygame.Surface(size)﻿
    w, h = size﻿
    for y in range(h):﻿
        k = y / float(max(1, h - 1))﻿
        c = (int(top[0] + (bot[0] - top[0]) * k),﻿
             int(top[1] + (bot[1] - top[1]) * k),﻿
             int(top[2] + (bot[2] - top[2]) * k))﻿
        pygame.draw.line(surf, c, (0, y), (w, y))﻿
    return surf﻿


# --- parlama (glow) sprite'lari, toplamali karisim ile cizilir ---﻿
# Yaricap 6'nin, siddet 0.25'in katlarina yuvarlanir -az sayida sprite,﻿
# onbellek hic bosaltilmaz (kasmayi onler).﻿
_glow = {}﻿


def glow(r, color, iq):﻿
    r = int((r + 5) // 6 * 6)﻿
    key = (r, color, iq)﻿
    g = _glow.get(key)﻿
    if g is None:﻿
        if len(_glow) 600:﻿
            _glow.clear()﻿
        inten = iq / 4.0﻿
        g = pygame.Surface((r * 2, r * 2))﻿
        g.fill((0, 0, 0))﻿
        for i in range(r, 0, -3):﻿
            k = (1 - i / float(r)) ** 2 * inten﻿
            pygame.draw.circle(g, shade(color, k), (r, r), i)﻿
        _glow[key] = g﻿
    return g﻿


def blit_glow(surf, pos, r, color, intensity=1.0):﻿
    iq = int(round(intensity * 4))﻿
    if iq <= 0:﻿
        return﻿
    if iq 4:﻿
        iq = 4﻿
    g = glow(r, color, iq)﻿
    rr = g.get_width() // 2﻿
    surf.blit(g, (int(pos[0]) - rr, int(pos[1]) - rr),﻿
              special_flags=pygame.BLEND_RGB_ADD)﻿


# --- yazi ---﻿
_fonts = {}﻿
_tcache = {}﻿
_safe = {}﻿
_fit = {}﻿


def get_font(sz):﻿
    f = _fonts.get(sz)﻿
    if f is None:﻿
        f = pygame.font.Font(None, sz)﻿
        _fonts[sz] = f﻿
    return f﻿


def safe_text(txt):﻿
    """Fontta olmayan harfleri (varsa) en yakin ASCII harfe cevirir."""﻿
    s = _safe.get(txt)﻿
    if s is None:﻿
        f = get_font(40)﻿
        out = []﻿
        for ch in txt:﻿
            if ord(ch) < 128:﻿
                out.append(ch)﻿
                continue﻿
            ok = True﻿
            try:﻿
                m = f.metrics(ch)﻿
                ok = bool(m) and m[0] is not None﻿
            except Exception:﻿
                ok = True﻿
            if ok:﻿
                out.append(ch)﻿
            else:﻿
                base = unicodedata.normalize('NFD', ch)[:1]﻿
                out.append(base if (base and ord(base) < 128) else ch)﻿
        s = u''.join(out)﻿
        _safe[txt] = s﻿
    return s﻿


def fit_size(txt, size, maxw):﻿
    key = (txt, size, maxw)﻿
    v = _fit.get(key)﻿
    if v is None:﻿
        s = size﻿
        st = safe_text(txt)﻿
        while s 16 and get_font(s).size(st)[0] maxw:﻿
            s -= 2﻿
        v = s﻿
        _fit[key] = v﻿
    return v﻿


def text_surface(txt, size, color, shadow=True):﻿
    key = (txt, size, color, shadow)﻿
    s = _tcache.get(key)﻿
    if s is None:﻿
        if len(_tcache) 600:﻿
            _tcache.clear()﻿
        f = get_font(size)﻿
        st = safe_text(txt)﻿
        base = f.render(st, True, color)﻿
        if shadow:﻿
            sh = f.render(st, True, shade(color, 0.22))﻿
            w, h = base.get_size()﻿
            s = pygame.Surface((w + 6, h + 6), pygame.SRCALPHA)﻿
            s.blit(sh, (4, 5))﻿
            s.blit(base, (0, 0))﻿
        else:﻿
            s = base﻿
        _tcache[key] = s﻿
    return s﻿


def draw_text(surf, txt, size, color, pos, anchor='center',﻿
              scale=1.0, alpha=255, shadow=True):﻿
    s = text_surface(txt, size, color, shadow)﻿
    if abs(scale - 1.0) 0.01:﻿
        s = pygame.transform.smoothscale(﻿
            s, (max(1, int(s.get_width() * scale)),﻿
                max(1, int(s.get_height() * scale))))﻿
        if alpha < 255:﻿
            s.set_alpha(alpha)﻿
    elif alpha < 255:﻿
        s.set_alpha(alpha)﻿
    r = s.get_rect()﻿
    setattr(r, anchor, (int(pos[0]), int(pos[1])))﻿
    surf.blit(s, r)﻿
    if alpha < 255 and abs(scale - 1.0) <= 0.01:﻿
        s.set_alpha(255)﻿
    return r﻿


# --------------------------------------------------------------------------﻿
#  Ses (kodla uretilen basit sentezler; mixer yoksa sessiz calisir)﻿
# --------------------------------------------------------------------------﻿
RATE = 22050﻿


def mk_sound(notes, vol=0.5, decay=4.0, wave='sine'):﻿
    a = array.array('h')﻿
    for f, d, sw in notes:﻿
        n = int(RATE * d)﻿
        for i in range(n):﻿
            t = i / float(RATE)﻿
            v = math.sin(2 * math.pi * (f * t + 0.5 * sw * t * t))﻿
            if wave == 'square':﻿
                v = 0.6 if v = 0 else -0.6﻿
            env = math.exp(-decay * i / float(n)) * min(1.0, i / 80.0)﻿
            a.append(int(32767 * vol * v * env))﻿
    return pygame.mixer.Sound(buffer=a.tobytes())﻿


class Sfx:﻿
    def __init__(self):﻿
        self.on = True﻿
        self.snd = {}﻿
        if not SOUND_OK:﻿
            return﻿
        try:﻿
            self.snd['hit'] = mk_sound([(520, .09, -1500)], .75, 5)﻿
            self.snd['wall'] = mk_sound([(260, .07, -400)], .5, 5)﻿
            self.snd['click'] = mk_sound([(900, .05, 600)], .4, 4, 'square')﻿
            self.snd['tick'] = mk_sound([(620, .09, 0)], .5, 3)﻿
            self.snd['go'] = mk_sound([(1000, .22, 600)], .5, 3)﻿
            self.snd['goal'] = mk_sound(﻿
                [(523, .1, 0), (659, .1, 0), (784, .1, 0), (1047, .28, 0)],﻿
                .5, 2.5)﻿
            self.snd['lose'] = mk_sound(﻿
                [(392, .16, 0), (330, .16, 0), (262, .4, -60)], .5, 2, 'square')﻿
            self.snd['win'] = mk_sound(﻿
                [(523, .1, 0), (659, .1, 0), (784, .1, 0), (1047, .1, 0),﻿
                 (784, .1, 0), (1047, .4, 0)], .5, 2)﻿
        except Exception:﻿
            self.snd = {}﻿

    def play(self, name, vol=1.0):﻿
        if self.on and name in self.snd:﻿
            try:﻿
                s = self.snd[name]﻿
                s.set_volume(clamp(vol, 0.05, 1.0))﻿
                s.play()﻿
            except Exception:﻿
                pass﻿


# --------------------------------------------------------------------------﻿
#  Parcaciklar﻿
# --------------------------------------------------------------------------﻿
class Particles:﻿
    def __init__(self):﻿
        self.p = []﻿

    def burst(self, x, y, color, n=24, speed=320, life=0.7, size=5,﻿
              grav=0.0, drag=1.6, spread=(0.0, 6.2832)):﻿
        if len(self.p) 220:﻿
            return﻿
        for _ in range(n):﻿
            a = random.uniform(spread[0], spread[1])﻿
            v = random.uniform(0.25, 1.0) * speed﻿
            lf = life * random.uniform(0.6, 1.0)﻿
            self.p.append([x, y, math.cos(a) * v, math.sin(a) * v, lf, lf,﻿
                           size * random.uniform(0.6, 1.2), color, grav, drag])﻿

    def update(self, dt):﻿
        out = []﻿
        for p in self.p:﻿
            p[4] -= dt﻿
            if p[4] <= 0:﻿
                continue﻿
            k = max(0.0, 1 - p[9] * dt)﻿
            p[2] *= k﻿
            p[3] = p[3] * k + p[8] * dt﻿
            p[0] += p[2] * dt﻿
            p[1] += p[3] * dt﻿
