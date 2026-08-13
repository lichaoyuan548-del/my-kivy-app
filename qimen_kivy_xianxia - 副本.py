# -*- coding: utf-8 -*-
"""
奇门遁甲排盘 - Kivy 手机版 + 玄幻特效
【计算逻辑100%保留】修复：宫位弹窗点击闪退 + Spinner中文显示
"""
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.core.text import Label as CoreLabel
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line, Ellipse, Triangle, PushMatrix, PopMatrix, Rotate, InstructionGroup
from kivy.graphics.texture import Texture
from kivy.animation import Animation
from kivy.uix.floatlayout import FloatLayout
from kivy.properties import NumericProperty

from lunar_python import Solar, Lunar
from lunar_python.util import ShouXingUtil
import math
import os
import random
from datetime import datetime, timedelta, date

try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    HAS_PYGAME = True
except Exception:
    HAS_PYGAME = False

# ===================== 背景图片接入（内嵌 base64，纯追加）=====================
try:
    import qimen_bg_layer as _bg_layer
    HAS_BG_LAYER = True
except Exception:
    _bg_layer = None
    HAS_BG_LAYER = False

# ---------- 中文字体 ----------
_CN_FONT = "CNFont"
_font_candidates = [
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
]
_font_path = None
for _p in _font_candidates:
    if os.path.exists(_p):
        _font_path = _p
        break
if _font_path:
    try:
        LabelBase.register(name=_CN_FONT, fn_regular=_font_path)
    except Exception:
        _CN_FONT = "Roboto"
else:
    _CN_FONT = "Roboto"

# ===================== 核心计算（完全不变）=====================
def ji_gong(gong):
    return 2 if gong == 5 else gong

JIEQI_HOLIST = [
    {"name":"冬至","huangjing":270,"hou":["蚯蚓结","麋角解","水泉动"]},
    {"name":"小寒","huangjing":285,"hou":["雁北乡","鹊始巢","雉始雊"]},
    {"name":"大寒","huangjing":300,"hou":["鸡始乳","征鸟厉疾","水泽腹坚"]},
    {"name":"立春","huangjing":315,"hou":["东风解冻","蛰虫始振","鱼陟负冰"]},
    {"name":"雨水","huangjing":330,"hou":["獭祭鱼","鸿雁来","草木萌动"]},
    {"name":"惊蛰","huangjing":345,"hou":["桃始华","仓庚鸣","鹰化为鸠"]},
    {"name":"春分","huangjing":0,"hou":["玄鸟至","雷乃发声","始电"]},
    {"name":"清明","huangjing":15,"hou":["桐始华","田鼠化为鴽","虹始见"]},
    {"name":"谷雨","huangjing":30,"hou":["萍始生","鸣鸠拂其羽","戴胜降于桑"]},
    {"name":"立夏","huangjing":45,"hou":["蝼蝈鸣","蚯蚓出","王瓜生"]},
    {"name":"小满","huangjing":60,"hou":["苦菜秀","靡草死","麦秋至"]},
    {"name":"芒种","huangjing":75,"hou":["螳螂生","鵙始鸣","反舌无声"]},
    {"name":"夏至","huangjing":90,"hou":["鹿角解","蜩始鸣","半夏生"]},
    {"name":"小暑","huangjing":105,"hou":["温风至","蟋蟀居宇","鹰始鸷"]},
    {"name":"大暑","huangjing":120,"hou":["腐草为萤","土润溽暑","大雨时行"]},
    {"name":"立秋","huangjing":135,"hou":["凉风至","白露降","寒蝉鸣"]},
    {"name":"处暑","huangjing":150,"hou":["鹰乃祭鸟","天地始肃","禾乃登"]},
    {"name":"白露","huangjing":165,"hou":["鸿雁来","玄鸟归","群鸟养羞"]},
    {"name":"秋分","huangjing":180,"hou":["雷始收声","蛰虫坯户","水始涸"]},
    {"name":"寒露","huangjing":195,"hou":["鸿雁来宾","雀入大水为蛤","菊有黄华"]},
    {"name":"霜降","huangjing":210,"hou":["豺乃祭兽","草木黄落","蛰虫咸俯"]},
    {"name":"立冬","huangjing":225,"hou":["水始冰","地始冻","雉入大水为蜃"]},
    {"name":"小雪","huangjing":240,"hou":["虹藏不见","天气上升地气下降","闭塞而成冬"]},
    {"name":"大雪","huangjing":255,"hou":["鹖鴠不鸣","虎始交","荔挺出"]},
]

PI_GUA_ASTRONOMY = [
    {"gua":"复卦 ☷☷☷☷☷☳","start_jd_hj":270,"end_jd_hj":300,"desc":"冬至～大寒"},
    {"gua":"临卦 ☷☷☷☷☳☳","start_jd_hj":300,"end_jd_hj":330,"desc":"大寒～雨水"},
    {"gua":"泰卦 ☷☷☷☳☳☳","start_jd_hj":330,"end_jd_hj":0,"desc":"雨水～春分"},
    {"gua":"大壮卦 ☷☷☳☳☳☳","start_jd_hj":0,"end_jd_hj":30,"desc":"春分～谷雨"},
    {"gua":"夬卦 ☷☳☳☳☳☳","start_jd_hj":30,"end_jd_hj":60,"desc":"谷雨～小满"},
    {"gua":"乾卦 ☳☳☳☳☳☳","start_jd_hj":60,"end_jd_hj":90,"desc":"小满～夏至"},
    {"gua":"姤卦 ☳☷☷☷☷☷","start_jd_hj":90,"end_jd_hj":120,"desc":"夏至～大暑"},
    {"gua":"遁卦 ☳☳☷☷☷☷","start_jd_hj":120,"end_jd_hj":150,"desc":"大暑～处暑"},
    {"gua":"否卦 ☳☳☳☷☷☷","start_jd_hj":150,"end_jd_hj":180,"desc":"处暑～秋分"},
    {"gua":"观卦 ☳☳☳☳☷☷","start_jd_hj":180,"end_jd_hj":210,"desc":"秋分～霜降"},
    {"gua":"剥卦 ☳☳☳☳☳☷","start_jd_hj":210,"end_jd_hj":240,"desc":"霜降～小雪"},
    {"gua":"坤卦 ☷☷☷☷☷☷","start_jd_hj":240,"end_jd_hj":270,"desc":"小雪～冬至"},
]

YAO_SEQ = ["初爻","二爻","三爻","四爻","五爻","上爻"]
current_hou_data = {"jieqi_name":"","hou_name":"","hou_rank":"","jieqi_hj":0,"hou_start_hj":0,"hou_end_hj":0,"pi_gua":"","yao_pos":"","true_jd":0}

# ===================== 七十二候增强数据（新增，不影响原有计算）=====================
HOU_DETAILS = {
    "冬至":  [("蚯蚓结","水","阴"),("麋角解","火","阳"),("水泉动","水","阳")],
    "小寒":  [("雁北乡","木","阳"),("鹊始巢","火","阳"),("雉始雊","火","阴")],
    "大寒":  [("鸡始乳","金","阴"),("征鸟厉疾","金","阳"),("水泽腹坚","水","阴")],
    "立春":  [("东风解冻","木","阳"),("蛰虫始振","土","阴"),("鱼陟负冰","水","阳")],
    "雨水":  [("獭祭鱼","水","阴"),("鸿雁来","木","阳"),("草木萌动","木","阳")],
    "惊蛰":  [("桃始华","木","阳"),("仓庚鸣","火","阳"),("鹰化为鸠","木","阴")],
    "春分":  [("玄鸟至","水","阴"),("雷乃发声","火","阳"),("始电","火","阳")],
    "清明":  [("桐始华","木","阳"),("田鼠化为鴽","火","阴"),("虹始见","火","阴")],
    "谷雨":  [("萍始生","水","阴"),("鸣鸠拂其羽","水","阴"),("戴胜降于桑","火","阳")],
    "立夏":  [("蝼蝈鸣","火","阳"),("蚯蚓出","土","阴"),("王瓜生","土","阴")],
    "小满":  [("苦菜秀","木","阴"),("靡草死","木","阴"),("麦秋至","金","阳")],
    "芒种":  [("螳螂生","火","阳"),("鵙始鸣","金","阳"),("反舌无声","木","阴")],
    "夏至":  [("鹿角解","火","阴"),("蜩始鸣","火","阳"),("半夏生","火","阴")],
    "小暑":  [("温风至","火","阳"),("蟋蟀居宇","火","阴"),("鹰始鸷","金","阳")],
    "大暑":  [("腐草为萤","火","阴"),("土润溽暑","土","阴"),("大雨时行","水","阳")],
    "立秋":  [("凉风至","金","阴"),("白露降","金","阴"),("寒蝉鸣","金","阴")],
    "处暑":  [("鹰乃祭鸟","金","阳"),("天地始肃","金","阴"),("禾乃登","土","阳")],
    "白露":  [("鸿雁来","木","阳"),("玄鸟归","水","阴"),("群鸟养羞","金","阴")],
    "秋分":  [("雷始收声","火","阴"),("蛰虫坯户","土","阴"),("水始涸","水","阴")],
    "寒露":  [("鸿雁来宾","木","阳"),("雀入大水为蛤","水","阴"),("菊有黄华","土","阴")],
    "霜降":  [("豺乃祭兽","金","阳"),("草木黄落","木","阴"),("蛰虫咸俯","土","阴")],
    "立冬":  [("水始冰","水","阴"),("地始冻","土","阴"),("雉入大水为蜃","水","阴")],
    "小雪":  [("虹藏不见","火","阴"),("天气上升地气下降","金","阴"),("闭塞而成冬","水","阴")],
    "大雪":  [("鹖鴠不鸣","水","阴"),("虎始交","金","阳"),("荔挺出","木","阳")],
}

PIGUA_ENHANCED = {
    "复卦": {"symbol":"复","wuxing":"土","yao_type":["阴","阴","阴","阴","阴","阳"],"nature":"一阳来复","meaning":"冬至阳生，万物复苏"},
    "临卦": {"symbol":"临","wuxing":"土","yao_type":["阴","阴","阴","阴","阳","阳"],"nature":"阳气渐长","meaning":"二阳浸长，临民施教"},
    "泰卦": {"symbol":"泰","wuxing":"土","yao_type":["阴","阴","阴","阳","阳","阳"],"nature":"天地交泰","meaning":"三阳开泰，万物通达"},
    "大壮卦": {"symbol":"大壮","wuxing":"金","yao_type":["阴","阴","阳","阳","阳","阳"],"nature":"阳气壮盛","meaning":"四阳壮长，雷在天上"},
    "夬卦": {"symbol":"夬","wuxing":"金","yao_type":["阴","阳","阳","阳","阳","阳"],"nature":"阳极将变","meaning":"五阳决阴，刚决柔"},
    "乾卦": {"symbol":"乾","wuxing":"金","yao_type":["阳","阳","阳","阳","阳","阳"],"nature":"纯阳至健","meaning":"六阳纯全，天行健"},
    "姤卦": {"symbol":"姤","wuxing":"火","yao_type":["阳","阴","阴","阴","阴","阴"],"nature":"一阴初遇","meaning":"夏至阴生，柔遇刚"},
    "遁卦": {"symbol":"遁","wuxing":"火","yao_type":["阳","阳","阴","阴","阴","阴"],"nature":"阳退阴进","meaning":"二阴渐长，君子退避"},
    "否卦": {"symbol":"否","wuxing":"火","yao_type":["阳","阳","阳","阴","阴","阴"],"nature":"天地不交","meaning":"三阴否塞，万物不通"},
    "观卦": {"symbol":"观","wuxing":"木","yao_type":["阳","阳","阳","阳","阴","阴"],"nature":"阴气观示","meaning":"四阴在下，风行地上"},
    "剥卦": {"symbol":"剥","wuxing":"木","yao_type":["阳","阳","阳","阳","阳","阴"],"nature":"阳气剥落","meaning":"五阴剥阳，山附于地"},
    "坤卦": {"symbol":"坤","wuxing":"土","yao_type":["阴","阴","阴","阴","阴","阴"],"nature":"纯阴至顺","meaning":"六阴纯全，地势坤"},
}

_HOU_LOOKUP_TABLE = None
_PIGUA_LOOKUP_TABLE = None

def _precompute_hou_lookup():
    global _HOU_LOOKUP_TABLE
    if _HOU_LOOKUP_TABLE is not None:
        return
    _HOU_LOOKUP_TABLE = {}
    for jq in JIEQI_HOLIST:
        name = jq["name"]
        base_hj = jq["huangjing"]
        details = HOU_DETAILS.get(name, [])
        for i, hou_name in enumerate(jq["hou"]):
            s_hj = base_hj + i * 5
            e_hj = s_hj + 5
            wuxing = details[i][1] if i < len(details) else ""
            yy = details[i][2] if i < len(details) else ""
            _HOU_LOOKUP_TABLE[hou_name] = {
                "jieqi": name, "rank": ["初候","次候","末候"][i],
                "start_hj": s_hj, "end_hj": e_hj,
                "wuxing": wuxing, "yinyang": yy, "index": i
            }

def _precompute_pigua_lookup():
    global _PIGUA_LOOKUP_TABLE
    if _PIGUA_LOOKUP_TABLE is not None:
        return
    _PIGUA_LOOKUP_TABLE = {}
    for pig in PI_GUA_ASTRONOMY:
        raw_name = pig["gua"].split(" ")[0]
        short = raw_name.replace("卦","")
        enhanced = PIGUA_ENHANCED.get(raw_name, PIGUA_ENHANCED.get(short, {}))
        s, e = pig["start_jd_hj"], pig["end_jd_hj"]
        _PIGUA_LOOKUP_TABLE[(s, e)] = {
            "full_name": pig["gua"], "short_name": short,
            "desc": pig["desc"],
            "wuxing": enhanced.get("wuxing",""), "yao_type": enhanced.get("yao_type",[]),
            "nature": enhanced.get("nature",""), "meaning": enhanced.get("meaning",""),
            "start_hj": s, "end_hj": e
        }

def _match_pigua(hou_start_hj):
    _precompute_pigua_lookup()
    for (s, e), info in _PIGUA_LOOKUP_TABLE.items():
        if s > e:
            if hou_start_hj >= s or hou_start_hj < e:
                return info
        else:
            if s <= hou_start_hj < e:
                return info
    return None

def calc_hou_progress_in_jieqi(solar_true, jieqi_name):
    _precompute_hou_lookup()
    lunar = solar_true.getLunar()
    jq_table = lunar.getJieQiTable()
    jq_list_all = lunar.getJieQiList()
    jd_now = solar_true.getJulianDay()
    jq_start_jd = jq_end_jd = None
    found_idx = -1
    for idx, name in enumerate(jq_list_all):
        if name == jieqi_name:
            jq_start_jd = jq_table[name].getJulianDay()
            found_idx = idx
            break
    if found_idx < 0:
        return 0.0, ""
    if found_idx + 1 < len(jq_list_all):
        jq_end_jd = jq_table[jq_list_all[found_idx+1]].getJulianDay()
    else:
        next_solar = Solar.fromYmd(solar_true.getYear()+1, 1, 1)
        next_lunar = next_solar.getLunar()
        jq_end_jd = next_lunar.getJieQiTable()[next_lunar.getJieQiList()[0]].getJulianDay()
    total_jd = max(jq_end_jd - jq_start_jd, 0.0001)
    progress = (jd_now - jq_start_jd) / total_jd
    progress = max(0.0, min(1.0, progress))
    jq_info = next((j for j in JIEQI_HOLIST if j["name"] == jieqi_name), None)
    if not jq_info:
        return progress, ""
    hou_list = jq_info["hou"]
    if progress < 1/3:
        return progress, f"{hou_list[0]}（初候）{progress*100:.1f}%"
    elif progress < 2/3:
        return progress, f"{hou_list[1]}（次候）{progress*100:.1f}%"
    else:
        return progress, f"{hou_list[2]}（末候）{progress*100:.1f}%"

def get_gua_symbol_lines(yao_type):
    return ["⚊" if y == "阳" else "⚋" for y in reversed(yao_type)]

def format_hou_wuxing(wuxing):
    colors = {"金":"白","木":"绿","水":"蓝","火":"红","土":"黄"}
    return colors.get(wuxing, "")

GONG_SHEN_SHA = {
    1: {"gong_name": "坎一宫", "si_zhu_shensha": ["天乙贵人、文昌、学堂、词馆", "羊刃(子)、劫煞、灾煞、咸池", "将星、华盖、天医、太极贵人"]},
    2: {"gong_name": "坤二宫", "si_zhu_shensha": ["天乙贵人、福星贵人、天德贵人", "寡宿、孤辰、绞煞、卷舌", "驿马、天喜、红鸾、地网"]},
    3: {"gong_name": "震三宫", "si_zhu_shensha": ["文昌、魁罡、词馆、学堂", "羊刃(卯)、桃花、咸池、大耗", "天赦、三奇贵人、华盖"]},
    4: {"gong_name": "巽四宫", "si_zhu_shensha": ["天乙贵人、天德、月德贵人", "孤辰、寡宿、亡神、劫煞", "驿马、红鸾、天喜、太极贵人"]},
    5: {"gong_name": "中五宫(寄坤二)", "si_zhu_shensha": ["天厨贵人、福星贵人、太极贵人", "勾绞、飞廉、大耗、小耗", "华盖、将星、天医、国印贵人"]},
    6: {"gong_name": "乾六宫", "si_zhu_shensha": ["天乙贵人、国印贵人、词馆", "劫煞、灾煞、亡神、白虎", "将星、华盖、学堂、天喜"]},
    7: {"gong_name": "兑七宫", "si_zhu_shensha": ["天乙贵人、文昌、学堂", "羊刃(酉)、咸池、桃花、大耗", "魁罡、天赦、福星贵人"]},
    8: {"gong_name": "艮八宫", "si_zhu_shensha": ["天乙贵人、太极贵人、国印", "孤辰、寡宿、卷舌、绞煞", "驿马、华盖、天医、福星贵人"]},
    9: {"gong_name": "离九宫", "si_zhu_shensha": ["天乙贵人、文昌、学堂、词馆", "羊刃(午)、咸池、桃花、劫煞", "将星、天赦、三奇贵人、天喜"]}
}

BAGUA_YINYANG = {1:"阴",2:"阴",3:"阳",4:"阳",5:"中性",6:"阳",7:"阳",8:"阴",9:"阴"}
STAR_YINYANG = {"天蓬":"阴","天芮":"阴","天冲":"阳","天辅":"阳","天英":"阴","天任":"阳","天柱":"阴","天心":"阳"}
MEN_YINYANG = {"休门":"阴","生门":"阳","伤门":"阳","杜门":"阳","景门":"阴","死门":"阴","惊门":"阴","开门":"阳"}
TIANGONG_RULE = [
    {"segment":"冬至三节气","jieqi_list":["冬至","小寒","大寒"],"start_gong":1},
    {"segment":"立春三节气","jieqi_list":["立春","雨水","惊蛰"],"start_gong":8},
    {"segment":"春分三节气","jieqi_list":["春分","清明","谷雨"],"start_gong":3},
    {"segment":"立夏三节气","jieqi_list":["立夏","小满","芒种"],"start_gong":4},
    {"segment":"夏至三节气","jieqi_list":["夏至","小暑","大暑"],"start_gong":9},
    {"segment":"立秋三节气","jieqi_list":["立秋","处暑","白露"],"start_gong":2},
    {"segment":"秋分三节气","jieqi_list":["秋分","寒露","霜降"],"start_gong":7},
    {"segment":"立冬三节气","jieqi_list":["立冬","小雪","大雪"],"start_gong":6},
]
SHUN_ZHUAN_GONG = [1,8,3,4,9,2,7,6]
jifeng_liuqi_all_gong = {}

def get_gong_yin_yang(gong_num): return BAGUA_YINYANG.get(gong_num, "中性")
def get_star_yinyang(star_name): return STAR_YINYANG.get(star_name, "未知")
def get_men_yinyang(men_name): return MEN_YINYANG.get(men_name, "未知")

def calc_tian_gong_yinyang(jieqi_name):
    rule_item = next((r for r in TIANGONG_RULE if jieqi_name in r["jieqi_list"]), None)
    if not rule_item: return {g:"中性" for g in range(1,10)}
    pos = SHUN_ZHUAN_GONG.index(rule_item["start_gong"])
    res = {}
    for idx in range(8):
        gong = SHUN_ZHUAN_GONG[(pos + idx) % 8]
        res[gong] = BAGUA_YINYANG[gong]
    res[5] = "中性"
    return res

def get_hou_yinyang():
    h = current_hou_data.get("hou_start_hj", 0) % 360
    return "阳候" if 0 <= h < 180 else "阴候"

def calc_jifeng_liuqi(tianpan_xing, tianpan_men, jieqi_name):
    global jifeng_liuqi_all_gong
    tiangong_map = calc_tian_gong_yinyang(jieqi_name)
    hou_yin = get_hou_yinyang()
    ws_text = "阳候｜阳耀阴藏：宫中阳力彰显，阴力潜藏收敛" if hou_yin == "阳候" else "阴候｜阳衰阴盛：宫中阳力衰弱，阴力量旺盛"
    out = {}
    for g in range(1,10):
        out[g] = {
            "tianxing": get_star_yinyang(tianpan_xing.get(g,"")),
            "tianmen": get_men_yinyang(tianpan_men.get(g,"")),
            "tiangong": tiangong_map.get(g, "中性"),
            "digong": get_gong_yin_yang(g),
            "dimen": get_gong_yin_yang(g),
            "dixing": get_gong_yin_yang(g),
            "hou_yinyang": hou_yin,
            "wangshuai_rule": ws_text
        }
    jifeng_liuqi_all_gong = out

city_longitude = {
    "北京": (116.40, 39.90), "上海": (121.47, 31.23), "广州": (113.27, 23.13), "深圳": (114.07, 22.62),
    "成都": (104.07, 30.67), "重庆": (106.55, 29.56), "西安": (108.95, 34.27), "杭州": (120.15, 30.28),
    "南京": (118.78, 32.04), "武汉": (114.31, 30.59), "郑州": (113.65, 34.76), "沈阳": (123.43, 41.80),
    "长春": (125.33, 43.88), "哈尔滨": (126.63, 45.75), "天津": (117.20, 39.13), "济南": (117.00, 36.67),
    "青岛": (120.38, 36.07), "福州": (119.30, 26.08), "厦门": (118.10, 24.46), "长沙": (112.93, 28.23),
    "合肥": (117.28, 31.86), "昆明": (102.71, 25.04), "贵阳": (106.63, 26.65), "南宁": (108.32, 22.82),
    "兰州": (103.83, 36.06), "银川": (106.27, 38.48), "西宁": (101.78, 36.62), "乌鲁木齐": (87.62, 43.82),
    "石家庄": (114.48, 38.04), "太原": (112.55, 37.87), "呼和浩特": (111.75, 40.82), "海口": (110.35, 20.03),
    "三亚": (109.51, 18.25), "绵阳": (104.67, 31.47), "广元": (105.84, 32.44),
    "东京": (139.70, 35.68), "首尔": (126.98, 37.57), "新加坡": (103.82, 1.35), "曼谷": (100.50, 13.75),
    "吉隆坡": (101.68, 3.14), "河内": (105.85, 21.02), "雅加达": (106.82, -6.18), "迪拜": (55.27, 25.20),
    "伦敦": (-0.13, 51.51), "巴黎": (2.35, 48.86), "柏林": (13.41, 52.52), "罗马": (12.49, 41.90),
    "莫斯科": (37.62, 55.75), "阿姆斯特丹": (4.89, 52.37),
    "纽约": (-74.01, 40.71), "洛杉矶": (-118.24, 34.05), "芝加哥": (-87.63, 41.88),
    "多伦多": (-79.38, 43.65), "温哥华": (-123.12, 49.28), "墨西哥城": (-99.13, 19.43),
    "悉尼": (151.21, -33.87), "墨尔本": (144.96, -37.81), "奥克兰": (174.77, -36.87)
}
city_list = list(city_longitude.keys())

GAN = ["甲","乙","丙","丁","戊","己","庚","辛","壬","癸"]
ZHI = ["子","丑","寅","卯","辰","巳","午","未","申","酉","戌","亥"]
SIXTY_JIAZI = [GAN[i%10] + ZHI[i%12] for i in range(60)]
XUN_SHOU_MAP = {"甲子":"戊","甲戌":"己","甲申":"庚","甲午":"辛","甲辰":"壬","甲寅":"癸"}
YUANDAN_XING = {1:"天蓬",2:"天芮",3:"天冲",4:"天辅",6:"天心",7:"天柱",8:"天任",9:"天英"}
XING_ORDER = ["天蓬","天任","天冲","天辅","天英","天芮","天柱","天心"]
YUANDAN_MEN = {1:"休门",2:"死门",3:"伤门",4:"杜门",6:"开门",7:"惊门",8:"生门",9:"景门"}
MEN_ORDER = ["休门","生门","伤门","杜门","景门","死门","惊门","开门"]
SHEN_ORDER = ["直符","螣蛇","太阴","六合","白虎","玄武","九地","九天"]
QIYI_ORDER = ["戊","己","庚","辛","壬","癸","丁","丙","乙"]
yang_ju_table = {"冬至":[1,7,4],"小寒":[2,8,5],"大寒":[3,9,6],"立春":[8,5,2],"雨水":[9,6,3],"惊蛰":[1,7,4],"春分":[3,9,6],"清明":[4,1,7],"谷雨":[5,2,8],"立夏":[4,1,7],"小满":[5,2,8],"芒种":[6,3,9]}
yin_ju_table = {"夏至":[9,3,6],"小暑":[8,2,5],"大暑":[7,1,4],"立秋":[2,5,8],"处暑":[1,4,7],"白露":[9,3,6],"秋分":[7,1,4],"寒露":[6,9,3],"霜降":[5,8,2],"立冬":[6,9,3],"小雪":[5,8,2],"大雪":[4,7,1]}
BA_GUA_NAME = {1:"坎",2:"坤",3:"震",4:"巽",5:"中",6:"乾",7:"兑",8:"艮",9:"离"}

# ===================== 十二长生（新增，不影响原有计算）=====================
# 十二长生顺序：长生→沐浴→冠带→临官→帝旺→衰→病→死→墓→绝→胎→养
CHANGSHENG_ORDER = ["长生","沐浴","冠带","临官","帝旺","衰","病","死","墓","绝","胎","养"]

# 十天干寄生十二宫起点（长生所在地支）及顺逆：
# 阳干顺行，阴干逆行（五行长生法，戊己同丙丁寄坤艮，此处戊同丙、己同丁，为常见通行做法）
CHANGSHENG_START = {
    "甲": ("亥", True),   "乙": ("午", False),
    "丙": ("寅", True),   "丁": ("酉", False),
    "戊": ("寅", True),   "己": ("酉", False),
    "庚": ("巳", True),   "辛": ("子", False),
    "壬": ("申", True),   "癸": ("卯", False),
}

# 九宫（后天八卦）与地支的寄宫对应关系，中五宫寄坤二宫
GONG_ZHI_MAP = {
    1: ["子"], 2: ["未","申"], 3: ["卯"], 4: ["辰","巳"],
    5: ["未","申"], 6: ["戌","亥"], 7: ["酉"], 8: ["丑","寅"], 9: ["午"],
}

def get_changsheng_stage(gan, zhi):
    """根据天干、地支返回该干在此支上的十二长生阶段"""
    if gan not in CHANGSHENG_START or zhi not in ZHI:
        return ""
    start_zhi, forward = CHANGSHENG_START[gan]
    start_idx = ZHI.index(start_zhi)
    zhi_idx = ZHI.index(zhi)
    if forward:
        offset = (zhi_idx - start_idx) % 12
    else:
        offset = (start_idx - zhi_idx) % 12
    return CHANGSHENG_ORDER[offset]

def calc_gong_changsheng(gan_dict):
    """
    输入：{gong: 天干} 的映射（如 tianpan_qiyi 或 dipan_qiyi）
    输出：{gong: 十二长生描述字符串}，若该宫寄两个地支则以"/"分隔两个长生阶段
    """
    result = {}
    for gong in range(1, 10):
        gan = gan_dict.get(gong, "")
        zhi_list = GONG_ZHI_MAP.get(gong, [])
        if not gan or not zhi_list:
            result[gong] = ""
            continue
        stages = [get_changsheng_stage(gan, z) for z in zhi_list]
        result[gong] = "/".join(stages)
    return result

def get_gong_by_zhi(zhi):
    """返回寄有该地支的所有宫位号列表"""
    return [g for g, zs in GONG_ZHI_MAP.items() if zhi in zs]

# ===================== 十二值神（十二青龙，黄道黑道十二神，新增）=====================
# 以"时支"起"青龙"，顺行十二地支排列（时家十二值神法）
SHI_ZHI_SHEN_ORDER = ["青龙","明堂","天刑","朱雀","金匮","天德","白虎","玉堂","天牢","玄武","司命","勾陈"]

def calc_shi_zhi_shen(hour_zhi):
    """返回 {地支: 值神} 的完整12项字典，以时支为起点"青龙"顺排"""
    if hour_zhi not in ZHI:
        return {}
    start_idx = ZHI.index(hour_zhi)
    return {ZHI[(start_idx + i) % 12]: SHI_ZHI_SHEN_ORDER[i] for i in range(12)}

def calc_gong_shi_zhi_shen(hour_zhi):
    """按宫位输出值神（寄两地支的宫以"/"分隔两值神）"""
    zhi_shen = calc_shi_zhi_shen(hour_zhi)
    result = {}
    for gong in range(1, 10):
        zs = GONG_ZHI_MAP.get(gong, [])
        result[gong] = "/".join(zhi_shen.get(z, "") for z in zs) if zs else ""
    return result

# ===================== 天门地户（新增，固定宫位，不随时局变化）=====================
# 后天八卦方位固定：乾（戌亥）为天门，巽（辰巳）为地户
TIANMEN_DIHU_GONG = {6: "天门", 4: "地户"}

# ===================== 日计空亡（新增，以日柱所在旬计算旬空）=====================
def get_xun_head_zhi(gz):
    """输入任意干支，返回其所在旬的旬首地支（旬首必为甲）"""
    idx = SIXTY_JIAZI.index(gz)
    xun_head_gz = SIXTY_JIAZI[idx - (idx % 10)]
    return xun_head_gz[1]

def get_kongwang_zhi(gz):
    """根据干支所在旬，返回该旬对应的两个空亡地支（如日柱空亡、时柱空亡）"""
    xun_head_zhi = get_xun_head_zhi(gz)
    start_idx = ZHI.index(xun_head_zhi)
    return ZHI[(start_idx + 10) % 12], ZHI[(start_idx + 11) % 12]

# ===================== 时计马星（新增，驿马，以时支三合局定马）=====================
YIMA_MAP = {}
for _group, _ma in [(["申","子","辰"], "寅"), (["寅","午","戌"], "申"),
                     (["巳","酉","丑"], "亥"), (["亥","卯","未"], "巳")]:
    for _z in _group:
        YIMA_MAP[_z] = _ma

def get_yima_zhi(zhi):
    """输入地支（此处传入时支），返回对应驿马地支"""
    return YIMA_MAP.get(zhi, "")

# ===================== 六亲（新增，以时干为「我」，推天地盘干六亲）=====================
GAN_WUXING = {"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
WUXING_SHENG = {"木":"火","火":"土","土":"金","金":"水","水":"木"}  # 五行相生：key生value
WUXING_KE = {"木":"土","土":"水","水":"火","火":"金","金":"木"}     # 五行相克：key克value

def calc_liuqin(ref_gan, target_gan):
    """以 ref_gan（如时干）为"我"，返回 target_gan 相对于我的六亲"""
    if ref_gan not in GAN_WUXING or target_gan not in GAN_WUXING:
        return ""
    wo = GAN_WUXING[ref_gan]
    ta = GAN_WUXING[target_gan]
    if ta == wo:
        return "兄弟"
    if WUXING_SHENG.get(ta) == wo:
        return "父母"
    if WUXING_SHENG.get(wo) == ta:
        return "子孙"
    if WUXING_KE.get(wo) == ta:
        return "妻财"
    if WUXING_KE.get(ta) == wo:
        return "官鬼"
    return ""

def calc_gong_liuqin(gan_dict, ref_gan):
    """输入 {gong: 天干} 映射（天盘干或地盘干）与参照干（时干），返回 {gong: 六亲}"""
    result = {}
    for gong in range(1, 10):
        gan = gan_dict.get(gong, "")
        result[gong] = calc_liuqin(ref_gan, gan) if gan else ""
    return result

def calc_equation_of_time(dt):
    day_of_year = dt.timetuple().tm_yday
    B = math.radians((360/365)*(day_of_year-81))
    return 9.87*math.sin(2*B) - 7.53*math.cos(B) - 1.5*math.sin(B)

def calc_true_solar_datetime(std_year, std_month, std_day, std_h, std_m, std_s, lon):
    std_dt = datetime(std_year, std_month, std_day, std_h, std_m, std_s)
    lon_corr = (lon - 120.0) * 4.0
    eot = calc_equation_of_time(std_dt)
    total_corr = lon_corr + eot
    return std_dt + timedelta(minutes=total_corr), lon_corr, eot, total_corr

def get_accurate_hou_info(solar_true, jieqi_name):
    _precompute_hou_lookup()
    _precompute_pigua_lookup()
    target_jq = next(((idx, jq) for idx, jq in enumerate(JIEQI_HOLIST) if jq["name"] == jieqi_name), None)
    if not target_jq: return ("未知","未知",0,0,"未知","未知")
    jq_index, target_jq = target_jq
    base_hj = target_jq["huangjing"]
    hou_list = target_jq["hou"]
    lunar = solar_true.getLunar()
    jq_table = lunar.getJieQiTable()
    jq_list_all = lunar.getJieQiList()
    jd_now = solar_true.getJulianDay()
    jq_start_jd = jq_end_jd = None
    found_idx = -1
    for idx, name in enumerate(jq_list_all):
        if name == jieqi_name:
            jq_start_jd = jq_table[name].getJulianDay()
            found_idx = idx
            break
    if found_idx + 1 < len(jq_list_all):
        jq_end_jd = jq_table[jq_list_all[found_idx+1]].getJulianDay()
    else:
        next_year_solar = Solar.fromYmd(solar_true.getYear()+1, 1, 1)
        next_lunar = next_year_solar.getLunar()
        jq_end_jd = next_lunar.getJieQiTable()[next_lunar.getJieQiList()[0]].getJulianDay()
    progress = (jd_now - jq_start_jd) / max(jq_end_jd - jq_start_jd, 0.0001)
    progress_hj = progress * 15
    if progress_hj < 5:
        hou_index, hou_rank, hou_s_hj, hou_e_hj = 0, "初候", base_hj, base_hj+5
    elif progress_hj < 10:
        hou_index, hou_rank, hou_s_hj, hou_e_hj = 1, "次候", base_hj+5, base_hj+10
    else:
        hou_index, hou_rank, hou_s_hj, hou_e_hj = 2, "末候", base_hj+10, base_hj+15
    hou_name = hou_list[hou_index]
    if hou_e_hj >= 360:
        hou_s_hj -= 360
        hou_e_hj -= 360
    pigua_info = _match_pigua(hou_s_hj)
    pigua_name = pigua_info["full_name"] if pigua_info else "未知卦"
    yao_name = YAO_SEQ[(jq_index * 3 + hou_index) % 18 // 3]
    return hou_name, hou_rank, hou_s_hj, hou_e_hj, pigua_name, yao_name

def get_current_jieqi(solar):
    lunar = solar.getLunar()
    jq_table = lunar.getJieQiTable()
    now_jd = solar.getJulianDay()
    target = None
    for fullname, s in jq_table.items():
        if s.getJulianDay() <= now_jd:
            target = fullname.strip()
    return target

# ===================== 七十二候 / 十二辟卦 · 定气法精确推算（新增，不影响原有计算）=====================
# lunar_python 在年界附近会给节气使用英文键（如 DONG_ZHI、XIAO_HAN…），统一映射回中文
JIEQI_EN_NAME_MAP = {
    "DA_XUE": "大雪", "DONG_ZHI": "冬至", "XIAO_HAN": "小寒", "DA_HAN": "大寒",
    "LI_CHUN": "立春", "YU_SHUI": "雨水", "JING_ZHE": "惊蛰",
}

# 十二辟卦对应的月建（中气所在之月）与阴阳消长方向
PI_GUA_MONTH = {
    "复": "十一月(子月)", "临": "十二月(丑月)", "泰": "正月(寅月)", "大壮": "二月(卯月)",
    "夬": "三月(辰月)", "乾": "四月(巳月)", "姤": "五月(午月)", "遁": "六月(未月)",
    "否": "七月(申月)", "观": "八月(酉月)", "剥": "九月(戌月)", "坤": "十月(亥月)",
}
PI_GUA_XIAO_XI = {
    "复": "阳息", "临": "阳息", "泰": "阳息", "大壮": "阳息", "夬": "阳息", "乾": "阳息",
    "姤": "阴消", "遁": "阴消", "否": "阴消", "观": "阴消", "剥": "阴消", "坤": "阴消",
}


def normalize_jieqi_name(name):
    """将农历库在年界附近返回的英文节气键（DONG_ZHI 等）统一转回中文"""
    if not name:
        return name
    return JIEQI_EN_NAME_MAP.get(name.strip(), name.strip())


def calc_true_solar_longitude(solar):
    """
    计算某时刻真太阳黄经（度，春分=0°）。
    使用寿星天文历（与 lunar_python 节气表同源）的黄经算法，为「定气法」核心。
    """
    jd = solar.getJulianDay() - 1.0 / 3.0
    t = (jd - Solar.J2000) / 36525.0
    L = ShouXingUtil.saLon(t, 10) % (2.0 * math.pi)
    return L * 180.0 / math.pi


def calc_solar_by_longitude(L_deg, near_solar=None):
    """
    给定真太阳黄经（度，春分=0°），返回太阳交此黄经的时刻（北京时间显示）。
    传 near_solar 时返回其之后最近的一次交刻；否则返回 2000 年前后的一次交刻。
    """
    w = (L_deg % 360.0) * (math.pi / 180.0)
    t = ShouXingUtil.saLonT(w)
    jd0 = t * 36525.0 - ShouXingUtil.dtT(t) + ShouXingUtil.ONE_THIRD + Solar.J2000
    if near_solar is not None:
        now_jd = near_solar.getJulianDay()
        k = math.floor((now_jd - jd0) / 365.2422) + 1
        while True:
            jd = jd0 + 365.2422 * k
            for _ in range(4):
                tt = (jd - ShouXingUtil.ONE_THIRD - Solar.J2000 + ShouXingUtil.dtT((jd - Solar.J2000) / 36525.0)) / 36525.0
                L_now = ShouXingUtil.saLon(tt, 10) % (2.0 * math.pi)
                dL = (w - L_now + math.pi) % (2.0 * math.pi) - math.pi
                jd += dL / (2.0 * math.pi / 365.25)
            if jd > now_jd:
                jd0 = jd
                break
            k += 1
    return Solar.fromJulianDay(jd0)


def get_hou_pigua_by_longitude(L, jieqi_name=None):
    """
    依据真太阳黄经（定气法）一次推算出：当前节气、候（初/次/末候）及黄经区间、
    十二辟卦与当值爻（采用传统一候一爻：每卦六爻与所辖六候一一对应）。
    返回值与 get_accurate_hou_info 兼容并更完整。
    """
    _precompute_hou_lookup()
    _precompute_pigua_lookup()
    Ln = L % 360.0
    term_index = int(((Ln + 90.0) % 360.0) // 15.0) % 24
    if jieqi_name:
        jq_cn = normalize_jieqi_name(jieqi_name)
        for i, jq in enumerate(JIEQI_HOLIST):
            if jq["name"] == jq_cn:
                term_index = i
                break
    jieqi = JIEQI_HOLIST[term_index]
    base_hj = jieqi["huangjing"]
    pos = (Ln - base_hj) % 360.0
    hou_index = int(pos // 5.0)
    if hou_index > 2:
        hou_index = 2
    hou_rank = ["初候", "次候", "末候"][hou_index]
    hou_name = jieqi["hou"][hou_index]
    hou_s_hj = base_hj + hou_index * 5
    hou_e_hj = hou_s_hj + 5
    if hou_e_hj >= 360:
        hou_s_hj -= 360
        hou_e_hj -= 360
    global_hou = term_index * 3 + hou_index
    pi_index = int(((Ln - 270.0) % 360.0) // 30.0) % 12
    pigua = PI_GUA_ASTRONOMY[pi_index]
    yao_index = global_hou % 6
    return {
        "jieqi_name": jieqi["name"],
        "hou_name": hou_name, "hou_rank": hou_rank, "hou_index": hou_index,
        "hou_start_hj": hou_s_hj, "hou_end_hj": hou_e_hj,
        "pi_gua": pigua["gua"], "pi_gua_short": pigua["gua"].split(" ")[0].replace("卦", ""),
        "pi_gua_window": pigua["desc"], "pi_index": pi_index,
        "yao_pos": YAO_SEQ[yao_index], "yao_index": yao_index,
        "hou_in_gua": yao_index + 1,
        "solar_longitude": Ln,
        "term_progress": min(1.0, max(0.0, (pos % 15.0) / 15.0)),
        "hou_progress": min(1.0, max(0.0, (pos % 5.0) / 5.0)),
    }


def get_futou_info(solar):
    """拆补法定三元（依日干支符头定元）。

    规则（用户给定）：
    1. 看当日日干：甲乙丙丁戊（前五干）→ 符头干推至「甲」；己庚辛壬癸（后五干）→ 符头干推至「己」。
    2. 从当日干支在六十甲子中向前回退，找到该符头干所在的干支（即为符头日）。
    3. 按符头日地支定元：子午卯酉=上元，寅申巳亥=中元，辰戌丑未=下元。
    4. 返回 (当日干支, 符头干支, 元序号, 元名)。
    """
    day_gz = solar.getLunar().getDayInGanZhi()
    idx = SIXTY_JIAZI.index(day_gz)
    target_gan = "甲" if day_gz[0] in ("甲", "乙", "丙", "丁", "戊") else "己"
    fu_tou_gz = day_gz
    for back in range(60):
        gz = SIXTY_JIAZI[(idx - back) % 60]
        if gz[0] == target_gan:
            fu_tou_gz = gz
            break
    zhi = fu_tou_gz[1]
    if zhi in ("子", "午", "卯", "酉"):
        return day_gz, fu_tou_gz, 0, "上元"
    if zhi in ("寅", "申", "巳", "亥"):
        return day_gz, fu_tou_gz, 1, "中元"
    return day_gz, fu_tou_gz, 2, "下元"

# ===================== 置闰法定局（古法超神接气·闰奇，纯新增，不影响拆补法） =====================
_JQ_ORDER_24 = ["冬至","小寒","大寒","立春","雨水","惊蛰","春分","清明","谷雨","立夏","小满","芒种",
                "夏至","小暑","大暑","立秋","处暑","白露","秋分","寒露","霜降","立冬","小雪","大雪"]

# 二十四节气交节时太阳黄经（度，春分=0°）
_JQ_YELLOW_DEG = {
    "小寒":285,"大寒":300,"立春":315,"雨水":330,"惊蛰":345,"春分":0,"清明":15,"谷雨":30,
    "立夏":45,"小满":60,"芒种":75,"夏至":90,"小暑":105,"大暑":120,"立秋":135,"处暑":150,
    "白露":165,"秋分":180,"寒露":195,"霜降":210,"立冬":225,"小雪":240,"大雪":255,"冬至":270,
}

# 置闰法上元符头日（每十五日一遇）
_SHANGYUAN_FUTOU = ("甲子", "甲午", "己卯", "己酉")


def _next_jieqi_name(jq):
    i = _JQ_ORDER_24.index(jq) % 24
    return _JQ_ORDER_24[(i + 1) % 24]


def _jq_jiaojie_dt(jq, near_solar):
    """near 时刻最近一次交节时刻（过去或未来）。calc_solar_by_longitude 返回未来交刻，
    同一黄经角每隔一整回归年重复，比较未来与回推 365.2422 天两个候选，取距 near 更近者。"""
    fut = calc_solar_by_longitude(_JQ_YELLOW_DEG[jq], near_solar)
    prev = Solar.fromJulianDay(fut.getJulianDay() - 365.2422)
    if near_solar.getJulianDay() - prev.getJulianDay() < fut.getJulianDay() - near_solar.getJulianDay():
        return prev
    return fut


def _prev_shangyuan_futou(ref_solar):
    """ref 当日或之前的最近置闰上元符头日。返回 (Solar, 与 ref 的整天数差)。"""
    for back in range(0, 60):
        s = Solar.fromJulianDay(ref_solar.getJulianDay() - back)
        if s.getLunar().getDayInGanZhi() in _SHANGYUAN_FUTOU:
            return s, back
    return ref_solar, 0


def _prev_jieqi_name(jq):
    i = _JQ_ORDER_24.index(jq)
    return _JQ_ORDER_24[(i - 1) % 24]


def _fmt_jq_time(solar, jq):
    """solar 附近该节气最近一次交节时刻文本（当前/上一节气均应为已过时刻）。"""
    return _jq_jiaojie_dt(jq, solar).toYmdHms()


def _zr_day_num(solar):
    """以公历日期为单位的整天序号（去掉时刻），跨年/跨月正确，仅用于整天数差。"""
    return date(solar.getYear(), solar.getMonth(), solar.getDay()).toordinal()


def _jq_jiaojie_before(jq, ref_solar):
    """ref 时刻之前（含过去）最近一次交节。与 _jq_jiaojie_dt 不同：后者取距 ref 最近，
    跨年回退时二者会同时指向同一场交节，本函数保证严格向过去逐场推进。"""
    jd = _jq_jiaojie_dt(jq, ref_solar)
    if jd.getJulianDay() > ref_solar.getJulianDay():
        jd = Solar.fromJulianDay(jd.getJulianDay() - 365.2422)
    return jd


def _zr_find_anchor(solar, jq):
    """置闰锚点：自当前节气向过去找“最近的、交节气后有甲己符头的节气”，
    返回 (节气名, 该节气首符头日 Solar)。该符头日即置闰窗口链的起点。
    每个节气交节后至多 9 天内必有甲己日（60 花甲 5 天一轮），故锚点最多回溯一个节气。
    注意：参考日 ref 随回退逐场递减，否则跨年回退会反复命中同一场交节。"""
    cur = jq
    ref = solar
    for _ in range(150):
        jq_dt = _jq_jiaojie_before(cur, ref)
        # 该节气交节后（含交节日）第一个上元符头日（置闰法 15 日体系：甲子/甲午/己卯/己酉）
        _start = Solar.fromYmdHms(jq_dt.getYear(), jq_dt.getMonth(), jq_dt.getDay(), 0, 0, 0)
        _futou = None
        for _f in range(0, 16):
            s = Solar.fromJulianDay(_start.getJulianDay() + _f)
            if s.getLunar().getDayInGanZhi() in _SHANGYUAN_FUTOU:
                _futou = s
                break
        if _futou is not None:
            return cur, _futou
        ref = Solar.fromJulianDay(jq_dt.getJulianDay() - 0.01)
        cur = _prev_jieqi_name(cur)
    # 兜底：当前节气交节日 0 时
    return cur, Solar.fromYmdHms(solar.getYear(), solar.getMonth(), solar.getDay(), 0, 0, 0)


def _zr_futou_for_jq(jq, ref_jd):
    """某节气对应的上元符头日（甲子/甲午/己卯/己酉，15日一轮）。
    返回两个口径：
    - shen_s（交节前最近上元符头），d_shen = 交节整天 - 符头整天 ∈ [0,14]
      （置闰判据：d_shen>=9 触发闰奇）；
    - 最近符头（前后各 8 天取绝对值最小者）有符号 d_jieqi ∈ [-7,+7]
      （备注：>0 超神、<0 接气、=0 正授）。
    返回 (shen_s, d_shen, d_jieqi)。
    """
    jq_dt = _jq_jiaojie_dt(jq, Solar.fromJulianDay(ref_jd))
    while jq_dt.getJulianDay() - ref_jd > 180.0:
        jq_dt = Solar.fromJulianDay(jq_dt.getJulianDay() - 365.2422)
    while ref_jd - jq_dt.getJulianDay() > 180.0:
        jq_dt = Solar.fromJulianDay(jq_dt.getJulianDay() + 365.2422)
    s0 = Solar.fromYmd(jq_dt.getYear(), jq_dt.getMonth(), jq_dt.getDay())
    # 交节前最近符头（超神判据）
    shen_s, d_shen = s0, 0
    for off in range(0, 15):
        s = Solar.fromJulianDay(s0.getJulianDay() - off)
        if s.getLunar().getDayInGanZhi() in _SHANGYUAN_FUTOU:
            shen_s, d_shen = s, off
            break
    # 距交节最近符头（备注判据）
    best_s, best_d = shen_s, d_shen
    for off in range(-8, 9):
        s = Solar.fromJulianDay(s0.getJulianDay() + off)
        if s.getLunar().getDayInGanZhi() in _SHANGYUAN_FUTOU:
            if abs(off) < abs(best_d):
                best_s, best_d = s, off
            break
    return shen_s, d_shen, best_d


def calc_zhirun_eff_jieqi(solar, jq):
    """置闰法管辖节气判定。
    依据：
    - 交节时刻：交节前用上一节、交节后用本节（并输出是否处于闰奇 30 天窗口）。
    - 上元符头日 = 交节前最近一名（15日体系），d = 交节整天 - 符头整天 ∈ [0,14]。
    - 闰奇：仅芒种/大雪 且 d>=9 → 该节三元重复 30 天（L=30）。
    返回 (eff_jq, 上元符头日Solar, L, d, leap)。
    """
    jq_dt = _jq_jiaojie_dt(jq, solar)
    while jq_dt.getJulianDay() - solar.getJulianDay() > 0.0:
        jq_dt = Solar.fromJulianDay(jq_dt.getJulianDay() - 365.2422)
    ft, d_shen, d_jieqi = _zr_futou_for_jq(jq, solar.getJulianDay())
    leap = (jq in ("芒种", "大雪")) and d_shen >= 9
    L = 30.0 if leap else 15.0
    # 交节后 L 天内用本节；若还未到交节，用上一节
    passed = solar.getJulianDay() >= jq_dt.getJulianDay()
    d = d_jieqi if not leap else d_shen
    if not passed:
        prev = _prev_jieqi_name(jq)
        return prev, ft, L, d, leap
    return jq, ft, L, d, leap


def calc_zhirun_ju_info(solar, jq):
    """置闰法完整定局信息（v6 重构）。
    - eff_jq：实际用局节气（含超神提前用本节、接气顺延用上节的口径由调用方判定）。
    - 元：按当日日干支推符头（甲/己，5日一轮）定元（与拆补法同规则）。
    - leap/L/d：闰奇（芒种/大雪超神≥9 日 → 30 天）标记与超神天数，供备注。
    """
    eff_jq, f_solar, L, d, leap = calc_zhirun_eff_jieqi(solar, jq)
    if f_solar is None:
        yuan_idx, yuan = 0, "上元"
    else:
        day_gz = solar.getLunar().getDayInGanZhi()
        idx = SIXTY_JIAZI.index(day_gz)
        target = "甲" if day_gz[0] in ("甲", "乙", "丙", "丁", "戊") else "己"
        fu_tou = day_gz
        for back in range(60):
            gz2 = SIXTY_JIAZI[(idx - back) % 60]
            if gz2[0] == target:
                fu_tou = gz2
                break
        zhi = fu_tou[1]
        if zhi in ("子", "午", "卯", "酉"):
            yuan_idx, yuan = 0, "上元"
        elif zhi in ("寅", "申", "巳", "亥"):
            yuan_idx, yuan = 1, "中元"
        else:
            yuan_idx, yuan = 2, "下元"
    return {
        "eff_jq": eff_jq, "f_solar": f_solar, "win_len": L,
        "shen_chao_days": max(0, d), "jieqi_days": d, "leap": leap,
        "yuan_idx": yuan_idx, "yuan": yuan,
    }


def calc_zhirun_remark(zinfo):
    """置闰法本局备注：正授 / 超神N日 / 接气N日 / 超神N日·闰奇（三元重排）。"""
    d = zinfo["jieqi_days"]
    if zinfo["leap"]:
        return f"超神{d}日·闰奇（{zinfo['eff_jq']}三元重排）"
    if d > 0:
        return f"超神{d}日"
    if d < 0:
        return f"接气{-d}日"
    return "正授"


def _prev_jia_ji_gz(solar):
    """solar 当日或之前的最近甲/己日干支（拆补法符头=每五日一遇的普通甲己日）。"""
    for back in range(0, 60):
        s = Solar.fromJulianDay(solar.getJulianDay() - back)
        gz = s.getLunar().getDayInGanZhi()
        if gz[0] in ("甲", "己"):
            return gz, s
    return solar.getLunar().getDayInGanZhi(), solar

def _next_jia_ji_days(gz):
    """给定某日日干支，返回从该日次日算起、到下一个甲/己（符头）日的整天数。
    当日即为符头日时不取当天（当天已换局），故从次日开始向后搜索（拆补法下一符头）。"""
    idx = SIXTY_JIAZI.index(gz)
    for n in range(1, 60):
        g = SIXTY_JIAZI[(idx + n) % 60]
        if g[0] in ("甲", "己"):
            return n
    return 5


# ===================== 旬时定局法（纯新增，不置闰不拆补）=====================
# 规则（用户给定）：
#   直接看日历当前处在哪个节气的第几元，用该元局数为'甲子旬'十个时辰的局数；
#   甲戌旬起：阳遁每过一旬加一局、阴遁每过一旬减一局，旬序：甲子0、甲戌1、甲申2、
#   甲午3、甲辰4、甲寅5；超出 1~9 范围时按 阳遁进/阴遁退 循环回来。
XUN_ORDER_SHIZUN = ["甲子", "甲戌", "甲申", "甲午", "甲辰", "甲寅"]


def get_xun_seq_from_shizhu(shizhu):
    """返回时辰干支所在旬的旬序（甲子=0 ... 甲寅=5）。"""
    idx = SIXTY_JIAZI.index(shizhu)
    return (idx - (idx % 10)) // 10


def calc_xunshi_ju(base_ju, is_yang, xun_seq):
    """旬时法局数：甲子旬(序0)用基础局；阳遁每旬+1、阴遁每旬-1，超界循环。
    base_ju: 节气第几元对应的基础局（1~9）；is_yang: 是否阳遁；xun_seq: 旬序0~5。"""
    if is_yang:
        ju = base_ju + xun_seq
        while ju > 9:
            ju -= 9
        return ju
    ju = base_ju - xun_seq
    while ju < 1:
        ju += 9
    return ju


def calc_xunshi_dingju(solar, cur_jq):
    """旬时定局法完整定局：返回 (is_yangdun, ju, yuan_idx, yuan_name, xun_seq, xun_name, base_ju)。
    定元：用当日日干支推符头（甲/己，5日一轮）定上中下元（与拆补法同规则）；
    基础局：该节气该元对应的局数（不置闰不拆补，直接查节气用局表）；
    旬局：基础局按旬序 阳遁+旬序 / 阴遁-旬序。"""
    day_gz = solar.getLunar().getDayInGanZhi()
    idx = SIXTY_JIAZI.index(day_gz)
    target = "甲" if day_gz[0] in ("甲", "乙", "丙", "丁", "戊") else "己"
    fu_tou = day_gz
    for back in range(60):
        gz2 = SIXTY_JIAZI[(idx - back) % 60]
        if gz2[0] == target:
            fu_tou = gz2
            break
    zhi = fu_tou[1]
    if zhi in ("子", "午", "卯", "酉"):
        yuan_idx, yuan_name = 0, "上元"
    elif zhi in ("寅", "申", "巳", "亥"):
        yuan_idx, yuan_name = 1, "中元"
    else:
        yuan_idx, yuan_name = 2, "下元"
    # 基础局（节气该元对应的局数）
    if cur_jq in yang_ju_table:
        is_yangdun = True
        base_ju = yang_ju_table[cur_jq][yuan_idx]
    elif cur_jq in yin_ju_table:
        is_yangdun = False
        base_ju = yin_ju_table[cur_jq][yuan_idx]
    else:
        return None, None, yuan_idx, yuan_name, 0, "", 0
    # 时辰旬序
    hour_zhu = solar.getLunar().getTimeInGanZhi()
    xun_seq = get_xun_seq_from_shizhu(hour_zhu)
    xun_name = XUN_ORDER_SHIZUN[xun_seq]
    ju = calc_xunshi_ju(base_ju, is_yangdun, xun_seq)
    return is_yangdun, ju, yuan_idx, yuan_name, xun_seq, xun_name, base_ju


def get_xunshou_from_shizhu(shizhu):
    idx = SIXTY_JIAZI.index(shizhu)
    xun_head_gz = SIXTY_JIAZI[idx - (idx % 10)]
    return xun_head_gz, XUN_SHOU_MAP[xun_head_gz]

def build_dipan_qiyi(ju_num, is_yang):
    dipan = {i: "" for i in range(1,10)}
    seq = QIYI_ORDER
    gong_sequence = [1,2,3,4,5,6,7,8,9] if is_yang else [1,9,8,7,6,5,4,3,2]
    start_index = gong_sequence.index(ju_num)
    for step in range(9):
        gong = gong_sequence[(start_index + step) % 9]
        dipan[gong] = seq[step]
    return dipan

# ===================== 自定义中文下拉 =====================
class CNSpinnerOption(SpinnerOption):
    def __init__(self, **kwargs):
        kwargs.setdefault("font_name", _CN_FONT)
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0.14, 0.09, 0.26, 1)
        self.color = (0.88, 0.93, 1.0, 1)
        self.height = dp(38)
        self.font_size = "14sp"
        self.bind(state=self._on_state)

    def _on_state(self, instance, value):
        if value == "down":
            self.background_color = (0.15, 0.25, 0.45, 1)
            self.color = (0.65, 0.90, 1.0, 1)
        else:
            self.background_color = (0.14, 0.09, 0.26, 1)
            self.color = (0.88, 0.93, 1.0, 1)

# ===================== 视觉组件 =====================
class MysticalBackground(Widget):
    """优化版：指令对象池化——星星/粒子只创建一次指令，逐帧仅更新 pos/size/rgba，
    不再 clear+重建（消除每帧数百次图形对象分配，显著降低 GC 与渲染开销）"""
    def __init__(self, draw_bg=True, **kwargs):
        super().__init__(**kwargs)
        self.draw_bg = draw_bg
        self.stars = []
        self.particles = []
        self._pgroup = InstructionGroup()
        Clock.schedule_interval(self._update, 1/30)
        self.bind(size=self._regen)

    def _regen(self, *a):
        w = max(self.width, 1)
        h = max(self.height, 1)
        self.canvas.before.clear()
        with self.canvas.before:
            if self.draw_bg:
                Color(0.04, 0.02, 0.12, 1)
                Rectangle(pos=self.pos, size=self.size)
            self.stars = []
            for _ in range(80):
                col = Color(0.85, 0.75, 1.0, 1.0)
                e = Ellipse()
                self.stars.append({
                    "col": col, "e": e,
                    "x": random.random()*w, "y": random.random()*h,
                    "r": random.uniform(0.6, 2.2), "a": random.uniform(0.15, 0.7),
                    "sp": random.uniform(0.2, 1.2),
                    "tw": random.uniform(0, math.pi*2), "twsp": random.uniform(0.6, 2.4),
                    "tone": random.choice([(0.85, 0.75, 1.0), (0.70, 0.90, 1.0), (1.0, 0.95, 0.75)]),
                })
        self.canvas.before.add(self._pgroup)   # 粒子组恒在星层之上

    def _update(self, dt):
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        for s in self.stars:
            s["y"] += s["sp"] * 0.4
            if s["y"] > h:
                s["y"] = 0
                s["x"] = random.random() * w
            s["tw"] += dt * s["twsp"]
            flick = 0.75 + 0.25 * math.sin(s["tw"])
            c = s["tone"]
            s["col"].rgba = (c[0], c[1], c[2], s["a"] * flick)
            s["e"].pos = (s["x"], s["y"])
            s["e"].size = (s["r"]*2, s["r"]*2)
        dead = []
        for p in self.particles:
            p["life"] -= dt
            if p["life"] <= 0:
                dead.append(p)
                continue
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["col"].rgba = (0.55, 0.85, 1.0, max(0.0, p["life"]))
            p["e"].pos = (p["x"], p["y"])
            p["e"].size = (p["r"], p["r"])
        for p in dead:
            self.particles.remove(p)
            self._pgroup.remove(p["col"])
            self._pgroup.remove(p["e"])

    def burst(self, x, y, n=25):
        for _ in range(n):
            col = Color(0.55, 0.85, 1.0, 1.0)
            e = Ellipse()
            self._pgroup.add(col)
            self._pgroup.add(e)
            self.particles.append({"col": col, "e": e,
                                   "x": x, "y": y,
                                   "vx": random.uniform(-3,3), "vy": random.uniform(-3,3),
                                   "r": random.uniform(2,5), "life": random.uniform(0.6,1.4)})

# ===================== pygame 玄幻动态背景（新增，不影响原有计算）=====================
# ===================== 玄幻符文层（新增，不影响原有计算）=====================
_XIANXIA_CHARS = ["道","玄","灵","炁","丹","缘","乾","坤","震","巽","离","坎","艮","兑","☯","风","云","雷","电","德"]
_char_tex_cache = {}

def _get_char_texture(ch, size):
    """将单个汉字/符号预渲染为纹理并缓存（尺寸量化到 4px 步进，缓存命中率高、显存省）"""
    size_q = max(8, int(size // 4.0) * 4)
    key = (ch, size_q)
    tex = _char_tex_cache.get(key)
    if tex is not None:
        return tex
    try:
        lbl = CoreLabel(text=str(ch), font_name=_CN_FONT, font_size=float(size_q),
                        color=(1, 1, 1, 1), outline_width=1, outline_color=(0.1, 0.05, 0.2, 0.6))
        lbl.refresh()
        tex = lbl.texture
    except Exception:
        tex = None
    _char_tex_cache[key] = tex
    return tex


class XianxiaRunes(Widget):
    """全屏漂浮符文层：指令池化——每条符文的 (Color/Rotate/Rectangle) 只建一次，
    逐帧仅更新属性（含旋转矩阵复用 Push/Pop），spawn 出的符文即建即入池"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.runes = []
        self.bind(size=self._regen)
        Clock.schedule_interval(self._update, 1 / 30)

    def _regen(self, *a):
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        self.canvas.before.clear()
        with self.canvas.before:
            self.runes = []
            for _ in range(18):
                r = self._new_rune(w, h)
                insts = self._build_rune_insts(r)
                self.runes.append(insts)

    def _new_rune(self, w, h):
        meteoric = random.random() < 0.28       # 28% 流星符文：斜向运动 + 拖尾淡出
        return {
            "ch": random.choice(_XIANXIA_CHARS),
            "size": random.uniform(18, 42),
            "x": random.random() * w,
            "y": random.random() * h,
            "vy": random.uniform(0.4, 2.0),
            "vx": (random.uniform(-1.2, 1.2) if meteoric else 0.0),
            "fric": random.uniform(0.985, 0.998),   # 流星减速系数
            "sway": random.uniform(0.5, 2.2),
            "phase": random.uniform(0, math.pi * 2),
            "spin": random.uniform(-1.6, 1.6) if meteoric else random.uniform(-0.8, 0.8),
            "angle": random.uniform(0, 360),
            "alpha": random.uniform(0.10, 0.38) if not meteoric else random.uniform(0.30, 0.55),
            "meteoric": meteoric,
            "color": random.choice([(0.85, 0.75, 1.0), (0.65, 0.90, 1.0),
                                    (0.55, 0.85, 1.0), (0.70, 1.00, 0.85),
                                    (1.00, 0.88, 0.60)]),
        }

    def _build_rune_insts(self, r):
        """为一条符文创建并登记 (Push/Color/Rotate/Rectangle/Pop) 指令与纹理尺寸"""
        tex = _get_char_texture(r["ch"], r["size"])
        ts = tex.size if tex else (0, 0)
        scale = r["size"] / float(max(ts)) if (ts and max(ts) > 0) else 1.0
        # 符文辉光：淡色放大圆（位于内容之下，营造"发光/法印"感）——必须先创建，垫底
        halo_col = Color(1.0, 1.0, 1.0, 0.16)
        halo = Ellipse()
        push = PushMatrix()
        col = Color(1.0, 1.0, 1.0, 1.0)
        rot = Rotate(angle=0.0, origin=(0.0, 0.0))
        rect = Rectangle()
        pop = PopMatrix()
        r.update({
            "halo_col": halo_col, "halo": halo,
            "push": push, "col": col, "rot": rot, "rect": rect, "pop": pop,
            "dw": ts[0] * scale, "dh": ts[1] * scale,
            "tex": tex,
        })
        return r

    def _update(self, dt):
        if not self.runes:
            return
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        for r in self.runes:
            r["y"] += r["vy"]
            r["x"] += r.get("vx", 0.0)
            r["vy"] *= r.get("fric", 1.0)
            r["vx"] *= r.get("fric", 1.0)
            r["phase"] += 0.02
            r["angle"] += r["spin"]
            if r["y"] > h + 60 or (r.get("meteoric") and r["y"] < -50):
                r["y"] = random.uniform(-40, 0)
                r["x"] = random.random() * w
                r["vy"] = random.uniform(0.4, 2.0)
                r["vx"] = random.uniform(-1.2, 1.2) if r.get("meteoric") else 0.0
            if not r.get("tex"):
                continue
            x = r["x"] + math.sin(r["phase"]) * r["sway"]
            # 富相位闪烁：主闪烁 + 次级波纹
            flicker = r["alpha"] * (0.75 + 0.25 * math.sin(r["phase"] * 3 + math.sin(r["phase"] * 0.7) * 0.8))
            c = r["color"]
            r["col"].rgba = (c[0], c[1], c[2], flicker)
            # 辉光随闪烁同步
            r["halo_col"].rgba = (c[0], c[1], c[2], flicker * 0.45)
            rr = max(r["dw"], r["dh"]) * (1.35 + 0.18 * math.sin(r["phase"] * 2))
            hx = x + r["dw"] / 2 - rr / 2
            hy = r["y"] + r["dh"] / 2 - rr / 2
            r["halo"].pos = (hx, hy)
            r["halo"].size = (rr, rr)
            r["rot"].angle = r["angle"]
            r["rot"].origin = (x + r["dw"] / 2, r["y"] + r["dh"] / 2)
            r["rect"].pos = (x, r["y"])
            r["rect"].size = (r["dw"], r["dh"])
            r["rect"].texture = r["tex"]

    def spawn(self, x, y, ch=None, n=5):
        """在指定位置爆出一小群符文（用于点击宫位等反馈），指令即建即入池"""
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        with self.canvas.before:
            for _ in range(n):
                rune = self._new_rune(w, h)
                rune["ch"] = ch or random.choice(["道", "玄", "灵", "乾", "坤", "☯"])
                rune["size"] = random.uniform(22, 44)
                rune["x"] = x + random.uniform(-20, 20)
                rune["y"] = y + random.uniform(-14, 26)
                rune["vy"] = random.uniform(1, 4)
                rune["alpha"] = random.uniform(0.35, 0.60)
                rune["color"] = random.choice([(0.60, 0.85, 1.0), (0.90, 0.80, 1.0), (0.70, 1.00, 0.90)])
                insts = self._build_rune_insts(rune)
                self.runes.append(insts)

class Card(BoxLayout):
    def __init__(self, bg=(0.08, 0.05, 0.18, 0.92), radius=14, border=(0.35, 0.55, 0.95, 0.45), **kwargs):
        super().__init__(**kwargs)
        self._radius = radius
        with self.canvas.before:
            Color(*bg)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(radius)]*4)
            self._border_col = Color(*border)
            self._border = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(radius)), width=1.2)
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._border.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(self._radius))

class GongCell(Button):
    COLORS = {
        1:(0.12,0.18,0.38,1), 2:(0.18,0.16,0.46,1), 3:(0.10,0.28,0.38,1),
        4:(0.12,0.30,0.40,1), 5:(0.18,0.12,0.28,1), 6:(0.22,0.14,0.32,1),
        7:(0.20,0.18,0.44,1), 8:(0.16,0.22,0.42,1), 9:(0.30,0.14,0.36,1),
    }
    _glow = NumericProperty(0.0)

    def __init__(self, gong_num, text="", app_ref=None, **kwargs):
        kwargs.setdefault("font_name", _CN_FONT)
        super().__init__(**kwargs)
        self.gong_num = gong_num
        self.app_ref = app_ref
        self.text = text
        self.halign = "left"
        self.valign = "top"
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0,0,0,0)
        self.color = (0.88, 0.93, 1.0, 1)
        self.font_size = "11sp"
        self.padding = (dp(6), dp(6))
        with self.canvas.before:
            self._rect_col = Color(*self.COLORS.get(gong_num, (0.15,0.12,0.25,1)))
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(10)]*4)
            self._border_col = Color(0.45, 0.65, 0.95, 0.55)
            self._border = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(10)), width=1.4)
        self.bind(size=self._fit, pos=self._fit)
        self.bind(on_press=self._on_press_fx)

    def _fit(self, *a):
        self.text_size = (max(self.width-dp(12),1), max(self.height-dp(12),1))
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._border.rounded_rectangle = (self.x, self.y, self.width, self.height, dp(10))

    def _on_press_fx(self, *a):
        if self.app_ref and hasattr(self.app_ref, "bg"):
            try:
                self.app_ref.bg.burst(self.center_x, self.center_y, n=25)
            except Exception:
                pass
        if self.app_ref and hasattr(self.app_ref, "runes"):
            try:
                self.app_ref.runes.spawn(self.center_x, self.center_y, ch=None, n=5)
            except Exception:
                pass
        try:
            Animation(_glow=1.0, duration=0.12) + Animation(_glow=0.0, duration=0.35).start(self)
        except Exception:
            pass

    def on__glow(self, instance, value):
        """辉光动画：直接更新颜色/边框宽度，不再 clear+重建指令"""
        try:
            base = self.COLORS.get(self.gong_num, (0.15,0.12,0.25,1))
            self._rect_col.rgba = (base[0]+value*0.25, base[1]+value*0.15, base[2]+value*0.1, 1)
            self._border_col.rgba = (0.55, 0.80, 1.0, 0.55+value*0.4)
            self._border.width = 1.4+value*1.5
            self._rect.pos = self.pos
            self._rect.size = self.size
        except Exception:
            pass

def cn_label(text, size=12, bold=False, color=(0.85,0.90,0.98,1), h=None, **kw):
    lbl = Label(text=str(text), font_name=_CN_FONT, font_size=f"{size}sp", bold=bold, color=color,
                size_hint_y=None, height=dp(h if h is not None else size+10),
                halign=kw.get("halign","left"), valign="middle")
    lbl.bind(size=lambda i,v: setattr(i, "text_size", (i.width, None)))
    return lbl

# ===================== 玄幻修仙背景（内联版，独立代码块，不影响排盘逻辑）=====================
# 功能：深色渐变天幕 + 层叠山峦 + 浮空岛 + 灵气光柱 + 云雾 + 发光神树 + 灵气粒子
#       随系统真实时间在 晨/昼/昏/夜 四态间平滑过渡（每 8 秒读取一次，线性插值）
#       全部相对比例坐标，自动适配横竖屏旋转；纯 Canvas 绘制，无外部图片

def _lerp(a, b, t):
    """数值线性插值：a → b，t 取 0~1"""
    return a + (b - a) * t


def _lerp_color(c1, c2, t):
    """颜色线性插值：c1/c2 为 (r,g,b)，各分量取值 0~1"""
    return (_lerp(c1[0], c2[0], t),
            _lerp(c1[1], c2[1], t),
            _lerp(c1[2], c2[2], t))


# 昼夜主题：sky_top/sky_bottom 天幕渐变、pillar 光柱透明度、cloud 云雾、
#           tree 神树发光强度、particle 粒子透明度
_NIGHT = dict(
    sky_top=(0.045, 0.055, 0.14),      # 深紫墨蓝天幕
    sky_bottom=(0.10, 0.045, 0.22),
    pillar=0.60, cloud=0.10, tree=1.00, particle=0.85,
)
_DAWN = dict(
    sky_top=(0.24, 0.13, 0.17),        # 橙粉暖调
    sky_bottom=(0.46, 0.26, 0.29),
    pillar=0.45, cloud=0.18, tree=0.65, particle=0.55,
)
_DAY = dict(
    sky_top=(0.26, 0.44, 0.56),        # 明亮青蓝调
    sky_bottom=(0.50, 0.66, 0.71),
    pillar=0.30, cloud=0.32, tree=0.40, particle=0.35,
)
_DUSK = dict(
    sky_top=(0.32, 0.15, 0.25),        # 橙红紫调
    sky_bottom=(0.56, 0.31, 0.36),
    pillar=0.55, cloud=0.22, tree=0.85, particle=0.70,
)

# 主题关键点（小时小数, 主题）：落在相邻两点之间时线性插值，保证平滑过渡
# 时间轴：0~4:00 夜 → 4:00~6:00 夜渐入晨 → 6:00 晨(橙粉) → 6:00~7:30 晨渐入昼
#         → 7:30~16:30 昼(明亮青蓝) → 16:30~18:00 昼渐入昏 → 18:00 昏(橙红紫)
#         → 18:00~19:30 昏渐入夜 → 19:30~24:00 夜(深紫墨蓝，发光最强)
_THEME_KEYPOINTS = [
    (0.0, _NIGHT),
    (4.0, _NIGHT),
    (6.0, _DAWN),
    (7.5, _DAY),
    (16.5, _DAY),
    (18.0, _DUSK),
    (19.5, _NIGHT),
    (24.0, _NIGHT),
]


def _theme_at(hours):
    """根据一天中的小时数（小数）插值出当前主题参数，禁止突变"""
    if hours >= 24.0:
        hours -= 24.0
    for i in range(len(_THEME_KEYPOINTS) - 1):
        t0, th0 = _THEME_KEYPOINTS[i]
        t1, th1 = _THEME_KEYPOINTS[i + 1]
        if t0 <= hours <= t1:
            if t1 == t0:
                return dict(th0)
            k = (hours - t0) / (t1 - t0)
            return {
                "sky_top": _lerp_color(th0["sky_top"], th1["sky_top"], k),
                "sky_bottom": _lerp_color(th0["sky_bottom"], th1["sky_bottom"], k),
                "pillar": _lerp(th0["pillar"], th1["pillar"], k),
                "cloud": _lerp(th0["cloud"], th1["cloud"], k),
                "tree": _lerp(th0["tree"], th1["tree"], k),
                "particle": _lerp(th0["particle"], th1["particle"], k),
            }
    return dict(_NIGHT)


class XianxiaBackground(Widget):
    """玄幻修仙背景层：挂在主程序根布局的最底层（z 序最下方）"""

    # ---- 元素数量（控制手机端指令总量） ----
    N_MOUNT_LAYERS = 3     # 山峦层数
    N_MOUNT_PEAKS = 5      # 每层山峰数
    N_ISLANDS = 5          # 浮空岛数量（3~5）
    N_PILLARS = 4          # 灵气光柱数量（3~5）
    N_CLOUDS = 12          # 云雾团数（10~15）
    N_PARTICLES = 25       # 灵气粒子数（<30）

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._time = 0.0                  # 动画时钟（秒）
        self._theme = dict(_NIGHT)        # 当前主题参数（初始为夜间，启动后立即刷新）
        self._theme_hours = 0.0           # 最近一次读取的系统时间（小时）
        self._grad_tex = None             # 渐变底色纹理（1 像素宽 × 64 行，主题变化时重建）
        self._mountains = []              # 山峦三角形（比例坐标）
        self._islands = []                # 浮空岛参数
        self._pillars = []                # 光柱参数
        self._clouds = []                 # 云雾参数
        self._tree = {}                   # 神树参数
        self._particles = []              # 灵气粒子参数

        self._make_scenery()              # 按比例坐标生成全部元素
        self._build_dyn()                 # 动态层指令池：只建一次，逐帧更新属性
        self.bind(size=self._on_layout)   # 尺寸变化（含横竖屏旋转）时重建静态层
        # 动画帧：30fps，保证手机流畅
        Clock.schedule_interval(self._update, 1.0 / 30)
        # 昼夜主题：每 8 秒读取一次系统时间（不在每帧读取，节省性能）
        Clock.schedule_interval(self._refresh_theme, 8.0)
        Clock.schedule_once(self._refresh_theme, 0.1)   # 启动后立即应用当前主题

    # ---------------- 元素生成（全部使用相对比例坐标） ----------------

    def _make_scenery(self):
        """一次性生成所有元素的参数（坐标为宽高的比例，0~1）"""
        rng = random.Random(20260811)     # 固定随机种子：每次运行布局稳定

        # 1) 远景山峦：3 层，每层 5 座峰，从远到近逐渐变高变实（暗紫灰）
        self._mountains = []
        for li in range(self.N_MOUNT_LAYERS):
            base_y = 0.02 + li * 0.015                 # 各层基底高度
            peak_h = 0.10 + li * 0.06                  # 峰高基数
            alpha = 0.40 + li * 0.10                   # 越近越实
            col = (0.10 + li * 0.03, 0.08 + li * 0.02, 0.17 + li * 0.04)
            layer = []
            step = 1.0 / (self.N_MOUNT_PEAKS - 1)
            for pi in range(self.N_MOUNT_PEAKS):
                vx = pi * step
                px = vx + (rng.random() - 0.5) * step * 0.5   # 峰顶横向抖动
                # 中间峰高、两侧峰略低，形成连绵山势
                center_k = 1.0 - abs(pi - (self.N_MOUNT_PEAKS - 1) / 2.0) * 0.35
                hgt = (peak_h + rng.random() * peak_h * 1.6) * center_k
                left = max(0.0, vx - step * 0.6)
                right = min(1.0, vx + step * 0.6)
                layer.append({
                    "p1": (left, base_y),
                    "p2": (px, base_y + hgt),
                    "p3": (right, base_y),
                    "col": (col[0], col[1], col[2], alpha),
                })
            self._mountains.append(layer)

        # 2) 浮空岛：椭圆台面 + 倒三角锥石体，悬浮不同高度，缓慢上下浮动
        self._islands = []
        for i in range(self.N_ISLANDS):
            self._islands.append({
                "fx": 0.06 + 0.88 * i / max(self.N_ISLANDS - 1, 1),  # 横向均匀铺开
                "fy": rng.uniform(0.16, 0.42),                        # 不同悬浮高度
                "w": rng.uniform(0.10, 0.15),                         # 岛宽（占屏宽比例）
                "h": rng.uniform(0.07, 0.12),                         # 石锥高（占屏高比例）
                "amp": rng.uniform(0.006, 0.014),                     # 上下浮动幅度
                "speed": rng.uniform(0.5, 1.1),                       # 浮动速度
                "phase": rng.uniform(0, math.pi * 2),
            })

        # 3) 灵气光柱：自地面升起，呼吸式透明度脉冲
        self._pillars = []
        for _ in range(self.N_PILLARS):
            self._pillars.append({
                "fx": rng.uniform(0.12, 0.88),     # 横向位置
                "h": rng.uniform(0.35, 0.60),      # 柱高（占屏高比例）
                "w": rng.uniform(0.045, 0.075),    # 柱宽（占屏宽比例）
                "speed": rng.uniform(0.4, 0.9),    # 呼吸速度
                "phase": rng.uniform(0, math.pi * 2),
            })

        # 4) 云雾：半透明椭圆团，缓慢水平飘动
        self._clouds = []
        for _ in range(self.N_CLOUDS):
            self._clouds.append({
                "fx": rng.uniform(-0.15, 1.15),    # 横向位置（允许出屏，便于循环）
                "fy": rng.uniform(0.08, 0.52),     # 悬浮高度
                "w": rng.uniform(0.10, 0.18),      # 云宽（占屏宽比例）
                "spd": rng.uniform(0.004, 0.012),  # 水平漂移速度（比例/秒）
                "s": rng.uniform(0.7, 1.3),        # 随机缩放
                "phase": rng.uniform(0, math.pi * 2),
            })

        # 5) 神树：立于左前方地面，树干 + 多层发光圆冠
        self._tree = {
            "fx": 0.14,          # 树根横向位置
            "fy": 0.05,          # 树根纵向位置（地面）
            "h": 0.22,           # 树高（占屏高比例）
            "r": 0.085,          # 树冠核心圆半径（占屏高比例）
        }

        # 6) 灵气粒子：小圆点缓慢上飘 + 闪烁
        self._particles = []
        for _ in range(self.N_PARTICLES):
            self._particles.append({
                "fx": rng.random(),
                "fy": rng.random(),
                "r": rng.uniform(1.2, 3.0),        # 半径（像素）
                "spd": rng.uniform(0.008, 0.022),  # 上飘速度（比例/秒）
                "tw": rng.uniform(0, math.pi * 2), # 闪烁相位
                "sp": rng.uniform(0.8, 2.0),       # 闪烁速度
            })

    # ---------------- 静态层（渐变底色 + 远景山峦） ----------------

    def _rebuild_static(self):
        """重建静态层：渐变底色纹理 + 山峦（布局变化 / 昼夜主题变化时调用）"""
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        if w < 2 or h < 2:
            return
        # 1) 将当前主题的天幕渐变烘焙进 1×64 纹理（拉伸后即平滑渐变，无外部图片）
        top = self._theme["sky_top"]
        bot = self._theme["sky_bottom"]
        rows = 64
        raw = bytearray()
        for i in range(rows):
            t = i / (rows - 1)
            c = _lerp_color(top, bot, t)
            raw += bytes((int(c[0] * 255), int(c[1] * 255), int(c[2] * 255), 255))
        if self._grad_tex is None:
            self._grad_tex = Texture.create(size=(1, rows), colorfmt="rgba")
        self._grad_tex.blit_buffer(bytes(raw), colorfmt="rgba", bufferfmt="ubyte")
        # 2) 重绘 canvas.before（渐变打底，山峦叠加其上）
        self.canvas.before.clear()
        with self.canvas.before:
            Color(1, 1, 1, 1)
            Rectangle(pos=self.pos, size=self.size, texture=self._grad_tex)
            self._draw_mountains(w, h)

    def _draw_mountains(self, w, h):
        """绘制 3 层层叠山峦（三角形拼接，半透明暗紫灰）"""
        for layer in self._mountains:
            for tr in layer:
                c = tr["col"]
                Color(c[0], c[1], c[2], c[3])
                p1, p2, p3 = tr["p1"], tr["p2"], tr["p3"]
                Triangle(points=(p1[0] * w, p1[1] * h,
                                 p2[0] * w, p2[1] * h,
                                 p3[0] * w, p3[1] * h))

    def _on_layout(self, *a):
        """尺寸变化（含手机横竖屏旋转）时重建静态层"""
        self._rebuild_static()

    # ---------------- 昼夜主题 ----------------

    def _refresh_theme(self, dt):
        """每 8 秒读取一次系统真实时间，插值出当前主题并重建渐变底色"""
        now = datetime.now()
        hours = now.hour + now.minute / 60.0 + now.second / 3600.0
        self._theme_hours = hours
        self._theme = _theme_at(hours)
        self._rebuild_static()

    # ---------------- 每帧动画 ----------------

    def _build_dyn(self):
        """构建动态层指令池：光柱/浮岛/神树/云雾/粒子的全部图形指令只创建一次，
        每帧仅更新 pos/size/rgba/points，彻底消除逐帧 clear+新建 的对象开销"""
        self.canvas.clear()
        with self.canvas:
            # ── 灵气光柱：每柱 5 段 + 顶端光球 ──
            self._p_insts = []
            for p in self._pillars:
                segs = []
                for _i in range(5):
                    col = Color(0.72, 0.88, 1.0, 0.3)
                    rect = Rectangle()
                    segs.append([col, rect])
                tip_col = Color(0.85, 0.95, 1.0, 0.55)
                tip = Ellipse()
                segs.append([tip_col, tip])
                self._p_insts.append(segs)
            # ── 浮空岛：石体三角形 + 台面椭圆 ──
            self._i_insts = []
            for _isl in self._islands:
                col1 = Color(0.22, 0.17, 0.33, 0.85)
                tri = Triangle()
                col2 = Color(0.30, 0.52, 0.46, 0.90)
                ell = Ellipse()
                self._i_insts.append([col1, tri, col2, ell])
            # ── 发光神树：光晕2椭圆 + 树干/侧枝3线 + 树冠4圆 ──
            self._tree_insts = {
                "halo1": Color(1, 1, 1, 0.1), "halo1_e": Ellipse(),
                "halo2": Color(1, 1, 1, 0.16), "halo2_e": Ellipse(),
                "trunk_l": Line(points=[0, 0, 0, 0], width=4, cap="round"),
                "br1": Line(points=[0, 0, 0, 0], width=2, cap="round"),
                "br2": Line(points=[0, 0, 0, 0], width=2, cap="round"),
            }
            self._tree_crowns = []
            for _i in range(4):
                col = Color(1, 1, 1, 0.3)
                ell = Ellipse()
                self._tree_crowns.append([col, ell])
            # ── 云雾：每团 3 椭圆（多一簇小云，层次更丰富）──
            self._c_insts = []
            for _cl in self._clouds:
                col = Color(0.92, 0.96, 1.0, 0.3)
                e1 = Ellipse()
                e2 = Ellipse()
                e3 = Ellipse()
                self._c_insts.append([col, e1, e2, e3])
            # ── 灵气粒子：每粒 2 圆（外辉光 + 内核）──
            self._pt_insts = []
            for _p in self._particles:
                colH = Color(0.78, 0.90, 1.0, 0.25)
                ellH = Ellipse()
                colC = Color(0.95, 1.00, 1.0, 0.85)
                ellC = Ellipse()
                self._pt_insts.append([colH, ellH, colC, ellC])

    def _update(self, dt):
        """每帧绘制动态元素：指令池化，仅更新属性（无任何指令分配/销毁）"""
        dt = min(dt, 0.25)                    # 防止后台恢复后 dt 过大造成跳变
        self._time += dt
        th = self._theme
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        if w < 2 or h < 2:
            return
        t = self._time

        # ── 灵气光柱（蓝白，自地面升起，呼吸式透明度脉冲）──
        for p, segs in zip(self._pillars, self._p_insts):
            cx = p["fx"] * w
            ph = p["h"] * h
            pw = p["w"] * w
            breathe = 0.72 + 0.28 * math.sin(t * p["speed"] + p["phase"])
            base_a = th["pillar"] * breathe
            n_seg = len(segs) - 1          # 最后一项是顶端光球
            for i, (col, rect) in enumerate(segs[:n_seg]):
                k = i / (n_seg - 1)
                seg_w = pw * (1.35 - 0.6 * k)
                seg_a = base_a * (1.0 - k * 0.62)
                col.rgba = (0.72, 0.88, 1.0, seg_a)
                rect.pos = (cx - seg_w / 2, k * ph)
                rect.size = (seg_w, ph / n_seg + 1)
            # 顶端光球：随呼吸缩放
            tip_col, tip = segs[-1]
            tip_a = min(1.0, base_a * 1.15)
            tip_col.rgba = (0.85, 0.95, 1.0, tip_a)
            tr_ = pw * (0.55 + 0.2 * math.sin(t * p["speed"] * 1.6 + p["phase"]))
            tip.pos = (cx - tr_, ph - tr_)
            tip.size = (tr_ * 2, tr_ * 2)

        # ── 浮空岛（椭圆台面 + 倒三角锥石体，缓慢上下浮动）──
        for isl, insts in zip(self._islands, self._i_insts):
            col1, tri, col2, ell = insts
            x = isl["fx"] * w
            y = (isl["fy"] + math.sin(t * isl["speed"] + isl["phase"]) * isl["amp"]) * h
            iw = isl["w"] * w
            tw = iw * 0.30                            # 台面椭圆厚度
            tri.points = [x - iw / 2, y - tw * 0.25,
                          x + iw / 2, y - tw * 0.25,
                          x, y - isl["h"] * h]
            ell.pos = (x - iw / 2, y - tw / 2)
            ell.size = (iw, tw)

        # ── 发光神树（树干 + 多层发光圆冠，青蓝↔紫 呼吸渐变）──
        tr = self._tree
        tx = tr["fx"] * w
        ty = tr["fy"] * h
        tree_h = tr["h"] * h
        cr = tr["r"] * h
        mix = (math.sin(t * 0.4) + 1.0) / 2.0
        glow = _lerp_color((0.35, 0.72, 1.0), (0.62, 0.42, 1.0), mix)
        strong = th["tree"]
        crown_x = tx
        crown_y = ty + tree_h * 0.62
        halo = 1.0 + 0.08 * math.sin(t * 0.7)
        ti = self._tree_insts
        ti["halo1"].rgba = (glow[0], glow[1], glow[2], 0.10 * strong)
        ti["halo1_e"].pos = (crown_x - cr * 1.7 * halo, crown_y - cr * 1.7 * halo)
        ti["halo1_e"].size = (cr * 3.4 * halo, cr * 3.4 * halo)
        ti["halo2"].rgba = (glow[0], glow[1], glow[2], 0.16 * strong)
        ti["halo2_e"].pos = (crown_x - cr * 1.25, crown_y - cr * 1.25)
        ti["halo2_e"].size = (cr * 2.5, cr * 2.5)
        ti["trunk_l"].points = [tx, ty, tx, ty + tree_h * 0.55]
        ti["br1"].points = [tx, ty + tree_h * 0.30, tx - cr * 0.5, ty + tree_h * 0.44]
        ti["br2"].points = [tx, ty + tree_h * 0.42, tx + cr * 0.55, ty + tree_h * 0.55]
        for i, (col, ell) in enumerate(self._tree_crowns):
            ang = i * 1.5708
            ox = crown_x + math.cos(ang) * cr * 0.42
            oy = crown_y + math.sin(ang) * cr * 0.42
            rr = cr * (0.55 + 0.18 * ((i + 1) % 2))
            col.rgba = (glow[0], glow[1], glow[2], (0.30 + i * 0.08) * strong)
            ell.pos = (ox - rr, oy - rr)
            ell.size = (rr * 2, rr * 2)

        # ── 云雾（半透明椭圆群，缓慢水平飘动，白天更明显）──
        cloud_a = th["cloud"]
        for cl, insts in zip(self._clouds, self._c_insts):
            col, e1, e2, e3 = insts
            cl["fx"] += cl["spd"] * dt * (w / h) * 0.5   # 横屏时按比例稍快
            if cl["fx"] > 1.25:
                cl["fx"] = -0.25                          # 出屏循环
            cw = cl["w"] * w * cl["s"]
            ch_ = cw * 0.36
            cx = cl["fx"] * w
            cy = cl["fy"] * h + math.sin(t * 0.3 + cl["phase"]) * h * 0.008
            a = cloud_a * (0.75 + 0.25 * math.sin(t * 0.5 + cl["phase"]))
            col.rgba = (0.92, 0.96, 1.0, a)
            e1.pos = (cx - cw / 2, cy - ch_ / 2)
            e1.size = (cw, ch_)
            e2.pos = (cx - cw * 0.72, cy - ch_ * 0.75)
            e2.size = (cw * 0.62, ch_ * 0.8)
            # 第三簇小云（右下方）
            e3.pos = (cx + cw * 0.15, cy - ch_ * 0.42)
            e3.size = (cw * 0.46, ch_ * 0.55)

        # ── 灵气粒子（≤30 个，缓慢上飘 + 闪烁，夜间更明显）──
        pa = th["particle"]
        for pt, insts in zip(self._particles, self._pt_insts):
            colH, ellH, colC, ellC = insts
            pt["fy"] += pt["spd"] * dt
            if pt["fy"] > 1.05:                            # 飘出顶部后回到底部
                pt["fy"] = -0.05
                pt["fx"] = random.random()
            tw = 0.55 + 0.45 * math.sin(t * pt["sp"] + pt["tw"])
            px = pt["fx"] * w - pt["r"]
            py = pt["fy"] * h - pt["r"]
            # 外层辉光（大而淡）
            colH.rgba = (0.78, 0.90, 1.0, pa * tw * 0.30)
            hr = pt["r"] * 2.6
            ellH.pos = (px - pt["r"] * 0.6, py - pt["r"] * 0.6)
            ellH.size = (hr * 2, hr * 2)
            # 内核（小而亮）
            colC.rgba = (0.96, 1.00, 1.0, pa * tw)
            ellC.pos = (px, py)
            ellC.size = (pt["r"] * 2, pt["r"] * 2)


def init_background(parent_widget):
    """创建玄幻修仙背景层并挂到父容器最底层（所有 UI 元素之下），返回背景实例"""
    if parent_widget is None:
        return None
    bg = XianxiaBackground(size_hint=(1, 1))
    # index=0 插入内部子列表最前 → 绘制在最底层，主程序界面覆盖其上
    parent_widget.add_widget(bg, index=0)
    return bg

# ===================== 太虚星盘·灵气汇聚 叠加特效（纯叠加层，不拦截点击，不影响排盘逻辑）=====================
class TaixuOverlayFx(Widget):
    """叠加在背景之上的特效层（指令池化版）：
    - 缓慢旋转的太虚星盘阵法（圆环/六芒星/刻度线条只建一次，逐帧更新 points/circle/rgba）
    - 青/紫双色灵气粒子（指令池化，逐帧更新 pos/size/rgba）
    无触摸事件处理，不阻挡任何点击；位于背景与主界面之间"""
    N_PARTICLES = 30

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._time = 0.0
        self._angle = 0.0
        self._particles = []
        self._build_insts()
        self.bind(size=self._make_particles)
        Clock.schedule_interval(self._update, 1.0 / 30)

    def _build_insts(self):
        """星盘/灵粒指令池：只创建一次，之后逐帧更新属性"""
        self.canvas.clear()
        with self.canvas:
            self._push = PushMatrix()
            self._rot = Rotate(angle=0.0, origin=(0.0, 0.0))
            self._ring_col = Color(0.39, 0.78, 1.0, 0.1)
            self._ring1 = Line(circle=(0, 0, 1), width=1)
            self._ring2 = Line(circle=(0, 0, 1), width=1)
            self._star_col = Color(0.39, 0.78, 1.0, 0.1)
            self._star_lines = [Line(points=[0, 0, 0, 0, 0, 0, 0, 0], width=1) for _ in range(2)]
            self._tick_col = Color(0.39, 0.78, 1.0, 0.1)
            self._ticks = [Line(points=[0, 0, 0, 0], width=1) for _ in range(8)]
            self._dot_col = Color(0.47, 0.82, 1.0, 0.18)
            self._dot = Ellipse()
            self._pop = PopMatrix()
            # 灵粒：外圈辉光(色1+圆1) + 核心亮点(色2+圆2)
            self._p_insts = []
            for _ in range(self.N_PARTICLES):
                col1 = Color(0.35, 0.88, 1.0, 0.5)
                e1 = Ellipse()
                col2 = Color(0.35, 0.88, 1.0, 0.5)
                e2 = Ellipse()
                self._p_insts.append([col1, e1, col2, e2])

    def _make_particles(self, *a):
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        rng = random.Random(20260812)
        self._particles = [{
            "fx": rng.random(), "fy": rng.random(),
            "r": rng.uniform(1.4, 3.2),        # 半径（像素）
            "spd": rng.uniform(0.008, 0.020),  # 上飘速度（比例/秒）
            "tw": rng.uniform(0, math.pi * 2), # 呼吸相位
            "sp": rng.uniform(0.8, 2.0),       # 呼吸速度
            "purple": rng.random() < 0.38,     # 38% 淡紫，其余灵气青
        } for _ in range(self.N_PARTICLES)]

    def _update(self, dt):
        dt = min(dt, 0.25)                    # 防止后台恢复后 dt 过大造成跳变
        self._time += dt
        w = max(self.width, 1.0)
        h = max(self.height, 1.0)
        if w < 2 or h < 2:
            return
        t = self._time
        self._angle += 0.001                  # 每帧仅旋转 0.001 弧度（极慢，约 3.5 分钟一圈）

        # ── 太虚星盘阵法（缓慢旋转 + 缩放呼吸）──
        cx, cy = w / 2, h / 2
        R = min(w, h) * 0.42 * (1.0 + 0.04 * math.sin(t * 0.35))   # 轻微缩放呼吸
        breathe = 0.85 + 0.15 * math.sin(t * 0.5)     # 呼吸感透明度
        line_a = 0.10 * breathe
        self._rot.angle = math.degrees(self._angle)
        self._rot.origin = (cx, cy)
        self._ring_col.rgba = (0.39, 0.78, 1.0, line_a)
        self._ring1.circle = (cx, cy, R)
        self._ring2.circle = (cx, cy, R * 0.68)
        # 六芒星（正、倒两个等边三角形交错）
        pts = []
        for i in range(6):
            a = i * math.pi / 3 - math.pi / 6
            pts.append((cx + math.cos(a) * R, cy + math.sin(a) * R))
        for idx, line in zip(((0, 2, 4), (1, 3, 5)), self._star_lines):
            line.points = [pts[idx[0]][0], pts[idx[0]][1],
                           pts[idx[1]][0], pts[idx[1]][1],
                           pts[idx[2]][0], pts[idx[2]][1],
                           pts[idx[0]][0], pts[idx[0]][1]]
        # 八位卦刻度（内轨 → 外轨）
        for i, line in enumerate(self._ticks):
            a = i * math.pi / 4 + self._angle * 0.25     # 刻度随盘面缓慢转动
            x1 = cx + math.cos(a) * R * 0.68
            y1 = cy + math.sin(a) * R * 0.68
            x2 = cx + math.cos(a) * R
            y2 = cy + math.sin(a) * R
            line.points = [x1, y1, x2, y2]
        # 星盘中心灵气聚合点（脉动光斑）
        pulse = 1.0 + 0.45 * math.sin(t * 1.6)
        self._dot_col.rgba = (0.55, 0.92, 1.0, line_a * 2.2 * (0.7 + 0.3 * math.sin(t * 2.2)))
        dr = 2.6 * pulse
        self._dot.pos = (cx - dr, cy - dr)
        self._dot.size = (dr * 2, dr * 2)

        # ── 灵气粒子（青/紫，上飘 + 呼吸闪烁 + 双层柔光）──
        for p, insts in zip(self._particles, self._p_insts):
            col1, e1, col2, e2 = insts
            p["fy"] += p["spd"] * dt
            if p["fy"] > 1.05:                        # 飘出顶部后回到底部
                p["fy"] = -0.05
                p["fx"] = random.random()
            tw = 0.55 + 0.45 * math.sin(t * p["sp"] + p["tw"])
            a = 0.5 * tw
            x = p["fx"] * w
            y = p["fy"] * h
            col = (0.69, 0.53, 1.0) if p["purple"] else (0.35, 0.88, 1.0)
            # 外圈辉光（大而淡，模拟 shadowBlur 效果）
            col1.rgba = (col[0], col[1], col[2], a * 0.25)
            e1.pos = (x - p["r"] * 2.6, y - p["r"] * 2.6)
            e1.size = (p["r"] * 5.2, p["r"] * 5.2)
            # 核心亮点
            col2.rgba = (col[0], col[1], col[2], a)
            e2.pos = (x - p["r"], y - p["r"])
            e2.size = (p["r"] * 2, p["r"] * 2)

# ===================== 主应用 =====================
class QimenKivyApp(App):
    def build(self):
        Window.clearcolor = (0.03, 0.01, 0.08, 1)
        self.title = "奇门遁甲排盘【真太阳时｜定气七十二候】· 玄幻版"
        root = FloatLayout()
        # --BG-IMAGE-BACKDROP--
        if HAS_BG_LAYER and _bg_layer._BG_B64:
            try:
                self.backdrop = _bg_layer.ImageBackdrop(size_hint=(1, 1))
                root.add_widget(self.backdrop, index=0)   # children 首位 => 最先绘制 => 最底层
                from kivy.clock import Clock as _Clock
                _Clock.schedule_once(lambda dt: self.backdrop.load_image(), 0.5)
            except Exception:
                self.backdrop = None
        else:
            self.backdrop = None
        # —— GLSL 修仙背景（Shader，最底层；开关 SHADER_BG_ENABLED）——
        self._saved_theme = dict(_NIGHT)
        if SHADER_BG_ENABLED:
            try:
                self.bg_xs = init_background(root)          # 原有矢量背景实例（保留引用用于主题联动）
                self.shader_bg = XianxiaShaderBG(size_hint=(1, 1))
                root.add_widget(self.shader_bg, index=0)    # 垫在 root 最底层
                def _sync_shader_theme(dt=None):
                    try:
                        xs = getattr(self, "bg_xs", None)
                        if xs is not None and getattr(xs, "_theme", None):
                            self.shader_bg.set_theme(xs._theme)
                            self._saved_theme = xs._theme
                        elif getattr(self, "shader_bg", None) is not None:
                            self.shader_bg.set_theme(self._saved_theme)
                    except Exception:
                        pass
                Clock.schedule_interval(_sync_shader_theme, 8.0)
                Clock.schedule_once(_sync_shader_theme, 0.6)
            except Exception:
                self.shader_bg = None
        else:
            self.bg_xs = init_background(root)
            self.shader_bg = None
        self.taixu_fx = TaixuOverlayFx(size_hint=(1,1))
        root.add_widget(self.taixu_fx)
        self.bg = MysticalBackground(draw_bg=False, size_hint=(1,1))
        root.add_widget(self.bg)
        self.runes = XianxiaRunes(size_hint=(1,1))
        root.add_widget(self.runes)

        main = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6), size_hint=(1,1))

        header = Card(bg=(0.12,0.06,0.28,0.95), radius=14, size_hint_y=None, height=dp(50),
                      padding=[dp(14),0], orientation="horizontal")
        header.add_widget(Label(text="☯  奇门遁甲 · 转盘排盘  ☯", font_name=_CN_FONT, font_size="17sp",
                                bold=True, color=(0.62,0.90,1.0,1)))
        self.header_card = header
        main.add_widget(header)
        self._header_t = 0.0
        Clock.schedule_interval(self._pulse_header, 1 / 30)

        form_scroll = ScrollView(size_hint_y=None, height=dp(280), do_scroll_x=False, bar_width=dp(3))
        form_card = Card(bg=(0.07,0.04,0.16,0.94), radius=14, orientation="vertical",
                         size_hint_y=None, padding=dp(10), spacing=dp(4))
        form_card.bind(minimum_height=form_card.setter("height"))

        form = GridLayout(cols=2, spacing=dp(6), size_hint_y=None, padding=dp(2))
        form.bind(minimum_height=form.setter("height"))

        def add_row(label_text, widget):
            form.add_widget(cn_label(label_text, size=12, color=(0.62,0.72,0.90,1), h=38, halign="right"))
            form.add_widget(widget)

        spin_kw = dict(
            size_hint_y=None, height=dp(38),
            font_name=_CN_FONT,
            background_color=(0.12, 0.08, 0.22, 1),
            color=(0.88, 0.93, 1.0, 1),
            option_cls=CNSpinnerOption,
            sync_height=True
        )
        input_kw = dict(size_hint_y=None, height=dp(38), font_size="14sp", font_name=_CN_FONT,
                        background_color=(0.12,0.08,0.22,1), foreground_color=(0.88,0.93,1.0,1),
                        padding=[dp(8),dp(8)], cursor_color=(0.55,0.85,1.0,1))

        self.cal_spin = Spinner(text="公历", values=["公历", "农历"], **spin_kw)
        add_row("历法类型", self.cal_spin)
        self.city_spin = Spinner(text="北京", values=city_list, **spin_kw)
        add_row("出生城市", self.city_spin)
        self.year_in = TextInput(text="2025", multiline=False, input_filter="int", **input_kw)
        add_row("出生年份", self.year_in)
        self.month_in = TextInput(text="8", multiline=False, input_filter="int", **input_kw)
        add_row("出生月份", self.month_in)
        self.day_in = TextInput(text="9", multiline=False, input_filter="int", **input_kw)
        add_row("出生日期", self.day_in)

        time_box = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(4))
        self.h_in = TextInput(text="12", multiline=False, input_filter="int", **input_kw)
        self.m_in = TextInput(text="00", multiline=False, input_filter="int", **input_kw)
        self.s_in = TextInput(text="00", multiline=False, input_filter="int", **input_kw)
        time_box.add_widget(self.h_in)
        time_box.add_widget(cn_label(":", size=14, h=38, color=(0.70,0.85,1.0,1), h_align="center"))
        time_box.add_widget(self.m_in)
        time_box.add_widget(cn_label(":", size=14, h=38, color=(0.70,0.85,1.0,1), h_align="center"))
        time_box.add_widget(self.s_in)
        add_row("时 : 分 : 秒", time_box)

        self.yd_spin = Spinner(text="自动推算", values=["自动推算", "阳遁", "阴遁"], **spin_kw)
        add_row("阴阳遁", self.yd_spin)
        self.ju_spin = Spinner(text="自动推算", values=["自动推算"]+[str(i) for i in range(1,10)], **spin_kw)
        add_row("局数", self.ju_spin)

        # 定局法切换（拆补法为默认原逻辑；置闰法按古法超神接气·闰奇；旬时法不拆不闰、直接按时辰旬加/减局）
        self.jufa_mode = "拆补"
        jufa_row = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(4))
        btn_cb = Button(text="拆补法", font_name=_CN_FONT, font_size="12sp", bold=True,
                        background_normal="", background_color=(0.16,0.34,0.52,1), color=(0.78,0.95,1.0,1))
        btn_zr = Button(text="置闰法", font_name=_CN_FONT, font_size="12sp", bold=True,
                        background_normal="", background_color=(0.12,0.18,0.30,1), color=(0.72,0.80,0.95,1))
        btn_xs = Button(text="旬时法", font_name=_CN_FONT, font_size="12sp", bold=True,
                        background_normal="", background_color=(0.30,0.20,0.42,1), color=(0.90,0.80,1.0,1))
        def _set_jufa(mode):
            self.jufa_mode = mode
            btn_cb.background_color = (0.16,0.34,0.52,1) if mode == "拆补" else (0.12,0.18,0.30,1)
            btn_zr.background_color = (0.16,0.34,0.52,1) if mode == "置闰" else (0.12,0.18,0.30,1)
            btn_xs.background_color = (0.30,0.20,0.42,1) if mode == "旬时" else (0.12,0.18,0.30,1)
        btn_cb.bind(on_press=lambda b: _set_jufa("拆补"))
        btn_zr.bind(on_press=lambda b: _set_jufa("置闰"))
        btn_xs.bind(on_press=lambda b: _set_jufa("旬时"))
        jufa_row.add_widget(btn_cb)
        jufa_row.add_widget(btn_zr)
        jufa_row.add_widget(btn_xs)
        add_row("定局法", jufa_row)

        form_card.add_widget(form)
        form_scroll.add_widget(form_card)
        main.add_widget(form_scroll)

        btn_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(10))
        btn_calc = Button(text="✦  开始排盘  ✦", font_name=_CN_FONT, font_size="15sp", bold=True,
                          background_normal="", background_color=(0.12,0.22,0.45,1), color=(0.70,0.92,1.0,1))
        btn_calc.bind(on_press=self.on_calc)
        btn_hou = Button(text="✧  七十二候详解  ✧", font_name=_CN_FONT, font_size="13sp",
                         background_normal="", background_color=(0.08,0.30,0.38,1), color=(0.72,0.92,0.95,1))
        btn_hou.bind(on_press=self.on_show_hou)
        btn_row.add_widget(btn_calc)
        btn_row.add_widget(btn_hou)
        btn_game = Button(text="☯  修仙小游戏  ☯", font_name=_CN_FONT, font_size="13sp",
                          background_normal="", background_color=(0.28,0.10,0.36,1), color=(0.95,0.85,1.0,1))
        btn_game.bind(on_press=self.open_mini_game)
        btn_row.add_widget(btn_game)
        main.add_widget(btn_row)

        self.result_scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.result_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8), padding=[0,dp(4),0,dp(16)])
        self.result_box.bind(minimum_height=self.result_box.setter("height"))
        self.result_scroll.add_widget(self.result_box)
        main.add_widget(self.result_scroll)

        tip = Card(bg=(0.08,0.05,0.18,0.9), radius=12, size_hint_y=None, height=dp(78),
                   padding=dp(14), orientation="vertical")
        tip.add_widget(cn_label("填写上方信息后，点击「开始排盘」", size=13, color=(0.65, 0.68, 0.85, 1), h=28, halign="center"))
        tip.add_widget(cn_label("排盘完成后点击九宫格 → 神煞 + 机锋六气 + 粒子特效", size=11, color=(0.55, 0.62, 0.80, 1), h=24, halign="center"))
        self.result_box.add_widget(tip)

        root.add_widget(main)
        root.add_widget(make_yongshen_panel(self))
        return root

    # ---------- 宫位弹窗（已加固，不再闪退）----------
    def open_gong_shensha_popup(self, gong_num):
        try:
            info = GONG_SHEN_SHA.get(gong_num)
            if not info:
                self._show_error(f"宫位 {gong_num} 数据不存在")
                return

            content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(6))
            
            # 标题
            title_lbl = cn_label(f"【{info['gong_name']}】四柱神煞参考", size=15, bold=True,
                                 color=(0.62,0.85,1.0,1), h=30)
            content.add_widget(title_lbl)

            scroll = ScrollView(size_hint=(1, 1), bar_width=dp(4), do_scroll_x=False)
            inner = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(4), padding=[0, 0, 0, dp(10)])
            inner.bind(minimum_height=inner.setter("height"))

            def add_line(txt, size=12, bold=False, color=(0.85, 0.90, 0.98, 1)):
                lbl = cn_label(txt, size=size, bold=bold, color=color, h=max(22, size + 8))
                inner.add_widget(lbl)

            add_line("说明：九宫映射四柱常用神煞，结合盘面星门、天干地支综合参考", 10, False, (0.62, 0.68, 0.85, 1))
            add_line("─" * 26, 10, False, (0.40, 0.50, 0.75, 1))

            for line in info.get("si_zhu_shensha", []):
                add_line(f"• {line}", 13)

            add_line("─" * 26, 10, False, (0.40, 0.50, 0.75, 1))
            add_line("【机锋六气信息】", 14, True, (0.55, 0.85, 0.92, 1))

            # 安全获取机锋数据（未排盘时也不会崩）
            current_data = jifeng_liuqi_all_gong.get(gong_num, {}) if jifeng_liuqi_all_gong else {}
            
            for key, prefix in [
                ("tianxing", "天星"), ("tianmen", "天门"), ("tiangong", "天宫"),
                ("digong", "地宫"), ("dimen", "地门"), ("dixing", "地星")
            ]:
                val = current_data.get(key, "暂无数据（请先排盘）")
                add_line(f"• {prefix}：{val}", 12)

            rule = current_data.get("wangshuai_rule", "暂无规则（请先排盘）")
            add_line(f"旺衰规则：{rule}", 11, False, (0.62, 0.68, 0.82, 1))

            add_line("─" * 26, 10, False, (0.40, 0.50, 0.75, 1))
            add_line("【十二长生（天地盘干）】", 14, True, (0.80, 0.85, 0.95, 1))
            tcs = getattr(self, "tianpan_changsheng", {}).get(gong_num, "") if hasattr(self, "tianpan_changsheng") else ""
            dcs = getattr(self, "dipan_changsheng", {}).get(gong_num, "") if hasattr(self, "dipan_changsheng") else ""
            add_line(f"• 天盘干长生：{tcs or '暂无数据（请先排盘）'}", 12)
            add_line(f"• 地盘干长生：{dcs or '暂无数据（请先排盘）'}", 12)

            add_line("─" * 26, 10, False, (0.40, 0.50, 0.75, 1))
            add_line("【十二值神（以时辰起青龙）】", 14, True, (0.55, 0.85, 0.95, 1))
            zhi_shen = getattr(self, "gong_shi_zhi_shen", {}).get(gong_num, "") if hasattr(self, "gong_shi_zhi_shen") else ""
            add_line(f"• 本宫值神：{zhi_shen or '暂无数据（请先排盘）'}", 12)

            add_line("─" * 26, 10, False, (0.40, 0.50, 0.75, 1))
            add_line("【天门地户 / 旬空 / 驿马】", 14, True, (0.90, 0.65, 0.95, 1))
            tm_dh = TIANMEN_DIHU_GONG.get(gong_num, "")
            add_line(f"• 天门地户：{tm_dh or '无（固定在乾6宫=天门，巽4宫=地户）'}", 12)
            kw_pair = getattr(self, "kongwang_zhi_pair", None)
            kw_gongs = getattr(self, "kongwang_gongs", set())
            if kw_pair:
                kw_status = f"是（旬空地支：{kw_pair[0]}{kw_pair[1]}）" if gong_num in kw_gongs else f"否（今日旬空地支：{kw_pair[0]}{kw_pair[1]}）"
            else:
                kw_status = "暂无数据（请先排盘）"
            add_line(f"• 日计空亡：{kw_status}", 12)
            ym_zhi = getattr(self, "yima_zhi", "")
            ym_gongs = getattr(self, "yima_gongs", set())
            if ym_zhi:
                ym_status = f"是（驿马地支：{ym_zhi}）" if gong_num in ym_gongs else f"否（本时驿马地支：{ym_zhi}）"
            else:
                ym_status = "暂无数据（请先排盘）"
            add_line(f"• 时计马星：{ym_status}", 12)

            add_line("─" * 26, 10, False, (0.40, 0.50, 0.75, 1))
            add_line("【六亲（以时干为「我」）】", 14, True, (0.80, 0.68, 1.0, 1))
            t_lq = getattr(self, "tianpan_liuqin", {}).get(gong_num, "") if hasattr(self, "tianpan_liuqin") else ""
            d_lq = getattr(self, "dipan_liuqin", {}).get(gong_num, "") if hasattr(self, "dipan_liuqin") else ""
            add_line(f"• 天盘干六亲：{t_lq or '暂无数据（请先排盘）'}", 12)
            add_line(f"• 地盘干六亲：{d_lq or '暂无数据（请先排盘）'}", 12)

            scroll.add_widget(inner)
            content.add_widget(scroll)

            # 关闭按钮
            close_btn = Button(
                text="关闭", size_hint_y=None, height=dp(42),
                font_name=_CN_FONT, background_normal="",
                background_color=(0.30,0.14,0.42,1), color=(1.0,0.72,0.95,1)
            )
            content.add_widget(close_btn)

            popup = Popup(
                title=f"☯ {info['gong_name']}",
                content=content,
                size_hint=(0.92, 0.80),
                title_size="15sp",
                title_color=(0.62,0.85,1.0,1),
                separator_color=(0.35, 0.55, 0.95, 1),
                background_color=(0.06, 0.03, 0.14, 0.98),
                auto_dismiss=True
            )
            close_btn.bind(on_press=popup.dismiss)
            popup.open()

        except Exception as e:
            import traceback
            traceback.print_exc()
            self._show_error(f"打开宫位信息失败：{str(e)}")

    def open_hou_pigua_window(self):
        try:
            _precompute_hou_lookup()
            _precompute_pigua_lookup()
            data = current_hou_data
            cur_hou = data.get("hou_name", "")
            cur_jq = data.get("jieqi_name", "")
            cur_pigua = data.get("pi_gua", "")
            cur_yao = data.get("yao_pos", "")

            content = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(6))

            scroll = ScrollView(size_hint=(1, 1), bar_width=dp(4), do_scroll_x=False)
            inner = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(4), padding=[0, 0, 0, dp(10)])
            inner.bind(minimum_height=inner.setter("height"))

            def add_lbl(txt, size=12, bold=False, color=(0.85, 0.90, 0.98, 1), h=None):
                lbl_h = h if h else max(20, size + 8)
                inner.add_widget(cn_label(txt, size=size, bold=bold, color=color, h=lbl_h))

            def add_separator(color=(0.40, 0.50, 0.75, 1)):
                inner.add_widget(cn_label("─" * 30, 10, False, color, h=14))

            def add_card_header(title, color=(0.62, 0.85, 1.0, 1)):
                inner.add_widget(cn_label(f"【{title}】", 13, True, color, h=28))

            # ── 当前状态卡片 ──
            add_card_header("当前时空气候状态", (0.62, 0.85, 1.0, 1))
            if cur_hou:
                yy_text = ""
                hou_info = _HOU_LOOKUP_TABLE.get(cur_hou, {}) if _HOU_LOOKUP_TABLE else {}
                if hou_info:
                    yy = hou_info.get("yinyang", "")
                    wx = hou_info.get("wuxing", "")
                    yy_text = f"  [{wx}·{yy}]" if wx else ""
                add_lbl(f"节气：{cur_jq}    候：{cur_hou}（{data.get('hou_rank', '')}）{yy_text}", 12, True, (0.65, 0.90, 1.0, 1))
                add_lbl(f"辟卦：{cur_pigua}    爻位：{cur_yao}", 12, True, (0.75, 0.60, 1.0, 1))
                add_lbl(f"黄经：{data.get('hou_start_hj', 0):.1f}° ~ {data.get('hou_end_hj', 0):.1f}°", 11, False, (0.55, 0.90, 0.92, 1))
                if data.get("solar_longitude") is not None:
                    add_lbl(f"真太阳黄经：{data['solar_longitude']:.2f}°（定气法）", 11, False, (0.55, 0.90, 0.92, 1))
                    _hp = data.get("hou_progress", 0.0)
                    _hfd = int(_hp * 20)
                    _hbar = "█" * _hfd + "░" * (20 - _hfd)
                    add_lbl(f"本候进度：{_hbar} {_hp*100:.1f}%", 11, False, (0.55, 0.90, 0.92, 1))
                if data.get("hou_in_gua"):
                    add_lbl(f"当值：{data['pi_gua']}·{data['yao_pos']}（本卦第{data['hou_in_gua']}候）", 11, True, (0.60, 0.85, 1.0, 1))
                if data.get("hou_end_time"):
                    add_lbl(f"交入下一候（北京时间）：{data['hou_end_time']}", 11, False, (0.55, 0.90, 0.92, 1))
            else:
                add_lbl("暂未排盘，请先点击「开始排盘」", 12, False, (0.62, 0.68, 0.85, 1))

            add_separator((0.45, 0.55, 0.80, 1))

            # ── 当前辟卦详解 ──
            if cur_pigua:
                short = cur_pigua.split(" ")[0].replace("卦", "")
                pig_info = None
                for key, val in PIGUA_ENHANCED.items():
                    if key.replace("卦", "") == short or key == cur_pigua.split(" ")[0]:
                        pig_info = val
                        break
                if pig_info:
                    add_card_header(f"{cur_pigua}·卦象详解", (0.60,0.80,1.0,1))
                    yao_lines = get_gua_symbol_lines(pig_info["yao_type"])
                    yao_names = ["上爻", "五爻", "四爻", "三爻", "二爻", "初爻"]
                    add_lbl(f"五行：{pig_info['wuxing']}    性质：{pig_info['nature']}", 12, True, (0.60, 0.85, 0.90, 1))
                    add_lbl(f"卦义：{pig_info['meaning']}", 12, False, (0.70, 0.80, 0.95, 1))
                    _m = PI_GUA_MONTH.get(short, "")
                    _xx = PI_GUA_XIAO_XI.get(short, "")
                    if _m or _xx:
                        add_lbl(f"月建：{_m}    阴阳消长：{_xx}", 11, False, (0.70, 0.80, 0.95, 1))
                    for j, (yl, yn) in enumerate(zip(yao_lines, yao_names)):
                        is_cur = (yn == cur_yao)
                        marker = " ← 当前" if is_cur else ""
                        line_color = (0.55, 0.85, 1.0, 1) if is_cur else (0.65, 0.72, 0.85, 1)
                        line_bold = is_cur
                        add_lbl(f"  {yn}：{yl}（{pig_info['yao_type'][j]}）{marker}", 12, line_bold, line_color)
                    add_separator((0.45, 0.55, 0.80, 1))

            # ── 十二辟卦总表 ──
            add_card_header("十二辟卦总表", (0.55, 0.70, 0.95, 1))
            for pig in PI_GUA_ASTRONOMY:
                raw = pig["gua"].split(" ")[0]
                short = raw.replace("卦", "")
                is_cur = short in cur_pigua if cur_pigua else False
                pig_enh = PIGUA_ENHANCED.get(raw, {})
                wx = pig_enh.get("wuxing", "")
                nature = pig_enh.get("nature", "")
                yao_type = pig_enh.get("yao_type", [])
                symbol_str = "".join(get_gua_symbol_lines(yao_type)) if yao_type else ""
                line_color = (0.55, 0.85, 1.0, 1) if is_cur else (0.68, 0.76, 0.90, 1)
                add_lbl(f"{'▸ ' if is_cur else '  '}{short}卦 [{wx}] {symbol_str}", 12, is_cur, line_color)
                add_lbl(f"    {pig['desc']}｜{nature}｜{PI_GUA_MONTH.get(short, '')}", 10, False, (0.50, 0.58, 0.75, 1))

            add_separator((0.45, 0.55, 0.80, 1))

            # ── 七十二候详表 ──
            add_card_header("七十二候详表", (0.55, 0.85, 0.92, 1))
            for jq in JIEQI_HOLIST:
                name = jq["name"]
                details = HOU_DETAILS.get(name, [])
                is_cur_jq = (name == cur_jq)
                jq_color = (0.62, 0.88, 1.0, 1) if is_cur_jq else (0.68, 0.76, 0.90, 1)
                add_lbl(f"{'▸ ' if is_cur_jq else '  '}{name}（{jq['huangjing']}°）", 12, is_cur_jq, jq_color)
                for i, hou_name in enumerate(jq["hou"]):
                    is_cur_hou = (hou_name == cur_hou and name == cur_jq)
                    rank = ["初候", "次候", "末候"][i]
                    if i < len(details):
                        wx = details[i][1]
                        yy = details[i][2]
                        extra = f" [{wx}·{yy}]"
                    else:
                        extra = ""
                    hou_color = (0.55, 0.85, 1.0, 1) if is_cur_hou else (0.68, 0.74, 0.85, 1)
                    marker = " ◀" if is_cur_hou else ""
                    add_lbl(f"    {rank}：{hou_name}{extra}{marker}", 11, is_cur_hou, hou_color)

            add_separator((0.45, 0.55, 0.80, 1))

            # ── 推算规则 ──
            add_card_header("推算规则（定气法）", (0.55, 0.70, 0.95, 1))
            add_lbl("二十四节气：太阳黄经每15°交一气（定气法，以真太阳黄经实测）", 11)
            add_lbl("七十二候：每个节气均分3候，每候太阳黄经跨度5°", 11)
            add_lbl("十二辟卦：按太阳黄经30°区间划分，每卦统辖2节气（6候）", 11)
            add_lbl("六爻分配：每卦六爻与所辖六候一一对应，一爻当值一候", 11)
            add_lbl("爻位推法：以冬至初候为复卦初爻，逐候递进，周而复始", 11)

            scroll.add_widget(inner)
            content.add_widget(scroll)

            close_btn = Button(text="关闭", size_hint_y=None, height=dp(42), font_name=_CN_FONT,
                               background_normal="", background_color=(0.08,0.32,0.40,1), color=(0.75,0.95,0.92,1))
            content.add_widget(close_btn)

            popup = Popup(title="✧ 七十二候 · 十二辟卦详解", content=content, size_hint=(0.94, 0.88),
                          title_size="14sp", title_color=(0.55, 0.88, 0.95, 1),
                          separator_color=(0.20, 0.50, 0.65, 1),
                          background_color=(0.05, 0.05, 0.16, 0.98))
            close_btn.bind(on_press=popup.dismiss)
            popup.open()
        except Exception as e:
            self._show_error(f"打开候详解失败：{str(e)}")

    def on_show_hou(self, instance):
        self.open_hou_pigua_window()

    def spawn_rune_ring(self, x, y, ch="☯", n=12):
        """在指定坐标向外喷一圈符文（指令即建即入池，后续只更新属性）"""
        if not hasattr(self, "runes"):
            return
        w = max(self.runes.width, 1.0)
        h = max(self.runes.height, 1.0)
        with self.runes.canvas.before:
            for i in range(n):
                rune = self.runes._new_rune(w, h)
                ang = (i / n) * math.pi * 2 + random.uniform(-0.2, 0.2)
                rune["ch"] = ch
                rune["size"] = random.uniform(16, 30)
                rune["x"] = x + math.cos(ang) * random.uniform(14, 26)
                rune["y"] = y + math.sin(ang) * random.uniform(14, 26)
                rune["vy"] = random.uniform(0.6, 1.8)
                rune["alpha"] = random.uniform(0.40, 0.65)
                rune["color"] = random.choice([(0.60, 0.85, 1.0), (0.92, 0.80, 1.0), (0.75, 1.00, 0.92)])
                self.runes._build_rune_insts(rune)
                self.runes.runes.append(rune)

    def _pulse_header(self, dt):
        """标题栏边框呼吸光效：低开销，每帧仅更新一次 rgba"""
        try:
            if not hasattr(self, "header_card"):
                return
            self._header_t += dt
            a = 0.40 + 0.30 * math.sin(self._header_t * 1.4)
            self.header_card._border_col.rgba = (0.62, 0.90, 1.0, a)
        except Exception:
            pass

    def _on_header_aura(self, *a):
        """标题栏轻微呼吸光效"""
        pass

    def open_mini_game(self, instance=None):
        """打开修仙小游戏独立窗口（纯新增，不影响排盘逻辑）"""
        try:
            game = XianxiaMiniGame(app_ref=self)
            self._last_game = game
            close_btn = Button(text="退出游戏", size_hint_y=None, height=dp(42),
                               font_name=_CN_FONT, background_normal="",
                               background_color=(0.25,0.15,0.35,1), color=(1.0,0.9,0.7,1))
            game.add_widget(close_btn)
            popup = Popup(title="☯ 修仙问道 · 小游戏", content=game, size_hint=(0.94, 0.80),
                          title_size="15sp", title_color=(1.0,0.88,0.45,1),
                          separator_color=(0.75,0.55,0.15,1),
                          background_color=(0.06,0.03,0.14,0.98))
            close_btn.bind(on_press=popup.dismiss)
            popup.bind(on_dismiss=lambda *a: game.stop())
            popup.open()
        except Exception as e:
            import traceback
            traceback.print_exc()
            self._show_error(f"打开小游戏失败：{str(e)}")

    def on_calc(self, instance):
        self.result_box.clear_widgets()
        if hasattr(self, "bg"):
            try:
                self.bg.burst(Window.width/2, Window.height*0.75, n=40)
            except Exception:
                pass
        try:
            self.spawn_rune_ring(Window.width/2, Window.height*0.78, ch="☯", n=14)
        except Exception:
            pass
        try:
            birth_type = self.cal_spin.text
            year = int(self.year_in.text)
            month = int(self.month_in.text)
            day = int(self.day_in.text)
            hh = int(self.h_in.text)
            mm = int(self.m_in.text)
            ss = int(self.s_in.text)
            city_name = self.city_spin.text.strip()

            if city_name not in city_longitude:
                self._show_error("请选择城市！")
                return
            local_lon, local_lat = city_longitude[city_name]
            if not (0 <= hh <= 23 and 0 <= mm <= 59 and 0 <= ss <= 59):
                self._show_error("时分秒数值非法！")
                return

            if birth_type == "公历":
                std_solar = Solar.fromYmdHms(year, month, day, hh, mm, ss)
            else:
                std_solar = Lunar.fromYmdHms(year, month, day, hh, mm, ss).getSolar()
            std_y, std_m, std_d = std_solar.getYear(), std_solar.getMonth(), std_solar.getDay()
            std_h, std_min, std_sec = std_solar.getHour(), std_solar.getMinute(), std_solar.getSecond()

            true_dt, lon_corr, eot_corr, total_corr = calc_true_solar_datetime(std_y, std_m, std_d, std_h, std_min, std_sec, local_lon)
            true_year, true_month, true_day = true_dt.year, true_dt.month, true_dt.day
            true_h, true_m, true_s = true_dt.hour, true_dt.minute, true_dt.second

            if birth_type == "公历":
                base_solar = Solar.fromYmdHms(true_year, true_month, true_day, true_h, true_m, true_s)
            else:
                base_solar = Lunar.fromYmdHms(true_year, true_month, true_day, true_h, true_m, true_s).getSolar()

            lunar_result = base_solar.getLunar()
            year_zhu = lunar_result.getYearInGanZhi()
            month_zhu = lunar_result.getMonthInGanZhi()
            day_zhu = lunar_result.getDayInGanZhi()
            hour_zhu = lunar_result.getTimeInGanZhi()
            shi_gan = hour_zhu[0]

            cur_jq = get_current_jieqi(base_solar)
            if cur_jq is None:
                self._show_error("获取不到当前节气！")
                return
            # 农历库在年界附近会给节气返回英文键（DONG_ZHI 等），统一转回中文，否则阴阳遁查表会失败
            cur_jq = normalize_jieqi_name(cur_jq)

            # 定气法：以真太阳黄经精确推算七十二候与十二辟卦（替代原时间线性近似）
            _hou_info = get_hou_pigua_by_longitude(calc_true_solar_longitude(base_solar), cur_jq)
            hou_name = _hou_info["hou_name"]
            hou_rank = _hou_info["hou_rank"]
            hou_s_hj = _hou_info["hou_start_hj"]
            hou_e_hj = _hou_info["hou_end_hj"]
            pigua_name = _hou_info["pi_gua"]
            yao_name = _hou_info["yao_pos"]
            current_hou_data.update({
                "jieqi_name": cur_jq, "hou_name": hou_name, "hou_rank": hou_rank,
                "hou_start_hj": hou_s_hj, "hou_end_hj": hou_e_hj,
                "pi_gua": pigua_name, "yao_pos": yao_name, "true_jd": base_solar.getJulianDay(),
                "solar_longitude": _hou_info["solar_longitude"],
                "hou_progress": _hou_info["hou_progress"],
                "term_progress": _hou_info["term_progress"],
                "hou_index": _hou_info["hou_index"],
                "hou_in_gua": _hou_info["hou_in_gua"],
                "pi_gua_short": _hou_info["pi_gua_short"],
                "pi_gua_window": _hou_info["pi_gua_window"],
                "pi_index": _hou_info["pi_index"],
                "hou_end_time": calc_solar_by_longitude(_hou_info["hou_end_hj"] % 360.0, base_solar).toYmdHms(),
            })

            day_gz = base_solar.getLunar().getDayInGanZhi()
            is_yangdun = False
            ju = 0
            yuan_idx, yuan = 0, "上元"
            fu_tou = day_gz
            # 定局法分派：拆补法按规范三元切分（交节起）；置闰法按超神接气·闰奇窗口链
            zr_note = ""
            zr_log = None
            zinfo = None
            if getattr(self, "jufa_mode", "拆补") == "旬时" \
                    and self.yd_spin.text == "自动推算" and self.ju_spin.text == "自动推算":
                try:
                    # 旬时定局法：不置闰不拆补，直接按当前节气的第几元定基础局；
                    # 甲子旬十个时辰用基础局，甲戌旬起阳遁每旬+1局、阴遁每旬-1局
                    xs = calc_xunshi_dingju(base_solar, cur_jq)
                    if xs[0] is None:
                        self._show_error(f"节气【{cur_jq}】不在阴阳遁表中！")
                        return
                    is_yangdun, ju, yuan_idx, yuan, xun_seq, xun_name, base_ju = xs
                    zr_note = f"旬时法：{cur_jq}{yuan}基础{('阳' if is_yangdun else '阴')}{base_ju}局，{xun_name}旬{'加' if is_yangdun else '减'}{xun_seq}局"
                    fu_tou = xun_name
                except Exception:
                    zr_note = ""
            elif getattr(self, "jufa_mode", "拆补") == "置闰" \
                    and self.yd_spin.text == "自动推算" and self.ju_spin.text == "自动推算":
                try:
                    zinfo = calc_zhirun_ju_info(base_solar, cur_jq)
                    eff_jq = zinfo["eff_jq"]
                    yuan_idx, yuan = zinfo["yuan_idx"], zinfo["yuan"]
                    if eff_jq in yang_ju_table:
                        is_yangdun = True
                        ju = yang_ju_table[eff_jq][yuan_idx]
                    elif eff_jq in yin_ju_table:
                        is_yangdun = False
                        ju = yin_ju_table[eff_jq][yuan_idx]
                    zr_note = calc_zhirun_remark(zinfo)
                    fu_tou = zinfo["f_solar"].getLunar().getDayInGanZhi() if zinfo["f_solar"] else day_gz
                except Exception:
                    zr_note = ""
            else:
                cur_jq_dt = _jq_jiaojie_dt(cur_jq, base_solar)
                if cur_jq_dt.getJulianDay() > base_solar.getJulianDay():
                    cur_jq_dt = Solar.fromJulianDay(cur_jq_dt.getJulianDay() - 365.2422)
                _d_gz, fu_tou, yuan_idx, yuan = get_futou_info(base_solar)
                if cur_jq in yang_ju_table:
                    is_yangdun = True
                    ju = yang_ju_table[cur_jq][yuan_idx]
                elif cur_jq in yin_ju_table:
                    is_yangdun = False
                    ju = yin_ju_table[cur_jq][yuan_idx]
                else:
                    self._show_error(f"节气【{cur_jq}】不在阴阳遁表中！")
                    return

            # 算法调试日志（规范：任何排盘前必须先输出：流派、触发条件变量、最终局数）
            prev_jq_dt = _jq_jiaojie_dt(_prev_jieqi_name(cur_jq), base_solar)
            if prev_jq_dt.getJulianDay() > base_solar.getJulianDay():
                prev_jq_dt = Solar.fromJulianDay(prev_jq_dt.getJulianDay() - 365.2422)
            if getattr(self, "jufa_mode", "拆补") == "旬时":
                # 旬时法调试日志
                zr_log = [
                    ("【算法调试日志】", True),
                    (f"流派：旬时定局法（不置闰不拆补）｜Target_Time：{base_solar.toYmdHms()}", False),
                    (f"节气：{cur_jq}｜当前元：{yuan}｜基础局：{'阳遁' if is_yangdun else '阴遁'}{base_ju}局", False),
                    (f"时柱：{base_solar.getLunar().getTimeInGanZhi()}｜时辰旬：{fu_tou}旬（旬序{xun_seq}）", False),
                    (f"定局：{'阳遁' if is_yangdun else '阴遁'}{ju}局（基础{'加' if is_yangdun else '减'}{xun_seq}局）", True),
                ]
            elif getattr(self, "jufa_mode", "拆补") == "置闰" and zinfo:
                if zinfo["f_solar"] is not None:
                    f_s = zinfo["f_solar"]
                    nxt_f_s = Solar.fromJulianDay(f_s.getJulianDay() + 15.0)
                    cur_jj_txt = f"上元符头 {f_s.getLunar().getDayInGanZhi()}日（{f_s.getYear()}-{f_s.getMonth():02d}-{f_s.getDay():02d}）"
                    nxt_jj_txt = f"上元符头 {nxt_f_s.getLunar().getDayInGanZhi()}日（{nxt_f_s.getYear()}-{nxt_f_s.getMonth():02d}-{nxt_f_s.getDay():02d}）"
                else:
                    cur_jj_txt, nxt_jj_txt = "未知", "未知"
                if zinfo["jieqi_days"] > 0:
                    sc_txt = f"超神{zinfo['jieqi_days']}日"
                elif zinfo["jieqi_days"] < 0:
                    sc_txt = f"接气{-zinfo['jieqi_days']}日"
                else:
                    sc_txt = "正授（0日）"
                leap_txt = f"是（Leap_Term={zinfo['eff_jq']}，窗口{zinfo['win_len']:.0f}天）" if zinfo["leap"] else "否"
                zr_log = [
                    ("【算法调试日志】", True),
                    (f"流派：置闰法｜Target_Time：{base_solar.toYmdHms()}", False),
                    (f"Solar_Term_Time（当前节气交节）：{cur_jq} {_fmt_jq_time(base_solar, cur_jq)}", False),
                    (f"Prev_Solar_Term_Time（上一节气交节）：{_prev_jieqi_name(cur_jq)} {_fmt_jq_time(base_solar, _prev_jieqi_name(cur_jq))}", False),
                    (f"Current_Jia_Ji：{cur_jj_txt}", False),
                    (f"Next_Jia_Ji：{nxt_jj_txt}", False),
                    (f"超神/接气天数：{sc_txt}｜Is_Leap_Active：{leap_txt}", False),
                    (f"Yuan_Status：{yuan}｜最终局数：{'阳遁' if is_yangdun else '阴遁'}{ju}局", True),
                ]
            else:
                _pj, pj_s = _prev_jia_ji_gz(base_solar)
                _nj_n = _next_jia_ji_days(cur_jq_dt.getLunar().getDayInGanZhi())
                _nj_s = Solar.fromJulianDay(cur_jq_dt.getJulianDay() + _nj_n)
                zr_log = [
                    ("【算法调试日志】", True),
                    (f"流派：拆补法｜Target_Time：{base_solar.toYmdHms()}", False),
                    (f"Solar_Term_Time（当前节气交节）：{cur_jq} {_fmt_jq_time(base_solar, cur_jq)}", False),
                    (f"Prev_Solar_Term_Time（上一节气交节）：{_prev_jieqi_name(cur_jq)} {_fmt_jq_time(base_solar, _prev_jieqi_name(cur_jq))}", False),
                    (f"Current_Jia_Ji：{_pj}日（{pj_s.getYear()}-{pj_s.getMonth():02d}-{pj_s.getDay():02d}）", False),
                    (f"Next_Jia_Ji：{_nj_s.getLunar().getDayInGanZhi()}日（{_nj_s.getYear()}-{_nj_s.getMonth():02d}-{_nj_s.getDay():02d}）", False),
                    (f"超神/接气天数：不适用（拆补法不判超神）｜Is_Leap_Active：否", False),
                    (f"Yuan_Status：{yuan}｜最终局数：{'阳遁' if is_yangdun else '阴遁'}{ju}局", True),
                ]

            if self.yd_spin.text == "阳遁": is_yangdun = True
            elif self.yd_spin.text == "阴遁": is_yangdun = False
            if self.ju_spin.text != "自动推算": ju = int(self.ju_spin.text)

            dipan_qiyi = build_dipan_qiyi(ju, is_yangdun)
            xun_head_gz, xun_yi = get_xunshou_from_shizhu(hour_zhu)
            xunshou_gong = next((g for g in range(1,10) if dipan_qiyi[g] == xun_yi), 0)
            zhi_fu_xing = YUANDAN_XING[ji_gong(xunshou_gong)]
            zhi_shi_men = YUANDAN_MEN[ji_gong(xunshou_gong)]

            shigan_gong = next((g for g in range(1,10) if dipan_qiyi[g] == shi_gan), 0)
            shigan_gong_ji = ji_gong(shigan_gong)

            xing_origin_gong = {xing: g for g, xing in YUANDAN_XING.items()}
            gong_list_rotate = [1,8,3,4,9,2,7,6]
            tianpan_xing, tianpan_qiyi = {}, {}
            fu_index = XING_ORDER.index(zhi_fu_xing)
            fu_pos = gong_list_rotate.index(shigan_gong_ji)
            for i, xing in enumerate(XING_ORDER):
                new_pos = (fu_pos + (i - fu_index)) % 8
                target_g = gong_list_rotate[new_pos]
                tianpan_xing[target_g] = xing
                tianpan_qiyi[target_g] = dipan_qiyi[xing_origin_gong[xing]]

            xun_start_index = SIXTY_JIAZI.index(xun_head_gz)
            step_count = SIXTY_JIAZI.index(hour_zhu) - xun_start_index
            jiu_gong_path = [1,2,3,4,5,6,7,8,9]
            start_gong_idx = jiu_gong_path.index(ji_gong(xunshou_gong))
            final_idx = (start_gong_idx + step_count) % 9 if is_yangdun else (start_gong_idx - step_count) % 9
            zhi_shi_gong = jiu_gong_path[final_idx]

            tianpan_men = {}
            fu_men_idx = MEN_ORDER.index(zhi_shi_men)
            gong_rotate_seq = [1,8,3,4,9,2,7,6]
            fu_men_pos = gong_rotate_seq.index(ji_gong(zhi_shi_gong))
            for i in range(8):
                gg = gong_rotate_seq[(fu_men_pos + i) % 8]
                tianpan_men[gg] = MEN_ORDER[(fu_men_idx + i) % 8]

            tianpan_shen = {}
            gong_8seq = [1,8,3,4,9,2,7,6]
            pos_fu = gong_8seq.index(shigan_gong_ji)
            for i, shen in enumerate(SHEN_ORDER):
                pp = (pos_fu + i) % 8 if is_yangdun else (pos_fu - i) % 8
                tianpan_shen[gong_8seq[pp]] = shen

            yin_yang_txt = "阳遁" if is_yangdun else "阴遁"
            calc_jifeng_liuqi(tianpan_xing, tianpan_men, cur_jq)

            # 天盘干、地盘干 十二长生（新增，不影响原有排盘逻辑）
            tianpan_changsheng = calc_gong_changsheng(tianpan_qiyi)
            dipan_changsheng = calc_gong_changsheng(dipan_qiyi)
            self.tianpan_changsheng = tianpan_changsheng
            self.dipan_changsheng = dipan_changsheng

            # 以时辰排十二值神（十二青龙）（新增）
            hour_zhi = hour_zhu[1] if len(hour_zhu) > 1 else ""
            gong_shi_zhi_shen = calc_gong_shi_zhi_shen(hour_zhi)
            self.gong_shi_zhi_shen = gong_shi_zhi_shen

            # 天门地户（新增，固定宫位）
            self.tianmen_dihu_gong = TIANMEN_DIHU_GONG

            # 日计空亡（新增，以日柱所在旬计算）
            kw_zhi_1, kw_zhi_2 = get_kongwang_zhi(day_zhu)
            kongwang_gongs = set(get_gong_by_zhi(kw_zhi_1)) | set(get_gong_by_zhi(kw_zhi_2))
            self.kongwang_zhi_pair = (kw_zhi_1, kw_zhi_2)
            self.kongwang_gongs = kongwang_gongs

            # 时计马星（新增，以时支三合局定驿马）
            yima_zhi = get_yima_zhi(hour_zhi)
            yima_gongs = set(get_gong_by_zhi(yima_zhi)) if yima_zhi else set()
            self.yima_zhi = yima_zhi
            self.yima_gongs = yima_gongs

            # 以时干排天地盘干六亲（新增）
            tianpan_liuqin = calc_gong_liuqin(tianpan_qiyi, shi_gan)
            dipan_liuqin = calc_gong_liuqin(dipan_qiyi, shi_gan)
            self.tianpan_liuqin = tianpan_liuqin
            self.dipan_liuqin = dipan_liuqin

            # 展示信息卡片
            info_card = Card(bg=(0.07,0.04,0.16,0.94), radius=14, orientation="vertical",
                             size_hint_y=None, padding=[dp(12),dp(10)], spacing=dp(2))
            info_card.bind(minimum_height=info_card.setter("height"))
            def add_info(txt, size=11, bold=False, color=(0.85,0.90,0.98,1), h=22):
                info_card.add_widget(cn_label(txt, size=size, bold=bold, color=color, h=h))

            # 算法调试日志（规范要求：任何排盘前必须先输出流派、触发条件变量与最终局数）
            if zr_log:
                add_info(zr_log[0][0], 11, True, (0.55,0.55,0.68,1), 24)
                for _t, _b in zr_log[1:]:
                    add_info(_t, 10, _b, (0.55,0.55,0.68,1), 20)
            _jf_txt = getattr(self, "jufa_mode", "拆补")
            add_info(f"☯ 奇门遁甲（转盘·{_jf_txt}｜真太阳时｜定气七十二候）", 13, True, (0.60,0.85,1.0,1), 26)
            add_info(f"历法：{birth_type}　城市：{city_name}　经度：{local_lon:.2f}°　纬度：{local_lat:.2f}°", 10)
            add_info(f"输入标准时间：{std_y}年{std_m:02d}月{std_d:02d}日 {std_h:02d}:{std_min:02d}:{std_sec:02d}", 10)
            add_info(f"真太阳时修正：经度 {lon_corr:.2f}min｜均时差 {eot_corr:.2f}min｜合计 {total_corr:.2f}min", 10, False, (0.75,0.60,1.0,1))
            add_info(f"排盘真太阳时：{true_year}年{true_month:02d}月{true_day:02d}日 {true_h:02d}:{true_m:02d}:{true_s:02d}", 10, True, (0.75,0.65,1.0,1))
            add_info(f"农历：{lunar_result.toFullString()}", 10)
            add_info(f"节气：{cur_jq}｜候：{hou_name}【{hou_rank}】｜辟卦：{pigua_name}【{yao_name}】", 10, True, (0.45,0.85,0.95,1), 24)
            add_info(f"黄经区间：{hou_s_hj:.1f}° ~ {hou_e_hj:.1f}°", 10, False, (0.42,0.82,0.92,1))
            add_info(f"真太阳黄经：{_hou_info['solar_longitude']:.2f}°（定气法）", 10, False, (0.45,0.85,0.92,1))
            _precompute_hou_lookup()
            _hou_detail = _HOU_LOOKUP_TABLE.get(hou_name, {}) if _HOU_LOOKUP_TABLE else {}
            _wx = _hou_detail.get("wuxing", "")
            _yy = _hou_detail.get("yinyang", "")
            if _wx or _yy:
                add_info(f"候五行：{_wx}　候阴阳：{_yy}", 10, False, (0.55,0.85,0.85,1))
            _tp = current_hou_data.get("term_progress", 0.0)
            _hp = current_hou_data.get("hou_progress", 0.0)
            _filled = int(_tp * 20)
            _bar = "█" * _filled + "░" * (20 - _filled)
            add_info(f"节气进度：{_bar} {_tp*100:.1f}%", 10, False, (0.72,0.80,0.95,1))
            add_info(f"本候进度：{_hp*100:.1f}%｜交入下一候：{current_hou_data.get('hou_end_time', '')}", 10, False, (0.72,0.80,0.95,1))
            add_info(f"年柱：{year_zhu}　月柱：{month_zhu}　日柱：{day_zhu}　时柱：{hour_zhu}", 12, True)
            add_info(f"符头：{fu_tou}　旬首：{xun_head_gz}（遁于{xun_yi}）", 10)
            add_info(f"局式：{yin_yang_txt}{ju}局　{yuan}　值符：{zhi_fu_xing}　值使：{zhi_shi_men}", 11, True, (0.75,0.80,1.0,1))
            if zr_note:
                _zr_label = "置闰法" if getattr(self, "jufa_mode", "拆补") == "置闰" else "旬时法"
                add_info(f"定局法：{_zr_label}｜{zr_note}", 10, False, (0.85,0.72,0.50,1))
            self.pan_meta = {
                "yin_yang_txt": yin_yang_txt, "ju": ju, "yuan": yuan,
                "fu_tou": fu_tou, "xun_head": xun_head_gz, "xun_yi": xun_yi,
                "zhi_fu_xing": zhi_fu_xing, "zhi_shi_men": zhi_shi_men,
                "year_zhu": year_zhu, "month_zhu": month_zhu, "day_zhu": day_zhu,
                "hour_zhu": hour_zhu, "cur_jq": cur_jq, "hou_name": hou_name,
                "jufa": getattr(self, "jufa_mode", "拆补"), "zr_note": zr_note,
            }
            add_info("点击下方九宫格 → 查看本宫神煞与机锋六气", 9, False, (0.75,0.85,1.0,1))
            def _fit_info(*a): info_card.height = max(info_card.minimum_height, dp(200))
            info_card.bind(minimum_height=_fit_info)
            Clock.schedule_once(lambda dt: _fit_info(), 0)
            self.result_box.add_widget(info_card)

            # 九宫格
            gong_grid_id = [[4,9,2],[3,5,7],[8,1,6]]
            grid_card = Card(bg=(0.05,0.03,0.12,0.9), radius=14, orientation="vertical",
                             size_hint_y=None, height=dp(460), padding=dp(8))
            grid = GridLayout(cols=3, spacing=dp(6), size_hint_y=1)
            for row in gong_grid_id:
                for gong in row:
                    gua = BA_GUA_NAME.get(gong, "")
                    if gong == 5:
                        s, xing, tg, men = "【寄坤二宫】", "", "", ""
                        dg = dipan_qiyi.get(gong, "")
                    else:
                        s = tianpan_shen.get(gong, "")
                        xing = tianpan_xing.get(gong, "")
                        tg = tianpan_qiyi.get(gong, "")
                        dg = dipan_qiyi.get(gong, "")
                        men = tianpan_men.get(gong, "")
                    tcs = tianpan_changsheng.get(gong, "")
                    dcs = dipan_changsheng.get(gong, "")
                    zhi_shen = gong_shi_zhi_shen.get(gong, "")
                    tm_dh = TIANMEN_DIHU_GONG.get(gong, "")
                    marks = []
                    if tm_dh:
                        marks.append(tm_dh)
                    if gong in kongwang_gongs:
                        marks.append("旬空")
                    if gong in yima_gongs:
                        marks.append("驿马")
                    mark_line = "  ".join(marks)
                    t_lq = tianpan_liuqin.get(gong, "")
                    d_lq = dipan_liuqin.get(gong, "")
                    cell_text = (f"【{gua}{gong}】\n{s}\n{xing}\n天:{tg}  地:{dg}\n{men}\n"
                                 f"天生:{tcs} 地生:{dcs}\n值神:{zhi_shen}\n{mark_line}\n"
                                 f"天亲:{t_lq} 地亲:{d_lq}")
                    cell = GongCell(gong, text=cell_text, app_ref=self)
                    cell.bind(on_press=lambda btn, g=gong: self.open_gong_shensha_popup(g))
                    grid.add_widget(cell)
            grid_card.add_widget(grid)
            self.result_box.add_widget(grid_card)
            Clock.schedule_once(lambda dt: setattr(self.result_scroll, "scroll_y", 1), 0.08)
            Clock.schedule_once(lambda dt: self.bg.burst(Window.width/2, Window.height*0.4, n=50) if hasattr(self, "bg") else None, 0.15)

        except Exception as e:
            import traceback
            traceback.print_exc()
            self._show_error(f"运行异常：{str(e)}")

    def _show_error(self, msg):
        try:
            content = BoxLayout(orientation="vertical", padding=dp(18), spacing=dp(12))
            content.add_widget(cn_label(str(msg), size=14, color=(0.95,0.45,0.80,1), h=60, halign="center"))
            btn = Button(text="关闭", size_hint_y=None, height=dp(42), font_name=_CN_FONT,
                         background_normal="", background_color=(0.30,0.14,0.42,1), color=(0.8,0.85,1.0,1))
            popup = Popup(title="提示", content=content, size_hint=(0.82,0.35), title_size="15sp",
                          title_color=(0.45,0.85,0.95,1), separator_color=(0.65,0.35,0.85,1),
                          background_color=(0.07,0.03,0.14,0.97))
            btn.bind(on_press=popup.dismiss)
            content.add_widget(btn)
            popup.open()
        except Exception:
            print("错误提示也失败了:", msg)


# ===================== 修仙小游戏（独立窗口，全新追加，不改动任何原有功能）=====================
_REALMS = [
    ("炼气期", 100), ("筑基期", 500), ("金丹期", 2000), ("元婴期", 8000),
    ("化神期", 30000), ("炼虚期", 100000), ("合体期", 400000),
    ("大乘期", 1500000), ("渡劫期", 6000000), ("飞升仙境", -1),
]
_REALM_COLORS = [
    (0.70, 0.90, 1.0), (0.55, 0.85, 1.0), (0.55, 1.00, 0.85), (0.70, 1.00, 0.60),
    (1.00, 0.95, 0.55), (1.00, 0.80, 0.50), (1.00, 0.65, 0.55), (0.95, 0.60, 1.00),
    (0.80, 0.55, 1.00), (1.00, 0.90, 0.40),
]
_REALM_CUM = []
_s = 0
for _r in _REALMS:
    _s += _r[1] if _r[1] > 0 else 0
    _REALM_CUM.append(_s)

def _fmt_num(n):
    if n >= 100000000:
        return f"{n/100000000:.2f}亿"
    if n >= 10000:
        return f"{n/10000:.2f}万"
    return f"{int(n)}"

class XianxiaMiniGame(BoxLayout):
    """修仙挂机小游戏（独立窗口内容）：每秒自动涨修为，点击修炼/炼丹/采灵石/突破，
    借用主界面的粒子与符文特效做反馈；关闭窗口自动停止计时器"""

    def __init__(self, app_ref=None, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", dp(12))
        kwargs.setdefault("spacing", dp(8))
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.xiwei = 0.0          # 修为（累计，不扣除）
        self.lingshi = 0.0        # 灵石
        self.realm_idx = 0        # 当前境界下标
        self.auto_step = 2        # 每秒自动修炼速度（随境界提升）

        self._title = cn_label("☯ 修仙问道 · 挂机小游戏 ☯", size=15, bold=True,
                               color=(1.0, 0.85, 0.45, 1), h=30, halign="center")
        self.add_widget(self._title)
        self._status = cn_label("", size=13, color=(0.75, 0.95, 1.0, 1), h=58, halign="center")
        self.add_widget(self._status)
        self._bar = cn_label("", size=12, color=(0.95, 0.88, 0.60, 1), h=24, halign="center")
        self.add_widget(self._bar)

        btn_style = dict(font_name=_CN_FONT, size_hint_y=None, height=dp(46),
                         background_normal="", color=(1.0, 0.92, 0.70, 1))
        self._btn_xiu = Button(text="修炼（点击 +修为）", background_color=(0.10,0.25,0.45,1), font_size="15sp", **btn_style)
        self._btn_dan = Button(text="炼丹（耗 10 灵石）", background_color=(0.10,0.42,0.25,1), font_size="14sp", **btn_style)
        self._btn_kuang = Button(text="采灵石（+灵石）", background_color=(0.35,0.20,0.10,1), font_size="14sp", **btn_style)
        self._btn_tp = Button(text="冲击瓶颈（突破）", background_color=(0.42,0.12,0.32,1), font_size="14sp", **btn_style)
        row1 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        row1.add_widget(self._btn_xiu)
        row1.add_widget(self._btn_dan)
        row2 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        row2.add_widget(self._btn_kuang)
        row2.add_widget(self._btn_tp)
        self.add_widget(row1)
        self.add_widget(row2)

        self._tip = cn_label("境界越高自动修炼越快；点击任意按钮有灵气反馈。", size=10,
                             color=(0.62, 0.68, 0.85, 1), h=22, halign="center")
        self.add_widget(self._tip)

        self._btn_xiu.bind(on_press=self._act_xiu)
        self._btn_dan.bind(on_press=self._act_dan)
        self._btn_kuang.bind(on_press=self._act_kuang)
        self._btn_tp.bind(on_press=self._act_tp)

        self._timer = Clock.schedule_interval(self._tick, 1.0)
        self._refresh()

    # ---------- 工具 ----------
    def _fmt(self, n):
        return _fmt_num(n)

    def _fx(self, x, y, n=18, ch=None):
        """借用主界面粒子/符文特效做反馈"""
        if not self.app_ref:
            return
        try:
            if hasattr(self.app_ref, "bg") and self.app_ref.bg:
                self.app_ref.bg.burst(x, y, n=n)
        except Exception:
            pass
        try:
            if hasattr(self.app_ref, "runes") and self.app_ref.runes:
                self.app_ref.runes.spawn(x, y, ch=ch, n=4)
        except Exception:
            pass

    def _flash_gain(self, msg, warn=False):
        self._tip.text = msg
        self._tip.color = (1.0, 0.55, 0.40, 1) if warn else (0.65, 1.00, 0.70, 1)
        Clock.schedule_once(self._reset_tip_color, 1.6)

    def _reset_tip_color(self, dt):
        try:
            if self._tip:
                self._tip.color = (0.62, 0.68, 0.85, 1)
        except Exception:
            pass

    # ---------- 游戏逻辑 ----------
    def _tick(self, dt):
        self.xiwei += self.auto_step
        self.lingshi += 1.0
        self._refresh()

    def _act_xiu(self, *a):
        gain = 50 + random.randint(0, 40)
        self.xiwei += gain
        self._fx(self.center_x, self.center_y, n=20)
        self._flash_gain(f"修炼 +{gain} 修为")
        self._refresh()

    def _act_dan(self, *a):
        if self.lingshi < 10:
            self._flash_gain(f"灵石不足（{self._fmt(self.lingshi)}），先去采灵石！", warn=True)
            return
        self.lingshi -= 10
        gain = 300 + random.randint(0, 100)
        self.xiwei += gain
        self._fx(self.center_x, self.center_y, n=30, ch="丹")
        self._flash_gain(f"服丹 +{gain} 修为")
        self._refresh()

    def _act_kuang(self, *a):
        gain = 3 + random.randint(0, 4)
        self.lingshi += gain
        self._fx(self.center_x, self.center_y, n=12, ch="灵")
        self._flash_gain(f"采得灵石 +{gain}")
        self._refresh()

    def _act_tp(self, *a):
        if self.realm_idx >= len(_REALMS) - 1:
            self._fx(self.center_x, self.center_y, n=60, ch="道")
            self._flash_gain("已达飞升仙境，你就是天道！", warn=True)
            return
        next_cum = _REALM_CUM[self.realm_idx + 1]
        if self.xiwei < next_cum:
            self._flash_gain(f"突破需 {self._fmt(next_cum)} 修为，还差 {self._fmt(next_cum - self.xiwei)}", warn=True)
            return
        self.realm_idx += 1
        self.auto_step = 2 + self.realm_idx * 12
        self._fx(self.center_x, self.center_y, n=50, ch=None)
        self._flash_gain(f"突破成功！进入【{_REALMS[self.realm_idx][0]}】")
        self._refresh()

    def _refresh(self):
        name, need = _REALMS[self.realm_idx]
        c = _REALM_COLORS[self.realm_idx]
        self._status.color = (c[0], c[1], c[2], 1)
        if self.realm_idx >= len(_REALMS) - 1:
            pct = 1.0
            self._status.text = f"境界：【{name}】　修为：{self._fmt(self.xiwei)}"
            self._bar.text = f"✦✦✦ 已证大道 · 与天同寿 ✦✦✦　灵石：{self._fmt(self.lingshi)}"
        else:
            cur_cum = _REALM_CUM[self.realm_idx]
            nxt_cum = _REALM_CUM[self.realm_idx + 1]
            pct = max(0.0, min(1.0, (self.xiwei - cur_cum) / max(nxt_cum - cur_cum, 1.0)))
            self._status.text = f"境界：【{name}】　修为：{self._fmt(self.xiwei)}／{self._fmt(nxt_cum)}"
            bar = "█" * int(pct * 20) + "░" * (20 - int(pct * 20))
            self._bar.text = f"{bar} {pct*100:.1f}%　灵石：{self._fmt(self.lingshi)}　速度：+{self.auto_step}/秒"

    def stop(self):
        """窗口关闭时停止定时器，避免后台空转"""
        try:
            Clock.unschedule(self._timer)
        except Exception:
            pass

# ===================== 修仙小游戏 · 扩展元素（纯追加补丁：不改动任何既有代码行）=====================
# 以"包装原方法"的方式注入：灵根（被动速度加成）、灵宠（灵石投喂+每秒产出）、
# 功法（灵石升级+速度加成）、机缘事件（随机奖励），全部仅在游戏窗口内生效。
_XIANXIA_PETS = ["炎凤", "玄龟", "白泽", "九尾狐", "谛听", "金蟾", "青鸾", "饕餮"]
_PET_GRADE = ["凡品", "下品", "中品", "上品", "极品", "仙品"]
_XIANXIA_GONGFA = ["《太虚炼炁诀》", "《长生养元经》", "《九天引雷术》", "《混元一气功》"]
_JIYUAN_EVENTS = [
    ("云游偶得秘境，捡到前辈遗藏", 800, 0), ("忽逢天降甘霖，灵气灌顶", 1500, 0),
    ("灵田药圃成熟，收得灵药若干", 0, 120), ("击败山野妖物，缴获灵石", 0, 80),
    ("顿悟天道，修为暴涨", 2000, 0), ("遇到云游道人指点迷津", 0, 60),
    ("夜观星象，引动周天灵气", 1000, 100), ("采到万年灵参，大补", 1200, 30),
]

_orig_game_init = XianxiaMiniGame.__init__
_orig_game_tick = XianxiaMiniGame._tick
_orig_game_refresh = XianxiaMiniGame._refresh
_orig_game_stop = XianxiaMiniGame.stop


def __init__(self, app_ref=None, **kwargs):
    """包装原 __init__：构建完原界面后，追加灵根/灵宠/功法/机缘 四个新元素"""
    _orig_game_init(self, app_ref=app_ref, **kwargs)
    self.linggen = random.choice(["天灵根", "地灵根", "凡灵根", "杂灵根"])
    self.linggen_bonus = {"天灵根": 2.2, "地灵根": 1.6, "凡灵根": 1.3, "杂灵根": 1.0}[self.linggen]
    self.pet_name = random.choice(_XIANXIA_PETS)
    self.pet_level = 0
    self.pet_gain = 0.0
    self.gongfa_name = random.choice(_XIANXIA_GONGFA)
    self.gongfa_level = 0
    self._jy_t = random.uniform(18, 30)

    self._ext_status = cn_label("", size=10, color=(0.85, 0.90, 1.0, 1), h=24, halign="center")
    self.add_widget(self._ext_status)
    row3 = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
    self._btn_feed = Button(text="投喂灵宠", background_color=(0.22, 0.30, 0.12, 1), font_size="13sp",
                            font_name=_CN_FONT, size_hint_y=None, height=dp(40),
                            background_normal="", color=(0.95, 1.0, 0.80, 1))
    self._btn_gongfa = Button(text="参悟功法", background_color=(0.30, 0.18, 0.45, 1), font_size="13sp",
                              font_name=_CN_FONT, size_hint_y=None, height=dp(40),
                              background_normal="", color=(0.90, 0.85, 1.0, 1))
    row3.add_widget(self._btn_feed)
    row3.add_widget(self._btn_gongfa)
    self.add_widget(row3)
    self._ext_jy = cn_label("机缘之门尚未开启…", size=10, color=(0.75, 0.85, 0.95, 1), h=20, halign="center")
    self.add_widget(self._ext_jy)
    self._btn_feed.bind(on_press=self._act_feed)
    self._btn_gongfa.bind(on_press=self._act_gongfa)
    self._refresh()


def _tick(self, dt):
    """每帧追加：灵根+功法被动收益、灵宠产出、机缘计时触发"""
    _orig_game_tick(self, dt)
    self.xiwei += self.auto_step * (self.linggen_bonus - 1.0) * (1.0 + 0.5 * self.gongfa_level)
    self.xiwei += self.pet_gain
    self._jy_t -= dt
    if self._jy_t <= 0:
        self._jy_t = random.uniform(22, 38)
        self._trigger_jiyuan()
    self._refresh()


def _refresh(self):
    """包装原 _refresh：额外刷新新元素的状态栏与按钮文案（元素未就绪时安全跳过）"""
    _orig_game_refresh(self)
    try:
        if getattr(self, "linggen", None) is None:
            return
        grade = _PET_GRADE[min(self.pet_level // 3, len(_PET_GRADE) - 1)]
        self._ext_status.text = (f"灵根：{self.linggen}（速度×{self.linggen_bonus:.1f}）　"
                                 f"灵宠：{self.pet_name}·{grade}·{self.pet_level}阶（+{self._fmt(self.pet_gain)}/秒）　"
                                 f"功法：{self.gongfa_name}{self.gongfa_level}层")
        self._btn_feed.text = f"投喂灵宠（{5 * (self.pet_level + 1)}灵石）"
        self._btn_gongfa.text = f"参悟功法·{self.gongfa_level + 1}层（{20 * (self.gongfa_level + 1)}灵石）"
    except Exception:
        pass


def _act_feed(self, *a):
    cost = 5 * (self.pet_level + 1)
    if self.lingshi < cost:
        self._flash_gain(f"灵石不足（需 {cost}），先采灵石！", warn=True)
        return
    self.lingshi -= cost
    self.pet_level += 1
    self.pet_gain = 1.0 + 3.0 * self.pet_level
    self._fx(self.center_x, self.center_y, n=16, ch="宠")
    self._flash_gain(f"{self.pet_name} 修为至 {self.pet_level} 阶！")
    self._refresh()


def _act_gongfa(self, *a):
    cost = 20 * (self.gongfa_level + 1)
    if self.lingshi < cost:
        self._flash_gain(f"灵石不足（需 {cost}），先采灵石！", warn=True)
        return
    self.lingshi -= cost
    self.gongfa_level += 1
    self._fx(self.center_x, self.center_y, n=18, ch="功")
    self._flash_gain(f"{self.gongfa_name}修至第 {self.gongfa_level} 层，修炼速度+{int(self.gongfa_level * 50)}%！")
    self._refresh()


def _trigger_jiyuan(self):
    txt, xw, ls = random.choice(_JIYUAN_EVENTS)
    self.xiwei += xw
    self.lingshi += ls
    self._fx(self.center_x, self.center_y, n=24, ch="缘")
    self._ext_jy.text = f"【机缘】{txt}，修为+{self._fmt(xw)}" if xw else f"【机缘】{txt}，灵石+{ls}"
    Clock.schedule_once(self._clear_jy, 8.0)


def _clear_jy(self, dt):
    try:
        self._ext_jy.text = "机缘之门尚未开启…"
    except Exception:
        pass


def game_stop(self):
    """包装原 stop：沿用原计时器清理逻辑"""
    _orig_game_stop(self)


XianxiaMiniGame.__init__ = __init__
XianxiaMiniGame._tick = _tick
XianxiaMiniGame._refresh = _refresh
XianxiaMiniGame.stop = game_stop
XianxiaMiniGame._act_feed = _act_feed
XianxiaMiniGame._act_gongfa = _act_gongfa
XianxiaMiniGame._trigger_jiyuan = _trigger_jiyuan
XianxiaMiniGame._clear_jy = _clear_jy

# ===================== 修仙者人物模型（纯追加补丁：链式包装上一轮补丁，不改任何既有行）=====================
# 功能：游戏窗口顶部新增「修仙者立绘 + 属性面板」——
#   立绘：纯 Canvas 矢量绘制（足底光环/灵环/金顶灵光/法袍/腰带/环绕灵珠），
#         随境界自动变色、呼吸浮动，突破瞬间爆发金色光环；
#   面板：称号（随境界变化）+ 气血/法力/攻击/防御/战力（随境界、灵宠、功法、修为实时成长）

_CHAR_TITLES = ["凡胎俗骨", "炼气修士", "筑基真人", "金丹老祖", "元婴老怪",
                "化神大能", "炼虚真君", "合体散仙", "大乘圣尊", "飞升仙君"]


class XianxiaCharModel(Widget):
    """修仙者形象模型：单层 Canvas 指令池，逐帧只改属性，不重建画布"""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.realm = 0
        self.breath = 0.0
        self.flash_t = 0.0
        self._col = [0.70, 0.90, 1.00, 1.0]
        self._spark = []
        with self.canvas:
            self._disc_c = Color(0.5, 0.7, 1.0, 0.3)
            self._disc = Ellipse(pos=(0, 0), size=(1, 1))
            self._ring_c = Color(0.6, 0.8, 1.0, 0.5)
            self._rings = [Line(circle=(0, 0, 1), width=1.4) for _ in range(3)]
            self._halo_c = Color(1.0, 0.85, 0.40, 0.9)
            self._halo = Line(circle=(0, 0, 1), width=1.6)
            self._head_c = Color(1.0, 0.90, 0.78, 1.0)
            self._head = Ellipse(pos=(0, 0), size=(1, 1))
            self._robe_c = Color(0.55, 0.45, 0.85, 1.0)
            self._robe = Triangle(points=[0, 0, 1, 0, 0, 1])
            self._belt_c = Color(0.95, 0.80, 0.35, 1.0)
            self._belt = Rectangle(pos=(0, 0), size=(1, 1))
            self._spark_c = Color(1.0, 0.95, 0.6, 0.9)
            for _ in range(3):
                self._spark.append(Ellipse(pos=(0, 0), size=(6, 6)))
            self._flash_c = Color(1.0, 0.95, 0.6, 0.0)
            self._flash = Line(circle=(0, 0, 0), width=2.2)

    def start(self):
        self._ev = Clock.schedule_interval(self._char_update, 1 / 30.0)

    def stop(self):
        if getattr(self, "_ev", None) is not None:
            Clock.unschedule(self._ev)
            self._ev = None

    def _note_realm(self, realm):
        if realm != self.realm:
            self.realm = realm
            self.flash_t = 0.6

    def _char_update(self, dt):
        try:
            self.breath += dt * 1.6
            tgt = _REALM_COLORS[min(self.realm, len(_REALM_COLORS) - 1)]
            k = min(1.0, dt * 3.0)
            for i in range(3):
                self._col[i] += (tgt[i] - self._col[i]) * k
            r, g, b = self._col
            w, h = self.size
            if w < 1 or h < 1:
                return
            cx = self.x + w * 0.5
            bob = math.sin(self.breath) * 2.0
            fy = self.y + h * 0.42 + bob
            R0 = h * 0.52
            self._disc.pos = (cx - R0, fy - h * 0.30)
            self._disc.size = (R0 * 2, h * 0.22)
            self._disc_c.rgba = (r, g, b, 0.30 + 0.12 * math.sin(self.breath * 3.0))
            pulse = 0.50 + 0.18 * math.sin(self.breath * 2.0)
            self._ring_c.rgba = (r, g, b, 0.55 * pulse)
            self._rings[0].circle = (cx, fy, R0 + 4)
            self._rings[1].circle = (cx, fy, R0 * 0.80)
            self._rings[2].circle = (cx, fy, R0 * 0.62)
            self._halo.circle = (cx, fy + h * 0.34, h * 0.085)
            self._halo_c.rgba = (1.0, 0.85, 0.40, 0.75 + 0.20 * math.sin(self.breath))
            hr = h * 0.10
            self._head.pos = (cx - hr, fy + h * 0.16 - hr)
            self._head.size = (hr * 2, hr * 2)
            tw = h * 0.34
            self._robe.points = [cx - tw, fy - h * 0.26, cx + tw, fy - h * 0.26, cx, fy + h * 0.18]
            self._robe_c.rgba = (0.45 + 0.25 * r, 0.35 + 0.25 * g, 0.60 + 0.25 * b, 1.0)
            self._belt.pos = (cx - tw * 0.5, fy - h * 0.02)
            self._belt.size = (tw, h * 0.045)
            for i, s in enumerate(self._spark):
                a = self.breath * 0.9 + i * 2.094
                sr = R0 + 8
                s.pos = (cx + math.cos(a) * sr - 3, fy + math.sin(a) * sr - 3)
            self._spark_c.rgba = (r, g, b, 0.9)
            if self.flash_t > 0:
                self.flash_t -= dt
                fr = R0 * (1.0 + (0.6 - self.flash_t) * 4.0)
                self._flash.circle = (cx, fy, fr)
                self._flash_c.rgba = (1.0, 0.95, 0.60, max(0.0, self.flash_t / 0.6) * 0.85)
            else:
                self._flash.circle = (0, 0, 0)
        except Exception:
            pass


_char_prev_init = XianxiaMiniGame.__init__
_char_prev_refresh = XianxiaMiniGame._refresh
_char_prev_stop = XianxiaMiniGame.stop


def _char_init_wrap(self, app_ref=None, **kwargs):
    _char_prev_init(self, app_ref=app_ref, **kwargs)
    try:
        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(168), spacing=dp(10))
        char = XianxiaCharModel(size_hint_x=None, width=dp(140))
        self._char = char
        self._char_title = cn_label(_CHAR_TITLES[0], size=12, bold=True,
                                    color=(1.0, 0.90, 0.60, 1), h=22, halign="center")
        self._char_stats = cn_label("", size=11, color=(0.82, 0.92, 1.0, 1), h=120, halign="left")
        col = BoxLayout(orientation="vertical", spacing=dp(2))
        col.add_widget(self._char_title)
        col.add_widget(self._char_stats)
        top.add_widget(char)
        top.add_widget(col)
        self.add_widget(top, index=0)
        char._note_realm(self.realm_idx)
        char.start()
    except Exception:
        pass


def _char_refresh_wrap(self):
    _char_prev_refresh(self)
    try:
        char = getattr(self, "_char", None)
        if char is None:
            return
        char._note_realm(self.realm_idx)
        base = self.realm_idx + 1
        hp = int(200 * base * (1 + 0.12 * self.pet_level))
        mp = int(120 * base * (1 + 0.12 * self.gongfa_level))
        atk = int(15 * base + 6 * self.pet_level)
        dfs = int(10 * base + 5 * self.gongfa_level)
        power = int(hp + mp * 1.6 + atk * 9 + dfs * 7 + self.xiwei / 50.0)
        self._char_title.text = "☯ " + _CHAR_TITLES[min(self.realm_idx, len(_CHAR_TITLES) - 1)]
        self._char_stats.text = (f"境界：{_REALMS[self.realm_idx][0]}\n"
                                 f"气血 {hp}　法力 {mp}\n"
                                 f"攻击 {atk}　防御 {dfs}\n"
                                 f"战力 ✦ {_fmt_num(power)}")
    except Exception:
        pass


def _char_stop_wrap(self):
    _char_prev_stop(self)
    try:
        char = getattr(self, "_char", None)
        if char is not None:
            char.stop()
    except Exception:
        pass


XianxiaMiniGame.__init__ = _char_init_wrap
XianxiaMiniGame._refresh = _char_refresh_wrap
XianxiaMiniGame.stop = _char_stop_wrap

# ===================== 功法图鉴 & 奇门道藏（纯追加补丁四：功法按键 + 搜索整理的奇门遁甲知识库）=====================
# 「功法图鉴」按钮：小游戏窗口新增一行按钮，打开奇门主题功法库；
# 「奇门道藏」按钮：主界面按钮行运行时插入（链式包装 build，不修改 build 源码），打开知识弹窗。
# 知识内容依据公开资料整理的奇门遁甲常识，仅作文化参考。

_QM_KNOWLEDGE = [
    ("✦ 基础总纲", [
        "奇门遁甲以「九宫八卦」为式盘，分天、地、人、神四盘：天盘九星主天时，人盘八门主人和，地盘九宫主地利，神盘八神主神助（运气）。",
        "口诀：天时不如地利，地利不如人和，人和不如神助。",
        "定局：冬至后用阳遁、夏至后用阴遁，依节气定局数（拆补/置闰校正）；阳遁顺布六仪、逆布三奇，阴遁逆布六仪、顺布三奇。",
        "值符值使：旬首六甲大将藏于六仪之下（甲子戊、甲戌己、甲申庚、甲午辛、甲辰壬、甲寅癸），其所落之星为值符、所使之门为值使。",
    ]),
    ("✦ 三奇六仪", [
        "三奇：乙为日奇、丙为月奇、丁为星奇，奇门以三奇临吉门为贵；六仪：戊己庚辛壬癸，为六甲之仪仗。",
        "奇仪顺逆：阳遁顺布六仪、逆布三奇；阴遁逆布六仪、顺布三奇。",
    ]),
    ("✦ 八门", [
        "开门、休门、生门为三吉门；死门、惊门、伤门为三凶门；杜门、景门为中平之门。",
        "开门（乾宫·金·西北）：功名仕途、开创基业、开业远行；休门（坎宫·水·北）：休养生息、见贵求名；生门（艮宫·土·东北）：求财谋利、种植养殖。",
        "伤门（震宫·木·东）：争斗刑伤、讨债缉盗；杜门（巽宫·木·东南）：闭塞藏形、防避灾祸；景门（离宫·火·南）：文书谋略、献策举贤。",
        "死门（坤宫·土·西南）：凶丧刑戮、吊唁杀牲；惊门（兑宫·金·西）：惊恐官非、斗讼伏兵。",
        "歌曰：吉门被克吉不就，凶门被克凶不起；吉门相生有大利，凶门得生祸难避。门生宫为和、宫生门为义、门克宫为迫、宫克门为制。",
        "八门执事歌：欲求财利往生方，葬猎须知死路强；征战远行开门吉，休门见贵最为良；惊门官讼是非多，杜门无事好逃藏；伤门搏斗能捉贼，景门饮酒好思量。",
    ]),
    ("✦ 九星", [
        "天辅、天心为上吉之星；天任、天冲为次吉；天禽居中主镇；天柱、天英为次凶；天蓬、天芮为大凶。",
        "天蓬（坎一·水）：冒险谋变、阴险多诈；天芮（坤二·土）：病灾招摇、善学多惑；天冲（震三·木）：直冲勇武、性急果断；天辅（巽四·木）：文昌辅弼、生助人才。",
        "天禽（中五·土）：居中镇守，阳遁阴遁俱寄坤宫；天心（乾六·金）：才俊谋略、医卜良方；天柱（兑七·金）：口舌讹诈、毁败之象。",
        "天任（艮八·土）：任重守成、性缓正直；天英（离九·火）：英华曜目、文明虚华。星逢旺相力增、休囚力减，须参月令。",
    ]),
    ("✦ 八神", [
        "值符：天乙贵人、诸神之首，所到之处百恶消散，主领导、贵重、资本；腾蛇：虚诈之神，主惊恐怪异、虚诈不实；太阴：阴祐之神，利密谋策划、暗中助力。",
        "六合：护卫之神，主婚姻交易、中介合作；白虎：凶暴之神，主杀伐争斗、疾病血光；玄武：奸盗之神，主盗贼逃亡、口舌暗昧。",
        "九地：坚牢之神，主隐晦固守、屯兵伏藏、缓慢长久（多论半凶半吉）；九天：威悍之神，主扬兵布阵、远行求名、奋发向上。",
        "排法：阳遁顺排、阴遁逆排，小值符随大值符落宫依序布列；四吉神：值符、六合、太阴、九天；四凶神：白虎、玄武、螣蛇、九地。",
        "歌曰：九天之上好扬兵，九地潜藏可立营；伏兵但向太阴位，若逢六合利逃形。",
    ]),
    ("✦ 九遁格局", [
        "九遁：天遁、地遁、人遁、风遁、云遁、龙遁、虎遁、神遁、鬼遁，为奇门吉格之九变，其中天地人三遁诸事皆吉。",
        "天遁（天盘丙奇+生门+临丁/太阴、九地）：得月华之精，宜遁迹隐形、求学谋官；地遁（乙奇+开门）：得日精，宜藏兵固营、修造婚嫁；人遁（丁奇+休门+太阴）：得星精，主暗中得助、横财近身。",
        "风遁：乙奇合三吉门落巽宫，宜顺风扬帆、行船；云遁：乙+三吉门临坤，宜隐遁求雨；龙遁：乙+开门临坎，宜水战布阵。",
        "虎遁：乙+生门临艮，宜防兽行猎；神遁：丙+生门合九天，宜祭祀请神；鬼遁：乙+杜门合九地，宜偷营劫寨、设伏增援。",
    ]),
    ("✦ 吉格凶格选萃", [
        "吉格：青龙返首（戊+丙）、飞鸟跌穴（丙+戊）、三奇得使（乙丙丁奇临值使门）、玉女守门（丁奇临值使门）、三奇贵人升殿等，遇之诸事顺遂。",
        "凶格：青龙逃走（乙+辛）、白虎猖狂（辛+乙）、朱雀投江（丁+癸）、螣蛇夭矫（癸+丁）、伏吟反吟、三奇入墓、六仪击刑、门迫宫制、五不遇时等，主忧疑破败，宜静不宜动。",
        "断法要诀：急则从神、缓则从门；看用神所落之宫，参其旺相休囚（月令）、门宫生克、星门神组合同断，不可单以一门一星定吉凶。",
    ]),
]

_QM_GONGFA = [
    ("开门·开辟万象功", "吉门·金",
     "攻击 +20，事业、开创类机缘更易触发",
     "取自开门。开门居乾宫为万物之始，开国之君皆自西北乾位起基业，主开创、前程、功名。"),
    ("休门·养元归息功", "吉门·水",
     "气血 +200，修养、见贵类收益加强",
     "坎宫休门为休养生息之地，旺于冬，宜见贵人、赴任迁徙，行此功如冬藏蕴生。"),
    ("生门·生息聚财功", "吉门·土",
     "灵石获取 +30%，求财机缘更易触发",
     "艮宫生门主财利、种植养殖，土生万物，生门所临之方即求财方向。"),
    ("景门·飞星献策功", "中平·火",
     "机缘事件概率提升，谋略类奖励更优",
     "离宫景门主文书、谋略、献策举贤，旺于夏，须谨防火血口舌之戒。"),
    ("杜门·藏形遁隐功", "中平·木",
     "危机伤害 -15%，防避类行动收益提升",
     "巽宫杜门为藏形之方，宜躲灾避难、保密潜藏，一开一杜、对立统一。"),
    ("天辅星·文昌养慧诀", "上吉星",
     "修炼速度 +25%，学识类机缘奖励提升",
     "天辅星为文昌之宿，旺相主生助贵人、学业有成，为九星中之上吉。"),
    ("天心星·妙手回春诀", "上吉星",
     "丹药效果 +50%，气血恢复翻倍",
     "天心星主才俊谋略、医卜良方，乾宫之宿，逢之可解厄化疾。"),
    ("白虎·杀伐破军诀", "凶神·金",
     "攻击 +40%，但机缘风险事件概率上升",
     "白虎为凶暴之神，主杀伐争斗、疾病血光，勇猛有余而暗藏凶险。"),
    ("玄武·暗渡潜影功", "凶神·水",
     "机缘概率大幅提升，但偶遇盗劫事件",
     "玄武为奸盗之神，主暗昧阴谋、盗贼逃亡，行险中取巧、富贵险中求。"),
    ("值符·天乙护身诀", "至吉神",
     "全属性 +10%，突破成功率提升",
     "值符为诸神之首、天乙贵人，所到之处百恶消散、诸凶寂灭，最吉之神。"),
    ("九天·扬兵布阵功", "吉神·金",
     "修炼速度 +35%，主动行动收益提升",
     "九天为威悍之神，利扬兵布阵、奋发向上，得门得奇则万福咸集。"),
    ("天遁·隐形遁迹功", "至吉格",
     "机缘触发后连获两段奖励",
     "天遁为九遁之首，丙奇合生门临太阴九地，得月精所蔽可遁迹隐形，凡事皆吉。"),
]


def _qm_body_label(text, color=(0.80, 0.88, 1.0, 1), size=12):
    lbl = Label(text=text, font_name=_CN_FONT, font_size=f"{size}sp", color=color,
                halign="left", valign="top", size_hint_y=None, text_size=(1, None))
    lbl.bind(width=lambda i, v: setattr(i, "text_size", (v - dp(4), None)))
    lbl.bind(texture_size=lambda i, v: setattr(i, "height", v[1] + dp(6)))
    return lbl


def _qm_scroll_popup(title_text, sections, width=0.92, height=0.86):
    content = BoxLayout(orientation="vertical")
    box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(10),
                    padding=[dp(6), dp(8), dp(6), dp(8)])
    box.bind(minimum_height=box.setter("height"))
    for sec, lines in sections:
        box.add_widget(cn_label(sec, size=14, bold=True, color=(1.0, 0.85, 0.45, 1), h=30, halign="left"))
        for ln in lines:
            box.add_widget(_qm_body_label(ln))
    sv = ScrollView(do_scroll_x=False, bar_width=dp(3), size_hint=(1, 1))
    sv.add_widget(box)
    content.add_widget(sv)
    row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10),
                    padding=[dp(8), dp(4), dp(8), dp(4)])
    close = Button(text="✕ 关闭", font_name=_CN_FONT, font_size="14sp", background_normal="",
                   background_color=(0.20, 0.12, 0.30, 1), color=(1.0, 0.9, 0.7, 1))
    popup = Popup(title=title_text, content=content, size_hint=(width, height),
                  title_size="15sp", title_color=(1.0, 0.88, 0.45, 1),
                  separator_color=(0.75, 0.55, 0.15, 1),
                  background_color=(0.05, 0.03, 0.12, 0.98))
    close.bind(on_press=popup.dismiss)
    row.add_widget(close)
    content.add_widget(row)
    popup.open()
    return popup


def _open_gongfa_lib(game):
    try:
        sections = [("%s  〔%s〕" % (name, grade), ["效果：%s" % eff, lore])
                    for name, grade, eff, lore in _QM_GONGFA]
        _qm_scroll_popup("📜 奇门功法图鉴 · 共%d部" % len(_QM_GONGFA), sections)
    except Exception:
        pass


def _open_qimen_lib(app):
    try:
        _qm_scroll_popup("🔮 奇门道藏 · 知识宝典", _QM_KNOWLEDGE, width=0.94, height=0.88)
    except Exception:
        pass


# 小游戏窗口新增「功法图鉴 / 奇门道藏」按钮行
_qm_prev_init = XianxiaMiniGame.__init__


def _qm_init_wrap(self, app_ref=None, **kwargs):
    _qm_prev_init(self, app_ref=app_ref, **kwargs)
    try:
        row4 = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        b1 = Button(text="📜 功法图鉴", font_name=_CN_FONT, font_size="13sp", background_normal="",
                    background_color=(0.16, 0.22, 0.40, 1), color=(0.85, 0.95, 1.0, 1))
        b2 = Button(text="🔮 奇门道藏", font_name=_CN_FONT, font_size="13sp", background_normal="",
                    background_color=(0.32, 0.16, 0.12, 1), color=(1.0, 0.85, 0.75, 1))
        b1.bind(on_press=lambda *a: _open_gongfa_lib(self))
        b2.bind(on_press=lambda *a: _open_qimen_lib(self))
        row4.add_widget(b1)
        row4.add_widget(b2)
        self.add_widget(row4)
    except Exception:
        pass


XianxiaMiniGame.__init__ = _qm_init_wrap


def _qm_walk(wnode):
    for c in list(getattr(wnode, "children", [])):
        yield c
        yield from _qm_walk(c)


# 主界面按钮行运行时插入「奇门道藏」按钮（不改 build 源码）
_qm_prev_build = QimenKivyApp.build


def _qm_build_wrap(self):
    root = _qm_prev_build(self)
    try:
        for w in _qm_walk(root):
            if isinstance(w, Button) and "修仙小游戏" in str(getattr(w, "text", "")):
                parent = w.parent
                if parent is not None:
                    kb = Button(text="🔮 奇门道藏", font_name=_CN_FONT, font_size="13sp",
                                background_normal="", background_color=(0.35, 0.18, 0.08, 1),
                                color=(1.0, 0.88, 0.72, 1))
                    kb.bind(on_press=lambda *a: _open_qimen_lib(self))
                    parent.add_widget(kb, index=parent.children.index(w) + 1)
                break
    except Exception:
        pass
    return root


QimenKivyApp.build = _qm_build_wrap

# ===================== 奇门道藏 · 续编（纯追加补丁五：扩充知识库，不修改任何既有行）=====================
# 依据公开资料补充：十干克应、节气定局、十天干象意、九宫旺相、测事速断、典籍流派

_QM_KNOWLEDGE += [
    ("✦ 十干克应（天地盘相加断事）", [
        "青龙返首（戊+丙）：甲子戊下临丙奇，甲木生丙火、母子相顾，百事皆吉，宜求职、诉讼、迁居、求财；若逢门克宫或落震宫（子卯相刑），则吉事变凶。",
        "飞鸟跌穴（丙+戊）：丙奇下临甲子戊，朱雀归巢之象，百事皆吉，宜求财、诉讼、婚姻、建造。",
        "青龙逃走（乙+辛）：乙木青龙受辛金之克，虎强龙弱，主主客皆伤、破财失脱，测婚姻主女方先起去意。",
        "白虎猖狂（辛+乙）：辛金白虎克乙木，主两败俱伤、出行惊诈，兴师动众必生惊扰，谋事不宜。",
        "朱雀投江（丁+癸）：丁火入癸水之江，主文书口舌沉沦、音信不通，宜守静不宜妄动。",
        "螣蛇夭矫（癸+丁）：癸水制丁火，主虚惊怪异、官司缠绕、作事不实。",
        "大格（庚+癸）、小格（癸+庚）：主行路艰难、官司破财、谋事受阻；五不遇时（时干克日干）：百事皆凶，宜静不宜动。",
        "三奇入墓：乙奇入墓在坤宫（未）、丙奇入墓在乾宫（戌）、丁奇入墓在艮宫（丑），奇暗而不显，谋为不利。",
    ]),
    ("✦ 节气定局（三元局数歌）", [
        "一年分阴阳遁：冬至至芒种用阳遁（顺布六仪、逆布三奇），夏至至大雪用阴遁（逆布六仪、顺布三奇），共十八局（阳九局+阴九局）。",
        "阳遁歌：冬至惊蛰一七四，小寒二八五同推；大寒春分三九六，立春八五二为规；雨水九六三节气，清明立夏四一七；谷雨小满五二八，芒种六三九无移。",
        "阴遁歌：夏至白露九三六，小暑八二五之间；大暑秋分七一四，立秋二五八循环；处暑排来一四七，寒露立冬六九三；霜降小雪五八二，大雪四七一相关。",
        "每节气分上中下三元，每元管五日（六十时辰即一局）；三元配合拆补、置闰、茅山等法校正起局，即可定出当元局数。",
    ]),
    ("✦ 十天干象意", [
        "甲：元帅首领，尊贵刚直，为十干之首，遁于六仪之下故曰「遁甲」；乙：花草藤蔓，柔韧迂回，主医道女子；丙：太阳之火，光明权威，性急热烈；丁：星火灯烛，文明希望，主文书巧技。",
        "戊：高山城墙，厚重资本，主诚信保守；己：田园之土，私欲含蓄，主中正执拗；庚：刀剑顽金，阻隔争杀，主变革肃杀；辛：珠玉首饰，精致细腻，主罪错革新。",
        "壬：江河大海，流动智谋，性浩荡不羁；癸：雨露泉水，暗昧孕育，主润物无声。十干与九宫、门星神相配，为断事之基。",
    ]),
    ("✦ 九宫八卦与旺相休囚", [
        "洛书九宫：坎一（北·水）、坤二（西南·土）、震三（东·木）、巽四（东南·木）、中五（土·寄坤二宫）、乾六（西北·金）、兑七（西·金）、艮八（东北·土）、离九（南·火）；先天八卦为体、后天八卦为用。",
        "旺相休囚死按月令：春木旺、火相、土死、金囚、水休；夏火旺、土相、金死、水囚、木休；秋金旺、水相、木死、火囚、土休；冬水旺、木相、火死、土囚、金休。",
        "四季末月（辰戌丑未）土旺、金相、水死、木囚、火休。星门宫逢旺相则力增，休囚则力减，故断吉凶必参月令。",
    ]),
    ("✦ 奇门测事速断（分类用神）", [
        "婚姻：看六合与乙庚（男看庚、女看乙）落宫，六合主婚姻中介；求财：看生门与戊（资本）落宫，生门所临之方即求财方向。",
        "官讼：惊门、白虎主诉讼口舌，开门主官方裁决；出行：九天、开门、休门所临方位利远行；疾病：天芮星与死门看病情轻重与医治方向。",
        "失物：玄武主盗贼，看其落宫方向寻踪；学业：天辅星主学业、景门主试卷、丁奇主文章；工作：开门主事业官职、值符主领导上司。",
        "合作：六合主中介、谈判和合；择方：开、休、生三吉门方位趋吉避凶；口诀「急则从神、缓从门」——急事往值符（神）所临之方，缓事从吉门方位。",
    ]),
    ("✦ 典籍与流派", [
        "典籍：《烟波钓叟歌》（奇门歌诀总纲）、《奇门遁甲统宗》、《御定奇门宝鉴》（清康熙敕编）、《奇门遁甲秘笈大全》、《奇门法窍》、《神机制敌太白阴经》（唐·李筌）。",
        "流派：转盘奇门（主流，星门按宫顺转）与飞盘奇门（星门飞布九宫，神盘多增太常为九神）；另有鸣法奇门、阴盘（排宫布局）与阳盘之分。",
        "起局法：拆补法、置闰法、茅山法；按起局时段分：年家、月家、日家、时家、刻家奇门，应用最广者为时家奇门（一时一局）。",
    ]),
]

# ===================== 奇门道藏 · 古法占事（纯追加补丁六：古书占法，不修改任何既有行）=====================
# 依《奇门遁甲元灵经》（二十四卷百二十占）及《烟波钓叟歌》所载占法整理

_QM_KNOWLEDGE += [
    ("✦ 古法占事·总纲", [
        "相传《奇门遁甲元灵经》二十四卷，载占法百二十余种：天时、岁时、地理、家宅、功名、升迁、婚姻、胎产、疾病、词讼、出行、行人、求财、贸易、走失、寻访、见贵、饮食、渔猎、贼盗等，莫不各有用神。",
        "凡占：先定用神（占何事即以何门何星何干为用神）所落之宫，再看门宫生克、旺相休囚、星门神组合与吉凶格局，合参而断；值符为诸事纲领，急则从神、缓则从门。",
        "凡值五不遇时、伏吟反吟、用神入墓、门迫宫制者，先视为不吉，宜待应期而动；得三奇、三吉门、吉神者先视为利。",
    ]),
    ("✦ 古法占天时（晴雨风雪）", [
        "占晴：天辅为风伯、天英为火神，二星乘旺相落离九宫，或克日时二干，主晴；玄武、白虎临之则主风雨。",
        "占雨：天蓬为水神云雾、天冲为雷祖、天芮为闪电、天柱为雨师，壬癸二干同为水神；天蓬、天柱乘壬癸游于坎兑震三宫皆主雨，与值符近则雨速、远则雨迟，游坤二宫主密云不雨。",
        "占雪：雪为凝阴之水气，乾兑二宫主之；天心乘壬癸到兑、或天柱乘壬癸到乾，皆主雪。",
        "九星司天：天蓬雨、天芮阴、天冲雷、天辅风、天禽晴、天心寒、天柱闪电、天任阴、天英晴；十干：甲乙风、丙丁日、戊己尘、庚辛寒、壬癸雨。",
    ]),
    ("✦ 古法占官途与功名", [
        "占升迁：以开门为官（掌法印）。开门加生旺之宫，又得三奇、吉格、吉门，太岁、月建乘吉神来相生，必主升迁高擢；有旺相而无吉格，或有吉格而太岁月建不生，亦不能升。",
        "占殿试甲第：太岁为主（天子）、月建为主考、日干为举子、景门为策论；景门旺相又得三奇并太岁生日干者为鼎甲，得三奇而太岁月建来生者为二甲，无奇无生者为三甲。",
        "占武举：甲申庚落宫为箭、甲午辛落宫为的（靶），相冲者为箭中；景门旺相又与值符相生者中。占投武：天冲为武士、值符为帅主，宫宫相生则投合录用。",
    ]),
    ("✦ 古法占婚姻与胎产", [
        "占婚姻：以六合、乙庚为主——男看庚、女看乙，六合宫生乙宫向女家求之、生庚宫向男家求之；庚克乙宫女家畏而不嫁，乙克庚宫男家嫌而不娶；乙宫带击刑主女性凶，逢生合主温良，庚宫带凶神主夫性暴。",
        "又法：男家问婚以地盘诸星为男家，门生宫、上干生下干而合吉格、干支逢生合者婚必成；门克宫、上干克下干、门迫相冲者必不成。",
        "占胎孕：以坤宫为孕母、宫所乘之门为胎，门属阳主男胎、属阴主女胎；逢伏吟胎稳而难产，逢白虎为血光之象产速；门伤杜入墓为死胎，宫得三奇必得好子。",
        "占生产：天盘奇仪为子、地盘奇仪为母，子母逢生旺之宫必安；阳星多产男、阴星多产女、阴阳相并主双生。",
    ]),
    ("✦ 古法占财货与失物", [
        "占求财：以生门与戊（资本）为用神，生门落旺相之宫、戊得生合者求财必得，其落宫方向即求财方位；逢门迫、宫克门者得而复失。",
        "占贸易合伙：以六合为合作、中介，六合落宫与用神宫相生比和者事成，相克者散；生门宫生六合宫者利市三倍。",
        "占失物走失：玄武主窃盗、六庚为敌为盗；看玄武落宫方向寻踪，玄武乘旺相者物在近处、落休囚者已远；若与时干宫相生则尚可寻回。占被盗以天蓬为贼、庚武同宫为大盗。",
        "占渔猎：以伤门主之，甲戌己为犬、甲午辛为鹰、甲寅癸为网；天盘星克伤门宫得物，伤门克天盘星不得物。",
    ]),
    ("✦ 古法占出行·行人·访谒", [
        "占出行：以时干为出行之人，开门、休门、九天所临之方利远行；用神宫逢生旺、门宫相生者途吉，逢凶格、门迫者宜缓。",
        "占行人归期：看用神落宫与值符之远近，近则速归、远则迟归；逢空亡、伏吟者暂难回，旺相生合之日即归期。",
        "占访见贵人：以休门宫为所见之人、时干为干谒之人，休门宫生时干宫而时干临三奇者必遂意；开门亦利求见，余门不取。",
    ]),
    ("✦ 古法应期与来意", [
        "应期断法：以用神所落宫之干支定应期（天干定月日、地支定时辰），与值符近者应速、远者应迟；逢空亡以填实、冲实之日为应，逢入墓以冲墓之日为应。",
        "占来意（射覆问事）：甲落阳干主求财之事、丁落阳干主嘱托之事、景门落阳干主文书之事；阳干为甲至戊、阴干为己至癸。",
        "占期约（约会）：年干为尊长、月干为同类、日干为自己、时干为卑幼；所落宫在值符前者先至、后者后至，宫相生比和者至、相克者不至。",
        "六仪击刑定位：戊击刑在震（子刑卯）、己击刑在坤（戌刑未）、庚击刑在艮（申刑寅）、辛击刑在离（午午自刑）、壬击刑在巽（辰辰自刑）、癸击刑在巽（寅刑巳）；用神逢击刑主暗伤破败。",
    ]),
]

# ===================== 十干克应·全表（纯追加补丁七，不修改任何既有行）=====================
# 依《奇门遁甲秘笈大全·十干克应诀》：天盘九干（六仪＋三奇）加地盘九干，共八十一格；
# 甲为值符隐而不见，其气寄于六仪之下，故天盘不见甲。

_QM_KNOWLEDGE += [
    ("✦ 十干克应·全表（八十一格）", [
        "凡断先看天盘干加临地盘干之克应，此八十一格为完备之数：甲为值符隐而不见，天盘九干各加地盘九干，共九九八十一；得吉格再合门星神断。",
        "天盘戊：戊+戊青龙伏吟（闭塞守静）、戊+乙青龙和会（门吉事吉）、戊+丙青龙返首（谋事大吉）、戊+丁青龙耀明（利见贵人）、戊+己贵人入狱（公私不利）、戊+庚值符飞宫（吉事不吉凶事更凶）、戊+辛青龙折足（吉门可谋凶门招灾）、戊+壬青龙入天牢（诸事不吉）、戊+癸青龙华盖（吉门招福凶门多耗）；",
        "天盘乙：乙+戊阴害阳门（利阴事）、乙+乙日奇伏吟（宜守己）、乙+丙奇仪顺遂（吉星迁职凶星反目）、乙+丁奇仪相佐（利文书考试）、乙+己日奇入墓（被土暗昧，逢生开二门为地遁）、乙+庚日奇被刑（争讼财产）、乙+辛青龙逃走（人亡财破，测婚女逃男）、乙+壬日奇入地（尊卑悖乱）、乙+癸华盖逢星（遁迹避难）；",
        "天盘丙：丙+戊飞鸟跌穴（百事吉）、丙+乙日月并行（公私皆吉）、丙+丙月奇悖师（文书逼迫破耗）、丙+丁星奇朱雀（贵人文书吉，逢三吉门为天遁）、丙+己火悖入刑（囚人刑杖文书不行）、丙+庚荧入太白（门户破败贼盗耗失）、丙+辛谋事能成（丙辛合病不凶）、丙+壬火入天罗（为客不利是非颇多）、丙+癸华盖悖师（阴人害事）；",
        "天盘丁：丁+戊青龙转光（官人升迁）、丁+乙人遁吉格（加官进爵，常人婚姻财帛喜）、丁+丙星随月转（贵人高升，常人乐中生悲）、丁+丁星奇入太阴（文书即至万事如意）、丁+己火入勾陈（奸私仇冤因女人）、丁+庚文书阻隔（行人必归）、丁+辛朱雀入狱（罪人释囚）、丁+壬贵人恩诏（讼狱公平，测婚多苟合）、丁+癸朱雀投江（文书口舌音信沉溺）；",
        "天盘己：己+戊犬遇青龙（门吉谋望遂意门凶枉费心机）、己+乙墓神不明（地户逢星宜遁形）、己+丙火悖地户（男人冤害女人淫污）、己+丁朱雀入墓（词讼先曲后直）、己+己地户逢鬼（病者发凶百事不遂）、己+庚刑格返名（先动者不利）、己+辛游魂入墓（遭阴邪鬼魅）、己+壬地网高张（奸情伤杀）、己+癸地刑玄武（疾病垂危囚狱之灾）；",
        "天盘庚：庚+戊天乙伏宫（百事不可谋大凶）、庚+乙太白逢星（退吉进凶）、庚+丙太白入荧（测贼必来，为客利主破财）、庚+丁亭亭之格（因私匿起官非，门吉有救）、庚+己官符刑格（官讼判刑牢狱）、庚+庚太白同宫（又名战格，官灾横祸）、庚+辛白虎干格（不宜远行求财大凶）、庚+壬上格（道路迷失音信难通）、庚+癸大格（主车祸、行人不至、官事不止）；",
        "天盘辛：辛+戊困龙被伤（官司破财宜守分）、辛+乙白虎猖狂（家败人亡，测婚离散因男人）、辛+丙合悖师（门吉吉门凶凶）、辛+丁狱神得奇（经商倍利囚人赦免）、辛+己入狱自刑（奴仆背主诉讼难伸）、辛+庚白虎出力（刀刃相残，强进血溅）、辛+辛伏吟天庭（讼狱自罹罪名）、辛+壬凶蛇入狱（两男争女讼狱不息）、辛+癸天牢华盖（日月失明误入天网）；",
        "天盘壬：壬+戊小蛇化龙（男人发达）、壬+乙小蛇得势（女人柔顺，测孕生子）、壬+丙水蛇入火（官灾刑禁）、壬+丁干合蛇刑（文书牵连男吉女凶）、壬+己反吟蛇刑（官讼败拆，顺守吉妄动凶）、壬+庚太白擒蛇（刑狱公平立剖邪正）、壬+辛螣蛇相缠（纵得吉门不安宁）、壬+壬蛇入地罗（外人缠绕）、壬+癸幼女奸淫（家丑外扬反福为祸）；",
        "天盘癸：癸+戊天乙会合（戊癸合，吉门求财婚姻美）、癸+乙华盖逢星（贵人禄位门吉则吉）、癸+丙华盖悖师（贵贱皆不利）、癸+丁螣蛇夭矫（文书官司火焚难逃）、癸+己华盖地户（音信皆阻避灾方吉）、癸+庚太白入网（即小格，暴力争讼自罹罪责）、癸+辛网盖天牢（官司败诉死罪难逃）、癸+壬复见螣蛇（嫁娶重婚后嫁无子）、癸+癸天网四张（行人失伴病讼皆伤）；",
    ]),
]

# ===================== 奇门知识补全（纯追加补丁八~十二，不修改任何既有行）=====================
# 流派排盘 / 用神类象 / 高级格局 / 旺衰应期 / 择吉风水

_QM_KNOWLEDGE += [
    ("✦ 流派与排盘体系总览", [
        "时家奇门为占测正宗（以时辰起局），另有日家、月家、年家（岁家）奇门：日家以日干支起局、月家以月干支、年家以年干支，多用于择吉与长远事体，其盘式与时家略有出入。",
        "转盘（排宫法）：八门八神九星，中宫天禽星寄坤二宫，为通行主流；飞盘（飞宫法）：比排宫多一中门，九门九神顺逆飞布，用法更繁，二法断局象意略异。",
        "阳盘奇门即传统奇门：冬至后阳遁九局顺行、夏至后阴遁九局逆行；近代另传阴盘奇门（王凤麟一系），以干支象意直读为主，多用于阴阳宅风水调理，与传统断法有别。",
        "法奇门（法术奇门）：以咒诀、符箓、罡步调理气运、化煞改运，重师承修炼，非纯预测之学；古籍如《金函玉镜》附有法奇门诸法，用之须明其本为道法辅助。",
        "值符与值使：值符星依旬首遁干所在之宫取星，随其时干落宫而飞（时干入中宫则寄坤二）；值使门为旬首原宫之门，随时宫而布；二值既定，余星余门顺逆依次飞布九宫。",
    ]),
    ("✦ 用神体系·六亲与类象速查", [
        "六亲用神：日干为自身，年干为父母祖辈，月干为兄弟姊妹，时干为子女晚辈并兼事体；日支为配偶，时支为下属；问事以时干为事体、值符为纲领、值使为应期，各取用神。",
        "十干类象（身命脏腑）：甲头面胆、乙颈项肝、丙肩额小肠、丁齿舌心、戊鼻面胃、己腹脾、庚筋大肠、辛胸肺、壬胫膀胱、癸足肾；测病以此配合天芮星与生死二门。",
        "九星类象：天蓬大盗冒险、天芮病患学生土地、天冲军警急躁、天辅文教辅佐、天禽中正统领、天心医药管理、天柱口舌骨干、天任老实田产、天英文彩血光。",
        "八门类象：开门官贵工作店面、休门休闲娱乐婚恋、生门财运田宅、伤门竞争车马伤残、杜门保密技术阻隔、景门文书学业红火、死门丧葬死地、惊门口舌惊恐。",
        "八神类象：值符贵人参谋、螣蛇虚惊缠绕、太阴谋划阴私、六合中介合作婚姻、白虎凶暴道路灾殃、玄武盗骗暧昧、九地低稳阴迟、九天高远上升；神随吉门吉格则吉象。",
    ]),
    ("✦ 高级格局·九遁与诈假贵神", [
        "九遁：天遁（丙+生门+丁）、地遁（乙+开门+己）、人遁（丁+休门+太阴）、神遁（丙+生门+九天）、鬼遁（丁+休门+九地）、龙遁（乙+休门临坎水）、虎遁（辛+生门临艮）、风遁（乙奇合开休生临巽）、云遁（乙奇合开休生临坤，诸家略异）；逢遁格主藏匿变化、转危为机，宜暗中谋事。",
        "三诈：真诈（三奇+三吉门+太阴）、重诈（三奇+三吉门+九地）、休诈（三奇+三吉门+六合）；得二者亦吉，主谋略策划、暗中运筹，百事可为，为最吉格局之一。",
        "五假：天假（三奇+景门+九天）、地假（六己+杜门+太阴九地）、人假（六庚+惊门+九天六合）、神假（丁己癸+伤门+九地六合）、鬼假（丁己癸+死门+太阴九地）；主假借天时、地利、人和之势而行事。",
        "三奇得使：乙逢犬马（乙+己辛）、丙鼠猴（丙+戊庚）、丁骑龙虎（丁+壬癸），得使主贵人有助、诸事可为；玉女守门：值使门临天盘丁奇，主婚姻喜庆、酒食宴会之象。",
        "天三门地四户：太冲、小吉、从魁为天三门，除、危、定、开为地四户（以月将、月建加时寻其临方）；六合、太阴、太常为地私门；太冲天马最贵，卒然有难乘天马之方宜逃避，此遁甲穿壬之法。",
    ]),
    ("✦ 旺衰·旬空·入墓·应期", [
        "五行旺相休囚死（四时）：春木旺火相水休金囚土死；夏火旺土相木休水囚金死；秋金旺水相土休火囚木死；冬水旺木相金休土囚火死；四季月（辰戌丑未）土旺金相火休木囚水死。",
        "六甲旬空：甲子旬空戌亥、甲戌旬空申酉、甲申旬空午未、甲午旬空辰巳、甲辰旬空寅卯、甲寅旬空子丑；用神逢空主虚而不实、谋事无凭，待填实冲实之时应事。",
        "三奇入墓：乙墓未（坤二）、丙墓戌（乾六）、丁墓丑（艮八）；六仪入墓：戊己墓辰（巽四）、庚辛墓丑（艮八）、壬癸墓辰（巽四）；用神入墓主事受困，待冲墓之日应。",
        "应期综合：以值符值使落宫之数定日数，远应年月、近应日时；旺相应速、休囚应迟；逢空以填实冲实之日应，逢墓以冲墓之日应，逢合以冲开之日应，逢冲以合住之日应。",
        "天网四张（癸+癸）主困守之局，宜静不宜动；地网高张（己+壬）主暗昧囚禁之象；凡网罗之格皆主受制难脱，行事宜缓图，不可强求。",
    ]),
    ("✦ 择吉用事·五阳五阴·奇门风水", [
        "择时用事：以事取用神——出行看时干与开休门、嫁娶看乙庚与六合、开市看生门与戊、入宅看休生门与值符、安葬看死门与坐山向首；用神得三吉门三奇、吉格吉神、旺相之宫者吉，择其时而用之。",
        "避忌：五不遇时（时干克日干且阴阳同性）、六仪击刑、门迫、天网四张、用神入墓、伏吟反吟皆不宜举大事；急则从神缓从门，用兵谋事先发者看五阳时。",
        "五阳时（时干甲乙丙丁戊）利客，宜先发制人、主动出击；五阴时（时干己庚辛壬癸）利主，宜静守待变、后发制人；天辅时百事皆宜，出行谋事尤吉。",
        "奇门风水：以值符为宅主、生门为宅舍财帛、开门为门路、休门为水口，九星落宫吉凶断砂水向背；阳宅以坐山配局择吉，得生旺吉格之宫受用者吉，凶宫受克者凶。",
    ]),
]


# ===================== 奇门知识补全·续（纯追加补丁十三，不修改任何既有行）=====================
# 九宫八卦方位 / 十天干旺衰长生 / 八门断事应用 / 八神断事应用 / 排盘实操总纲 / 常用口诀速记

_QM_KNOWLEDGE += [
    ("✦ 九宫八卦·方位颜色图解", [
        "坎一宫（正北·水·黑色）：主智谋、隐藏、行险、暗昧之事；体卦为中男，问婚姻主缘起北方之人。",
        "坤二宫（西南·土·黄色）：主柔顺、包容、田地、房产之事；为母象，问婚姻主女方稳重，问病主脾胃。",
        "震三宫（正东·木·青色）：主变动、奋起、声名、竞争之事；为长男，主开创、行动、雷厉风行。",
        "巽四宫（东南·木·绿色）：主渗透、文书、商贸、风与进退之事；为长女，主柔入、传播、入市经商。",
        "中五宫（居中·土·黄色）：主中枢、调和、仓储之事，转盘奇门寄坤二宫断事，不独立取象。",
        "乾六宫（西北·金·白色）：主君父、领导、功名、刚健之事；为天门，主权威、首脑、执法部门。",
        "兑七宫（正西·金·白色）：主口舌、毁折、喜悦、少女之事；主讼词歌乐、饮食宴会、缺破损耗。",
        "艮八宫（东北·土·黄色）：主山止、阻隔、少男、不动产之事；为生门之位，主田土、仓库、反背。",
        "离九宫（正南·火·赤色）：主文明、光明、文书、目疾之事；为中女，主文章、诏书、科甲、血光。",
    ]),
    ("✦ 十天干·旺衰长生要诀", [
        "十干配五行：甲乙木、丙丁火、戊己土、庚辛金、壬癸水；阳干甲丙戊庚壬、阴干乙丁己辛癸，阳顺阴逆观长生。",
        "长生诀：甲长生于亥、丙戊长生于寅、庚长生于巳、壬长生于申；乙长生于午、丁己长生于酉、辛长生于子、癸长生于卯。",
        "十干旺衰：春木旺、夏火旺、四季末月土旺、秋金旺、冬水旺；干逢旺相则力增、休囚则减，测事须参月令。",
        "十干所主（断事用）：甲主高树栋梁、乙主花草藤蔓、丙主太阳炉火、丁主灯火蜡烛、戊主城墙堤坝、己主田园菜圃、庚主刀剑顽铁、辛主珠玉首饰、壬主江湖大河、癸主雨露井泉。",
    ]),
    ("✦ 八门断事·应用细目", [
        "开门为官（求官看开门与值符）：开门临吉星吉格主官职晋升；开门加庚主文书阻隔；开门逢空主有职无权；开门入墓主官运闭塞。",
        "休门为贵（见贵求谋看休门）：休门临太阴主暗中有助；休门加丙奇主贵人庇护；休门逢白虎主见贵受阻见威严之人。",
        "生门为财（求财看生门与戊）：生门临吉星主财源茂盛；生门加丁奇主偏财横财；生门逢空主财在虚处；生门入墓主财被埋。",
        "伤门为车（出行车马看伤门）：伤门临青龙主出行顺利；伤门加白虎主车祸凶险；伤门逢空主车马无碍、竞争平缓。",
        "杜门为藏（躲藏保密看杜门）：杜门临三奇主藏身得宜；杜门加玄武主暗昧阴谋、密谋泄露。",
        "景门为文书（考试诉讼看景门）：景门临天辅主文星相助；景门加朱雀主文书口舌；景门逢空主试卷落空。",
        "死门为丧（阴宅丧事看死门）：死门临天芮主疾病沉重；死门加白虎主血光之灾；死门逢空主凶事化解。",
        "惊门为惊（口舌官非看惊门）：惊门临庚主官司惊扰；惊门加玄武主虚惊欺诈；惊门逢空主口舌可解。",
    ]),
    ("✦ 八神断事·应用细目", [
        "值符为贵（求贵人办事看值符）：值符临用神宫主有贵人相助；值符落空亡主贵人虚应；值符加庚主贵人被阻、事有反复。",
        "螣蛇为诈（测虚诈惊恐看螣蛇）：螣蛇临用神主虚惊怪异、作事不实；螣蛇加杜门主暗昧不明；螣蛇逢空主惊吓可解。",
        "太阴为谋（密谋策划看太阴）：太阴临用神主暗中得助、谋划顺利；太阴加六合主合伙密事；太阴逢白虎主阴谋败露。",
        "六合为合（合作婚姻看六合）：六合临用神主双方和合；六合加乙主婚缘成就；六合逢空主合作落空。",
        "白虎为凶（凶事血光看白虎）：白虎临用神主凶事凶速；白虎加惊门主官非惊恐；白虎逢空亡主凶势减轻。",
        "玄武为盗（盗贼暗昧看玄武）：玄武临用神主有人暗中算计；玄武加杜门主藏匿难寻；玄武逢空主贼踪消失。",
        "九地为守（埋伏静守看九地）：九地临用神主宜守不宜进；九地加杜门主潜伏得宜；九地逢空主守势难成。",
        "九天为动（高远进取看九天）：九天临用神主宜进不宜退；九天加开门主高升在望；九天逢空主远志难酬。",
    ]),
    ("✦ 奇门排盘·实操总纲", [
        "第一步（定局）：查当日节气与太白日数，依拆补/置闰/茅山法定阳遁阴遁与局数；此盘默认支持拆补、置闰、旬时三法。",
        "第二步（布地盘）：阳遁顺布六仪戊己庚辛壬癸、逆布三奇乙丙丁；阴遁逆布六仪、顺布三奇；戊从值符之宫起布。",
        "第三步（定值符值使）：旬首遁干落宫之星为值符、之门为值使；值符随时干转、值使随时宫飞。",
        "第四步（布天盘）：值符星随天盘时干落宫，其余八星按阳顺阴逆依次排布；天盘干随之寄宫亦有定式。",
        "第五步（布八门）：值使门随值使宫起，按阳顺阴逆排列八门；八门不入中宫，仅布八宫。",
        "第六步（布八神）：值符（大值符）紧随天盘值符星落宫，小值符随大值符，阳顺阴逆排八神。",
        "第七步（定格局）：依天盘干与地盘干化合出十干克应（如戊+丙青龙返首），合门星神断吉凶；再看旬空、驿马、入墓、击刑等加临。",
        "断事要诀：急则从神（值符）、缓则从门（吉门）；看用神落宫旺相休囚、门宫生克、星门神组合，综合参断方不失偏颇。",
    ]),
    ("✦ 常用口诀·速记总汇", [
        "烟波钓叟歌节选：阴阳顺逆妙难穷，二至还乡一九宫；若能了达阴阳理，天地都来一掌中。",
        "三奇贵人：乙奇日奇临休门，丙奇月奇临生门，丁奇星奇临开门，各得其位主吉庆。",
        "六仪击刑六句：戊刑在震子刑卯，己刑在坤戌刑未，庚刑在艮申刑寅，辛刑在离午自刑，壬癸在巽辰自刑。",
        "十干伏吟：天地盘干相同为伏吟，主静守不动、诸事困阻；冲合之局为反吟，主动荡反复、一成一败。",
        "门迫八句：吉门被克吉不就，凶门被克凶不起；吉门相生有大利，凶门得生祸难避。",
        "急缓二则：急则从神缓从门，事急往值符方、事缓思吉门方；三奇六仪之地可择时趋避。",
    ]),
]


# ===================== 占事问用神 · 悬浮窗口（纯追加，不影响任何既有代码）=====================
import re as _re

_YS_GONG_NAME = {1:"坎一宫",2:"坤二宫",3:"震三宫",4:"巽四宫",5:"中五宫",6:"乾六宫",7:"兑七宫",8:"艮八宫",9:"离九宫"}

_YONGSHEN_RULES = [
    (("求财","财运","破财","借钱","投资","生意","买卖","讨债","赚钱","开市","发财"),
     "求财", "生门为财、戊为资本（本钱）",
     "生门落生旺之宫、戊得生合者必得；用神落宫方向即求财方位；门迫、宫克门者得而复失；合伙以六合为中介。",
     [("门","生门","生门(财)"),("天","戊","天盘戊(资本)"),("地","戊","地盘戊(资本)"),("神","六合","六合(合伙)")]),
    (("婚姻","感情","恋爱","对象","娶","嫁","媒","配偶","婚配","相亲","成家","夫妻"),
     "婚姻", "男看庚（夫位）、女看乙（妻位），六合为媒",
     "六合宫生乙宫向女家求之、生庚宫向男家求之；乙庚相生比和者成，庚克乙女家畏嫁、乙克庚男家嫌娶；逢击刑主性情凶暴。",
     [("天","乙","天盘乙(女方)"),("天","庚","天盘庚(男方)"),("神","六合","六合(媒人)")]),
    (("考试","升学","科考","功名","文凭","论文","面试","应聘","中标","上榜"),
     "考试功名", "日干为考生、景门为试卷策论、天辅为文星、太岁为主考",
     "景门旺相又得三奇、太岁生日干者优等；得三奇无生者中等；无奇无生者不利；天辅旺相主文运昌明。",
     [("门","景门","景门(试卷)"),("星","天辅","天辅(文星)"),("天","丁","天盘丁(文书)")]),
    (("工作","升迁","官职","官运","求职","上任","事业","开张","开业","店铺","谋职","职务"),
     "工作官途", "开门为官职事业",
     "开门加生旺之宫又得三奇吉格、太岁月建相生者必升迁；开门落宫为工作环境，宫门相生则顺、门迫宫克则阻。",
     [("门","开门","开门(官职)"),("星","天心","天心(管理)"),("神","值符","值符(贵人)")]),
    (("疾病","健康","生病","住院","病情","病灾","瘟疫","疗病","患病","问病","治"),
     "疾病", "天芮星为病神、生死二门为生死之关",
     "天芮落宫为病所，用神宫生天芮宫病难愈；天芮休囚之月为愈期；临死门者危、临生门者无碍；白虎临宫主血光急病。",
     [("星","天芮","天芮(病神)"),("门","死门","死门"),("门","生门","生门"),("神","白虎","白虎(凶象)")]),
    (("失物","被盗","被偷","寻物","丢失","贼","盗","抢劫","丢钱","丢东西","失窃"),
     "失物寻盗", "玄武主窃盗、六庚为盗贼",
     "看玄武落宫之方向寻踪：旺相物在近处、休囚已远；庚武同宫为大盗；伤门为捕人，逢天网四张贼易擒。",
     [("神","玄武","玄武(贼)"),("天","庚","天盘庚(盗)"),("门","伤门","伤门(捕)")]),
    (("出行","外出","旅行","出差","远行","旅游","动身","启程","迁徙","乘车","驾"),
     "出行", "时干为出行之人、开门休门九天为利方",
     "用神宫生旺、门宫相生者途吉；逢凶格门迫者宜缓；出门之方逢天三门、天马尤利，行路逢庚主阻隔。",
     [("值符",None,"时干(值符宫)"),("门","开门","开门(出行)"),("门","休门","休门(行旅)"),("神","九天","九天(远行)")]),
    (("行人","归期","寻人","找人","走失","失踪","音信","下落","在外"),
     "行人归期", "时干（或年命）落宫为行人、值符为纲领",
     "用神与值符近则速归、远则迟归；逢空亡伏吟者暂难回；旺相生合之日即归期，逢六合主有伴同归。",
     [("值符",None,"时干(值符宫)"),("神","六合","六合(同伴)"),("门","生门","生门(归宿)")]),
    (("官司","诉讼","词讼","告状","打官司","官非","牢狱","案件","是非","纠纷","起诉"),
     "词讼", "开门为官府、惊门为口舌、六庚为对头",
     "日干宫克庚宫者胜、反者败；开门宫克庚宫者官判我胜；逢刑格、官符刑格主因官讼受刑；惊门旺相主口舌不休。",
     [("门","开门","开门(官府)"),("门","惊门","惊门(口舌)"),("天","庚","天盘庚(对头)")]),
    (("胎孕","怀孕","生产","生子","求子","生育","临产","孕","妊娠"),
     "胎孕生产", "坤宫为孕母、宫上门为胎",
     "门属阳主男胎、属阴主女胎；逢白虎产速、逢伏吟胎稳难产；宫得三奇必得好子，门伤杜入墓为死胎。",
     [("宫",2,"坤宫(孕母)"),("门","伤门","伤门"),("门","杜门","杜门"),("神","白虎","白虎(产速)")]),
    (("贵人","谒见","求见","拜访","领导","上司","求官","见官","求助","靠山"),
     "见贵人", "休门宫为所见之人、时干为干谒之人",
     "休门宫生时干宫、时干临三奇者必遂意；开门亦利求见，余门不取；值符为最大贵人，落宫生我者得助。",
     [("门","休门","休门(贵人)"),("神","值符","值符(至尊贵人)"),("值符",None,"时干(值符宫)")]),
    (("天气","晴雨","下雨","晴天","阴天","下雪","雷雨","气象","气候","阴晴"),
     "占天时", "天蓬水神、天冲雷祖、天芮闪电、天柱雨师，壬癸为水神",
     "天蓬天柱乘壬癸游坎兑震主雨；天辅天英乘旺落离九主晴；天心乘壬癸到兑、天柱乘壬癸到乾主雪；玄武白虎临之主风雨。",
     [("星","天蓬","天蓬(雨)"),("星","天柱","天柱(雨师)"),("星","天辅","天辅(风)"),("星","天英","天英(晴)"),("天","壬","天盘壬(水)"),("天","癸","天盘癸(水)")]),
    (("风水","阳宅","阴宅","住宅","房屋","买房","入宅","动土","安葬","墓地","祖坟","装修"),
     "风水宅运", "值符为宅主、生门为宅舍财帛、开门为门路、休门为水口",
     "九星落宫吉凶断砂水向背；坐山向首得生旺吉格之宫受用者吉、凶宫受克者凶；生门旺相主宅兴财聚。",
     [("神","值符","值符(宅主)"),("门","生门","生门(宅舍)"),("门","开门","开门(门路)"),("门","休门","休门(水口)")]),
    (("捕盗","破案","侦查","抓贼","缉拿","逃亡","追捕","逃犯"),
     "捕亡破案", "六庚为敌为盗、玄武为窃、天网地网为缉拿之象",
     "庚武落宫方向即贼之所在；天网四张（天癸+地癸）主贼困易捕；地网高张（己+壬）主暗昧难寻；伤门为捕役。",
     [("天","庚","天盘庚(贼)"),("神","玄武","玄武(盗)"),("天","癸","天盘癸(天网)"),("地","癸","地盘癸(天网)")]),
    (("谋事","求事","办事","委托","请托","商议","大事","可否","成否","成败","吉凶"),
     "谋事", "时干为事体、值符为纲领、值使为应期",
     "用神宫得吉门吉格旺相者谋必遂；逢五不遇、门迫、入墓者宜缓图；值使门落宫之数可参断应期。",
     [("值符",None,"时干(值符宫)"),("门","开门","开门(官事)"),("门","生门","生门(成事)")]),
    (("竞争","比赛","竞选","对敌","打仗","胜负","谈判","对抗","较量","争"),
     "竞争对敌", "六庚为敌、伤门为竞争、白虎为凶暴",
     "五阳时利客宜先发制人、五阴时利主宜静守待变；我宫克庚宫者胜、庚克我宫者败；白虎临宫主激烈。",
     [("天","庚","天盘庚(对手)"),("门","伤门","伤门(竞争)"),("神","白虎","白虎(凶势)")]),
    (("合伙","合作","投资合伙","拆伙","散伙","合股","入伙","退伙","股份","共同创业","拉伙"),
     "合伙合作", "六合为合作、生门为财利、日干为自方、时干为事体",
     "六合宫与用神宫相生比和者事成；生门宫生六合宫者利市三倍；六合逢空主合作落空；庚临六合宫防中途生变。",
     [("神","六合","六合(合作)"),("门","生门","生门(财利)"),("值符",None,"时干(事体)")]),
    (("家宅","住宅","房子","居家","乔迁","新居","搬家","安家","房屋","置业","看房"),
     "家宅居所", "值符为宅主、生门为宅舍财帛、开门为门路、休门为水口",
     "宅舍生身主家宅兴旺；开门为门路主出入顺遂；生门旺相主宅兴财聚；凶神临宅防是非暗耗；宅宫逢空主宅气虚。",
     [("神","值符","值符(宅主)"),("门","生门","生门(宅舍)"),("门","开门","开门(门路)"),("门","休门","休门(水口)")]),
    (("迁移","搬家","换工作","转会","跳槽","调任","改行","换居","乔迁","移居","换地方"),
     "迁移变动", "日干为身、时干为事体、开门为去处、值符为纲领",
     "身宫克去处宫者宜动、去宫克身宫者不宜动；开门生身主新处有利；身逢旬空主迁移难定；九天临身主远行高迁。",
     [("值符",None,"时干(事体)"),("门","开门","开门(去处)"),("神","九天","九天(远迁)"),("天","庚","天盘庚(阻隔)")]),
]

def _collect_pan(app_ref):
    pan = {"tian":{}, "di":{}, "men":{}, "xing":{}, "shen":{}, "marks":{}, "fu_gong":0}
    if not app_ref or not hasattr(app_ref, "result_box") or not app_ref.result_box:
        return pan
    for gc in app_ref.result_box.walk(loopback=True):
        if not isinstance(gc, GongCell):
            continue
        lines = gc.text.split("\n")
        line0 = lines[0] if lines else ""
        m = _re.search(r"(\d)", line0)
        if "寄" in line0:
            gong = 5
        elif m:
            gong = int(m.group(1))
        else:
            continue
        shen = lines[1].strip() if len(lines) > 1 else ""
        xing = lines[2].strip() if len(lines) > 2 else ""
        line3 = lines[3] if len(lines) > 3 else ""
        parts = line3.split("地:")
        tg = parts[0].replace("天:", "").strip() if parts else ""
        dg = parts[1].strip() if len(parts) > 1 else ""
        men = lines[4].strip() if len(lines) > 4 else ""
        marks = lines[7].strip() if len(lines) > 7 else ""
        if tg:
            pan["tian"][gong] = tg
        if dg:
            pan["di"][gong] = dg
        if men:
            pan["men"][gong] = men
        if xing:
            pan["xing"][gong] = xing
        if shen:
            pan["shen"][gong] = shen
        if marks:
            pan["marks"][gong] = marks
        if shen in ("值符", "直符"):
            pan["fu_gong"] = gong
    return pan

def _locate_all(items, pan):
    res = {}
    for typ, name, label in items:
        gong = 0
        if typ == "门":
            gong = next((g for g, v in pan["men"].items() if v == name), 0)
        elif typ == "星":
            gong = next((g for g, v in pan["xing"].items() if v == name), 0)
        elif typ == "神":
            gong = next((g for g, v in pan["shen"].items() if v == name), 0)
            if not gong and name == "值符":
                gong = next((g for g, v in pan["shen"].items() if v == "直符"), 0)
        elif typ == "天":
            gong = next((g for g, v in pan["tian"].items() if v == name), 0)
        elif typ == "地":
            gong = next((g for g, v in pan["di"].items() if v == name), 0)
        elif typ == "值符":
            gong = pan.get("fu_gong", 0)
        elif typ == "宫":
            gong = int(name) if name else 0
        res[label] = gong
    return res

def _fmt_pan_items(items, pan, pos_map=None):
    if pos_map is None:
        pos_map = _locate_all(items, pan)
    lines = []
    for typ, name, label in items:
        gong = pos_map.get(label, 0)
        if not gong:
            lines.append(f"　{label} → 未上盘")
            continue
        marks = pan["marks"].get(gong, "")
        lines.append(f"　{label} → {_YS_GONG_NAME[gong]}" + (f"（{marks}）" if marks else ""))
        if typ == "宫":
            s = pan["shen"].get(gong, ""); x = pan["xing"].get(gong, "")
            m_ = pan["men"].get(gong, ""); t_ = pan["tian"].get(gong, ""); d_ = pan["di"].get(gong, "")
            lines.append(f"　　　内含：{s}｜{x}｜门{m_}｜天{t_}地{d_}")
    fu = pan.get("fu_gong", 0)
    if fu:
        shi_men = pan["men"].get(fu, "")
        if shi_men:
            lines.append(f"　值使门{shi_men} → {_YS_GONG_NAME[fu]}（应期参此宫）")
    return lines

def _brief_verdict(rule, pan, pos_map):
    """依古法要点，用五行生克、三奇、吉凶神、旬空对本局作简要参断"""
    title = rule[1]
    fu = pan.get("fu_gong", 0)
    out = []

    def g(lbl):
        return pos_map.get(lbl, 0)

    def gan5(gong):
        return GAN_WUXING.get(pan["tian"].get(gong, ""), "")

    def shen_at(gong, n):
        return bool(gong) and pan["shen"].get(gong) == n

    def men_is(gong, n):
        return bool(gong) and pan["men"].get(gong) == n

    def qi_at(gong):
        return bool(gong) and pan["tian"].get(gong) in ("乙", "丙", "丁")

    def kong(gong):
        return bool(gong) and "旬空" in pan["marks"].get(gong, "")

    def rel5(a, b):
        if not a or not b:
            return ""
        if a == b:
            return "比"
        if WUXING_SHENG.get(a) == b:
            return "生"
        if WUXING_SHENG.get(b) == a:
            return "泄"
        if WUXING_KE.get(a) == b:
            return "克"
        return "被克"

    if title == "求财":
        sg, wg = g("生门(财)"), g("天盘戊(资本)")
        r = rel5(gan5(sg), gan5(wg)) if (sg and wg) else ""
        if r == "比": out.append("✦ 生门宫与戊宫比和，财路稳，本利俱得")
        elif r == "生": out.append("✦ 财宫生本钱，求财渐得")
        elif r == "泄": out.append("✧ 本钱生财位，得之费力")
        elif r == "克": out.append("⚠ 财位克本钱，防蚀本破耗")
        elif r == "被克": out.append("✦ 本钱制财位，得财有据")
        if sg and shen_at(sg, "值符"): out.append("✦ 值符临财宫，财有贵势相扶")
        if kong(sg) or kong(wg): out.append("✧ 财位逢旬空，财在虚处，应期难定")
        if not out: out.append("✧ 财宫无冲合，谋财中平，宜待生旺之时")
    elif title == "婚姻":
        yg, gg_, lg = g("天盘乙(女方)"), g("天盘庚(男方)"), g("六合(媒人)")
        if yg and gg_:
            r = rel5(gan5(yg), gan5(gg_))
            if r in ("比", "生"): out.append("✦ 乙庚相生比和，婚娶可成")
            elif r == "泄": out.append("✧ 乙生庚，女方情重，婚事可谈")
            elif r == "被克": out.append("✧ 男方势强克女，女方有畏，婚事需缓图")
            else: out.append("⚠ 乙木克庚金，女方强势，男方有嫌")
        if lg and (shen_at(lg, "值符") or qi_at(lg)): out.append("✦ 媒宫得值符三奇，媒人得力")
        if kong(yg) or kong(gg_): out.append("✧ 用神逢旬空，姻缘未就，宜另择时再占")
        if not out: out.append("✧ 乙庚无冲合，婚事中平，全看两家缘分")
    elif title == "考试功名":
        jm, fu_g = g("景门(试卷)"), fu
        r = rel5(gan5(jm), gan5(fu_g)) if (jm and fu_g) else ""
        if r == "生": out.append("✦ 景门生身，文卷助力，应试得意")
        elif r == "克": out.append("⚠ 景门克身，试卷压制，发挥受阻")
        elif r == "比": out.append("✦ 卷与我同气，平顺可成")
        if jm and qi_at(jm): out.append("✦ 景门宫得三奇，笔下生花")
        if fu_g and pan["xing"].get(fu_g) == "天辅": out.append("✦ 天辅文星临身，文章得第")
        if not out: out.append("✧ 卷面无冲克，成绩中平")
    elif title == "工作官途":
        km, fu_g = g("开门(官职)"), fu
        r = rel5(gan5(km), gan5(fu_g)) if (km and fu_g) else ""
        if r == "生": out.append("✦ 开门生身，官途得助，升迁有望")
        elif r == "克": out.append("⚠ 开门克身，官途受压，暂不宜动")
        elif r == "比": out.append("✦ 官与身同气，职位稳固")
        if km and shen_at(km, "值符"): out.append("✦ 值符临官位，贵人居之，大吉")
        if kong(km): out.append("✧ 官位旬空，职务虚悬，暂难实授")
        if not out: out.append("✧ 官星无生克，晋升中平")
    elif title == "疾病":
        tr, fu_g = g("天芮(病神)"), fu
        if tr:
            r = rel5(gan5(fu_g), gan5(tr)) if fu_g else ""
            if r == "克": out.append("✦ 身旺制病，病势可退")
            elif r == "被克": out.append("⚠ 病气克身，势重难脱")
            elif r == "比": out.append("✧ 病与身同气，缠绵难速愈")
            if men_is(tr, "死门"): out.append("⚠ 病宫临死门，凶危之象，宜重医")
            if men_is(tr, "生门"): out.append("✦ 病宫临生门，当有救应")
            if shen_at(tr, "白虎"): out.append("⚠ 白虎临病宫，防急症血光")
            if kong(tr): out.append("✧ 病宫旬空，病气虚空，或将渐愈")
        if not out: out.append("✧ 病局无冲克，病症中平，宜静养调理")
    elif title == "失物寻盗":
        xw, gg_ = g("玄武(贼)"), g("天盘庚(盗)")
        if xw and gg_ == xw: out.append("✦ 庚武同宫，贼迹未远，速沿玄武宫方向寻")
        elif kong(xw): out.append("⚠ 玄武宫旬空，物已远移，寻之费力")
        else: out.append("✧ 循玄武落宫方向寻访：旺相近、休囚远")
        if shen_at(xw, "螣蛇"): out.append("✧ 螣蛇临之，防贼调包掩饰")
    elif title == "出行":
        km, xm, fu_g = g("开门(出行)"), g("休门(行旅)"), fu
        if km and fu_g and rel5(gan5(km), gan5(fu_g)) in ("生", "比"): out.append("✦ 开门生身，去路顺遂")
        if xm and fu_g and rel5(gan5(xm), gan5(fu_g)) in ("生", "比"): out.append("✦ 休门相成，旅途安泰")
        if fu_g and pan["tian"].get(fu_g) == "庚": out.append("⚠ 庚临身宫，途中防阻隔争端")
        if kong(fu_g): out.append("✧ 身逢旬空，行期难定")
        if not out: out.append("✧ 门星无冲克，出行中平")
    elif title == "行人归期":
        fu_g, lg = fu, g("六合(同伴)")
        if kong(fu_g): out.append("✧ 行人身落旬空，音信杳然，归期难定")
        if lg and fu_g and rel5(gan5(lg), gan5(fu_g)) == "生": out.append("✦ 六合生身，有伴同归，归可期")
        if shen_at(fu_g, "九天"): out.append("✦ 九天临身，行人平安速归")
        if not out: out.append("✧ 行人宫无冲合，归期中平，待生旺之日")
    elif title == "词讼":
        km, gg_, fu_g = g("开门(官府)"), g("天盘庚(对头)"), fu
        if fu_g and gg_:
            r = rel5(gan5(fu_g), gan5(gg_))
            if r == "克": out.append("✦ 我克对头，讼事可胜")
            elif r == "被克": out.append("⚠ 对头克我，防败诉")
            elif r == "比": out.append("✧ 敌我同气，讼争胶着")
        if km and gg_ and km == gg_: out.append("⚠ 对头与官府同宫，对方有靠，慎讼")
        elif km and fu_g and rel5(gan5(km), gan5(fu_g)) == "生": out.append("✦ 官府生身，理直气壮")
        if not out: out.append("✧ 讼局无冲克，胜负各半")
    elif title == "胎孕生产":
        kg = g("坤宫(孕母)")
        if kg:
            mm = pan["men"].get(kg, "")
            if mm:
                yy = MEN_YINYANG.get(mm, "")
                if yy == "阳": out.append("✦ 坤宫之门属阳，主生男胎")
                elif yy == "阴": out.append("✦ 坤宫之门属阴，主生女胎")
            if shen_at(kg, "白虎"): out.append("✧ 白虎临坤，临产必速")
            if men_is(kg, "伤门") or men_is(kg, "杜门"): out.append("⚠ 伤杜临坤，防胎气受损")
            if qi_at(kg): out.append("✦ 三奇入坤，必得佳儿")
        if not out: out.append("✧ 胎宫无冲克，孕期平顺")
    elif title == "见贵人":
        xm, fu_g = g("休门(贵人)"), fu
        if xm and xm == fu_g: out.append("✦ 贵人与身同宫，所求即刻得见")
        elif xm and fu_g and rel5(gan5(xm), gan5(fu_g)) == "生": out.append("✦ 贵宫生身，必遂所愿")
        elif xm and fu_g and rel5(gan5(xm), gan5(fu_g)) == "克": out.append("⚠ 贵宫克身，求见徒劳")
        if kong(fu_g): out.append("✧ 身逢旬空，贵人虚应，另择日")
        if not out: out.append("✧ 贵星无冲合，见而中平")
    elif title == "占天时":
        p1, p2 = g("天蓬(雨)"), g("天柱(雨师)")
        wq, wg2 = g("天盘壬(水)"), g("天盘癸(水)")
        qb = g("天英(晴)")
        water_gongs = (1, 3, 7)
        if (p1 and p1 in water_gongs) or (p2 and p2 in water_gongs):
            if (wq in water_gongs) or (wg2 in water_gongs):
                out.append("✦ 雨星入泽水之宫乘壬癸，主雨将至")
            elif wq or wg2:
                out.append("✧ 雨星得壬癸水气，雨意渐浓")
            else:
                out.append("✧ 雨星入坎兑震水泽宫，雨意渐深")
        elif qb == 9:
            out.append("✦ 天英临离九，主晴")
        elif g("天辅(风)") == 9:
            out.append("✦ 天辅临离九，天晴有风")
        elif qb:
            out.append("✧ 晴星未入火宫，转晴待时")
        out.append("✧ 综参：雨星旺于水宫则雨，晴星旺于火宫则晴")
    elif title == "风水宅运":
        sg = g("生门(宅舍)")
        if shen_at(sg, "值符"): out.append("✦ 值符临宅，宅主得势，宅运昌")
        if qi_at(sg): out.append("✦ 三奇入宅宫，家宅生辉")
        if shen_at(sg, "白虎") or shen_at(sg, "玄武"): out.append("⚠ 凶神临宅，防宅内是非暗耗")
        if kong(sg): out.append("✧ 宅宫旬空，宅气虚乏，宜催气")
        if not out: out.append("✧ 宅宫无冲克，宅运中平")
    elif title == "捕亡破案":
        gg_, xw = g("天盘庚(贼)"), g("玄武(盗)")
        tx, dx = g("天盘癸(天网)"), g("地盘癸(天网)")
        if gg_ and gg_ == xw: out.append("✦ 庚武同宫，贼尚未远，速捕可擒")
        elif tx and tx == dx: out.append("✦ 天网四张，贼陷罗网，易擒")
        elif kong(xw): out.append("✧ 玄武宫旬空，贼踪难觅")
        else: out.append("✧ 贼星无网罗，捕之费力")
    elif title == "谋事":
        fu_g = fu
        if men_is(fu_g, "开门") or men_is(fu_g, "休门") or men_is(fu_g, "生门"): out.append("✦ 吉门临事体，谋事必成")
        if qi_at(fu_g): out.append("✦ 三奇临事，贵人有助")
        if shen_at(fu_g, "白虎") or shen_at(fu_g, "玄武"): out.append("⚠ 凶神临事，防小人暗算")
        if kong(fu_g): out.append("⚠ 事体旬空，成事无凭，宜缓")
        if not out: out.append("✧ 事体无冲合，谋之中平")
    elif title == "竞争对敌":
        gg_, fu_g = g("天盘庚(对手)"), fu
        if gg_ and fu_g:
            r = rel5(gan5(fu_g), gan5(gg_))
            if r == "克": out.append("✦ 我克对手，胜券在握")
            elif r == "被克": out.append("⚠ 对手克我，防败宜守")
            elif r == "比": out.append("✧ 敌我同气，势均力敌")
        if gg_ and pan["shen"].get(gg_) == "白虎": out.append("⚠ 白虎助敌，敌势凶猛")
        if not out: out.append("✧ 敌局无冲克，胜负难料")
    elif title == "合伙合作":
        lh, sg, fu_g = g("六合(合作)"), g("生门(财利)"), fu
        if lh and fu_g:
            r = rel5(gan5(lh), gan5(fu_g))
            if r in ("比", "生"): out.append("✦ 六合与事体比和相生，合作可成")
            elif r == "泄": out.append("✧ 合作方生事体，请托可谈而费神")
            elif r == "克": out.append("⚠ 合作方克事体，防对方主导、我受制")
            else: out.append("✧ 合作方被事体所制，我方占先机")
        if sg and pan["shen"].get(sg) == "六合": out.append("✦ 六合临财宫，合伙得利")
        if lh and pan["tian"].get(lh) == "庚": out.append("⚠ 庚临六合宫，防中途变卦、猜忌生隙")
        if kong(lh): out.append("⚠ 六合宫旬空，合伙之事虚而不实")
        if not out: out.append("✧ 六合无冲合，合作中平，全看诚意")
    elif title == "家宅居所":
        fg, sg, km = g("值符(宅主)"), g("生门(宅舍)"), g("开门(门路)")
        if fu and sg:
            r = rel5(gan5(fu), gan5(sg))
            if r in ("生", "比"): out.append("✦ 宅舍生身，家宅安泰兴旺")
            elif r == "克": out.append("⚠ 宅舍克身，居家劳顿、宅气逼人")
            elif r == "泄": out.append("✧ 身生宅舍，置业耗财费力")
        if km and pan["shen"].get(km) == "值符": out.append("✦ 值符临门路，出入有贵人")
        if sg and (pan["shen"].get(sg) == "白虎" or pan["shen"].get(sg) == "玄武"):
            out.append("⚠ 凶神临宅，防宅内是非暗耗")
        if kong(sg): out.append("✧ 宅宫旬空，宅气虚乏，宜合局催气")
        if not out: out.append("✧ 宅舍无冲克，家宅中平")
    elif title == "迁移变动":
        km, fu_g = g("开门(去处)"), fu
        jt = g("天盘庚(阻隔)")
        if km and fu_g:
            r = rel5(gan5(km), gan5(fu_g))
            if r in ("生", "比"): out.append("✦ 去处生身，迁移有利、新处可安")
            elif r == "克": out.append("⚠ 去处克身，新地水土不服，审慎再迁")
            elif r == "泄": out.append("✧ 身生去处，迁移劳心、得失各半")
        if shen_at(fu_g, "九天"): out.append("✦ 九天临身，远行高迁之象")
        if jt and fu_g and jt == fu_g: out.append("⚠ 庚临身宫，迁移途中防阻隔争端")
        if kong(fu_g): out.append("✧ 身逢旬空，迁移之事反复难定")
        if not out: out.append("✧ 迁移无声无克，动静自便，择吉而动")
    if not out:
        out.append("★ 用神散漫无凭，宜另起一时再占")
    return out

def _pan_analysis_text(app_ref):
    """分析盘局：全盘九宫布列、吉凶格、机要，供用神窗口调阅"""
    pan = _collect_pan(app_ref)
    if not pan["tian"]:
        return "☯ 分析盘局\n── 尚未排盘 ──\n先点击「开始排盘」，再回此窗口查看全盘分析。"
    lines = []
    meta = getattr(app_ref, "pan_meta", None)
    if meta:
        lines.append("☯ 【盘局总览】")
        lines.append(f"局式：{meta['yin_yang_txt']}{meta['ju']}局　{meta['yuan']}")
        _jf = meta.get("jufa", "拆补")
        _zn = meta.get("zr_note", "")
        lines.append(f"定局法：{_jf}" + (f"｜{_zn}" if _zn else ""))
        lines.append(f"四柱：{meta['year_zhu']} {meta['month_zhu']} {meta['day_zhu']} {meta['hour_zhu']}")
        lines.append(f"符头：{meta['fu_tou']}　旬首：{meta['xun_head']}（遁于{meta['xun_yi']}）")
        lines.append(f"节气：{meta['cur_jq']}｜候：{meta['hou_name']}")
        lines.append(f"值符星：{meta['zhi_fu_xing']}　值使门：{meta['zhi_shi_men']}")
    else:
        lines.append("☯ 【盘局总览】")
        lines.append("局式信息暂缺（请重新排盘）")
    lines.append("")
    lines.append("┌─ 九宫布列 ─┐")
    for g in range(1, 10):
        t_ = pan["tian"].get(g, "")
        d_ = pan["di"].get(g, "")
        m_ = pan["men"].get(g, "")
        x_ = pan["xing"].get(g, "")
        s_ = pan["shen"].get(g, "")
        mk = pan["marks"].get(g, "")
        lines.append(f"　{_YS_GONG_NAME[g]}｜{s_}·{x_}·{m_}｜天{t_}地{d_}" + (f"〔{mk}〕" if mk else ""))

    def gongs_of(pred):
        return [g for g in range(1, 10) if pred(g)]

    def fmt_gongs(gs, tag):
        if not gs:
            return None
        seg = "　".join(f"{_YS_GONG_NAME[g]}→{pan['tian'].get(g,'')}{pan['men'].get(g,'')}" for g in gs)
        return f"{tag}：{seg}"

    good = 0
    bad = 0
    win_line = fmt_gongs(gongs_of(lambda g: pan["men"].get(g) in ("开门", "休门", "生门")), "✦ 吉门开休生落")
    if win_line:
        lines.append(win_line)
        good += 1
    qi_line = fmt_gongs(gongs_of(lambda g: pan["tian"].get(g) in ("乙", "丙", "丁")), "✦ 三奇乙丙丁落")
    if qi_line:
        lines.append(qi_line)
        good += 1
    good_shen = fmt_gongs(gongs_of(lambda g: pan["shen"].get(g) in ("九天", "九地", "六合", "太阴")), "☆ 吉神九天九地六合太阴落")
    if good_shen:
        lines.append(good_shen)
        good += 1
    fu = pan.get("fu_gong", 0)
    if fu:
        lines.append(f"✦ 值符落{_YS_GONG_NAME[fu]}，全局纲领归位")
        shi = pan["men"].get(fu, "")
        if shi:
            lines.append(f"✦ 值使{shi}落{_YS_GONG_NAME[fu]}，应期参此宫")
    dead_line = fmt_gongs(gongs_of(lambda g: pan["men"].get(g) in ("死门", "惊门", "伤门", "杜门")), "⚠ 凶门死惊伤杜落")
    if dead_line:
        lines.append(dead_line)
        bad += 1
    bad_shen = fmt_gongs(gongs_of(lambda g: pan["shen"].get(g) in ("白虎", "玄武", "螣蛇")), "⚠ 凶神白虎玄武螣蛇落")
    if bad_shen:
        lines.append(bad_shen)
        bad += 1
    kong_gongs = gongs_of(lambda g: "旬空" in pan["marks"].get(g, ""))
    if kong_gongs:
        lines.append("✧ 旬空宫：" + "　".join(_YS_GONG_NAME[g] + f"（空{pan['di'].get(g,'')}）" for g in kong_gongs))
    yima_gongs = gongs_of(lambda g: "驿马" in pan["marks"].get(g, ""))
    if yima_gongs:
        lines.append("✧ 驿马宫：" + "　".join(_YS_GONG_NAME[g] for g in yima_gongs))
    tm_gongs = gongs_of(lambda g: "天门" in pan["marks"].get(g, ""))
    if tm_gongs:
        lines.append("✧ 天门宫：" + "　".join(_YS_GONG_NAME[g] for g in tm_gongs))
    dh_gongs = gongs_of(lambda g: "地户" in pan["marks"].get(g, ""))
    if dh_gongs:
        lines.append("✧ 地户宫：" + "　".join(_YS_GONG_NAME[g] for g in dh_gongs))
    lines.append("")
    if good > bad:
        lines.append("✦ 总评：吉格多临，此局阳气升腾，谋为顺遂")
    elif bad > good:
        lines.append("⚠ 总评：凶格偏重，此局宜静守，慎谋大举")
    else:
        lines.append("✧ 总评：吉凶参半，随用神而断，择吉时再行")
    lines.append("图例：✦吉 ✧平/缓 ⚠忌防 · 详细可点占事按钮参断单事")
    return "\n".join(lines)

def _yongshen_text(app_ref, raw):
    text = raw.strip()
    if not text:
        return "点击上方占事按钮，或输入关键词后回车。"
    if ("盘局" in text) or ("分析" in text):
        return _pan_analysis_text(app_ref)
    for kws, title, ys, duan, items in _YONGSHEN_RULES:
        if any(k in text for k in kws):
            rule = (kws, title, ys, duan, items)
            out = [f"【{title}】用神：{ys}", duan]
            pan = _collect_pan(app_ref)
            if not pan["tian"]:
                out.append("─ 简要参断 ─\n　（尚未排盘：先点「开始排盘」即可断局）")
            else:
                pos_map = _locate_all(items, pan)
                out.append("── 简要参断 ──")
                out += _brief_verdict(rule, pan, pos_map)
                out.append("── 用神落位 ──")
                out += _fmt_pan_items(items, pan, pos_map)
            out.append("图例：✦吉 ✧平/缓 ⚠忌防 · 简要参断，详断请合时令旺衰与格局")
            return "\n".join(out)
    return "未收录该占事，可点击：求财/婚姻/考试/升迁/疾病/失物/出行/行人/官司/胎孕/天气/风水/贵人/谋事/竞争"

_YS_QUICK_ITEMS = ["求财","婚姻","考试","升迁","疾病","失物","出行","行人",
                    "官司","胎孕","天气","风水","贵人","谋事","竞争","捕盗",
                    "合伙","家宅","迁移"]

def make_yongshen_panel(app_ref=None):
    card = Card(bg=(0.06,0.04,0.14,0.97), radius=12, border=(0.40,0.60,1.0,0.55),
                orientation="vertical", size_hint=(None,None), size=(dp(330),dp(375)),
                pos_hint={"right":0.985,"bottom":0.012}, spacing=dp(4), padding=dp(8))
    title_row = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(6))
    title_row.add_widget(cn_label("⚡ 查用神 · 点击占事 ⚡", size=13, bold=True, color=(0.65,0.92,1.0,1), h=30, halign="left"))
    btn_toggle = Button(text="—", font_name=_CN_FONT, font_size="14sp", size_hint=(None,1), width=dp(30),
                        background_normal="", background_color=(0.20,0.16,0.34,1), color=(0.75,0.85,1.0,1))
    title_row.add_widget(btn_toggle)
    card.add_widget(title_row)

    body = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(426), spacing=dp(4))
    inp = TextInput(hint_text="也可输入关键词查用神（回车）", multiline=False,
                    font_name=_CN_FONT, font_size="12sp", size_hint_y=None, height=dp(32),
                    background_color=(0.12,0.08,0.22,1), foreground_color=(0.88,0.93,1.0,1),
                    hint_text_color=(0.45,0.52,0.75,1), padding=[dp(8),dp(8)], cursor_color=(0.55,0.85,1.0,1))
    body.add_widget(inp)

    grid = GridLayout(cols=4, spacing=dp(3), size_hint_y=None, height=dp(196))
    for item in _YS_QUICK_ITEMS:
        b = Button(text=item, font_name=_CN_FONT, font_size="11sp", bold=True,
                   size_hint_y=None, height=dp(30), background_normal="",
                   background_color=(0.13,0.20,0.38,1), color=(0.80,0.90,1.0,1))
        b.bind(on_press=lambda btn, kw=item: _query(kw))
        grid.add_widget(b)
    body.add_widget(grid)

    btn_analyze = Button(text="🔍 分析盘局（全盘吉凶·九宫布列）", font_name=_CN_FONT, font_size="11sp", bold=True,
                         size_hint_y=None, height=dp(30), background_normal="",
                         background_color=(0.16,0.34,0.28,1), color=(0.80,1.0,0.90,1))
    btn_analyze.bind(on_press=lambda b: _query("分析盘局"))
    body.add_widget(btn_analyze)

    out_lbl = Label(text="点击上方占事按钮，即显用神位；已排盘时自动定位到当前盘面宫位。",
                    font_name=_CN_FONT, font_size="11sp", color=(0.80,0.88,1.0,1),
                    halign="left", valign="top", size_hint_y=None,
                    padding=[dp(6),dp(4)])
    out_lbl.bind(width=lambda i, v: setattr(i, "text_size", (max(v - dp(14), 1), None)))
    out_lbl.bind(texture_size=lambda i, v: setattr(i, "height", v[1] + dp(10)))
    out_box = BoxLayout(orientation="vertical", size_hint_y=None)
    out_box.add_widget(out_lbl)
    out_scroll = ScrollView(do_scroll_x=False, bar_width=dp(3), size_hint_y=None, height=dp(150))
    out_box.bind(minimum_height=out_box.setter("height"))
    out_scroll.add_widget(out_box)
    body.add_widget(out_scroll)
    card.add_widget(body)

    def _query(kw=None):
        if kw:
            inp.text = kw
            out_lbl.text = _yongshen_text(app_ref, kw)
        else:
            out_lbl.text = _yongshen_text(app_ref, inp.text)

    _COLLAPSED_H = dp(46)
    _EXPANDED_H = dp(474)

    def _toggle(*a):
        if body in card.children:
            card.remove_widget(body)
            card.height = _COLLAPSED_H
            btn_toggle.text = "＋"
        else:
            card.add_widget(body)
            card.height = _EXPANDED_H
            btn_toggle.text = "—"

    btn_toggle.bind(on_press=_toggle)
    inp.bind(on_text_validate=_query)
    return card


# ===================== 第二步/第三步：GLSL 修仙背景（Shader，集成版）=====================
# 全屏 Fragment Shader 渲染：Raymarching 仙山 + 体积云海 + 大气散射 + God Rays + 灵气粒子。
# 数学原理：
#   仙山 = 分形布朗运动(fbm)高度场 + 光线步进(Raymarching)求交，法线有限差分 + 高度分层着色；
#   云海 = 三维 fbm 密度场体积积分（Beer-Lambert 透明度累积 + 单次散射）；
#   大气 = 简化 Rayleigh(1+cos²θ) + Mie(cosθ^12) 前向散射；
#   体积光(God Rays) = 云中向太阳方向 light march 求遮挡，exp(-遮挡) 得透光度；
#   灵气粒子 = 格栅 hash 程序化柔光点（高斯 exp(-d²) 亮斑 + 相位呼吸）。
# 由第一步交付版移植，新增：昼夜主题联动（云量/粒子/天顶/地平线/太阳色）。
# 开关：SHADER_BG_ENABLED 默认 True；运行时可用 _shader_bg_toggle(app, bool) 切换。

VERTEX_SHADER = """
#version 120
attribute vec2 vPosition;          // Kivy 注入：顶点位置（widget 本地坐标，像素）
uniform mat4 u_model_view_mat;     // Kivy 注入：模型视图矩阵
uniform mat4 u_projection_mat;     // Kivy 注入：投影矩阵
uniform vec2 u_resolution;         // 屏幕尺寸（像素），由 Python 端传入
varying vec2 frag_uv;              // 传给片段的归一化坐标（0~1，左下原点）

void main() {
    // 归一化：x 除以宽、y 除以高 → [0,1]
    frag_uv = vec2(vPosition.x / u_resolution.x, vPosition.y / u_resolution.y);
    // 标准投影变换
    gl_Position = u_projection_mat * u_model_view_mat * vec4(vPosition, 0.0, 1.0);
}
"""


# ====================================================================================
# 二、GLSL 片段着色器（核心）
# ====================================================================================
# 本着色器负责"整幅画面"的合成，大致分 5 个效果层，从远到近：
#   A. 大气天空底色（简化 Rayleigh + Mie 散射，带日出方向光晕）
#   B. Raymarching 仙山（分形高度场 + 数值差分法线 + 高度分层着色 + 距离雾）
#   C. 体积云海（三维分形噪声密度场，ray march 积分单次散射）
#   D. 体积光 God Rays（云层采样时向太阳方向做 light march，得遮挡系数）
#   E. 灵气粒子（格栅 hash 定位的独立光点，高斯辐射发光，随时间漂移/闪烁）
#
# ── 关于"仙山"的数学原理 ─────────────────────────────────────────────
#   山体不用几何网格建模，而是用一个**二维分形噪声高度场**隐式定义：
#       height(p) = fbm(p * 频率1) * 振幅1 + fbm(p * 频率2) * 振幅2
#   其中 fbm（Fractal Brownian Motion，分形布朗运动）是把多份不同频率的
#   value-noise 加权求和——低频决定山脉骨架、高频叠加山脊与岩石细节，
#   因此"远看连绵起伏、近看崎岖嶙峋"。
#   判断"光线是否打在山体上"用 **Raymarching（光线步进）**：
#   从相机沿每条视线以可变步长前进，每一步比较"当前高度 p.y"与"地形高度
#   height(p.xz)"，当 p.y 落到地形以下即判定命中，并线性插值求得较精确交点。
#   山体法线用**有限差分**近似（对高度场在 x/z 两个方向各取 ±e 采样），
#   配合太阳方向做 Lambert 漫反射；同一点的颜色按高度分层：
#       低处=青蓝（植被/雾海）→ 中部=灰蓝（岩石）→ 高处=雪白（仙峰积雪）
#   再接一层指数距离雾，让远山融入天际。
#
# ── 关于"云海"的数学原理 ─────────────────────────────────────────────
#   云用**三维分形噪声密度场**定义：
#       density(p) = fbm(vec3(p.xz * 频率, t * 流速 · 偏移))
#   把噪声值低于阈值的部分剔除、剩余部分作烟状分布，就形成"云团"。
#   当视线穿过云层高度带时，按小步长对密度积分，每一步做**单次散射积分**：
#   密度 × 散射亮度 × 透明度累积（Beer-Lambert 衰减 exp(-σ·d)）。
#   云的位置/形状随时间 t 变化 → 云海缓缓流动，让画面"活"起来。
#
# ── 关于"大气散射/体积光"的数学原理 ─────────────────────────────────
#   大气散射简化为两条指数曲线混合：
#       Rayleigh（空气分子散射，天越蓝）：强度 ∝ (1 + cos²θ)，θ 为视线与太阳夹角
#       Mie（气溶胶前向散射，太阳周围光晕）：形状 ∝ 指数高峰，集中在太阳方向
#   天顶与地平线各取一个基色，按高度指数插值 → 深邃的天空渐变。
#   God Rays（体积光）在云采样时实现：每个采样点向太阳方向**再做一次短距离
#   light march**，累计途中云密度，得到该点"被云遮挡的程度"，
#   1 - 遮挡 就是到达该点的阳光比例，乘上太阳散射色 → 云缝中透出的光芒。
#
# ── 关于"灵气粒子"的数学原理 ────────────────────────────────────────
#   不建粒子系统，用**格栅 hash 光点**：把屏幕划成若干小格，对每格用哈希函数
#   （将格坐标打乱成伪随机数）生成一个粒子位置，再用高斯型亮度
#       glow = exp(-d² · 锐度)
#   得到柔和的发光点；相位随时间/格哈希变化 → 每颗粒子独自缓慢闪烁。
#   这类"程序化粒子"零实例开销，适合全屏漫天的灵气光点。
# ====================================================================================

FRAGMENT_SHADER = """
#version 120
#ifdef GL_ES
precision highp float;
#endif

// ---- 由 Python 端每帧注入的 uniform ----
uniform float u_time;          // 运行秒数（驱动云流动/粒子闪烁/相机缓动）
uniform vec2  u_resolution;    // 屏幕尺寸（像素）
varying vec2  frag_uv;         // 归一化坐标（0~1，左下原点）

// ============== 1. 随机数 / 噪声工具 ==============

// 二维哈希：把整数网格坐标打散为 [0,1) 伪随机数（整数倍进制扰动 + 点积混合）
float hash12(vec2 p) {
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}

// 三维哈希：同上一维扩展，用于云层的三维噪声
float hash13(vec3 p) {
    p = fract(p * 0.1031);
    p += dot(p, p.zyx + 31.32);
    return fract((p.x + p.y) * p.z);
}

// 二维 value-noise：四点双线性插值的平滑噪声（Hermite 平滑避免块状）
float noise2(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);              // smoothstep 的解析形式
    float a = hash12(i);
    float b = hash12(i + vec2(1.0, 0.0));
    float c = hash12(i + vec2(0.0, 1.0));
    float d = hash12(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

// 三维 value-noise（用于体积云）
float noise3(vec3 p) {
    vec3 i = floor(p);
    vec3 f = fract(p);
    vec3 u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(mix(hash13(i), hash13(i + vec3(1,0,0)), u.x),
            mix(hash13(i + vec3(0,1,0)), hash13(i + vec3(1,1,0)), u.x), u.y),
        mix(mix(hash13(i + vec3(0,0,1)), hash13(i + vec3(1,0,1)), u.x),
            mix(hash13(i + vec3(0,1,1)), hash13(i + vec3(1,1,1)), u.x), u.y),
        u.z);
}

// fbm：分形布朗运动 = 多层不同频率/振幅噪声加权和（每层频率×2、振幅×0.5）
// 这既是仙山高度场的数学核心，也是云密度场的数学核心
float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++) {
        v += a * noise2(p);
        p = p * 2.02;          // 频率翻倍（+2% 去周期对齐，避免明显规律）
        a *= 0.5;              // 振幅减半（octave 递减）
    }
    return v;
}

float fbm3(vec3 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 4; i++) {
        v += a * noise3(p);
        p = p * 2.03;
        a *= 0.5;
    }
    return v;
}

// ============== 2. 全局常量：太阳 / 雾 / 云参数 ==============

uniform vec2 u_mouse;          // 预留：鼠标影响相机朝向（可空）
const vec3 SUN_DIR = normalize(vec3(0.55, 0.35, -0.75));  // 太阳方向（偏右升起）
const vec3 SUN_COL = vec3(1.05, 0.85, 0.55);              // 日出暖色

// ============== 3. 大气散射（简化 Rayleigh + Mie）==============

// 输入视线方向 rd 与太阳方向，返回天空底色 + 太阳光晕
vec3 skyColor(vec3 rd) {
    float h = clamp(rd.y, 0.0, 1.0);               // 视线仰角分量
    // 天顶（深空蓝紫）→ 地平线（暖白）按仰角插值
    vec3 zenith = vec3(0.12, 0.20, 0.42);
    vec3 horizon = vec3(0.62, 0.52, 0.62);
    vec3 col = mix(horizon, zenith, pow(h, 0.85));

    // Rayleigh 散射：强度 ∝ (1 + cos²θ)，θ 是视线与太阳夹角 → 让天空带方向性泛光
    float cosT = dot(rd, SUN_DIR);
    float rayleigh = 1.0 + cosT * cosT;
    // Mie 前向散射：在太阳方向形成锐利光晕（指数高峰）
    float mie = pow(clamp(cosT, 0.0, 1.0), 12.0);

    col += SUN_COL * (rayleigh * 0.020 + mie * 0.50);
    // 地面以下露出的部分给一层淡雾（云海底色）
    if (rd.y < 0.0) {
        col = mix(col, vec3(0.78, 0.85, 0.92), clamp(-rd.y * 4.0, 0.0, 0.8));
    }
    return col;
}

// ============== 4. 仙山：高度场 + 光线步进 ==============

// 地形高度场：两层 fbm 叠加——低频定山脉骨架，高频加山脊细节
float terrainHeight(vec2 p) {
    float h = fbm(p * 0.0016 + vec2(50.0, 40.0)) * 60.0;   // 大尺度山体
    h += fbm(p * 0.012 + vec2(12.0, 7.0)) * 7.0;           // 中尺度岩石
    return h;
}

// 山体表面法线：对高度场在 x/z 两个方向取 ±e 有限差分，再归一化
// 原理：法线 ∝ 高度场梯度（负梯度），水平方向差分得两个斜率，y 取固定值
vec3 terrainNormal(vec2 q) {
    float e = 0.8;
    float hL = terrainHeight(q - vec2(e, 0.0));
    float hR = terrainHeight(q + vec2(e, 0.0));
    float hD = terrainHeight(q - vec2(0.0, e));
    float hU = terrainHeight(q + vec2(0.0, e));
    return normalize(vec3(hL - hR, 2.0 * e, hD - hU));
}

// Raymarch 仙山：成功返回 (是否命中, 命中距离, 交点世界坐标)
// 未命中：返回 距离=1e9 表示无交点
vec3 marchTerrain(vec3 ro, vec3 rd, out float dist, out bool hit) {
    hit = false;
    dist = 1e9;
    float t = 3.0;                       // 从近平面出发（避免打到相机身后）
    float tPrev = t;
    float hPrev = 1e9;
    for (int i = 0; i < 96; i++) {       // 最多 96 步
        vec3 p = ro + rd * t;
        float dh = p.y - terrainHeight(p.xz);   // 当前高度 - 地形高度（>0 在空中）
        if (dh < 0.5) {                  // 进入地表附近/穿过 → 确认命中
            // 线性插值：在上一采样与当前采样之间求近似交点（改善锯齿）
            float tt = tPrev + (t - tPrev) * hPrev / (hPrev - dh);
            dist = tt;
            hit = true;
            return ro + rd * tt;
        }
        tPrev = t;
        hPrev = dh;
        t += max(0.6, dh * 0.35);        // 自适应步长：离地面近时步长收紧
        if (t > 220.0) break;            // 超出视距视为无交点
    }
    return vec3(0.0);
}

// 山体着色：高度分层色带 + Lambert 光照 + 距离雾
// 数学：高度越高，颜色从植被青→岩石灰→雪白平滑过渡（smoothstep 分段）
vec3 shadeMountain(vec3 p, vec3 rd, float dist) {
    vec3 n = terrainNormal(p.xz);

    // 高度色带（三段 smoothstep 平滑衔接）
    vec3 lowCol  = vec3(0.10, 0.28, 0.30);   // 山脚：青蓝植被带
    vec3 midCol  = vec3(0.32, 0.36, 0.42);   // 山腰：灰蓝岩石
    vec3 snowCol = vec3(0.92, 0.94, 0.98);   // 山顶：积雪
    vec3 albedo = mix(lowCol, midCol, smoothstep(5.0, 22.0, p.y));
    albedo = mix(albedo, snowCol, smoothstep(30.0, 48.0, p.y));

    // Lambert 漫反射 + 微弱高光 + 环境光填充
    float diff = max(dot(n, SUN_DIR), 0.0);
    float spec = pow(max(dot(reflect(-SUN_DIR, n), -rd), 0.0), 24.0);
    vec3 col = albedo * (0.18 + 0.85 * diff) + SUN_COL * spec * 0.35;

    // 指数距离雾：远处被大气吞没，融入天空色
    float fog = 1.0 - exp(-dist * 0.0045);
    vec3 fogCol = skyColor(normalize(rd));
    col = mix(col, fogCol, clamp(fog, 0.0, 0.85));
    return col;
}

// ============== 5. 体积云海 + God Rays ==============

// 云密度场：三维 fbm，x/z 决定云团形状、y 平滑剔除底部、时间驱动流动
float cloudDensity(vec3 p) {
    vec3 q = vec3(p.x * 0.0012 + u_time * 0.008,   // x：随时间的横向流动
                  p.y * 0.012,                     // 垂直压缩（云是扁平层）
                  p.z * 0.0012 + u_time * 0.004);  // z：缓慢纵深流动
    float n = fbm3(q) * 1.4 - 0.55;                // 噪声偏移并压低到阈值下方
    // 用高度做羽化：云层在高度 [8, 26] 之间密度增强，边缘指数过渡
    float edge = smoothstep(6.0, 10.0, p.y) * (1.0 - smoothstep(24.0, 30.0, p.y));
    return max(n, 0.0) * edge;
}

// Light march：从采样点向太阳方向走 4 步，累加途中云密度 → 返回达光比例
// 1-遮挡 越大说明该点阳光越通透 → 云缝透光形成体积光
float lightMarch(vec3 p) {
    float occ = 0.0;
    float ls = 2.5;
    for (int i = 0; i < 4; i++) {
        p += SUN_DIR * ls;
        occ += cloudDensity(p) * 0.25;
    }
    return exp(-occ * 2.2);
}

// Ray march 云层：在云层高度带内积分单次散射
// 返回值 = 叠加到场景上的云散射色（已含透明度/遮挡/体积光）
vec3 marchCloud(vec3 ro, vec3 rd, float tNear, float tFar) {
    vec3 acc = vec3(0.0);
    float trans = 1.0;
    float t = tNear;
    float step = 2.2;
    int iters = 28;
    for (int i = 0; i < 28; i++) {
        if (i >= iters) break;
        vec3 p = ro + rd * t;
        if (p.y > 6.0 && p.y < 32.0) {          // 只采样云层高度带
            float dens = cloudDensity(p);
            if (dens > 0.004) {
                // 光量：light march 得到 遮挡系数 → 体积光
                float light = lightMarch(p);
                // 单次散射：密度 × 亮度（顶光+太阳橙+天蓝） × 呼吸微动
                vec3 scat = SUN_COL * (0.75 + 0.45 * light)
                          + vec3(0.35, 0.55, 0.90) * 0.20;
                acc += scat * dens * trans * 0.34;
                // Beer-Lambert 吸收：透明度按密度指数衰减
                trans *= exp(-dens * 0.14);
                if (trans < 0.02) break;         // 不透明即提前终止
            }
        }
        t += step;
        if (t > tFar) break;
    }
    return acc;
}

// ============== 6. 灵气粒子（格栅 hash 光点）==============

// 每个屏幕网格单元内生成一颗柔光粒子：
//   - 位置：格内伪随机偏移
//   - 亮度：高斯 exp(-d²)，d 为片元到粒子中心距离 → 柔和光斑
//   - 闪烁：相位接格哈希与时间 → 每粒各自呼吸
vec3 additiveParticles(vec2 uv, float t) {
    vec3 col = vec3(0.0);
    float grid = 22.0;                                    // 屏幕分格密度
    vec2 uvG = uv * grid;
    vec2 cell = floor(uvG);                               // 所在格
    vec2 f = fract(uvG);                                  // 格内坐标
    for (int dy = -1; dy <= 1; dy++) {
        for (int dx = -1; dx <= 1; dx++) {                // 只查邻近 3×3 格
            vec2 c = cell + vec2(float(dx), float(dy));
            float h = hash12(c);
            if (h < 0.55) continue;                        // 只让约一半格子有粒子
            // 粒子在格内位置 + 随时间整体缓慢上浮
            vec2 pos = vec2(hash12(c + 7.31), hash12(c + 3.17));
            pos.y = fract(pos.y + t * 0.10);               // 上浮循环
            vec2 dd = f - pos;
            float d = length(dd);
            float glow = exp(-d * d * 30.0);               // 高斯光斑
            // 颜色：青蓝为主，少量暖光，亮度随格哈希相位闪烁
            float ph = t * (1.2 + h * 1.6) + h * 6.28;
            float tw = 0.55 + 0.45 * sin(ph);
            vec3 pc = mix(vec3(0.55, 0.85, 1.00), vec3(0.95, 0.90, 0.70), step(0.5, h));
            col += pc * glow * tw * 0.85 * (h * 1.6);
        }
    }
    return col;
}

// ============== 7. 主渲染合成 ==============

vec3 render(vec2 uv) {
    float t = u_time;

    // ---- 相机：低空悬停，随时间轻微摆动（营造飞行感）----
    vec3 ro = vec3(sin(t * 0.05) * 6.0, 34.0, 30.0);       // 相机位置（空中）
    vec3 ta = vec3(0.0, 16.0, -60.0);                      // 注视点（远山方向）
    vec3 ww = normalize(ta - ro);
    vec3 uu = normalize(cross(ww, vec3(0.0, 1.0, 0.0)));
    vec3 vv = cross(uu, ww);
    // 由归一化屏幕坐标构造视线方向（考虑宽高比：x 乘以宽高比校正）
    vec2 q = (uv - 0.5) * vec2(u_resolution.x / u_resolution.y, 1.0);
    vec3 rd = normalize(q.x * uu + q.y * vv + 1.55 * ww);

    // A. 天空
    vec3 col = skyColor(rd);

    // B. 仙山（ray march）
    float dist;
    bool hit;
    vec3 hitP = marchTerrain(ro, rd, dist, hit);
    float cloudNear = 8.0;
    float cloudFar = dist;
    if (hit) {
        // 云只在"山体遮挡之前"的区间积分（云在近处、山在远处时云可见）
        cloudFar = min(cloudFar, dist - 0.5);
        vec3 mCol = shadeMountain(hitP, rd, dist);
        float fog = 1.0 - exp(-dist * 0.0045);
        // 远近混合：近处山清晰，远处山与天空融合（避免硬切）
        if (dist < 120.0) {
            col = mix(col, mCol, 1.0 - fog);
        } else {
            col = mCol;
        }
    }

    // C. 云海（体积散射）+ D. 体积光
    if (cloudFar > cloudNear) {
        vec3 cl = marchCloud(ro, rd, cloudNear, cloudFar);
        // 云散射光压到晴空之上（透明度已在 march 内累计）
        col = col * (1.0 - clamp(cl * 0.0, 0.0, 0.0) + 0.0) + cl;
    }

    // E. 灵气粒子（叠加层）
    col += additiveParticles(uv, t);

    // 简单 tone mapping（避免纯白过曝）+ Gamma
    col = 1.0 - exp(-col * 1.05);
    col = pow(col, vec3(1.0 / 2.2));
    return col;
}

void main() {
    vec3 c = render(frag_uv);
    gl_FragColor = vec4(c, 1.0);
}
"""


# ====================================================================================
# 三、Kivy 调用类
# ====================================================================================
# 关键点：
#   1) self.canvas 替换为 RenderContext（可注入自定义 uniform 的渲染上下文）
#   2) 画一个全屏 Rectangle 作为 Shader 的绘制载体（一个矩形 = 全屏片元）
#   3) 每帧把 u_time / u_resolution 写进 canvas 的 uniform；Kivy 会把它们
#      传给同名 GLSL 变量（u_resolution 在顶点与片段 shader 中都要用到）
class XianxiaShaderBG(Widget):
    """全屏 GLSL 修仙背景层：挂进任何布局后即整屏渲染仙山云海。"""

    # 可调参数（暴露成属性，方便外部微调/联动昼夜主题）
    cloud_amount = NumericProperty(1.0)     # 云量倍率（1.0=默认）
    particle_amount = NumericProperty(1.0)  # 粒子亮度倍率
    time_scale = NumericProperty(1.0)       # 时间流速（让动画加速/放慢）

    def __init__(self, **kwargs):
        # 关键词支持透传（如 size_hint / pos_hint），同时创建自定义渲染上下文
        super().__init__(**kwargs)
        self.canvas = RenderContext(
            vs=VERTEX_SHADER,
            fs=FRAGMENT_SHADER,
        )
        # 全屏矩形：Shader 的绘制载体（一个矩形铺满 widget 范围）
        with self.canvas:
            self._rect = Rectangle(pos=self.pos, size=self.size)

        self._start_time = time.time()      # 计时起点
        self._last_size = (0, 0)

        # 尺寸/位置变化时同步矩形
        self.bind(pos=self._update_rect, size=self._update_rect)
        # 每帧推送 uniform 并（必要时）刷新矩形
        Clock.schedule_interval(self._tick, 1.0 / 60.0)
        # 先推一次初始值（避免首帧 uniform 缺失导致黑屏）
        self._flush()

    def _update_rect(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _flush(self):
        """把当前 uniform 写进 RenderContext（Kivy 自动绑定到同名 GLSL 变量）"""
        self.canvas["u_time"] = (time.time() - self._start_time) * self.time_scale
        if self._last_size != (self.width, self.height):
            self._last_size = (self.width, self.height)
            self.canvas["u_resolution"] = [self.width, self.height]
        self.canvas["u_mouse"] = [Window.mouse_pos[0], Window.mouse_pos[1]]

    def _tick(self, dt):
        self._flush()


# 修仙特效层开关：True=Shader 新特效背景，False=原有矢量背景
SHADER_BG_ENABLED = True


def _shader_bg_toggle(app, enable):
    """动态开关 Shader 背景层：enable=True 显示并继续动画，False 隐藏并暂停。"""
    shader_bg = getattr(app, "shader_bg", None)
    if shader_bg is not None:
        shader_bg.opacity = 1.0 if enable else 0.0
        shader_bg._paused = not enable


if __name__ == "__main__":
    QimenKivyApp().run()