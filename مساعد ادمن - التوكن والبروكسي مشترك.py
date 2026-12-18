# -*- coding: utf-8 -*-
import json
import os
import secrets
import re
from datetime import datetime, timedelta
from flask import Flask, request, render_template_string, redirect, url_for, session, flash, jsonify, send_file, make_response
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

app = Flask(__name__)
app.secret_key = "super_secret_key_ayniq_v6_2026"

app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

BASE_URL = "https://api.ayniq.app"
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DB_PATH = os.path.join(BASE_DIR, "users_db.json")
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
LOGS_PATH = os.path.join(BASE_DIR, "activity_logs.json")
BOOKING_RECORDS_PATH = os.path.join(BASE_DIR, "booking_records.json")
PROXIES_DB_PATH = os.path.join(BASE_DIR, "proxies_db.json")
PERSISTENT_SESSIONS_PATH = os.path.join(BASE_DIR, "persistent_sessions.json")
MESSAGES_PATH = os.path.join(BASE_DIR, "messages.json")
ANNOUNCEMENTS_PATH = os.path.join(BASE_DIR, "announcements.json")
PRIVATE_MESSAGES_PATH = os.path.join(BASE_DIR, "private_messages.json")
VIP_OFFICES_PATH = os.path.join(BASE_DIR, "vip_offices.json")

OFFICES = {
         # baghdad (28 offices)
    "baghdad_adhamiya": {"name": "المعلومات المدنية الاعظمية", "uuid": "db2764c7-3138-44a3-b6da-f18941be5b02", "province": "baghdad"},
    "baghdad_kadhimiya_1": {"name": "المعلومات المدنية الكاظمية 1", "uuid": "147b3b35-c9c3-4613-83de-640dc3492919", "province": "baghdad"},
    "baghdad_kadhimiya_2": {"name": "المعلومات المدنية الكاظمية 2", "uuid": "76c88c8d-2ccb-46bf-b0bf-a2a25a4c6951", "province": "baghdad"},
    "baghdad_rusafa_1": {"name": "المعلومات المدنية الرصافة 1", "uuid": "422b84d8-3b13-453e-8602-88938595bab8", "province": "baghdad"},
    "baghdad_rusafa_2": {"name": "المعلومات المدنية الرصافة 2", "uuid": "57223758-5e7b-499a-a781-7007cdef2ba4", "province": "baghdad"},
    "baghdad_jadida": {"name": "المعلومات المدنية بغداد الجديدة", "uuid": "39fcb28b-88f6-4e99-a90e-fa002c016e1b", "province": "baghdad"},
    "baghdad_karada_sharqiya": {"name": "المعلومات المدنية الكرادة الشرقية", "uuid": "52e557c3-a092-4f3c-bbc0-5d65ce69f367", "province": "baghdad"},
    "baghdad_rashdiya": {"name": "المعلومات المدنية الراشدية", "uuid": "b321f91c-67dc-4583-aac6-6d1b86cb175f", "province": "baghdad"},
    "baghdad_sadr_1": {"name": "المعلومات المدنية الصدر", "uuid": "3ec0c62a-0d32-498a-9e8a-4f2977585e47", "province": "baghdad"},
    "baghdad_sadr_2": {"name": "المعلومات المدنية الصدر 2", "uuid": "8dd4ced2-db39-4723-af05-a2312581012c", "province": "baghdad"},
    "baghdad_madain": {"name": "المعلومات المدنية المدائن", "uuid": "6a655c57-c644-42e4-a9a8-c6fe0f839319", "province": "baghdad"},
    "baghdad_jisr": {"name": "المعلومات المدنية الجسر", "uuid": "83cd3dae-88c2-4c5f-a632-f62782594ff7", "province": "baghdad"},
    "baghdad_wahda": {"name": "المعلومات المدنية الوحدة", "uuid": "b4e382b3-0885-488a-b0e3-f615de8e09f9", "province": "baghdad"},
    "baghdad_karkh_1": {"name": "المعلومات المدنية الكرخ", "uuid": "d3c7c1e9-652c-4a6e-9b32-7ee77816745c", "province": "baghdad"},
    "baghdad_karkh_2": {"name": "المعلومات المدنية الكرخ 2", "uuid": "45e27478-e6c5-4865-9721-ab2fd86c542f", "province": "baghdad"},
    "baghdad_mansour_1": {"name": "المعلومات المدنية المنصور", "uuid": "6f9aae21-3158-4173-8c5d-28fc6e4d0e73", "province": "baghdad"},
    "baghdad_mansour_2": {"name": "المعلومات المدنية المنصور 2", "uuid": "dc7e50b8-c254-4989-8136-9f976a774f93", "province": "baghdad"},
    "baghdad_taji": {"name": "المعلومات المدنية التاجي", "uuid": "3b9f9777-bd05-4d10-ac20-ecd200329a2b", "province": "baghdad"},
    "baghdad_tarmiya": {"name": "المعلومات المدنية الطارمية", "uuid": "2bb51dd0-42ab-4005-833d-b1bddf404acd", "province": "baghdad"},
    "baghdad_abu_ghraib": {"name": "المعلومات المدنية أبي غريب", "uuid": "ce6d3c3e-4c03-45f8-b839-f8f35d518d2d", "province": "baghdad"},
    "baghdad_nasr_salam": {"name": "المعلومات المدنية النصر والسلام", "uuid": "35918338-74f0-4487-b5fe-ae879d8f7384", "province": "baghdad"},
    "baghdad_mahmoudiya": {"name": "المعلومات المدنية المحمودية", "uuid": "96adb699-306f-43d1-b763-6772f3f2e23b", "province": "baghdad"},
    "baghdad_rasheed": {"name": "المعلومات المدنية الرشيد", "uuid": "3572353a-45e6-4232-b06b-bb76cf433f46", "province": "baghdad"},
    "baghdad_yousifiya": {"name": "المعلومات المدنية اليوسفية", "uuid": "038e28a1-5811-4f1a-a8b3-157577e213a6", "province": "baghdad"},
    "baghdad_latifiya": {"name": "المعلومات المدنية اللطيفية", "uuid": "61daa680-498e-462e-ab08-1157cf5c426b", "province": "baghdad"},
    "baghdad_rusafa_central": {"name": "التسجيل المركزي بغداد الرصافة مساءً", "uuid": "a5559e0d-840f-44a1-8696-36a4f1b89bc3", "province": "baghdad"},
    "baghdad_karkh_central": {"name": "التسجيل المركزي بغداد الكرخ / أبي غريب", "uuid": "6a993335-3c3a-4e02-8410-69517fd45051", "province": "baghdad"},
    "baghdad_rusafa_2_central": {"name": "التسجيل المركزي في بغداد الرصافة / 2 (الحسينية)", "uuid": "b940dcf2-bdb5-4369-bf89-5d1f22f8b2a9", "province": "baghdad"},



    # Karbala
    "karbala_center": {"name": "كربلاء", "uuid": "d1c3ca75-6fdd-4557-8393-806e79e5fa80", "province": "karbala"},
    "karbala_husseiniya": {"name": "الحسينية", "uuid": "61ecdb70-008d-4bad-a320-acb7e62b628d", "province": "karbala"},
    "karbala_hur": {"name": "الحر", "uuid": "7f782f18-2d3f-4a99-84ab-c03268f103a0", "province": "karbala"},
    "karbala_hindiya": {"name": "الهندية", "uuid": "917641b4-27a7-446c-b1ac-4bd7d0c3176f", "province": "karbala"},
    "karbala_jadwal_gharbi": {"name": "الجدول الغربي", "uuid": "0357079d-b5e2-4f18-b279-49fef9f5a5d5", "province": "karbala"},
    "karbala_khairat": {"name": "الخيرات", "uuid": "c992db6e-f3a1-4768-adc2-b4085fe6672f", "province": "karbala"},
    "karbala_ain_tamur": {"name": "عين التمر", "uuid": "f09f5915-255c-4f21-a671-3ad0e236c9e4", "province": "karbala"},
    "karbala_central": {"name": "التسجيل المركزي كربلاء", "uuid": "d9bf0ca3-5815-4d88-bff7-cc3d7ad55e69", "province": "karbala"},

    # Najaf
    "najaf_center": {"name": "النجف", "uuid": "e3681373-8016-4948-ac64-d8e0262dad33", "province": "najaf"},
    "najaf_haidariya": {"name": "الحیدریة", "uuid": "bd6a6fde-b847-4fd9-a8ce-c68fa1ae4ea3", "province": "najaf"},
    "najaf_kufa": {"name": "الكوفة", "uuid": "c488947d-836b-4263-bce7-afd1c7f70901", "province": "najaf"},
    "najaf_abbasiya": {"name": "العباسیة", "uuid": "cc99be3e-a97c-4caa-b064-5ce1970de91a", "province": "najaf"},
    "najaf_huriya": {"name": "الحریة", "uuid": "88964eb2-c3f0-4da3-9431-31cdd6a83a21", "province": "najaf"},
    "najaf_manathira": {"name": "المناذرة", "uuid": "95d84b68-9959-4696-b2ca-98358f1e0949", "province": "najaf"},
    "najaf_hira": {"name": "الحیرة", "uuid": "02004805-96f8-424f-9c51-6978d84ca1bc", "province": "najaf"},
    "najaf_mishkhab": {"name": "المشخاب", "uuid": "0d00b091-550b-4715-8a53-7654f027e7a4", "province": "najaf"},
    "najaf_qadisiya": {"name": "القادسیة", "uuid": "74ab6228-3f86-45f2-ab64-71cbab2f3c21", "province": "najaf"},
    "najaf_central": {"name": "التسجيل المركزي النجف", "uuid": "7caf77d7-c444-42a4-9461-a693648cdddf", "province": "najaf"},

    # Basra
    "basra_center": {"name": "البصرة", "uuid": "684cc75b-2a2f-483f-bf1a-efecad573e63", "province": "basra"},
    "basra_maqal": {"name": "المعقل", "uuid": "28cada8d-f304-4901-a93d-552e23bdc06e", "province": "basra"},
    "basra_hartha": {"name": "الھارثة", "uuid": "f65286ed-42eb-4f09-9a21-51e821f628a0", "province": "basra"},
    "basra_shatt_arab": {"name": "شط العرب", "uuid": "bbd9d70c-4d71-415d-8adc-f0e946292220", "province": "basra"},
    "basra_nashwa": {"name": "النشوة", "uuid": "41408244-bad2-401b-bdad-d4e929e99a38", "province": "basra"},
    "basra_qurna": {"name": "القرنة", "uuid": "e34ef5aa-e036-4066-9a6e-21e3c3ba5caa", "province": "basra"},
    "basra_dair": {"name": "الدیر", "uuid": "8c923647-9fde-4deb-8da1-46418888236d", "province": "basra"},
    "basra_thaghar": {"name": "الثغر", "uuid": "7e013710-c1f1-4817-90cb-5231c3c2b97b", "province": "basra"},
    "basra_abu_khasib": {"name": "ابي الخصیب", "uuid": "f3b3cd3d-04c8-4ac0-b355-e05e74163520", "province": "basra"},
    "basra_madina": {"name": "المدینة", "uuid": "b67d397f-8f84-4d08-a0ab-8f1fccd1521a", "province": "basra"},
    "basra_talha": {"name": "طلحة", "uuid": "2a7f3bda-8549-4888-bbe2-8b08b8f475ca", "province": "basra"},
    "basra_izz": {"name": "العز", "uuid": "863c038c-0358-4654-8272-9d7bd56963bc", "province": "basra"},
    "basra_zubair": {"name": "الزبیر", "uuid": "b973408a-a9c9-44f5-9d93-3029397e2798", "province": "basra"},
    "basra_safwan": {"name": "سفوان", "uuid": "00d85ae7-b626-4d18-85b0-95d204101d84", "province": "basra"},
    "basra_umm_qasr": {"name": "ام قصر", "uuid": "3621443c-f40a-4834-8cc8-10d8e5458750", "province": "basra"},
    "basra_faw": {"name": "الفاو", "uuid": "dad344e3-4b61-4af8-b650-af8404424208", "province": "basra"},
    "basra_siba": {"name": "السیبة", "uuid": "a16407ae-1cba-4c80-b752-0a3c5c88b1a6", "province": "basra"},
    "basra_central": {"name": "التسجيل المركزي البصره", "uuid": "c08b84d4-686f-4219-8e77-453cefb7a210", "province": "basra"},

    # Anbar
    "anbar_ramadi": {"name": "الرمادي", "uuid": "8ebddec9-9db9-46a7-b409-1614adcda1ff", "province": "anbar"},
    "anbar_habbaniya": {"name": "الحبانیة", "uuid": "a00fc6cc-707a-4b61-b132-c8693a78be24", "province": "anbar"},
    "anbar_fallujah": {"name": "الفلوجة", "uuid": "46e5aa56-863f-413f-b7de-64f33e648d83", "province": "anbar"},
    "anbar_amiriya": {"name": "العامریة", "uuid": "36953fe9-2b7d-4cb8-94a6-0da7f8a8a45f", "province": "anbar"},
    "anbar_saqlawiya": {"name": "الصقلاویة", "uuid": "61560b69-18b9-408e-9980-6c4c235be61e", "province": "anbar"},
    "anbar_karma": {"name": "الكرمة", "uuid": "23d06628-7f81-472b-9adb-189fed630722", "province": "anbar"},
    "anbar_hit": {"name": "ھیت", "uuid": "b73c1382-da33-4db2-9e51-c56c43b02447", "province": "anbar"},
    "anbar_kubaisa": {"name": "كبیسة", "uuid": "7ed200f9-fadb-4959-bf00-f7a572066082", "province": "anbar"},
    "anbar_baghdadi": {"name": "البغدادي", "uuid": "4688ac08-791d-4dd2-bf44-e121aa94f90b", "province": "anbar"},
    "anbar_furat": {"name": "الفرات", "uuid": "fd3414b7-c42d-4382-9c83-ca46774c2170", "province": "anbar"},
    "anbar_ana": {"name": "عنه", "uuid": "f37d836b-2ef9-48ef-8ac3-bb6c403b26bb", "province": "anbar"},
    "anbar_haditha": {"name": "حدیثة", "uuid": "6fb2b405-0fae-44f8-aa84-82a2778cff91", "province": "anbar"},
    "anbar_barwana": {"name": "بروانه", "uuid": "a2c00024-df57-4915-a2e8-630bed5a3901", "province": "anbar"},
    "anbar_haqlaniya": {"name": "الحقلانیة", "uuid": "1db56811-4b59-4b55-826f-20e3f66b773a", "province": "anbar"},
    "anbar_rawa": {"name": "راوه", "uuid": "c2575ea3-e44d-47a6-b309-ec1669d6ea4e", "province": "anbar"},
    "anbar_qaim_1": {"name": "القائم 1", "uuid": "acbd9274-8101-4a68-892d-5cbe6629900c", "province": "anbar"},
    "anbar_qaim_2": {"name": "القائم 2", "uuid": "0a882976-4758-4d43-847f-1f33147a01eb", "province": "anbar"},
    "anbar_rutba": {"name": "الرطبة", "uuid": "31e4347c-33b4-4391-9134-63bda85bd93e", "province": "anbar"},
    "anbar_nukhaib": {"name": "النخیب", "uuid": "887aa97a-0bd7-4fd3-8f94-2d6385514a90", "province": "anbar"},
    "anbar_central": {"name": "التسجيل المركزي الانبار", "uuid": "b3022fe8-a545-4575-8909-35f4b7dbfa17", "province": "anbar"},

    # Babylon
    "babylon_hilla": {"name": "الحلة", "uuid": "449cc4b7-065c-4483-94e3-32323c0bedb4", "province": "babylon"},
    "babylon_abu_gharaq": {"name": "ابي غرق", "uuid": "6a31ca7e-8a12-4b5a-8630-96b8726e2a91", "province": "babylon"},
    "babylon_kifl": {"name": "الكفل", "uuid": "bc02df7a-7383-4a31-bfbb-bd31f7c241fa", "province": "babylon"},
    "babylon_hashimiya": {"name": "الهاشمية", "uuid": "0c53736c-746b-45b7-9d18-6f212b9782fe", "province": "babylon"},
    "babylon_hamza_gharbi": {"name": "حمزة الغربي", "uuid": "39969f76-453f-4475-8ecc-76e8b5746ceb", "province": "babylon"},
    "babylon_qasim": {"name": "القاسم", "uuid": "439dd1fb-1a46-4d23-84b8-f52d738b5125", "province": "babylon"},
    "babylon_shomali": {"name": "الشوملي", "uuid": "ef0f60fd-2201-4775-b110-0a97af1c782f", "province": "babylon"},
    "babylon_taliaa": {"name": "الطليعة", "uuid": "29d0f433-38ef-40a8-99d0-392369fff3f5", "province": "babylon"},
    "babylon_mahawil": {"name": "المحاويل", "uuid": "21662361-2629-4b9d-87f2-d27f49eb0f09", "province": "babylon"},
    "babylon_nil": {"name": "النيل", "uuid": "9f56a1a3-f197-4c2b-9600-6077f96fc5d8", "province": "babylon"},
    "babylon_imam": {"name": "الامام", "uuid": "8d4d206e-dc28-40c1-b533-1a82009c2fa6", "province": "babylon"},
    "babylon_mashrou": {"name": "المشروع", "uuid": "2872382b-1e44-4220-bd9a-4b8b187259bf", "province": "babylon"},
    "babylon_musayyib": {"name": "المسيب", "uuid": "9fff8904-4996-42e1-a63a-b8952f561472", "province": "babylon"},
    "babylon_jurf_nasr": {"name": "جرف النصر", "uuid": "6fefef6f-d054-489e-a96a-491d2d97b47b", "province": "babylon"},
    "babylon_iskandariya": {"name": "الاسكندرية", "uuid": "e7cf145f-6cd4-4970-a1d6-a6676039b83b", "province": "babylon"},
    "babylon_sudda": {"name": "السدة", "uuid": "202e7978-fc61-4f72-9129-a4b11e436b69", "province": "babylon"},
    "babylon_central": {"name": "التسجيل المركزي بابل", "uuid": "29e3cc0f-7800-4b96-8da9-2bf9d3b63ee8", "province": "babylon"},

    # Erbil
    "erbil_west": {"name": "اربيل غرب", "uuid": "ddf379e0-9b44-4837-89cf-4d5597b97638", "province": "erbil"},
    "erbil_east": {"name": "اربيل شرق", "uuid": "069af71d-92d2-4298-adbd-be06419604e5", "province": "erbil"},
    "erbil_ankawa": {"name": "عين كاوة", "uuid": "9c8bc298-5c5e-4601-b976-25dd3e902c82", "province": "erbil"},
    "erbil_bahrka": {"name": "بحركة", "uuid": "bf71e0f4-f929-48d1-909f-ba4d91210fc8", "province": "erbil"},
    "erbil_shamamak": {"name": "شمامك", "uuid": "b002d2f5-278a-45b3-89b6-acf194d26151", "province": "erbil"},
    "erbil_dashty_hawler": {"name": "ده شتي هه ولير", "uuid": "9373b1e0-eace-40c6-945c-b64df5332461", "province": "erbil"},
    "erbil_kasnazan": {"name": "كسنزان", "uuid": "4a8c26e4-1788-4c20-b01e-2e3b83ba0f86", "province": "erbil"},
    "erbil_qushtapa": {"name": "قوشتبه", "uuid": "57016431-c6c6-4b5a-97fe-86b8e333c958", "province": "erbil"},
    "erbil_koya": {"name": "كويسنجق", "uuid": "9c1256c5-d3ce-41ff-90af-edc47df2d733", "province": "erbil"},
    "erbil_taq_taq": {"name": "طق طق", "uuid": "48851307-9830-4f2c-9869-fc04c01ccf0c", "province": "erbil"},
    "erbil_shaqlawa": {"name": "شقلاوة", "uuid": "277ee38a-1e1f-4440-8c18-dbc6c224950a", "province": "erbil"},
    "erbil_hiran": {"name": "هيران", "uuid": "529a5f98-4dd3-43e5-a946-df6e7e4a2b9f", "province": "erbil"},
    "erbil_salahuddin": {"name": "صلاح الدين", "uuid": "f06ee455-57d9-4c84-91e6-a442444dadd0", "province": "erbil"},
    "erbil_harir": {"name": "حرير", "uuid": "2ff062f4-9c21-4147-9481-f4a0c5199cb8", "province": "erbil"},
    "erbil_basirma": {"name": "باسرمة", "uuid": "8d0b2cb2-6446-4d09-924c-0925d6de5c30", "province": "erbil"},
    "erbil_soran": {"name": "سوران", "uuid": "61c17eab-5f8a-4cde-9b54-134df0ee4273", "province": "erbil"},
    "erbil_diana": {"name": "ديانا", "uuid": "584458d9-4cef-4f45-a49c-586f54b6f833", "province": "erbil"},
    "erbil_sidakan": {"name": "سيدة كان", "uuid": "21c5a9b8-f20f-4ab3-bcc5-97e44e40bacc", "province": "erbil"},
    "erbil_khalifan": {"name": "خليفان", "uuid": "1292322f-ac71-41b6-a28e-b39232b02c57", "province": "erbil"},
    "erbil_mergasor": {"name": "ميركه سور", "uuid": "5719e94b-ada6-43c8-acd7-91797e9c2cab", "province": "erbil"},
    "erbil_barzan": {"name": "بارازان", "uuid": "f6bca8ca-c2c8-49e3-8154-128bf2c69511", "province": "erbil"},
    "erbil_rawanduz": {"name": "راوندوز", "uuid": "874af63c-6b42-4b99-bd10-482958eb0af3", "province": "erbil"},
    "erbil_choman": {"name": "جومان", "uuid": "6983a7d1-4652-4c8b-90f3-1eb6283dfb63", "province": "erbil"},
    "erbil_galala": {"name": "كلالة", "uuid": "9e08bfe7-96ca-4fb0-acda-3587679577aa", "province": "erbil"},
    "erbil_makhmour": {"name": "مخمور", "uuid": "56628ffe-38fe-4902-96f7-16ad9688376a", "province": "erbil"},
    "erbil_gwer": {"name": "كوير", "uuid": "f32b6d70-00a4-4d8e-be11-fa1bdd58fd58", "province": "erbil"},
    "erbil_qaraj": {"name": "قراج", "uuid": "b7ce5344-c634-49ae-9eb3-25025a796733", "province": "erbil"},
    "erbil_khabat": {"name": "خه بات", "uuid": "159f7da1-1645-4b66-b3d5-d59f6b13fa10", "province": "erbil"},
    "erbil_rizgari": {"name": "رزكاري اربيل", "uuid": "d51a5aac-0300-4498-9089-ba3fda5c3e9c", "province": "erbil"},
    "erbil_kawergosk": {"name": "كوركوسك", "uuid": "d7cc71f2-a970-46d6-a201-c113cb864121", "province": "erbil"},
    "erbil_central": {"name": "التسجيل المركزي اربيل", "uuid": "add4c2be-9949-4d50-ae2b-d7c06aac5616", "province": "erbil"},

    # Sulaymaniyah
    "sulaymaniyah_center": {"name": "السليمانية", "uuid": "b3f9ce0a-d6ba-46d5-9aab-eac7c6d01cbf", "province": "sulaymaniyah"},
    "sulaymaniyah_bakarjo": {"name": "بكرجو", "uuid": "f3e419c0-5237-4aca-8fd0-bdd1b166320e", "province": "sulaymaniyah"},
    "sulaymaniyah_tanjero": {"name": "تانجرو", "uuid": "19a261e6-f807-4b89-a400-e1bd792493e1", "province": "sulaymaniyah"},
    "sulaymaniyah_bazian": {"name": "بازيان", "uuid": "1ef85395-7b37-468d-88a6-33596db9f666", "province": "sulaymaniyah"},
    "sulaymaniyah_qaradagh": {"name": "قره داغ", "uuid": "c88963c0-2b8e-4757-8663-5b532466d879", "province": "sulaymaniyah"},
    "sulaymaniyah_pshdar": {"name": "بشدر", "uuid": "7890eba6-9954-4c53-846c-632facc43a8d", "province": "sulaymaniyah"},
    "sulaymaniyah_nawdasht": {"name": "ناودشت", "uuid": "ca0611e0-0ac6-4290-b663-641757e7596f", "province": "sulaymaniyah"},
    "sulaymaniyah_hero": {"name": "هيرو", "uuid": "9b2fbcdf-5e85-4d3e-882b-a2e4c5b12e1e", "province": "sulaymaniyah"},
    "sulaymaniyah_rania": {"name": "رانيه", "uuid": "8717f87a-d0ef-4dbc-a5d2-5dd56c07d46b", "province": "sulaymaniyah"},
    "sulaymaniyah_qurna": {"name": "قورنة", "uuid": "1d7c3900-08d9-4c3d-8554-1b9f546ddd1d", "province": "sulaymaniyah"},
    "sulaymaniyah_betwata": {"name": "بيتواته", "uuid": "7bd4380d-a557-4a1e-b3b7-d60cad0b22de", "province": "sulaymaniyah"},
    "sulaymaniyah_haji_awa": {"name": "حاجي اوة", "uuid": "ceb4d1a3-f169-4d1e-9328-e74f71e99342", "province": "sulaymaniyah"},
    "sulaymaniyah_dukan": {"name": "دوكان", "uuid": "80fb68fc-a1ff-4617-a19e-8da3d8d1e591", "province": "sulaymaniyah"},
    "sulaymaniyah_surdash": {"name": "سورداش", "uuid": "1e30051d-e937-4238-8761-8ccd317252e8", "province": "sulaymaniyah"},
    "sulaymaniyah_piramagrun": {"name": "بيره مكرون", "uuid": "fec26160-cb35-4575-b75b-04a7484a0f8e", "province": "sulaymaniyah"},
    "sulaymaniyah_darbandikhan": {"name": "دربندخان", "uuid": "83de5122-852f-4774-8c3f-f6b1280073d4", "province": "sulaymaniyah"},
    "sulaymaniyah_warmawa": {"name": "وارماوه", "uuid": "35053055-e5e1-4266-b3a3-d3df625630bf", "province": "sulaymaniyah"},
    "sulaymaniyah_halabja": {"name": "حلبجه", "uuid": "fe94da6d-6066-4261-9b95-8d96f4b7b126", "province": "sulaymaniyah"},
    "sulaymaniyah_sirwan": {"name": "سيروان", "uuid": "d87a9db0-7629-40b4-ac67-a0e69cf8c721", "province": "sulaymaniyah"},
    "sulaymaniyah_biyara": {"name": "بيارة", "uuid": "c3c54180-5df4-4a3a-b654-0077010549ba", "province": "sulaymaniyah"},
    "sulaymaniyah_khurmal": {"name": "خورمال", "uuid": "6caafd66-2472-42a8-8737-f8d64289544c", "province": "sulaymaniyah"},
    "sulaymaniyah_said_sadiq": {"name": "سيد صادق", "uuid": "c81f5834-aef6-407d-bc77-856ac3d5f468", "province": "sulaymaniyah"},
    "sulaymaniyah_surujik": {"name": "سروجك", "uuid": "ddb347ab-4581-484e-9fbb-7ab25b140aeb", "province": "sulaymaniyah"},
    "sulaymaniyah_sharbazher": {"name": "شهربازار", "uuid": "ecb79b18-db67-4f3e-8608-62361e938ef4", "province": "sulaymaniyah"},
    "sulaymaniyah_penjwen": {"name": "بنجوين", "uuid": "2b433a75-c6a9-4ca2-9ccf-0757003282e4", "province": "sulaymaniyah"},
    "sulaymaniyah_garmik": {"name": "كرمك", "uuid": "745553bd-75a8-4602-9e6f-8abf7000b46e", "province": "sulaymaniyah"},
    "sulaymaniyah_mawat": {"name": "ماوت", "uuid": "b67a7a39-c51b-4050-9db8-aec43feba83f", "province": "sulaymaniyah"},
    "sulaymaniyah_kalar": {"name": "كلار", "uuid": "3375e4bc-b770-4dc5-b33a-5bc06e0560f8", "province": "sulaymaniyah"},
    "sulaymaniyah_kifri": {"name": "كفري", "uuid": "7ced6c11-5799-401f-b0dd-7a35f5c20915", "province": "sulaymaniyah"},
    "sulaymaniyah_chamchamal": {"name": "جمجمال", "uuid": "728dd47a-e6c2-4017-b039-06801dd2cab8", "province": "sulaymaniyah"},
    "sulaymaniyah_agjalar": {"name": "اغجلر", "uuid": "a32e9dcf-04db-46c4-ad09-3fc94bb39099", "province": "sulaymaniyah"},
    "sulaymaniyah_sangaw": {"name": "سينكاو", "uuid": "237f7ab1-b7f6-4b86-8ccd-b5ff87b1fc7b", "province": "sulaymaniyah"},
    "sulaymaniyah_sarqala": {"name": "سر قلعه", "uuid": "044e4823-80fc-443b-8b39-f5586e18a04d", "province": "sulaymaniyah"},
    "sulaymaniyah_bibaz": {"name": "بيباز", "uuid": "27d8ab2e-eee7-49f2-bb45-6e0221f54c5f", "province": "sulaymaniyah"},
    "sulaymaniyah_rizgari": {"name": "رزكاري السليمانية", "uuid": "c5410c51-c718-4a89-98f8-1706d8364133", "province": "sulaymaniyah"},
    "sulaymaniyah_qadir_karam": {"name": "قادر كرم", "uuid": "34b003a6-b105-4be3-9934-b2374d0d447b", "province": "sulaymaniyah"},
    "sulaymaniyah_central": {"name": "التسجيل المركزي السليمانية", "uuid": "26ce3ad1-cf91-44be-b3bd-d6b9a1c08d21", "province": "sulaymaniyah"},

    # Salahaddin
    "salahaddin_tikrit": {"name": "تكريت", "uuid": "488ef016-9941-4eb6-8a6e-eb44e2228009", "province": "salahaddin"},
    "salahaddin_alam": {"name": "العلم", "uuid": "a79f0633-25d6-4a15-8e6f-1771fd4e584e", "province": "salahaddin"},
    "salahaddin_baiji": {"name": "بيجي", "uuid": "6f8cb17f-e8e9-4edf-ab7a-08ab2056241b", "province": "salahaddin"},
    "salahaddin_siniya": {"name": "الصينية", "uuid": "17a0c8b0-d6fc-43df-92bc-f67ab0f7f4b2", "province": "salahaddin"},
    "salahaddin_shirqat": {"name": "الشرقاط", "uuid": "96862d34-db1e-45b5-af52-1c9d9cb6555c", "province": "salahaddin"},
    "salahaddin_tuz": {"name": "الطوز", "uuid": "90c11f34-f803-49ac-975e-7eb0a49359c4", "province": "salahaddin"},
    "salahaddin_sulaiman_bek": {"name": "سليمان بيك", "uuid": "60aaf3ec-2b0a-47e2-a43f-38307bf8bcc5", "province": "salahaddin"},
    "salahaddin_amerli": {"name": "آمرلي", "uuid": "df91a402-a7a0-46ea-8add-50c6e394dc03", "province": "salahaddin"},
    "salahaddin_samarra": {"name": "سامراء", "uuid": "ce2c9719-58e6-4b96-9fab-6d5a072442a1", "province": "salahaddin"},
    "salahaddin_dijla": {"name": "دجلة", "uuid": "bcfcffac-326d-4696-97e9-76e9eb5f89f3", "province": "salahaddin"},
    "salahaddin_balad": {"name": "بلد", "uuid": "e34a089f-109a-42aa-bf6e-52ea4db57b0e", "province": "salahaddin"},
    "salahaddin_yathrib": {"name": "يثرب", "uuid": "926f4e41-0fad-44cb-a44d-9cfe40dec80f", "province": "salahaddin"},
    "salahaddin_ishaqi": {"name": "الاسحاقي", "uuid": "c3384dba-dc29-41db-9069-f3ca453c5a75", "province": "salahaddin"},
    "salahaddin_dhuluiya": {"name": "الضلوعية", "uuid": "233ff17e-8c2e-45cb-85c5-0cce15978f49", "province": "salahaddin"},
    "salahaddin_dujail": {"name": "الدجيل", "uuid": "c72511e5-851d-48d8-8f0f-f1111445dfa7", "province": "salahaddin"},
    "salahaddin_dour": {"name": "الدور", "uuid": "6c325537-86bf-4ece-8129-415acea9034e", "province": "salahaddin"},
    "salahaddin_central": {"name": "التسجيل المركزي صلاح الدين", "uuid": "5aa62ce1-93fd-4d8b-b71a-c0783c9530c5", "province": "salahaddin"},

    # Diwaniyah
    "diwaniyah_center": {"name": "الديوانية", "uuid": "fcff8a42-c7a6-4af8-a678-2d0e86e7a05f", "province": "diwaniyah"},
    "diwaniyah_daghara": {"name": "الدغارة", "uuid": "9b46fd01-ace2-4f82-90b3-92f327d947aa", "province": "diwaniyah"},
    "diwaniyah_saniya": {"name": "السنية", "uuid": "b987ea2c-24a7-4b68-8e7b-07331f2553f7", "province": "diwaniyah"},
    "diwaniyah_shafiya": {"name": "الشافعية", "uuid": "a089900b-4616-416e-988c-eba967a5e2fa", "province": "diwaniyah"},
    "diwaniyah_afak": {"name": "عفك", "uuid": "8ae617c2-a271-46a7-84f3-fd77fb4cc6fc", "province": "diwaniyah"},
    "diwaniyah_sumer": {"name": "سومر", "uuid": "66118bf5-b061-4861-952e-eebb4d67a755", "province": "diwaniyah"},
    "diwaniyah_bdeir": {"name": "البدير", "uuid": "42e6ea7c-6b8d-4dac-8a32-eae86bca1d53", "province": "diwaniyah"},
    "diwaniyah_naffar": {"name": "نفر", "uuid": "42363420-5f6f-472e-97e0-9b2fdf037047", "province": "diwaniyah"},
    "diwaniyah_hamza": {"name": "الحمزة", "uuid": "92fdf067-ab07-4bc0-86c9-40d6a112e706", "province": "diwaniyah"},
    "diwaniyah_sudair": {"name": "السدير", "uuid": "d32375d5-06bc-467b-a401-d856f40556aa", "province": "diwaniyah"},
    "diwaniyah_shinafiya": {"name": "الشنافية", "uuid": "4b27318c-060f-4445-aaa3-52132e471777", "province": "diwaniyah"},
    "diwaniyah_shamiya": {"name": "الشامية", "uuid": "3fd7b6ae-d532-4bb9-af76-9dd80aef74c1", "province": "diwaniyah"},
    "diwaniyah_salahiya": {"name": "الصلاحية", "uuid": "ed740b18-59be-4f87-8e6e-2d198de5d41c", "province": "diwaniyah"},
    "diwaniyah_ghammas": {"name": "غماس", "uuid": "26452863-d795-4a8b-8a49-2903f3dc36e4", "province": "diwaniyah"},
    "diwaniyah_mihannawiya": {"name": "المهناوية", "uuid": "0cba12f2-44c2-4a43-af21-a18028864052", "province": "diwaniyah"},
    "diwaniyah_central": {"name": "التسجيل المركزي الديوانية", "uuid": "819928e3-27ba-4717-a44c-4f696b56810c", "province": "diwaniyah"},

    # Muthanna
    "muthanna_samawa": {"name": "السماوة", "uuid": "59b30d07-ae1d-454e-8f2f-7f25f9da67c7", "province": "muthanna"},
    "muthanna_suwair": {"name": "السوير", "uuid": "581e483a-ad6d-4b04-a092-fa119c22e921", "province": "muthanna"},
    "muthanna_khidhir": {"name": "الخضر", "uuid": "7d275614-ef64-4205-8b52-7323f8690189", "province": "muthanna"},
    "muthanna_darraji": {"name": "الدراجي", "uuid": "d18bc7f6-f66d-48b1-816f-ae76e6d64c9f", "province": "muthanna"},
    "muthanna_salman": {"name": "السلمان", "uuid": "eb0aa216-a75f-40e7-8c6e-3e95f72e385d", "province": "muthanna"},
    "muthanna_busiya": {"name": "بصية", "uuid": "833ee9c4-9baf-45a2-9592-79876eee746f", "province": "muthanna"},
    "muthanna_rumaitha": {"name": "الرميثة", "uuid": "4afb2fc6-dbd8-4f13-ad20-baf646672c41", "province": "muthanna"},
    "muthanna_majd": {"name": "المجد", "uuid": "7810ac0f-b13a-4f1a-b5cb-54b9e98840bf", "province": "muthanna"},
    "muthanna_hilal": {"name": "الهلال", "uuid": "f22c4913-b0f9-4321-96b9-ae6f6d193f96", "province": "muthanna"},
    "muthanna_najmi": {"name": "النجمي", "uuid": "1bb0787d-42f5-48a5-8e25-7fa568cba13d", "province": "muthanna"},
    "muthanna_warka": {"name": "الوركاء", "uuid": "f35be3a7-f9ad-4c5a-9922-4b19e0129f32", "province": "muthanna"},
    "muthanna_karama": {"name": "الكرامة", "uuid": "516bd729-f34a-4481-9cc4-3529f949d569", "province": "muthanna"},
    "muthanna_central": {"name": "التسجيل المركزي المثنى", "uuid": "35b3ecff-4868-4b14-8704-437a8f985607", "province": "muthanna"},

    # Thiqar
    "thiqar_nasiriya": {"name": "الناصرية", "uuid": "f0a2966f-1695-408a-b557-a9ce8bc5339a", "province": "thiqar"},
    "thiqar_batha": {"name": "البطحاء", "uuid": "48d6d288-d82f-49d6-a3cb-be5953e2c95a", "province": "thiqar"},
    "thiqar_islah": {"name": "الاصلاح", "uuid": "283bbe74-62ab-4cd2-8115-171531d0c09d", "province": "thiqar"},
    "thiqar_sayid_dakhil": {"name": "سيد دخيل", "uuid": "00b886d1-58b0-4078-ae6f-ac6a5bff25c1", "province": "thiqar"},
    "thiqar_ur": {"name": "أور", "uuid": "9fbfdad4-7c40-4a2a-81c6-118db2412d07", "province": "thiqar"},
    "thiqar_suq_shuyukh": {"name": "سوق الشيوخ", "uuid": "1ccd9c8c-a971-4a95-8a03-8a57cbdf2cd0", "province": "thiqar"},
    "thiqar_fadhliya": {"name": "الفضلية", "uuid": "3e554971-d9c9-47a6-a47b-93320587bd05", "province": "thiqar"},
    "thiqar_bani_said": {"name": "بني سعيد", "uuid": "414d0808-6d67-4e28-a258-00e4127e1a28", "province": "thiqar"},
    "thiqar_akika": {"name": "العكيكة", "uuid": "8b5931c9-1e19-4a1f-ac5b-e6c7cb1e9116", "province": "thiqar"},
    "thiqar_tar": {"name": "الطار", "uuid": "6edb19dd-d517-4604-8204-986c250361f1", "province": "thiqar"},
    "thiqar_shatra": {"name": "الشطرة", "uuid": "5f004603-e548-4d67-a402-d537ad3ab7da", "province": "thiqar"},
    "thiqar_gharraf": {"name": "الغراف", "uuid": "832b6740-5241-4b43-b302-b6f7e0782806", "province": "thiqar"},
    "thiqar_dawayah": {"name": "الدواية", "uuid": "39ec46b3-574c-463a-ada9-504aea384156", "province": "thiqar"},
    "thiqar_chibayish": {"name": "الجبايش", "uuid": "b6db5744-5814-46c3-8a05-6801af2904de", "province": "thiqar"},
    "thiqar_hammar": {"name": "الحمار", "uuid": "14c67662-5e32-4795-822d-c55d6f31e300", "province": "thiqar"},
    "thiqar_fuhud": {"name": "الفهود", "uuid": "ee9939d6-ea4b-4e04-ade6-7f6e0632828f", "province": "thiqar"},
    "thiqar_rifai": {"name": "الرفاعي", "uuid": "9f665f20-d17e-452b-830a-1828609b2933", "province": "thiqar"},
    "thiqar_nasr": {"name": "النصر", "uuid": "15003122-1f05-41ae-82d1-5918bc5d6fb3", "province": "thiqar"},
    "thiqar_qalat_sukkar": {"name": "قلعة سكر", "uuid": "c6135a96-8afc-4bcf-9862-e64e60fae402", "province": "thiqar"},
    "thiqar_fajr": {"name": "الفجر", "uuid": "d40901f5-c362-488f-a3cd-f6400e353458", "province": "thiqar"},
    "thiqar_central": {"name": "التسجيل المركزي ذي قار", "uuid": "b5087527-9551-43bf-b636-b1602293bc0f", "province": "thiqar"},

    # Maysan
    "maysan_amara": {"name": "العمارة", "uuid": "cf061e13-a08f-49f4-87d2-d67b8e592be5", "province": "maysan"},
    "maysan_musharrah": {"name": "المشرح", "uuid": "bd5a5fda-accf-4d17-9c09-0a29d001e27e", "province": "maysan"},
    "maysan_kumait": {"name": "كميت", "uuid": "af7da7ce-3b68-42ec-a834-4fd30881b45f", "province": "maysan"},
    "maysan_ali_gharbi": {"name": "علي الغربي", "uuid": "44cf52b7-48b5-4411-9a4e-3b9939a7560c", "province": "maysan"},
    "maysan_ali_sharqi": {"name": "علي الشرقي", "uuid": "335e5f3b-afeb-43da-aee2-ca844dd14813", "province": "maysan"},
    "maysan_maimouna": {"name": "الميمونة", "uuid": "ab94d3fa-707b-4e4e-b6a4-c6844cccf93a", "province": "maysan"},
    "maysan_salam": {"name": "السلام", "uuid": "32e4389b-e4a9-4095-8b3f-0e7d24a4462d", "province": "maysan"},
    "maysan_majar_kabir": {"name": "المجر الكبير", "uuid": "4ef0e6f4-e086-451e-b03e-aa364f78db3f", "province": "maysan"},
    "maysan_adil": {"name": "العدل", "uuid": "e4503b83-7729-4a3d-ab7f-2fc2e1317a95", "province": "maysan"},
    "maysan_khair": {"name": "الخير", "uuid": "9a73ff44-27a9-4612-bd93-2ace50bfec5a", "province": "maysan"},
    "maysan_kahla": {"name": "الكحلاء", "uuid": "728b74a8-271a-4114-bfe5-6fca31231f44", "province": "maysan"},
    "maysan_bani_hashim": {"name": "بني هاشم", "uuid": "92536d7c-a367-42d0-a938-fbc0ddd4b3cc", "province": "maysan"},
    "maysan_qalat_salih": {"name": "قلعة صالح", "uuid": "322c6925-a273-474b-8178-07073157bc42", "province": "maysan"},
    "maysan_uzair": {"name": "العزير", "uuid": "8779258a-ec79-4d37-bdea-6a7666fd7ac8", "province": "maysan"},
    "maysan_central": {"name": "التسجيل المركزي ميسان", "uuid": "38de1359-c94f-4e63-88bf-ac13177cbd75", "province": "maysan"},

    # Wasit
    "wasit_kut": {"name": "الكوت", "uuid": "09b3e99a-ccbb-4062-a151-fbfacffc6a22", "province": "wasit"},
    "wasit_wasit": {"name": "واسط", "uuid": "4212627a-1104-4b9a-8acc-d79df475d844", "province": "wasit"},
    "wasit_shaikh_saad": {"name": "شيخ سعد", "uuid": "0e2f0d6d-f005-45c0-b7df-d05ebb79922a", "province": "wasit"},
    "wasit_badra": {"name": "بدرة", "uuid": "f46a5b17-45d6-43c8-96f3-18133d297b4a", "province": "wasit"},
    "wasit_jassan": {"name": "جصان", "uuid": "604d58cc-13bb-4cd2-940b-bd184e233cf7", "province": "wasit"},
    "wasit_zurbatiya": {"name": "زرباطية", "uuid": "143fb467-1b5f-43c4-a8cf-6b1dca388016", "province": "wasit"},
    "wasit_hai": {"name": "الحي", "uuid": "53ef5bb9-668a-4b90-87ff-4db8384a41ac", "province": "wasit"},
    "wasit_muwafaqiya": {"name": "الموفقية", "uuid": "4278449c-6e8b-44e8-9c7d-39efd204ba53", "province": "wasit"},
    "wasit_bashair": {"name": "البشائر", "uuid": "cbeeac2e-609a-4c12-a3e3-f46214a5c256", "province": "wasit"},
    "wasit_numaniya": {"name": "النعمانية", "uuid": "8d829142-0b04-4650-8213-25d62f5d71ed", "province": "wasit"},
    "wasit_ahrar": {"name": "الأحرار", "uuid": "6f7fdbcd-423e-4908-9e18-43a07f6102aa", "province": "wasit"},
    "wasit_aziziya": {"name": "العزيزية", "uuid": "3e5db2ae-0dcf-42a6-a886-7a885bc5e7bf", "province": "wasit"},
    "wasit_hafriyah": {"name": "الحفرية", "uuid": "c0f7deb8-3c33-45e1-9d4b-c2d916a57046", "province": "wasit"},
    "wasit_dabouni": {"name": "الدبوني", "uuid": "7c832adc-f8f1-4fdc-ab71-279f6a788265", "province": "wasit"},
    "wasit_suwaira": {"name": "الصويرة", "uuid": "b258faf1-55f8-4c39-bbb4-88bf3c42acac", "province": "wasit"},
    "wasit_shahimiya": {"name": "الشحيمية", "uuid": "48749817-955e-4888-aaba-f3cb0fb22343", "province": "wasit"},
    "wasit_zubaidiya": {"name": "الزبيدية", "uuid": "22dcf40e-db15-4f16-be7a-4dcc2abfe090", "province": "wasit"},
    "wasit_central": {"name": "التسجيل المركزي واسط", "uuid": "ed60d6b0-e201-40b8-8b87-cee9956a666f", "province": "wasit"},

    # Kirkuk
    "kirkuk_center": {"name": "كركوك", "uuid": "88709ebb-e3bf-4697-914e-15112631b81e", "province": "kirkuk"},
    "kirkuk_altun_kupri": {"name": "التون كوبري", "uuid": "4ff2072a-df2e-4df6-9c37-5cb7470f19a3", "province": "kirkuk"},
    "kirkuk_taza": {"name": "تازه", "uuid": "2e6363c9-d6cf-41d7-8313-9f1b40c8c8e4", "province": "kirkuk"},
    "kirkuk_qara_hasan": {"name": "قره حسن", "uuid": "355a3e57-5fbb-4b90-9533-630d550286b6", "province": "kirkuk"},
    "kirkuk_multaqa": {"name": "الملتقى", "uuid": "cb62e003-cf00-4e17-be2d-4af0503ebeae", "province": "kirkuk"},
    "kirkuk_hawija": {"name": "الحويجة", "uuid": "4ce4d092-05cf-46e4-9e0f-62d947aa48ae", "province": "kirkuk"},
    "kirkuk_riyadh": {"name": "الرياض", "uuid": "6d79a0fe-4004-41dc-a65d-ac10290edd4e", "province": "kirkuk"},
    "kirkuk_zab": {"name": "الزاب", "uuid": "70e89edc-e77f-4075-b9df-36e17c8213f1", "province": "kirkuk"},
    "kirkuk_abbasi": {"name": "العباسي", "uuid": "725b40f6-d546-483e-ba87-8d55a00b1267", "province": "kirkuk"},
    "kirkuk_daquq": {"name": "داقوق", "uuid": "55f1d939-45fd-42d7-93f0-af50814bfb83", "province": "kirkuk"},
    "kirkuk_rashad": {"name": "الرشاد", "uuid": "27ce74be-e27e-4f81-826b-be7f59d13ac5", "province": "kirkuk"},
    "kirkuk_ahad": {"name": "العهد", "uuid": "324aae6e-abff-4c85-b4e9-d7bb1429658e", "province": "kirkuk"},
    "kirkuk_dibis": {"name": "الدبس", "uuid": "d4176e3f-491d-4616-b52a-dfaf7ffa43fd", "province": "kirkuk"},
    "kirkuk_shwan": {"name": "شوان", "uuid": "cbc3f96f-1178-49d7-bcc5-2645ab9cd362", "province": "kirkuk"},
    "kirkuk_hangeer": {"name": "هنچیر", "uuid": "badffacf-7b5c-4c35-ac57-f33bafb5b437", "province": "kirkuk"},
    "kirkuk_central": {"name": "التسجيل المركزي كركوك", "uuid": "38583e7c-9e3d-4184-ba21-1d9af685b8f8", "province": "kirkuk"},
# ninawa
"nineveh_ayman": {
    "name": "أيمن",
    "uuid": "9117dadb-6563-48f1-aca1-f6cd7896d4a7",
    "province": "ninawa"
},
"nineveh_aysar": {
    "name": "أيسر",
    "uuid": "0b3c251b-e28a-4b3d-9859-909dc6b21b97",
    "province": "ninawa"
},
"nineveh_hammam_ali": {
    "name": "حمام العليل",
    "uuid": "8295b95a-971f-4300-8c38-835cd9df0ca2",
    "province": "ninawa"
},
"nineveh_qayyarah": {
    "name": "القيارة",
    "uuid": "d68c15ab-a99d-4534-88ba-a958f114c475",
    "province": "ninawa"
},
"nineveh_shoura": {
    "name": "الشورة",
    "uuid": "1b854974-73f9-48da-b798-9def2948b141",
    "province": "ninawa"
},
"nineveh_baashiqa": {
    "name": "بعشيقة",
    "uuid": "b6920038-049c-4079-bed9-5989f4507014",
    "province": "ninawa"
},
"nineveh_mahalabia": {
    "name": "المحلبية",
    "uuid": "576e66f2-cc2c-47c1-96dd-4ed9a06d9136",
    "province": "ninawa"
},
"nineveh_tal_afar": {
    "name": "تلعفر",
    "uuid": "d49297b3-822c-487c-8d32-768364c09106",
    "province": "ninawa"
},
"nineveh_zummar": {
    "name": "زمار",
    "uuid": "f183e25b-b084-4301-97c9-a662b87816fe",
    "province": "ninawa"
},
"nineveh_rabia": {
    "name": "ربيعة",
    "uuid": "11fa175b-c8fa-488d-9e15-b47e4e171f95",
    "province": "ninawa"
},
"nineveh_ayadiya": {
    "name": "العياضية",
    "uuid": "0cab9299-8b5e-4b7d-a5ef-f4411665fad8",
    "province": "ninawa"
},
"nineveh_sinjar": {
    "name": "سنجار",
    "uuid": "9477303b-f344-4b72-b0ca-3ae7c7d72648",
    "province": "ninawa"
},
"nineveh_shimal": {
    "name": "الشمال",
    "uuid": "73c1d0de-141f-4e62-b39d-1b3b1a8263ee",
    "province": "ninawa"
},
"nineveh_qayrawan": {
    "name": "القيـروان",
    "uuid": "b5adc3af-ceb9-409d-83c9-747704c289ce",
    "province": "ninawa"
},
"nineveh_baaj": {
    "name": "البعاج",
    "uuid": "51c0fb4a-1880-42e4-b387-cb91adaac009",
    "province": "ninawa"
},
"nineveh_qahtaniya": {
    "name": "القحطانية",
    "uuid": "0ef44b1d-f660-4c68-be2a-1d03b4dcf83f",
    "province": "ninawa"
},
"nineveh_hadar": {
    "name": "الحضر",
    "uuid": "a386ecea-3f28-4be2-a94b-7d8809716f47",
    "province": "ninawa"
},
"nineveh_tall": {
    "name": "التل",
    "uuid": "4fa510b1-5e93-42f0-b03e-8c5b26e00e63",
    "province": "ninawa"
},
"nineveh_telkif": {
    "name": "تلكيف",
    "uuid": "c2515602-45e8-4c86-99dd-32c701422de9",
    "province": "ninawa"
},
"nineveh_alqosh": {
    "name": "القوش",
    "uuid": "aec5d601-7a64-4333-a67f-9e651f745de1",
    "province": "ninawa"
},
"nineveh_wana": {
    "name": "وانه",
    "uuid": "5e7e9c43-a16d-4927-a852-36ee94cb6cc9",
    "province": "ninawa"
},
"nineveh_hamdaniya": {
    "name": "الحمدانية",
    "uuid": "3acaf357-3f20-4a58-951a-f3d09f629c43",
    "province": "ninawa"
},
"nineveh_nimrud": {
    "name": "نمرود",
    "uuid": "9c8eeaa0-9089-4464-9250-91cb81e0650d",
    "province": "ninawa"
},
"nineveh_bartella": {
    "name": "برطلة",
    "uuid": "b53f9175-1a7a-4c9f-90d2-52499c50cfec",
    "province": "ninawa"
},
"nineveh_sheikhan": {
    "name": "الشيخان",
    "uuid": "2cb19936-22cc-446d-acc3-84227ba0dcad",
    "province": "ninawa"
},
"nineveh_zilkan": {
    "name": "زيلكان",
    "uuid": "2ac40f03-8e32-4910-af25-a7a201ef518c",
    "province": "ninawa"
},
"nineveh_adnaniya": {
    "name": "العدنانية",
    "uuid": "55086f0c-9c46-4345-bc39-df3263f6df09",
    "province": "ninawa"
},
"nineveh_central_registration": {
    "name": "التسجيل المركزي نينوى",
    "uuid": "f36bd39a-6987-4c55-ba35-23bf5ce789af",
    "province": "ninawa"
}, 
       # Diyala
    "diyala_baqubah": {
        "name": "دائرة بعقوبة",
        "uuid": "3f55cc27-64ce-4f7a-945f-84e56ba2f6ca",
        "province": "diyala"
    },
    "diyala_kanaan": {
        "name": "دائرة كنعان",
        "uuid": "3063e3e4-d6c0-46bc-a691-e9f9d2fc68c2",
        "province": "diyala"
    },
    "diyala_bani_saad": {
        "name": "دائرة بني سعد",
        "uuid": "3bb367b2-96fb-4f24-948a-7a132f67ff5c",
        "province": "diyala"
    },
    "diyala_al_mabar": {
        "name": "دائرة المعبر",
        "uuid": "c0f5a334-959d-4a68-8ef9-1dd052fb40d5",
        "province": "diyala"
    },
    "diyala_eshnona": {
        "name": "دائرة اشنونا",
        "uuid": "65532f1f-e01d-4869-b25a-ae2e6a6714f5",
        "province": "diyala"
    },
    "diyala_muqdadiyah": {
        "name": "دائرة المقدادية",
        "uuid": "3d42f83e-86fe-46c7-96e2-f847ca2ec75e",
        "province": "diyala"
    },
    "diyala_abi_saida": {
        "name": "دائرة ابي صيدا",
        "uuid": "601a4d88-0924-4739-ac9e-cf4a0ef53152",
        "province": "diyala"
    },
    "diyala_al_wajihiya": {
        "name": "دائرة الوجيهية",
        "uuid": "f6826577-0e5a-4f43-834e-04944dc481fd",
        "province": "diyala"
    },
    "diyala_khalis": {
        "name": "دائرة الخالص",
        "uuid": "5ab5e1ec-9bdf-462f-87b3-0f61fb277a30",
        "province": "diyala"
    },
    "diyala_hibhib": {
        "name": "دائرة هبهب",
        "uuid": "7a92cfb2-17c2-44e7-b989-d3fc817d046a",
        "province": "diyala"
    },
    "diyala_mansouriyah": {
        "name": "دائرة المنصورية",
        "uuid": "3bf2a872-c099-443b-9d26-15db032d1839",
        "province": "diyala"
    },
    "diyala_adheem": {
        "name": "دائرة السد العظيم",
        "uuid": "893ebaec-371d-4859-a359-6c80e2a4d990",
        "province": "diyala"
    },
    "diyala_dar_salam": {
        "name": "دائرة دار السلام",
        "uuid": "ed7efdd7-13da-4006-9330-0f1a4000895b",
        "province": "diyala"
    },
    "diyala_khanaqin": {
        "name": "دائرة خانقين",
        "uuid": "02567dfb-2ffa-4a60-aec8-52692ac39098",
        "province": "diyala"
    },
    "diyala_sadiyya": {
        "name": "دائرة السعدية",
        "uuid": "8f7d1c67-ade8-47f1-94a8-cce76a23c7b7",
        "province": "diyala"
    },
    "diyala_jalawla": {
        "name": "دائرة جلولاء",
        "uuid": "0819b9b8-1fdc-4953-86ae-1fc952e0cfc3",
        "province": "diyala"
    },
    "diyala_qurtuba": {
        "name": "دائرة قرطبة",
        "uuid": "3bc5a9ed-6389-47ae-93bc-3b99f03420da",
        "province": "diyala"
    },
    "diyala_jabara": {
        "name": "دائرة جبارة",
        "uuid": "79ab992c-6075-4d88-a326-539cc90ec350",
        "province": "diyala"
    },
    "diyala_baladruz": {
        "name": "دائرة بلدروز",
        "uuid": "41abb3e9-6278-4eb0-860b-f7f4d2bb5e13",
        "province": "diyala"
    },
    "diyala_mandali": {
        "name": "دائرة مندلي",
        "uuid": "aef72114-2274-4ddc-b5b9-8c7e06f75b26",
        "province": "diyala"
    },
    "diyala_jdeidet_shatt": {
        "name": "دائرة جديدة الشط",
        "uuid": "7dd0f0f4-0912-423e-b11b-3e27a82f5c1a",
        "province": "diyala"
    },
    "diyala_central": {
        "name": "دائرة التسجيل المركزي ديالى",
        "uuid": "2df6330e-8771-499f-ac18-3c729bc728ec",
        "province": "diyala"
    }
}






PROVINCES_MAP = {
    "baghdad": "بغداد", "ninawa": "نينوى",
    "karbala": "كربلاء", "najaf": "النجف",
    "basra": "البصرة", "anbar": "الأنبار",
    "babylon": "بابل", "erbil": "أربيل",
    "sulaymaniyah": "السليمانية",
    "salahaddin": "صلاح الدين", "diwaniyah": "الديوانية",
    "muthanna": "المثنى", "thiqar": "ذي قار",
    "maysan": "ميسان", "wasit": "واسط",
    "kirkuk": "كركوك",
    "diyala": "ديالى"
}


# ========== دوال المساعدة ==========
def load_json(path, default_data=None):
    if default_data is None: default_data = {} if not isinstance(default_data, list) else []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            try: return json.load(f)
            except: return default_data
    return default_data

def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def get_user_session_path():
    username = session.get('username', 'unknown')
    return os.path.join(BASE_DIR, f"sessions_{username}.json")

def log_activity(username, action, details=""):
    logs = load_json(LOGS_PATH, [])
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logs.insert(0, {"time": now, "user": username, "action": action, "details": details})
    save_json(LOGS_PATH, logs[:500])

def load_persistent_sessions():
    return load_json(PERSISTENT_SESSIONS_PATH, {})

def save_persistent_session(session_id, username, role):
    sessions = load_persistent_sessions()
    sessions[session_id] = {"username": username, "role": role, "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "last_activity": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
    save_json(PERSISTENT_SESSIONS_PATH, sessions)

def update_persistent_session_activity(session_id):
    sessions = load_persistent_sessions()
    if session_id in sessions:
        sessions[session_id]["last_activity"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        save_json(PERSISTENT_SESSIONS_PATH, sessions)

def remove_persistent_session(session_id):
    sessions = load_persistent_sessions()
    if session_id in sessions:
        del sessions[session_id]
        save_json(PERSISTENT_SESSIONS_PATH, sessions)

def cleanup_old_sessions():
    sessions = load_persistent_sessions()
    cutoff = datetime.now() - timedelta(days=30)
    to_remove = [sid for sid, data in sessions.items() if datetime.strptime(data.get("last_activity", "2000-01-01 00:00:00"), "%Y-%m-%d %H:%M:%S") < cutoff]
    for sid in to_remove: del sessions[sid]
    if to_remove: save_json(PERSISTENT_SESSIONS_PATH, sessions)

def get_proxy_dict(proxy_url):
    if not proxy_url or proxy_url.strip() == "": return None
    return {"http": proxy_url.strip(), "https": proxy_url.strip()}

def get_proxy_for_user(username):
    proxies_db = load_json(PROXIES_DB_PATH, {})
    user_proxy = proxies_db.get(username, {})
    if user_proxy.get("enabled") and user_proxy.get("proxy_url"):
        return get_proxy_dict(user_proxy["proxy_url"])
    return None

def create_session_for_user(username):
    session_req = requests.Session()
    retries = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries)
    session_req.mount('http://', adapter)
    session_req.mount('https://', adapter)
    proxy = get_proxy_for_user(username)
    if proxy: session_req.proxies.update(proxy)
    return session_req

def get_headers(token=None):
    config = load_json(CONFIG_PATH, {"firebase_token": ""})
    h = {
        "User-Agent": "com.moi.ayniq 1.11.21",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "timezone": "Asia/Baghdad",
        "accept-language": "ar-IQ",
        "device-id": "TP1A.220624.014",
        "host": "api.ayniq.app",
        "x-firebase-messaging-token": "e6roXU6aSduc0W0CcTDcsK:APA91bHsBElbzqMG3LJe-zF-yKkAqu0p2ilXaTMFYxsIvIfVf3zicDx8t930Hn98PTfTNtxZ6Zr1eqtM-2jW1dUKFkzN8yjj-wvxnT76JQufl0NyVrwuX4c",
        "x-firebase-installations-id": "e6roXU6aSduc0W0CcTDcsK",
        "x-firebase-appcheck": config.get("firebase_token", "")
    }
    if token: h["Authorization"] = f"Bearer {token}"
    return h

def init_system():
    db = load_json(DB_PATH, {})
    if "admin" not in db:
        db["admin"] = {"password": "admin", "role": "admin", "banned": False, "stats": 0, "device_fingerprint": None, "device_token": None, "last_login": None, "assistant": False}
        save_json(DB_PATH, db)
    for u in db:
        if "device_fingerprint" not in db[u]: db[u]["device_fingerprint"] = None
        if "device_token" not in db[u]: db[u]["device_token"] = None
        if "last_login" not in db[u]: db[u]["last_login"] = None
        if "vip_offices_whitelist" not in db[u]: db[u]["vip_offices_whitelist"] = []
        if "assistant" not in db[u]: db[u]["assistant"] = (db[u].get("role") == "assistant")
        # إزالة vip_enabled القديم تماماً
        db[u].pop("vip_enabled", None)
    save_json(DB_PATH, db)
    config = load_json(CONFIG_PATH, {})
    if "firebase_token" not in config:
        config["firebase_token"] = "eyJraWQiOiJrMnhhbUEiLCJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJzdWIiOiIxOjY5NDAyODM2NTk0NzphbmRyb2lkOjllMGRlYTdmMWNlYzZkMjFiMzcyZGUiLCJhdWQiOlsicHJvamVjdHMvNjk0MDI4MzY1OTQ3IiwicHJvamVjdHMvYXluaXEtYzExZmMiXSwicHJvdmlkZXIiOiJwbGF5X2ludGVncml0eSIsImlzcyI6Imh0dHBzOi8vZmlyZWJhc2VhcHBjaGVjay5nb29nbGVhcGlzLmNvbS82OTQwMjgzNjU5NDciLCJleHAiOjE3ODQ3OTQ5MjUsImlhdCI6MTc4NDc5MTMyNSwianRpIjoiTnhGS1Itb3B6dDVWZXZaOGVJaGZHRDdCNVFSOFJObGVyaHQxNUhCek1sYyJ9.4PsSHun88RpL66T7dbc9fy7_EIMAcYPjFiEhwDWohPMk1tK02L7BCYNoF6YlvUD9ZwzoaVWsNY4YARLUSKcjT6ah8eeESW9nxv87DBODHaxUaaqtZCz_X_QvDVSHJyws9Qkrcp91sgEmsuWPRUq_Yo5gPGrVV4H2PNsve2aU5eB6CoraZXG1PVpEvT4g56LwKpwv60_thdaJFeqJABf7jiDYb3iMq46bbrS46ZA7IBja8UerjSuWGd9ApKawxcYG8FrRiUH89JqY-gyG9T-KFAfK_GQhFDo-EXhT7MuPksV2fmA0ikw7qBg-T7VPy6EnZHYA1XZF74Mur-AKJ6YGPvgo3TvFV5Ck-BX1wy8jccjlJoq6YrVrbLVxXGZ6VI4xBT2XWr8lVyvDHHSd35gpfwaCG3m1yMeMbxrftwiW3C99y4hOvgkIi1dMeNsgq-DwFuBr6vyP-Xav0lsPGItVAPty9bE00fwk89nstr1aop5EBxXwMc5f1cLpMH5a2qkr"
        save_json(CONFIG_PATH, config)
    for p in [PROXIES_DB_PATH, LOGS_PATH, BOOKING_RECORDS_PATH, PERSISTENT_SESSIONS_PATH, MESSAGES_PATH, ANNOUNCEMENTS_PATH, PRIVATE_MESSAGES_PATH, VIP_OFFICES_PATH]:
        if not os.path.exists(p):
            if 'MESSAGES' in p: save_json(p, [])
            elif 'ANNOUNCEMENTS' in p: save_json(p, {"active": None})
            elif 'PRIVATE_MESSAGES' in p: save_json(p, [])
            elif 'VIP_OFFICES' in p: save_json(p, [])
            else: save_json(p, {} if 'DB' in p or 'SESSIONS' in p else [])

def get_proxy_status(username):
    proxies_db = load_json(PROXIES_DB_PATH, {})
    user_proxy = proxies_db.get(username, {})
    return user_proxy.get("enabled") and bool(user_proxy.get("proxy_url"))

def get_private_message_for_user(username):
    pms = load_json(PRIVATE_MESSAGES_PATH, [])
    for msg in reversed(pms):
        if msg.get("to_user") == username and not msg.get("dismissed"):
            return msg
    return None

def dismiss_private_message(msg_id):
    pms = load_json(PRIVATE_MESSAGES_PATH, [])
    for msg in pms:
        if msg.get("id") == msg_id:
            msg["dismissed"] = True
            save_json(PRIVATE_MESSAGES_PATH, pms)
            return True
    return False

init_system()
app.jinja_env.globals['get_proxy_status'] = get_proxy_status

@app.before_request
def check_single_device():
    if not hasattr(app, '_last_cleanup') or (datetime.now() - app._last_cleanup).total_seconds() > 3600:
        cleanup_old_sessions()
        app._last_cleanup = datetime.now()

    if 'username' not in session:
        persistent_id = request.cookies.get('persistent_session')
        if persistent_id:
            ps = load_persistent_sessions()
            if persistent_id in ps:
                data = ps[persistent_id]
                username, role = data.get("username"), data.get("role")
                if username and role:
                    db = load_json(DB_PATH, {})
                    if username in db and not db[username].get("banned"):
                        saved_token = db[username].get("device_token")
                        if saved_token:
                            cookie_token = request.cookies.get('device_token')
                            if cookie_token != saved_token:
                                remove_persistent_session(persistent_id)
                            else:
                                session['username'] = username
                                session['role'] = role
                                session.permanent = True
                                update_persistent_session_activity(persistent_id)
                        else:
                            session['username'] = username
                            session['role'] = role
                            session.permanent = True
                            update_persistent_session_activity(persistent_id)
                    else:
                        remove_persistent_session(persistent_id)

    if 'username' in session and session.get('role') == 'assistant':
        if request.endpoint not in ('login', 'logout', 'static', 'assistant_token', 'dismiss_private_msg'):
            return redirect(url_for('assistant_token'))

    if 'username' in session and session.get('role') != 'admin':
        if request.endpoint in ('login', 'logout', 'static',
                                'booking_new', 'api_get_days', 'api_get_slots_route',
                                'api_submit_booking', 'api_bookings',
                                'send_message', 'get_messages', 'get_announcement',
                                'dismiss_private_msg', 'upload_sessions'):
            return
        db = load_json(DB_PATH, {})
        username = session['username']
        if username in db:
            saved_token = db[username].get("device_token")
            if saved_token:
                cookie_token = request.cookies.get('device_token')
                if cookie_token != saved_token:
                    session.clear()
                    persistent_id = request.cookies.get('persistent_session')
                    if persistent_id:
                        remove_persistent_session(persistent_id)
                    flash("\U0001F6AB تم اكتشاف جهاز مختلف! يسمح بالدخول من جهاز واحد فقط.", "error")
                    return redirect(url_for('login'))

@app.after_request
def set_device_token_cookie(response):
    if 'username' in session and session.get('role') != 'admin':
        db = load_json(DB_PATH, {})
        username = session['username']
        if username in db:
            saved_token = db[username].get("device_token")
            cookie_token = request.cookies.get('device_token')
            if saved_token and cookie_token != saved_token:
                response.set_cookie('device_token', saved_token, max_age=timedelta(days=365), httponly=True, samesite='Lax')
            elif not saved_token:
                new_token = secrets.token_hex(32)
                db[username]["device_token"] = new_token
                save_json(DB_PATH, db)
                response.set_cookie('device_token', new_token, max_age=timedelta(days=365), httponly=True, samesite='Lax')
    return response

# ========== القالب العام ==========
BASE_LAYOUT = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>AYNIQ PRO v6 - البطاقة الوطنية الموحدة</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.rtl.min.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700&display=swap');
        :root { --primary-gradient: linear-gradient(135deg, #1FAE8A 0%, #21786B 100%); --sidebar-width: 280px; }
        * { font-family: 'Cairo', sans-serif; }
        body { background: #ffffff; color: #333333; min-height: 100vh; position: relative; }
        .designer-info { position: fixed; top: 15px; left: 25px; text-align: left; z-index: 2000; background: rgba(255,255,255,0.95); padding: 8px 18px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); direction: ltr; }
        .designer-info strong { color: #1FAE8A; font-size: 15px; }
        .designer-info span { color: #555; font-size: 13px; display: inline-block; font-weight: bold; }
        .sidebar { position: fixed; top: 0; right: 0; width: var(--sidebar-width); height: 100vh; background: #ffffff; border-left: 1px solid #eeeeee; padding: 15px; z-index: 1000; transition: transform 0.3s ease; overflow-y: auto; }
        .main-content { margin-right: var(--sidebar-width); min-height: 100vh; background: #f8f9fa; padding: 20px; transition: margin 0.3s ease; }
        .sidebar-header { text-align: center; padding: 15px 0; border-bottom: 2px solid #eeeeee; margin-bottom: 15px; }
        .sidebar-header h4 { color: #1FAE8A; font-weight: 700; margin: 0; font-size: 17px; }
        .sidebar-header small { color: #777; font-size: 12px; }
        .nav-item-custom { display: flex; align-items: center; padding: 10px 12px; margin: 4px 0; border-radius: 10px; color: #555; text-decoration: none; transition: all 0.3s ease; font-weight: 600; font-size: 13px; }
        .nav-item-custom:hover, .nav-item-custom.active { background: #e6f6f3; color: #1FAE8A; transform: translateX(-3px); }
        .nav-item-custom i { margin-left: 8px; width: 22px; text-align: center; }
        .nav-item-custom.highlight { background: #1FAE8A; color: #fff !important; margin: 8px 0; box-shadow: 0 4px 12px rgba(31,174,138,0.3); }
        .nav-item-custom.highlight:hover { background: #21786B; color: #fff !important; }
        .card-dashboard { border: 1px solid #eeeeee; border-radius: 20px; background: #ffffff; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
        .stat-card { background: var(--primary-gradient); color: #fff; border-radius: 20px; padding: 20px; position: relative; overflow: hidden; }
        .stat-card i { position: absolute; left: 20px; bottom: -20px; font-size: 80px; opacity: 0.2; }
        .btn-gradient { background: var(--primary-gradient); border: none; color: #fff; padding: 10px 25px; border-radius: 12px; font-weight: 600; transition: all 0.3s ease; cursor: pointer; }
        .btn-gradient:hover { transform: scale(1.03); color: #fff; }
        .form-control, .form-select { border: 1px solid #ddd; border-radius: 8px; background-color: #fbfbfb; color: #333; }
        .btn-action { display: inline-flex; align-items: center; gap: 5px; padding: 8px 14px; border-radius: 10px; font-size: 13px; font-weight: 600; text-decoration: none; transition: all 0.3s ease; border: none; cursor: pointer; white-space: nowrap; }
        .btn-action-delete { background: #fef2f2; color: #ef4444; border: 1px solid #fecaca; }
        .btn-action-delete:hover { background: #ef4444; color: #fff; }
        .mobile-menu-btn { display: none; position: fixed; top: 15px; right: 15px; z-index: 2001; background: #fff; border: 1px solid #ddd; border-radius: 10px; padding: 10px 14px; font-size: 20px; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
        .sidebar-overlay { display: none; position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.4); z-index: 999; }
        .sidebar-overlay.show { display: block; }
        
        .announcement-fixed {
            position: fixed; bottom: 30px; left: 50%; transform: translateX(-50%); z-index: 9999;
            background: linear-gradient(135deg, #ffc107, #ff9800); color: #000; border-radius: 50px;
            padding: 14px 30px; box-shadow: 0 8px 30px rgba(255,152,0,0.5); display: flex; align-items: center;
            gap: 15px; font-weight: 700; font-size: 15px; max-width: 90vw; white-space: nowrap; overflow: hidden;
            text-overflow: ellipsis; animation: bounce 2s infinite;
        }
        .announcement-fixed .msg { flex: 1; overflow: hidden; text-overflow: ellipsis; }
        .announcement-fixed .dismiss { cursor: pointer; background: rgba(0,0,0,0.2); border-radius: 50%; width: 28px; height: 28px; display: flex; align-items: center; justify-content: center; font-size: 16px; color: #000; flex-shrink: 0; }
        .announcement-fixed .dismiss:hover { background: rgba(0,0,0,0.4); color: #fff; }
        @keyframes bounce { 0%, 100% { transform: translateX(-50%) translateY(0); } 50% { transform: translateX(-50%) translateY(-10px); } }
        @media (max-width: 768px) {
            .mobile-menu-btn { display: block !important; }
            .sidebar { transform: translateX(100%); z-index: 1000; }
            .sidebar.show { transform: translateX(0); box-shadow: -5px 0 25px rgba(0,0,0,0.2); }
            .main-content { margin-right: 0 !important; padding-top: 60px !important; }
            .designer-info { top: 10px; left: 10px; padding: 5px 12px; font-size: 11px; }
            .designer-info strong { font-size: 13px; }
            .designer-info span { font-size: 11px; }
            .announcement-fixed { bottom: 15px; padding: 10px 20px; font-size: 13px; border-radius: 30px; }
        }
    </style>
</head>
<body>
    <div class="designer-info"><strong>المطور للتواصل تلي @VIP_12ii<strong><br><span></sنورan></div>
    <button class="mobile-menu-btn" onclick="toggleSidebar()"><i class="fa-solid fa-bars"></i></button>
    <div class="sidebar-overlay" id="sidebarOverlay" onclick="toggleSidebar()"></div>
    <div class="sidebar" id="sidebar">
        <div class="sidebar-header"><h4><i class="fa-solid fa-passport"></i> الموحدة PRO</h4><small>نظام حجز البطاقة الوطنية</small></div>
        {% if session.get('username') %}
        <div class="mb-4 px-3 py-2" style="background: #f8f9fa; border: 1px solid #eee; border-radius: 12px;">
            <small style="color:#333; font-weight: bold;"><i class="fa-solid fa-user-circle"></i> {{ session['username'] }}</small>
            {% set proxy_status = get_proxy_status(session['username']) %}
            <br><small class="{{ 'text-success' if proxy_status else 'text-warning' }}" style="font-weight: 600;"><i class="fa-solid fa-shield-halved"></i> {{ '\U0001F7E2 بروكسي مفعل' if proxy_status else '\U0001F7E1 بدون بروكسي' }}</small>
        </div>
        {% endif %}
        {% if session.get('role') == 'assistant' %}
        <a href="{{ url_for('assistant_token') }}" class="nav-item-custom highlight {{ 'active' if request.endpoint == 'assistant_token' }}"><i class="fa-solid fa-key"></i> تغيير التوكن</a>
        {% else %}
        <a href="{{ url_for('dashboard') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'dashboard' }}"><i class="fa-solid fa-table-cells"></i> لوحة التحكم</a>
        <a href="{{ url_for('booking_new') }}" class="nav-item-custom highlight {{ 'active' if request.endpoint == 'booking_new' }}"><i class="fa-solid fa-calendar-plus"></i> 🟢 واجهة الحجز</a>
        <a href="{{ url_for('query_page') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'query_page' }}"><i class="fa-solid fa-search"></i> 🔍 الاستعلام</a>
        <a href="{{ url_for('manage_data') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'manage_data' }}"><i class="fa-solid fa-user-pen"></i> إدارة بيانات المواطن</a>
        {% if session.get('role') == 'admin' %}
        <a href="{{ url_for('admin_panel') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'admin_panel' }}"><i class="fa-solid fa-sliders"></i> لوحة الإدارة</a>
        <a href="{{ url_for('admin_messages') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'admin_messages' }}"><i class="fa-solid fa-envelope"></i> رسائل المستخدمين</a>
        <a href="{{ url_for('admin_announcement') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'admin_announcement' }}"><i class="fa-solid fa-bullhorn"></i> الإشعارات العامة</a>
        <a href="{{ url_for('proxy_settings') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'proxy_settings' }}"><i class="fa-solid fa-shield-halved"></i> إدارة بروكسي المستخدمين</a>
        {% endif %}
        <a href="{{ url_for('support_page') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'support_page' }}"><i class="fa-solid fa-headset"></i> تواصل مع المطور</a>
        <a href="{{ url_for('upload_sessions') }}" class="nav-item-custom {{ 'active' if request.endpoint == 'upload_sessions' }}"><i class="fa-solid fa-upload"></i> 📂 رفع جلسات</a>
        <a href="{{ url_for('download_sessions') }}" class="nav-item-custom"><i class="fa-solid fa-download"></i> 💾 تحميل الجلسات</a>
        {% endif %}
        <a href="{{ url_for('logout') }}" class="nav-item-custom text-danger" style="margin-top: auto;"><i class="fa-solid fa-sign-out-alt"></i> تسجيل الخروج</a>
    </div>
    <div class="main-content">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ 'danger' if category=='error' else 'success' }} alert-dismissible fade show" role="alert" style="border-radius: 10px;">{{ message }}<button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        {{ content | safe }}
    </div>
    
    {% if private_message %}
    <div class="announcement-fixed" id="privateMsgBar"><span class="msg"><i class="fa-solid fa-envelope"></i> رسالة خاصة: {{ private_message.message }}</span><span class="dismiss" onclick="dismissPrivateMsg('{{ private_message.id }}')">\u2715</span></div>
    {% elif announcement and announcement.strip() %}
    <div class="announcement-fixed" id="announcementBar"><span class="msg"><i class="fa-solid fa-bullhorn"></i> {{ announcement }}</span><span class="dismiss" onclick="dismissAnnouncement()">\u2715</span></div>
    {% endif %}
    
    <script>
        function toggleSidebar(){document.getElementById('sidebar').classList.toggle('show');document.getElementById('sidebarOverlay').classList.toggle('show');}
        function dismissAnnouncement() { document.getElementById('announcementBar').style.display = 'none'; }
        function dismissPrivateMsg(msgId) { fetch('/dismiss-private-message/' + msgId, {method:'POST'}).then(function(){ document.getElementById('privateMsgBar').style.display = 'none'; }); }
    </script>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>
    {{ scripts | safe }}
</body>
</html>
"""

def render_page(template_str, context=None, scripts_str=""):
    if context is None: context = {}
    ann_data = load_json(ANNOUNCEMENTS_PATH, {"active": None})
    if isinstance(ann_data, list): ann_data = {"active": None}
    announcement_text = ann_data.get("active") if isinstance(ann_data, dict) else None
    context['announcement'] = announcement_text
    private_msg = None
    if 'username' in session: private_msg = get_private_message_for_user(session['username'])
    context['private_message'] = private_msg
    rendered_content = render_template_string(template_str, **context)
    rendered_scripts = render_template_string(scripts_str, **context) if scripts_str else ""
    return render_template_string(BASE_LAYOUT, content=rendered_content, scripts=rendered_scripts, 
                                  announcement=announcement_text, private_message=private_msg)

# ========== صفحات التطبيق ==========
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session: return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        db = load_json(DB_PATH, {})
        if username in db and db[username]["password"] == password:
            if db[username].get("banned"):
                flash("\u274C حسابك محظور!", "error")
                return redirect(url_for('login'))
            if db[username].get("role") != "admin":
                saved_token = db[username].get("device_token")
                if saved_token:
                    cookie_token = request.cookies.get('device_token')
                    if cookie_token != saved_token:
                        flash("\U0001F6AB تم اكتشاف جهاز مختلف! يسمح بالدخول من جهاز واحد فقط. راجع الأدمن لإعادة تعيين الجهاز.", "error")
                        return redirect(url_for('login'))
            session['username'] = username
            session['role'] = db[username]['role']
            session.permanent = True
            if not db[username].get("device_token"):
                new_token = secrets.token_hex(32)
                db[username]["device_token"] = new_token
            else: new_token = None
            db[username]["last_login"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_json(DB_PATH, db)
            persistent_id = secrets.token_hex(32)
            save_persistent_session(persistent_id, username, db[username]['role'])
            log_activity(username, "تسجيل دخول")
            resp = make_response(redirect(url_for('dashboard')))
            resp.set_cookie('persistent_session', persistent_id, max_age=timedelta(days=30), httponly=True, samesite='Lax')
            if new_token: resp.set_cookie('device_token', new_token, max_age=timedelta(days=365), httponly=True, samesite='Lax')
            elif db[username].get("device_token"): resp.set_cookie('device_token', db[username]["device_token"], max_age=timedelta(days=365), httponly=True, samesite='Lax')
            return resp
        else: flash("خطأ في اسم المستخدم أو كلمة المرور!", "error")
    return render_template_string("""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>تسجيل الدخول - AYNIQ PRO</title><link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css"><style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:'Cairo',sans-serif;background:linear-gradient(135deg,#f0fdf4 0%,#ecfeff 100%);min-height:100vh;display:flex;align-items:center;justify-content:center;padding:20px;direction:rtl}.login-container{width:100%;max-width:420px;background:#ffffff;border-radius:24px;box-shadow:0 20px 60px rgba(0,0,0,0.08);overflow:hidden}.login-header{background:linear-gradient(135deg,#1FAE8A 0%,#21786B 100%);padding:40px 30px 30px;text-align:center;color:#ffffff;position:relative}.login-body{padding:50px 30px 30px}.input-group{margin-bottom:22px}.input-group label{display:block;font-weight:600;color:#374151;margin-bottom:8px;font-size:14px}.input-wrapper{position:relative;display:flex;align-items:center}.input-wrapper i{position:absolute;right:14px;color:#9ca3af;font-size:16px;z-index:1}.input-wrapper input{width:100%;padding:14px 42px 14px 16px;border:2px solid #e5e7eb;border-radius:12px;font-family:'Cairo',sans-serif;font-size:15px;background:#f9fafb;color:#1f2937}.input-wrapper input:focus{outline:none;border-color:#1FAE8A;background:#ffffff;box-shadow:0 0 0 4px rgba(31,174,138,0.1)}.btn-login{width:100%;padding:15px;background:linear-gradient(135deg,#1FAE8A 0%,#21786B 100%);color:#ffffff;border:none;border-radius:12px;font-family:'Cairo',sans-serif;font-size:16px;font-weight:700;cursor:pointer}.session-info{text-align:center;margin-top:20px;padding:12px;background:#f0fdf4;border-radius:10px;border:1px solid #bbf7d0}.session-info span{color:#065f46;font-size:13px;font-weight:600}.alert{padding:12px 16px;border-radius:10px;margin-bottom:20px;font-size:14px;font-weight:600}.alert-error{background:#fef2f2;color:#dc2626;border:1px solid #fecaca}</style></head><body><div class="login-container"><div class="login-header"><h2>AYNIQ PRO v6</h2><p>نظام حجز البطاقة الوطنية الموحدة</p></div><div class="login-body">{% with messages=get_flashed_messages(with_categories=true) %}{% if messages %}{% for category,message in messages %}<div class="alert alert-{{ 'error' if category=='error' else 'success' }}">{{ message }}</div>{% endfor %}{% endif %}{% endwith %}<form method="POST" autocomplete="off"><div class="input-group"><label>اسم المستخدم</label><div class="input-wrapper"><input type="text" name="username" placeholder="أدخل اسم المستخدم" required><i class="fa-solid fa-user"></i></div></div><div class="input-group"><label>كلمة المرور</label><div class="input-wrapper"><input type="password" name="password" placeholder="أدخل كلمة المرور" required><i class="fa-solid fa-lock"></i></div></div><button type="submit" class="btn-login"><i class="fa-solid fa-arrow-right-to-bracket" style="margin-left:8px;"></i>دخول النظام</button></form><div class="session-info"><i class="fa-solid fa-clock"></i><span>الجلسة تدوم 30 يوماً</span></div></div></div></body></html>""")

@app.route('/assistant-token', methods=['GET', 'POST'])
def assistant_token():
    if 'username' not in session:
        return redirect(url_for('login'))
    if session.get('role') != 'assistant':
        return redirect(url_for('dashboard'))
    db = load_json(DB_PATH, {})
    username = session['username']
    if username not in db:
        session.clear()
        return redirect(url_for('login'))
    config = load_json(CONFIG_PATH, {})
    if request.method == 'POST':
        token = request.form.get('firebase_token', '').strip()
        if not token:
            flash('❌ التوكن فارغ', 'error')
        else:
            # التوكن مشترك بين الأدمن والمساعد: يحفظ في config.json
            config['firebase_token'] = token
            config['token_updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            config['token_updated_by'] = username
            save_json(CONFIG_PATH, config)
            flash('✅ تم تحديث التوكن المشترك للنظام', 'success')
        return redirect(url_for('assistant_token'))
    current = config.get('firebase_token', '')
    template = "<div class='row justify-content-center'><div class='col-md-7'><div class='card-dashboard p-4'><div class='text-center mb-4'><div style='font-size:48px;'>👤</div><h3>لوحة المستخدم المساعد</h3><p class='text-muted mb-0'>هذه اللوحة مخصصة لتغيير التوكن فقط</p></div><form method='POST'><label class='form-label fw-bold'>🔑 التوكن</label><textarea name='firebase_token' class='form-control mb-3' rows='6' dir='ltr' placeholder='أدخل التوكن الجديد' required>{{ current }}</textarea><button class='btn btn-gradient w-100' type='submit'><i class='fa-solid fa-key'></i> حفظ التوكن</button></form></div></div></div>"
    return render_page(template, {'current': current})

@app.route('/logout')
def logout():
    if 'username' in session: log_activity(session['username'], "تسجيل خروج")
    persistent_id = request.cookies.get('persistent_session')
    if persistent_id: remove_persistent_session(persistent_id)
    session.clear()
    resp = make_response(redirect(url_for('login')))
    resp.delete_cookie('persistent_session')
    return resp

@app.route('/dismiss-private-message/<msg_id>', methods=['POST'])
def dismiss_private_msg(msg_id):
    if 'username' not in session: return jsonify({"success": False}), 403
    dismiss_private_message(msg_id)
    return jsonify({"success": True})

@app.route('/download-sessions')
def download_sessions():
    if 'username' not in session: return redirect(url_for('login'))
    user_file = get_user_session_path()
    if not os.path.exists(user_file): save_json(user_file, {})
    return send_file(user_file, as_attachment=True)

@app.route('/')
def dashboard():
    if 'username' not in session: return redirect(url_for('login'))
    if session.get('role') == 'assistant': return redirect(url_for('assistant_token'))
    sessions = load_json(get_user_session_path(), {})
    session_count = len(sessions)
    records = load_json(BOOKING_RECORDS_PATH, [])
    user_bookings = [r for r in records if r.get('username') == session['username']]
    booking_count = len(user_bookings)
    template = """
    <div class="row mb-4">
        <div class="col-md-4 mb-3"><div class="stat-card"><i class="fa-solid fa-mobile-screen"></i><h4>{{ session_count }}</h4><p>الجلسات النشطة</p></div></div>
        <div class="col-md-4 mb-3"><div class="stat-card" style="background:linear-gradient(135deg,#10b981 0%,#059669 100%);"><i class="fa-solid fa-calendar-check"></i><h4>{{ booking_count }}</h4><p>حجوزات ناجحة</p></div></div>
        <div class="col-md-4 mb-3"><div class="stat-card" style="background:linear-gradient(135deg,#3b82f6 0%,#2563eb 100%);"><i class="fa-solid fa-shield-halved"></i><p>نظام الموحدة الذكي v6</p><small>API متزامن ومحمي</small></div></div>
    </div>
    <div class="alert alert-info border-start border-4 border-info" style="background-color:#f0f9ff;color:#0369a1;"><strong>\u26A0\uFE0F تعليمات:</strong> استخدم <strong>واجهة الحجز</strong> من القائمة الجانبية للحجز. استخدم <strong>إدارة بيانات المواطن</strong> لتجهيز الجلسة أولاً.</div>
    <div class="row">
        <div class="col-md-4 mb-4">
            <div class="card-dashboard p-4"><h4 class="mb-3" style="color:#1FAE8A;"><i class="fa-solid fa-phone-plus"></i> إضافة حساب جديد</h4><form action="{{ url_for('send_otp') }}" method="POST"><div class="mb-3"><label class="form-label" style="font-weight:600;">رقم الموبايل</label><input type="text" name="phone" class="form-control" placeholder="07xxxxxxxx" required></div><button type="submit" class="btn btn-gradient w-100">إرسال رمز OTP</button></form></div>
        </div>
        <div class="col-md-8">
            <div class="card-dashboard p-4"><h4 class="mb-3" style="color:#333;"><i class="fa-solid fa-users text-primary" style="color:#3b82f6!important;"></i> الحسابات المسجلة</h4>
                <div class="table-responsive"><table class="table table-hover align-middle"><thead class="table-light"><tr><th>رقم الهاتف</th><th>اسم المواطن</th><th style="width:100px;">الإجراءات</th></tr></thead>
                <tbody>{% for phone,u in target_sessions.items() %}<tr><td><strong dir="ltr" style="color:#1FAE8A;font-size:15px;">{{ phone }}</strong></td><td style="font-weight:600;">{{ u.payload.citizen_name if (u.payload and u.payload.citizen_name) else '\u26A0\uFE0F لا توجد بيانات' }}</td><td style="white-space: nowrap;"><a href="{{ url_for('delete_account',phone=phone) }}" class="btn-action btn-action-delete" onclick="return confirm('هل أنت متأكد؟')"><i class="fa-solid fa-trash-can"></i></a></td></tr>{% else %}<tr><td colspan="3" class="text-center text-muted py-4">لا توجد حسابات مضافة بعد.</td></tr>{% endfor %}</tbody></table></div>
            </div>
        </div>
    </div>
    """
    return render_page(template, {'target_sessions': sessions, 'session_count': session_count, 'booking_count': booking_count})

@app.route('/booking-new')
def booking_new():
    if 'username' not in session: return redirect(url_for('login'))
    sessions = load_json(get_user_session_path(), {})
    sessions_json = json.dumps(sessions, ensure_ascii=False)
    db = load_json(DB_PATH, {})
    user_whitelist = db.get(session['username'], {}).get('vip_offices_whitelist', [])
    vip_offices_list = load_json(VIP_OFFICES_PATH, [])
    offices_with_vip = {}
    for key, val in OFFICES.items():
        offices_with_vip[key] = {**val, "vip": key in vip_offices_list}
    template = """
    <!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>واجهة الحجز - الموحدة PRO</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css">
    <style>
        * { margin:0; padding:0; box-sizing:border-box; }
        body { font-family:'Cairo',sans-serif; background:#f8fafc; min-height:100vh; direction:rtl; padding:20px; }
        .booking-wrapper { max-width:850px; margin:0 auto; }
        .booking-header { background:linear-gradient(135deg,#1FAE8A 0%,#21786B 100%); border-radius:20px; padding:25px; text-align:center; color:#fff; margin-bottom:25px; }
        .step-card { background:#fff; border-radius:16px; padding:20px; margin-bottom:12px; border:1px solid #e2e8f0; box-shadow:0 4px 10px rgba(0,0,0,0.03); }
        .step-title { display:flex; align-items:center; gap:10px; margin-bottom:12px; font-size:15px; font-weight:700; color:#334155; }
        .step-number { background:#1FAE8A; color:#fff; width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:13px; font-weight:700; flex-shrink:0; }
        .form-group { margin-bottom:14px; }
        .form-group label { display:block; font-weight:600; color:#475569; margin-bottom:5px; font-size:13px; }
        .form-group select, .form-group input { width:100%; padding:11px; border:2px solid #e2e8f0; border-radius:10px; font-family:'Cairo',sans-serif; font-size:14px; background:#f8fafc; color:#1e293b; }
        .form-group select:focus, .form-group input:focus { outline:none; border-color:#1FAE8A; box-shadow:0 0 0 4px rgba(31,174,138,0.1); background:#fff; }
        .form-group select:disabled { background:#f1f5f9; color:#94a3b8; }
        .btn-book { width:100%; padding:15px; background:linear-gradient(135deg,#1FAE8A 0%,#21786B 100%); color:#fff; border:none; border-radius:12px; font-size:16px; font-weight:700; cursor:pointer; margin-top:10px; }
        .btn-book:hover:not(:disabled) { transform:translateY(-2px); box-shadow:0 10px 25px rgba(31,174,138,0.3); }
        .btn-book:disabled { background:#cbd5e1; cursor:not-allowed; }
        .btn-back { display:inline-flex; align-items:center; gap:6px; background:#f1f5f9; color:#475569; padding:8px 18px; border-radius:10px; text-decoration:none; font-weight:600; font-size:13px; margin-bottom:20px; border:1px solid #cbd5e1; }
        .result-box { padding:14px; border-radius:12px; font-size:14px; font-weight:600; text-align:center; margin-top:15px; display:none; }
        .result-success { background:#ecfdf5; color:#065f46; border:1px solid #a7f3d0; }
        .result-error { background:#fef2f2; color:#991b1b; border:1px solid #fecaca; }
        .result-info { background:#eff6ff; color:#1e40af; border:1px solid #bfdbfe; }
        .continuous-toggle-btn { background:linear-gradient(135deg,#f97316 0%,#ea580c 100%); color:#fff; border:none; padding:14px 20px; border-radius:12px; font-weight:700; font-size:15px; cursor:pointer; width:100%; margin:15px 0 10px; display:flex; align-items:center; justify-content:center; gap:8px; transition:0.2s; }
        .continuous-toggle-btn:hover { transform:translateY(-1px); box-shadow:0 8px 20px rgba(249,115,22,0.3); }
        .continuous-toggle-btn i { font-size:18px; }
        .continuous-panel { background:#fff; border-radius:16px; padding:20px; margin-bottom:15px; border:1px solid #e2e8f0; display:none; }
        .continuous-panel h5 { margin-bottom:15px; color:#334155; }
        .time-select { height:180px; border:1px solid #ddd; border-radius:8px; padding:8px; }
        .btn-start-continuous { background:#10b981; color:#fff; border:none; padding:14px; border-radius:12px; font-weight:700; font-size:15px; cursor:pointer; width:100%; margin-top:15px; }
        .btn-start-continuous:hover { background:#059669; }
        .btn-stop-continuous { background:#ef4444; color:#fff; border:none; padding:14px; border-radius:12px; font-weight:700; font-size:15px; cursor:pointer; width:100%; margin-top:10px; display:none; }
        .btn-stop-continuous:hover { background:#dc2626; }
        @media(max-width:768px){ body{padding:10px;} .step-card{padding:15px;} }
    </style>
    </head>
    <body>
    <div class="booking-wrapper">
        <a href="/" class="btn-back"><i class="fa-solid fa-arrow-right"></i> العودة للوحة التحكم</a>
        <div class="booking-header"><h2><i class="fa-solid fa-calendar-check" style="margin-left:8px;"></i>واجهة الحجز</h2><p>اختر الجلسة ← المحافظة ← الدائرة ← التاريخ ← الوقت</p></div>
        <div class="step-card"><div class="step-title"><span class="step-number">1</span>اختر رقم الجلسة</div><div class="form-group"><select id="phone_select" onchange="onPhoneSelect()"><option value="">-- اختر رقم الجلسة --</option>{% for phone,data in sessions.items() %}<option value="{{ phone }}">{{ phone }} {{ ('- '+data.payload.citizen_name) if (data.payload and data.payload.citizen_name) else '' }}</option>{% endfor %}</select></div></div>
        <div class="step-card" id="step2" style="opacity:0.5;"><div class="step-title"><span class="step-number">2</span>اختر المحافظة</div><div class="form-group"><select id="province_select" disabled onchange="filterOffices()"><option value="">-- اختر المحافظة --</option>{% for pid,pname in PROVINCES_MAP.items() %}<option value="{{ pid }}">{{ pname }}</option>{% endfor %}</select></div></div>
        <div class="step-card" id="step3" style="opacity:0.5;"><div class="step-title"><span class="step-number">3</span>اختر الدائرة</div><div class="form-group"><select id="office_select" disabled onchange="updateContinuousSlots();fetchDays();checkVipOffice();"><option>اختر المحافظة أولاً...</option></select></div></div>
        <div class="step-card" id="step4" style="opacity:0.5;"><div class="step-title"><span class="step-number">4</span>اختر التاريخ</div><div class="form-group"><select id="day_select" disabled onchange="fetchSlots()"><option>اختر الدائرة أولاً...</option></select></div></div>
        <div class="step-card" id="step5" style="opacity:0.5;"><div class="step-title"><span class="step-number">5</span>اختر الوقت</div><div class="form-group"><select id="slot_select" disabled><option>اختر التاريخ أولاً...</option></select></div></div>
        <button id="btn_execute" class="btn-book" disabled onclick="submitBooking()"><i class="fa-solid fa-paper-plane" style="margin-left:8px;"></i>تأكيد الحجز وتنفيذه</button>
        <button id="btn_continuous_toggle" class="continuous-toggle-btn" disabled onclick="toggleContinuousPanel()"><i class="fa-solid fa-bolt"></i> إعدادات الحجز المستمر</button>
        <div id="continuousPanel" class="continuous-panel">
            <h5><i class="fa-solid fa-cog"></i> إعدادات الحجز المستمر</h5>
            <div class="row">
                <div class="col-md-6 mb-3"><label class="fw-bold mb-1">التاريخ المستهدف</label><input type="date" id="cont_target_date" class="form-control"></div>
                <div class="col-md-6 mb-3"><label class="fw-bold mb-1">الفاصل (ثواني)</label><input type="number" id="cont_interval" class="form-control" value="4" min="1"></div>
                <div class="col-md-12 mb-3"><label class="fw-bold mb-1">عدد المحاولات (0 = غير محدود)</label><input type="number" id="cont_max_attempts" class="form-control" value="0" min="0"></div>
            </div>
            <label class="fw-bold mb-1">اختر الأوقات (تلقائية حسب الدائرة)</label>
            <select id="cont_slots_manual" class="form-select time-select" multiple></select>
            <small class="text-muted d-block mb-3">اضغط Ctrl أو Shift للاختيار المتعدد</small>
            <button class="btn-start-continuous" id="btn_start_continuous" onclick="startContinuous()"><i class="fa-solid fa-play"></i> ابدأ الحجز المستمر</button>
            <button class="btn-stop-continuous" id="btn_stop_continuous" onclick="stopContinuous()"><i class="fa-solid fa-stop"></i> إيقاف</button>
        </div>
        <div id="result_box" class="result-box"></div>
    </div>
    <script>
        var currentPhone = "";
        var sessionsData = {{ sessions_json|safe }};
        var officesData = {{ offices_json|safe }};
        var userWhitelist = {{ user_whitelist|tojson }};
        var continuousSlotsMap = {
            "ninawa_aysar": ["3:00 PM","3:30 PM","4:00 PM","4:30 PM","5:00 PM","5:30 PM","6:00 PM","6:30 PM","7:00 PM","7:30 PM","8:00 PM","8:30 PM","9:00 PM"],
            "default": ["8:00 AM","8:30 AM","9:00 AM","9:30 AM","10:00 AM","10:30 AM","11:00 AM","11:30 AM","12:00 PM","12:30 PM","1:00 PM","1:30 PM"]
        };
        var pendingContinuousSlots = null;
        var continuousInterval = null;
        var continuousAttempts = 0;
        var maxAttempts = 0;
        var targetOfficeId = null;
        var targetDay = null;

        function getContinuousSlots(officeId) { return continuousSlotsMap[officeId] || continuousSlotsMap["default"]; }

        function updateContinuousSlots() {
            var officeId = document.getElementById('office_select').value;
            var slotSelect = document.getElementById('cont_slots_manual');
            if (!officeId) { slotSelect.innerHTML = ''; return; }
            var slots = getContinuousSlots(officeId);
            slotSelect.innerHTML = '';
            slots.forEach(function(slot) {
                var option = document.createElement('option');
                option.value = slot;
                option.text = slot.replace('AM', 'ص').replace('PM', 'م');
                slotSelect.appendChild(option);
            });
            if (pendingContinuousSlots && pendingContinuousSlots.length > 0) {
                for (var i = 0; i < slotSelect.options.length; i++) {
                    if (pendingContinuousSlots.indexOf(slotSelect.options[i].value) !== -1) slotSelect.options[i].selected = true;
                }
                pendingContinuousSlots = null;
            }
            if (currentPhone) saveSettings(currentPhone);
        }

        function checkVipOffice() {
            var officeId = document.getElementById('office_select').value;
            if (!officeId) return;
            var isVip = officesData[officeId] && officesData[officeId].vip;
            var allowed = userWhitelist.includes(officeId);
            if (isVip && !allowed) {
                document.getElementById('btn_execute').disabled = true;
                document.getElementById('btn_continuous_toggle').disabled = true;
                showResult('error', '\u26D4 هذه الدائرة VIP مقفولة. راسل المطور لفتحها.');
            } else {
                document.getElementById('btn_execute').disabled = false;
                document.getElementById('btn_continuous_toggle').disabled = false;
            }
        }

        function convertTo24Hour(time12h) {
            var parts = time12h.split(' ');
            var timePart = parts[0], ampm = parts[1];
            var hour = parseInt(timePart.split(':')[0]), minute = timePart.split(':')[1];
            if (ampm === 'PM' && hour < 12) hour += 12;
            if (ampm === 'AM' && hour === 12) hour = 0;
            return hour.toString().padStart(2, '0') + ':' + minute + ':00';
        }

        function saveSettings(phone) {
            if (!phone) return;
            var settings = {
                targetDate: document.getElementById('cont_target_date').value,
                interval: document.getElementById('cont_interval').value,
                maxAttempts: document.getElementById('cont_max_attempts').value,
                selectedSlots: Array.from(document.getElementById('cont_slots_manual').selectedOptions).map(o => o.value),
                officeId: document.getElementById('office_select').value
            };
            localStorage.setItem('contSettings_' + phone, JSON.stringify(settings));
        }

        function loadSettings(phone) {
            var data = localStorage.getItem('contSettings_' + phone);
            if (data) {
                var settings = JSON.parse(data);
                document.getElementById('cont_target_date').value = settings.targetDate || '';
                document.getElementById('cont_interval').value = settings.interval || 4;
                document.getElementById('cont_max_attempts').value = settings.maxAttempts || 0;
                pendingContinuousSlots = settings.selectedSlots || [];
                document.getElementById('continuousPanel').style.display = 'block';
            } else {
                document.getElementById('cont_target_date').value = '';
                document.getElementById('cont_interval').value = 4;
                document.getElementById('cont_max_attempts').value = 0;
                pendingContinuousSlots = [];
                document.getElementById('continuousPanel').style.display = 'none';
            }
        }

        document.getElementById('continuousPanel').addEventListener('change', function(e) { if (currentPhone) saveSettings(currentPhone); });
        document.getElementById('continuousPanel').addEventListener('input', function(e) { if (currentPhone) saveSettings(currentPhone); });

        function toggleContinuousPanel() {
            var panel = document.getElementById('continuousPanel');
            if (panel.style.display === 'block') { panel.style.display = 'none'; }
            else {
                panel.style.display = 'block';
                if (!document.getElementById('cont_target_date').value) document.getElementById('cont_target_date').value = document.getElementById('day_select').value || '';
                if (currentPhone) saveSettings(currentPhone);
            }
        }

        function onPhoneSelect(){
            currentPhone = document.getElementById('phone_select').value;
            if(!currentPhone){ document.getElementById('step2').style.opacity='0.5'; document.getElementById('province_select').disabled=true; resetSteps(); return; }
            document.getElementById('step2').style.opacity='1'; document.getElementById('province_select').disabled=false;
            resetSteps(); loadSettings(currentPhone);
            document.getElementById('btn_continuous_toggle').disabled = false;
        }

        function resetSteps(){
            for(var i=3;i<=5;i++) document.getElementById('step'+i).style.opacity='0.5';
            document.getElementById('office_select').disabled = true; document.getElementById('office_select').innerHTML='<option value="">اختر المحافظة أولاً...</option>';
            document.getElementById('day_select').disabled = true; document.getElementById('day_select').innerHTML='<option>اختر الدائرة أولاً...</option>';
            document.getElementById('slot_select').disabled = true; document.getElementById('slot_select').innerHTML='<option>اختر التاريخ أولاً...</option>';
            document.getElementById('btn_execute').disabled = true; document.getElementById('btn_continuous_toggle').disabled = true; hideResult();
        }

        function filterOffices(){
            var province = document.getElementById('province_select').value;
            var officeSelect = document.getElementById('office_select');
            if(!province){ officeSelect.innerHTML='<option value="">اختر المحافظة أولاً...</option>'; officeSelect.disabled=true; return; }
            officeSelect.innerHTML='<option value="">-- اختر الدائرة --</option>';
            for(var key in officesData){ if(officesData[key].province === province) officeSelect.innerHTML+='<option value="'+key+'">'+officesData[key].name+'</option>'; }
            officeSelect.disabled=false; document.getElementById('step3').style.opacity='1'; document.getElementById('step4').style.opacity='0.5';
            document.getElementById('day_select').disabled=true; document.getElementById('slot_select').disabled=true;
            document.getElementById('btn_execute').disabled=true; document.getElementById('btn_continuous_toggle').disabled = false;
            updateContinuousSlots(); checkVipOffice();
        }

        function fetchDays(){
            var officeId = document.getElementById('office_select').value; if(!officeId||!currentPhone) return;
            var daySelect = document.getElementById('day_select'); daySelect.disabled=true; daySelect.innerHTML='<option>\u23F3 جاري التحميل...</option>';
            fetch('/api-get-days/'+currentPhone+'/'+officeId).then(r=>r.json()).then(data=>{
                if(data.success && data.days.length>0){
                    daySelect.innerHTML='<option value="">-- اختر اليوم --</option>';
                    data.days.forEach(d=>{ daySelect.innerHTML+='<option value="'+d+'">\U0001F4C5 '+d+'</option>'; });
                    daySelect.disabled=false; document.getElementById('step4').style.opacity='1';
                } else { daySelect.innerHTML='<option>\u274C لا توجد أيام متاحة</option>'; }
            }).catch(err=>{ daySelect.innerHTML='<option>\u274C خطأ في الاتصال</option>'; });
        }

        function fetchSlots(){
            var officeId = document.getElementById('office_select').value; var day = document.getElementById('day_select').value; if(!day||!currentPhone) return;
            var slotSelect = document.getElementById('slot_select'); slotSelect.disabled=true; slotSelect.innerHTML='<option>\u23F3 جاري التحميل...</option>';
            fetch('/api-get-slots/'+currentPhone+'/'+officeId+'?day='+day).then(r=>r.json()).then(data=>{
                if(data.success && Object.keys(data.slots).length>0){
                    slotSelect.innerHTML='<option value="">-- حدد الساعة --</option>';
                    for(const[key,value] of Object.entries(data.slots)){ slotSelect.innerHTML+='<option value="'+key+'">\U0001F550 '+value.time+' | المقاعد: '+value.cap+'</option>'; }
                    slotSelect.disabled=false; document.getElementById('btn_execute').disabled=false; document.getElementById('btn_continuous_toggle').disabled=false; document.getElementById('step5').style.opacity='1';
                } else { slotSelect.innerHTML='<option>\u274C الأوقات ممتلئة</option>'; }
            }).catch(err=>{ slotSelect.innerHTML='<option>\u274C خطأ في الاتصال</option>'; });
        }

        function submitBooking(){
            var officeId = document.getElementById('office_select').value; var slotIdx = document.getElementById('slot_select').value; var day = document.getElementById('day_select').value;
            if(!slotIdx||!currentPhone){ showResult('error','اختر وقتاً'); return; }
            var btn = document.getElementById('btn_execute'); btn.disabled=true; btn.innerHTML='<i class="fa-solid fa-spinner fa-spin"></i> جاري...';
            fetch('/api-submit-booking',{ method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone:currentPhone, office_id:officeId, slot_idx:slotIdx, day:day}) })
            .then(r=>r.json()).then(data=>{ showResult(data.success?'success':'error', data.msg); btn.disabled=false; btn.innerHTML='<i class="fa-solid fa-paper-plane"></i> تأكيد الحجز'; })
            .catch(err=>{ showResult('error','خطأ في الاتصال'); btn.disabled=false; });
        }

        function showResult(type,message){ var box = document.getElementById('result_box'); box.style.display='block'; box.className='result-box result-'+type; box.innerHTML=message; if(type==='success') setTimeout(()=>{ box.style.display='none'; },15000); }
        function hideResult(){ document.getElementById('result_box').style.display='none'; }

        function startContinuous(){
            var officeId = document.getElementById('office_select').value;
            var isVip = officesData[officeId] && officesData[officeId].vip;
            var allowed = userWhitelist.includes(officeId);
            if (isVip && !allowed) { showResult('error', '\u26D4 هذه الدائرة VIP مقفولة. راسل المطور لفتحها.'); return; }
            var day = document.getElementById('cont_target_date').value;
            var intervalSec = parseInt(document.getElementById('cont_interval').value) || 4;
            maxAttempts = parseInt(document.getElementById('cont_max_attempts').value) || 0;
            var selectedOptions = Array.from(document.getElementById('cont_slots_manual').selectedOptions);
            if(!currentPhone || !officeId || !day || selectedOptions.length === 0){ showResult('error','الرجاء تعبئة جميع الخيارات واختيار وقت واحد على الأقل'); return; }
            var slots = selectedOptions.map(opt => opt.value);
            targetOfficeId = officeId; targetDay = day; continuousAttempts = 0;
            document.getElementById('btn_start_continuous').style.display = 'none'; document.getElementById('btn_stop_continuous').style.display = 'block';
            saveSettings(currentPhone); showResult('info', '\U0001F504 بدأ الحجز المستمر...');
            continuousInterval = setInterval(function(){ continuousAttempt(slots); }, intervalSec * 1000);
        }

        function continuousAttempt(slots) {
            if(maxAttempts > 0 && continuousAttempts >= maxAttempts){ stopContinuous(); showResult('error', '\u23F9\uFE0F انتهى عدد المحاولات المحدد'); return; }
            continuousAttempts++;
            var randomSlot = slots[Math.floor(Math.random() * slots.length)];
            var time24 = convertTo24Hour(randomSlot);
            var fullTime = targetDay + ' ' + time24;
            fetch('/api-submit-booking',{ method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ phone: currentPhone, office_id: targetOfficeId, day: targetDay, full_time: fullTime }) })
            .then(r=>r.json()).then(data=>{
                if(data.success){ showResult('success', '\U0001F3AF تم الحجز بنجاح! بعد ' + continuousAttempts + ' محاولة'); stopContinuous(); }
                else {
                    if (data.msg && (data.msg.includes('VIP') || data.msg.includes('\u26D4'))) { showResult('error', '\u26D4 ' + data.msg + ' - تم إيقاف المحاولات.'); stopContinuous(); return; }
                    showResult('info', '\U0001F504 محاولة ' + continuousAttempts + ': ' + data.msg);
                }
            }).catch(err=>{ showResult('error', 'خطأ في المحاولة ' + continuousAttempts); });
        }

        function stopContinuous(){ if(continuousInterval) clearInterval(continuousInterval); continuousInterval = null; document.getElementById('btn_start_continuous').style.display = 'block'; document.getElementById('btn_stop_continuous').style.display = 'none'; }
    </script>
    </body></html>
    """
    return render_template_string(template, sessions=sessions, sessions_json=sessions_json, offices_json=json.dumps(offices_with_vip, ensure_ascii=False), PROVINCES_MAP=PROVINCES_MAP, user_whitelist=user_whitelist)

@app.route('/query')
def query_page():
    if 'username' not in session: return redirect(url_for('login'))
    sessions = load_json(get_user_session_path(), {})
    template = """
<div id="query-page" style="max-width: 800px; margin: 0 auto;">
    <div class="card-dashboard p-4 mb-4">
        <h4 class="mb-3"><i class="fa-solid fa-search"></i> استعلام عن الحجوزات</h4>
        <div class="row g-3 align-items-end">
            <div class="col-md-6">
                <label class="form-label fw-bold">رقم الجلسة</label>
                <select id="query_phone" class="form-select">
                    <option value="">-- اختر --</option>
                    {% for phone, data in sessions.items() %}
                    <option value="{{ phone }}">{{ phone }} {{ ('- '+data.payload.citizen_name) if (data.payload and data.payload.citizen_name) else '' }}</option>
                    {% endfor %}
                </select>
            </div>
            <div class="col-md-3">
                <button class="btn btn-gradient w-100" onclick="loadLatestBooking()"><i class="fa-solid fa-clock-rotate-left"></i> آخر حجز</button>
            </div>
            <div class="col-md-3">
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" id="show_all" onchange="loadLatestBooking()">
                    <label class="form-check-label fw-bold" for="show_all">عرض الكل</label>
                </div>
            </div>
        </div>
        <div id="status" class="text-muted mt-3">اختر رقماً ثم اضغط "آخر حجز" أو فعّل "عرض الكل"</div>
    </div>
    <div id="listView" style="display:none;"><div class="row g-3" id="bookingsContainer"></div></div>
    <div id="cards-container" style="display: flex; flex-wrap: wrap; justify-content: center; gap: 30px; padding: 20px 0;"></div>
</div>
<style>
    .designer-info, .mobile-menu-btn { display: none !important; }
    .booking-card-custom { width: 390px !important; height: 844px !important; position: relative !important; background-color: #F4F4F4 !important; border-radius: 24px !important; box-shadow: 0 10px 30px rgba(0,0,0,0.5) !important; overflow: hidden !important; margin: 0 !important; padding: 0 !important; box-sizing: border-box !important; color: #2F2F2F !important; display: block !important; border: none !important; flex: none !important; }
    .booking-card-custom * { box-sizing: border-box !important; margin: 0; padding: 0; }
    .close-btn { position: absolute !important; top: 20px !important; right: 20px !important; font-size: 22px !important; color: #555 !important; cursor: pointer !important; z-index: 10 !important; font-weight: bold !important; background: none !important; border: none !important; }
    .booking-card-custom article { width: 350px !important; background-color: #FFFFFF !important; border-radius: 14px !important; padding: 16px !important; box-shadow: 0 2px 10px rgba(0,0,0,0.05) !important; position: absolute !important; top: 70px !important; left: 20px !important; z-index: 1 !important; }
    .booking-card-custom header { display: flex !important; gap: 12px !important; align-items: center !important; direction: rtl !important; }
    .booking-card-custom .card-header { display: flex !important; align-items: center !important; justify-content: center !important; background-color: #E6F6F3 !important; width: 42px !important; height: 42px !important; border-radius: 10px !important; flex-shrink: 0 !important; }
    .booking-card-custom .header-info { display: flex !important; flex-direction: column !important; text-align: right !important; }
    .booking-card-custom h1 { font-size: 15px !important; font-weight: 700 !important; color: #1a1a1a !important; line-height: 1.2 !important; }
    .booking-card-custom header p { font-size: 12px !important; color: #8A8A8A !important; margin-top: 4px !important; font-weight: 600 !important; }
    .booking-card-custom hr { border: none !important; border-top: 1px solid #EEEEEE !important; margin: 15px 0 !important; }
    .form-row { display: flex !important; align-items: center !important; justify-content: space-between !important; width: 100% !important; margin-bottom: 15px !important; direction: rtl !important; }
    .row-right { display: flex !important; align-items: center !important; gap: 10px !important; }
    .form-row strong { font-size: 13.5px !important; font-weight: 600 !important; color: #555 !important; }
    .form-row p { font-size: 14px !important; font-weight: 700 !important; color: #222 !important; text-align: left !important; }
    .box-section { border: 1px solid #EBEBEB !important; background-color: #F8F9FA !important; border-radius: 10px !important; padding: 12px !important; margin-bottom: 12px !important; text-align: right !important; }
    .box-section strong { display: block !important; font-size: 13px !important; font-weight: 700 !important; color: #21786B !important; margin-bottom: 4px !important; }
    .box-section p { font-size: 13.5px !important; color: #333 !important; font-weight: 700 !important; }
    .icon { width: 18px !important; height: 18px !important; display: inline-flex !important; align-items: center !important; justify-content: center !important; flex-shrink: 0 !important; }
    .icon svg { width: 100% !important; height: 100% !important; display: block !important; }
    .booking-card-custom footer { margin-top: 15px !important; text-align: right !important; display: block !important; }
    .update-line { font-size: 11px !important; color: #8A8A8A !important; font-weight: 500 !important; white-space: nowrap !important; display: block !important; margin-bottom: 8px !important; }
    .qr-btn { background: none !important; border: none !important; color: #21786B !important; font-size: 14px !important; font-weight: 700 !important; display: inline-flex !important; align-items: center !important; gap: 6px !important; cursor: pointer !important; padding: 0 !important; margin: 0 !important; }
    .qr-overlay { position: absolute !important; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.4) !important; display: none; flex-direction: column !important; justify-content: flex-end !important; z-index: 99 !important; }
    .qr-sheet { background: #FFFFFF !important; border-radius: 24px 24px 0 0 !important; padding: 15px 25px 35px 25px !important; box-shadow: 0 -5px 20px rgba(0,0,0,0.15) !important; width: 100% !important; display: flex !important; flex-direction: column !important; align-items: center !important; }
    .qr-header { width: 100% !important; font-size: 14px !important; color: #777 !important; text-align: right !important; margin-bottom: 15px !important; font-weight: 700 !important; }
    .qr-content { display: flex !important; justify-content: center !important; align-items: center !important; width: 250px !important; height: 320px !important; }
    .qr-content canvas, .qr-content img { width: 100% !important; height: 100% !important; }
    .booking-list-card { background: #fff; border-radius: 12px; padding: 15px; display: flex; align-items: center; gap: 15px; cursor: pointer; transition: 0.2s; border: 1px solid #eee; }
    .booking-list-card:hover { background: #f8f9fa; transform: translateY(-2px); box-shadow: 0 4px 15px rgba(0,0,0,0.05); }
    .booking-list-card .card-icon { width: 45px; height: 45px; background: #e6f6f3; border-radius: 10px; display: flex; align-items: center; justify-content: center; }
    .booking-list-card .card-info { flex: 1; }
    .booking-list-card .card-info h6 { font-size: 14px; font-weight: 700; margin: 0; color: #333; }
    .booking-list-card .card-info p { font-size: 12px; color: #666; margin: 4px 0 0; }
</style>
"""
    scripts = """
<script src="https://cdn.jsdelivr.net/npm/qrcode_js@1.0.0/qrcode.min.js"></script>
<script>
    var allBookings = [];
    var currentPhone = "";
    function getBaghdadTime(dateStr) {
        if (!dateStr) return null;
        const days = ["الأحد","الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت"];
        let d = new Date(String(dateStr).replace(' ','T'));
        if (isNaN(d.getTime())) return null;
        d.setHours(d.getHours() - 3);
        return { day: days[d.getDay()], displayDate: `${String(d.getDate()).padStart(2,'0')}-${String(d.getMonth()+1).padStart(2,'0')}-${d.getFullYear()}`, time: `${String(d.getHours()%12||12).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`, period: d.getHours()>=12?'م':'ص' };
    }
    function renderCard(b, phone, index) {
        const b_time = getBaghdadTime(b.booking_date);
        const u_time = getBaghdadTime(b.updated_at);
        if (!b_time) return null;
        const fullName = [b.citizen_name, b.citizen_name_2, b.citizen_name_3, b.citizen_surname].filter(Boolean).join(' ').trim();
        const phoneClean = phone.replace(/\\+/g, '');
        const card = document.createElement('div');
        card.className = 'booking-card-custom';
        card.innerHTML = `
            <div class="close-btn" onclick="this.closest('.booking-card-custom').remove()">\u2715</div>
            <article>
                <header><div class="card-header"><span class="icon"><svg width="18" height="18" viewBox="0 0 16 16" fill="none"><path fill-rule="evenodd" clip-rule="evenodd" d="M1.22834 6.23828L0.0389788 12.7724C-0.0330805 13.1718 0.0708366 13.5838 0.322665 13.8959C0.575251 14.2087 0.949201 14.3897 1.34439 14.3889H3.22248C3.01768 14.1346 2.86825 13.8288 2.79544 13.4894L1.22834 6.23828Z" fill="#21786B"/><path fill-rule="evenodd" clip-rule="evenodd" d="M9.35679 2.32757L9.82935 4.47309C9.89837 4.78829 10.2033 4.98568 10.5097 4.91468C10.8154 4.84368 11.0081 4.53005 10.9391 4.21485L10.4673 2.06932C10.3975 1.75413 10.0926 1.55674 9.78687 1.62774C9.48043 1.69873 9.28776 2.01237 9.35679 2.32757ZM4.42612 2.32757L4.89868 4.47309C4.96771 4.78829 5.27263 4.98568 5.57907 4.91468C5.88476 4.84368 6.07742 4.53005 6.00839 4.21485L5.5366 2.06932C5.46681 1.75413 5.16189 1.55674 4.8562 1.62774C4.54976 1.69873 4.3571 2.01237 4.42612 2.32757ZM14.793 7.36669H2.24933L3.53578 13.3195C3.6708 13.9445 4.20934 14.3892 4.83133 14.3884H14.6549C15.0577 14.3884 15.4385 14.2012 15.6903 13.8782C15.9429 13.5544 16.0384 13.1315 15.9512 12.7274L14.793 7.36669ZM5.08847 2.68555H2.89332C2.49054 2.68633 2.10977 2.87357 1.85794 3.19657C1.60535 3.52035 1.50978 3.94321 1.59701 4.34735L1.99675 6.1964H14.5404L14.0124 3.75519C13.8774 3.13026 13.3389 2.68555 12.7169 2.68555H11.3804L11.6785 4.0423C11.84 4.77724 11.391 5.50906 10.6765 5.67524L10.0188 2.68555H6.45001L6.74811 4.0423C6.90967 4.77724 6.46063 5.50906 5.7461 5.67524L5.08847 2.68555Z" fill="#21786B"/></svg></span></div><div class="header-info"><h1>حجز موعد اصدار البطاقة الوطنية</h1><p>${b_time.day} ${b_time.displayDate} | ${b_time.time} ${b_time.period}</p></div></header>
                <hr>
                <div class="form-row"><div class="row-right"><span class="icon"><svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M15.9755 8.00047C15.9755 3.6062 12.3947 0.0253906 8.00047 0.0253906C3.6062 0.0253906 0.0253906 3.6062 0.0253906 8.00047C0.0253906 10.3132 1.02228 12.3947 2.60134 13.8542C2.60134 13.8622 2.60134 13.8622 2.59337 13.8701C2.67312 13.9499 2.76882 14.0137 2.84857 14.0855C2.89642 14.1253 2.93629 14.1652 2.98414 14.1971C3.1277 14.3167 3.2872 14.4284 3.43872 14.54C3.49455 14.5799 3.5424 14.6118 3.59823 14.6517C3.74975 14.7554 3.90925 14.8511 4.07673 14.9388C4.13256 14.9707 4.19636 15.0106 4.25218 15.0425C4.41168 15.1302 4.57916 15.2099 4.75461 15.2817C4.81841 15.3136 4.88221 15.3455 4.94601 15.3694C5.12147 15.4412 5.29692 15.505 5.47237 15.5608C5.53617 15.5848 5.59997 15.6087 5.66377 15.6246C5.85517 15.6805 6.04657 15.7283 6.23798 15.7762C6.2938 15.7921 6.34963 15.8081 6.41343 15.816C6.63673 15.8639 6.86003 15.8958 7.09131 15.9197C7.12321 15.9197 7.15511 15.9277 7.18701 15.9357C7.45816 15.9596 7.72932 15.9755 8.00047 15.9755C8.27162 15.9755 8.54277 15.9596 8.80595 15.9357C8.83785 15.9357 8.86975 15.9277 8.90165 15.9197C9.13293 15.8958 9.35623 15.8639 9.57953 15.816C9.63536 15.8081 9.69118 15.7841 9.75499 15.7762C9.94639 15.7283 10.1458 15.6884 10.3292 15.6246C10.393 15.6007 10.4568 15.5768 10.5206 15.5608C10.696 15.497 10.8795 15.4412 11.0469 15.3694C11.1107 15.3455 11.1745 15.3136 11.2383 15.2817C11.4058 15.2099 11.5733 15.1302 11.7408 15.0425C11.8046 15.0106 11.8604 14.9707 11.9162 14.9388C12.0757 14.8431 12.2352 14.7554 12.3947 14.6517C12.4506 14.6198 12.4984 14.5799 12.5542 14.54C12.7137 14.4284 12.8653 14.3167 13.0088 14.1971C13.0567 14.1572 13.0965 14.1174 13.1444 14.0855C13.2321 14.0137 13.3198 13.9419 13.3996 13.8701C13.3996 13.8622 13.3996 13.8622 13.3916 13.8542C14.9787 12.3947 15.9755 10.3132 15.9755 8.00047ZM11.9402 11.9641C9.77891 10.5126 6.23798 10.5126 4.06078 11.9641C3.70988 12.1954 3.42277 12.4665 3.18352 12.7616C1.97131 11.5334 1.22165 9.85069 1.22165 8.00047C1.22165 4.26016 4.26016 1.22165 8.00047 1.22165C11.7408 1.22165 14.7793 4.26016 14.7793 8.00047C14.7793 9.85069 14.0296 11.5334 12.8174 12.7616C12.5861 12.4665 12.2911 12.1954 11.9402 11.9641Z" fill="#707070"/><path d="M8.00042 3.95703C6.34958 3.95703 5.00977 5.29684 5.00977 6.94769C5.00977 8.56663 6.2778 9.88252 7.96054 9.93037H8.03232H8.08815H8.1041C9.71506 9.87455 10.9831 8.56663 10.9911 6.94769C10.9911 5.29684 9.65126 3.95703 8.00042 3.95703Z" fill="#707070"/></svg></span><strong>الاسم</strong></div><p>${fullName}</p></div>
                <div class="form-row"><div class="row-right"><span class="icon"><svg width="14" height="14" viewBox="0 0 14 14" fill="none"><path d="M0.549153 10.6158L2.31781 9.32992C2.85252 8.939 3.58774 8.99558 4.05548 9.46366L5.0015 10.4101C5.15575 10.5644 5.37683 10.621 5.5722 10.5541C8.06066 9.68484 9.6955 8.05949 10.5646 5.57501C10.6366 5.37955 10.58 5.15323 10.4206 4.99891L9.47977 4.05761C9.0119 3.58439 8.95534 2.85399 9.34609 2.31383L10.6314 0.549465C10.8628 0.230555 11.2227 0.0350942 11.6135 0.00423197C11.9991 -0.0266303 12.3847 0.11225 12.6623 0.39001C13.8294 1.55763 14.2767 3.23441 13.8294 4.76203C12.4721 9.41702 9.42328 12.4672 4.77034 13.8251C4.37959 13.9434 3.97856 14 3.57753 14C2.41557 14 1.26402 13.5268 0.389838 12.6523C0.112201 12.3746 -0.026618 11.9888 0.0042305 11.5979C0.035079 11.207 0.230454 10.852 0.549223 10.6154L0.549153 10.6158Z" fill="#707070"/></svg></span><strong>رقم الهاتف</strong></div><p dir="ltr">${b.citizen_phone || ''}</p></div>
                <div class="form-row"><div class="row-right"><span class="icon"><svg width="16" height="16" viewBox="0 0 16 16" fill="none"><path d="M5.12012 5.77539C5.35795 5.7754 5.59197 5.7925 5.82129 5.82422C5.8592 6.10033 5.9178 6.36969 5.99805 6.62988C5.71449 6.57146 5.42082 6.54103 5.12012 6.54102C2.72632 6.54102 0.78125 8.48609 0.78125 10.8799C0.781364 12.0638 1.26139 13.1408 2.03711 13.9268C2.19024 13.7379 2.37406 13.564 2.59863 13.416C3.99205 12.4872 6.25843 12.4871 7.6416 13.416C7.86613 13.564 8.05518 13.7379 8.20312 13.9268C8.97879 13.1408 9.45789 12.0638 9.45801 10.8799C9.45801 10.5786 9.4268 10.2841 9.36816 10C9.62844 10.0804 9.8976 10.1397 10.1738 10.1777C10.2056 10.4073 10.2236 10.6418 10.2236 10.8799C10.2235 12.3598 9.58596 13.692 8.57031 14.626C8.57523 14.6309 8.57519 14.631 8.5752 14.6357C8.52427 14.6816 8.46815 14.7276 8.41211 14.7734C8.38152 14.7939 8.35585 14.8202 8.3252 14.8457C8.23344 14.9222 8.13622 14.9931 8.03418 15.0645C7.99864 15.0899 7.96817 15.1154 7.93262 15.1357C7.83054 15.2021 7.72806 15.2591 7.62598 15.3203C7.59031 15.3407 7.55445 15.3663 7.51367 15.3867C7.40664 15.4428 7.29935 15.4932 7.19238 15.5391C7.15155 15.5595 7.11017 15.5804 7.06934 15.5957C6.96223 15.6416 6.84462 15.677 6.73242 15.7178C6.69171 15.728 6.65106 15.7435 6.61035 15.7588C6.49311 15.7996 6.36553 15.8249 6.24316 15.8555C6.20243 15.8605 6.1665 15.8767 6.13086 15.8818C5.98794 15.9125 5.84431 15.932 5.69629 15.9473C5.67606 15.9523 5.65597 15.958 5.63574 15.958C5.46738 15.9733 5.29359 15.9834 5.12012 15.9834C4.94668 15.9834 4.77304 15.9733 4.59961 15.958C4.5792 15.9529 4.55849 15.9473 4.53809 15.9473C4.3902 15.932 4.24728 15.9124 4.10449 15.8818C4.06371 15.8768 4.02787 15.8656 3.99219 15.8555C3.86969 15.8248 3.74652 15.7946 3.62402 15.7588C3.58333 15.7486 3.54265 15.7331 3.50195 15.7178C3.38969 15.6821 3.2773 15.6416 3.16504 15.5957C3.12426 15.5804 3.08374 15.5594 3.04297 15.5391C2.93068 15.4931 2.82279 15.4428 2.7207 15.3867C2.685 15.3663 2.64411 15.3407 2.6084 15.3203C2.50126 15.2642 2.39967 15.2021 2.30273 15.1357C2.26703 15.1102 2.2359 15.09 2.2002 15.0645C2.10331 14.9931 2.00096 14.9222 1.90918 14.8457C1.87856 14.8253 1.85289 14.7989 1.82227 14.7734C1.77132 14.7277 1.71007 14.6867 1.65918 14.6357C1.6642 14.6308 1.66406 14.6309 1.66406 14.626C0.653647 13.692 0.0157461 12.3598 0.015625 10.8799C0.015625 8.06753 2.30779 5.77539 5.12012 5.77539Z" fill="#707070"/><path d="M5.12007 8.29297C4.06353 8.29297 3.20605 9.15044 3.20605 10.207C3.20605 11.2431 4.01759 12.0853 5.09455 12.1159H5.14049H5.17622H5.18643C6.21744 12.0802 7.02898 11.2431 7.0341 10.207C7.0341 9.15044 6.17661 8.29297 5.12007 8.29297Z" fill="#707070"/><path d="M15.9845 5.11968C15.9845 2.30734 13.6927 0.015625 10.8804 0.015625C8.06808 0.015625 5.77637 2.30734 5.77637 5.11968C5.77637 6.59982 6.41438 7.93198 7.42501 8.86606C7.42501 8.87118 7.42501 8.87118 7.41989 8.87624C7.47089 8.92731 7.53214 8.96814 7.58321 9.0141C7.61381 9.03957 7.63934 9.0651 7.67 9.08552C7.76184 9.16206 7.86392 9.23355 7.96088 9.30498C7.99665 9.33051 8.02725 9.35093 8.06296 9.37646C8.15998 9.44283 8.26206 9.50408 8.3692 9.56021C8.40497 9.58062 8.44581 9.60616 8.48152 9.62658C8.5836 9.6827 8.6908 9.73371 8.80305 9.77966C8.84389 9.80008 8.88472 9.8205 8.92555 9.83579C9.03787 9.88174 9.15013 9.92257 9.26245 9.95829C9.30328 9.97365 9.34411 9.98894 9.38494 9.99912C9.50744 10.0349 9.62993 10.0655 9.75243 10.0961C9.78814 10.1063 9.82385 10.1166 9.86469 10.1216C10.0076 10.1523 10.1505 10.1727 10.2985 10.188C10.319 10.188 10.3394 10.1931 10.3598 10.1982C10.5334 10.2135 10.7069 10.2237 10.8804 10.2237C11.0539 10.2237 11.2275 10.2135 11.396 10.1982C11.4164 10.1982 11.4368 10.1931 11.4572 10.188C11.6052 10.1727 11.7481 10.1523 11.891 10.1216C11.9268 10.1166 11.9625 10.1012 12.0033 10.0961C12.1258 10.0655 12.2534 10.04 12.3708 9.99912C12.4116 9.98382 12.4525 9.96853 12.4933 9.95829C12.6056 9.91746 12.723 9.88174 12.8302 9.83579C12.871 9.8205 12.9119 9.80008 12.9527 9.77966C13.0598 9.73371 13.167 9.6827 13.2742 9.62658C13.3151 9.60616 13.3508 9.58062 13.3865 9.56021C13.4886 9.49896 13.5906 9.44283 13.6927 9.37646C13.7285 9.35605 13.7591 9.33051 13.7948 9.30498C13.8969 9.23355 13.9939 9.16206 14.0857 9.08552C14.1164 9.05998 14.1419 9.03451 14.1725 9.0141C14.2287 8.96814 14.2848 8.92219 14.3359 8.87624C14.3359 8.87118 14.3359 8.87118 14.3307 8.86606ZM13.4018 7.6564C12.0186 6.72744 9.75243 6.72744 8.35902 7.6564C8.13445 7.80443 7.9507 7.97794 7.79755 8.1668C7.02174 7.38075 6.542 6.30382 6.542 5.11968C6.542 2.72588 8.48664 0.781231 10.8804 0.781231C13.2742 0.781231 15.2189 2.72588 15.2189 5.11968C15.2189 6.30382 14.7391 7.38075 13.9632 8.1668C13.8153 7.97794 13.6264 7.80443 13.4018 7.6564Z" fill="#707070"/><path d="M10.8792 2.21289C12.1125 2.21289 13.1135 3.21349 13.1136 4.44664V4.44852C13.1077 5.65573 12.1601 6.63367 10.9567 6.6754L10.9511 6.67604H10.8492L10.8449 6.6754C9.5977 6.63988 8.64551 5.65882 8.64551 4.44664C8.64564 3.21358 9.64621 2.21289 10.8792 2.21289Z" fill="#707070"/></svg></span><strong>عدد افراد الاسرة</strong></div><p>${b.citizen_family || '0'}</p></div>
                <div class="box-section"><strong>البلد والمدينة</strong><p>${b.country ? b.country.name : 'العراق'} - ${b.city ? b.city.name : 'نينوى'}</p></div>
                <div class="box-section"><strong>المكتب والوزارة</strong><p>${b.office ? b.office.name : 'قسم المعلومات المدنية'} - ${b.ministry ? b.ministry.name : 'وزارة الداخلية'}</p></div>
                <footer><div class="update-line">اخر تحديث للحالة: ${u_time.displayDate || ''} ${u_time.time || ''} ${u_time.period || ''}</div><button type="button" class="qr-btn"><span class="icon"><svg width="21" height="20" viewBox="0 0 21 20" fill="none"><path d="M1.80957 7.5013V5.41797C1.80957 3.34297 3.48457 1.66797 5.55957 1.66797H7.6429" stroke="#21786B" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M12.6428 1.66797H14.7262C16.8012 1.66797 18.4762 3.34297 18.4762 5.41797V7.5013" stroke="#21786B" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M18.4761 13.332V14.582C18.4761 16.657 16.8011 18.332 14.7261 18.332H13.4761" stroke="#21786B" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M7.6429 18.3333H5.55957C3.48457 18.3333 1.80957 16.6583 1.80957 14.5833V12.5" stroke="#21786B" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/><path d="M8.89274 5.83203V7.4987C8.89274 8.33203 8.47607 8.7487 7.64274 8.7487H5.97607C5.14274 8.7487 4.72607 8.33203 4.72607 7.4987V5.83203C4.72607 4.9987 5.14274 4.58203 5.97607 4.58203H7.64274C8.47607 4.58203 8.89274 4.9987 8.89274 5.83203ZM15.5595 5.83203V7.4987C15.5595 8.33203 15.1428 8.7487 14.3095 8.7487H12.6428C11.8095 8.7487 11.3928 8.33203 11.3928 7.4987V5.83203C11.3928 4.9987 11.8095 4.58203 12.6428 4.58203H14.3095C15.1428 4.58203 15.5595 4.9987 15.5595 5.83203ZM8.89274 12.5V14.1667C8.89274 15 8.47607 15.4167 7.64274 15.4167H5.97607C5.14274 15.4167 4.72607 15 4.72607 14.1667V12.5C4.72607 11.6667 5.14274 11.25 5.97607 11.25H7.64274C8.47607 11.25 8.89274 11.6667 8.89274 12.5ZM15.5595 12.5V14.1667C15.5595 15 15.1428 15.4167 14.3095 15.4167H12.6428C11.8095 15.4167 11.3928 15 11.3928 14.1667V12.5C11.3928 11.6667 11.8095 11.25 12.6428 11.25H14.3095C15.1428 11.25 15.5595 11.6667 15.5595 12.5Z" stroke="#21786B" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>إظهار رمز QR</button></footer>
            </article>
            <div class="qr-overlay"><div class="qr-sheet"><div class="qr-header">رمز Qr</div><div class="qr-content"><div id="qr-${phoneClean}-${index}"></div></div></div></div>
        `;
        return card;
    }
    function renderListItem(b, index) {
        const b_time = getBaghdadTime(b.booking_date);
        if (!b_time) return null;
        const div = document.createElement('div');
        div.className = 'col-md-6 col-lg-4';
        div.innerHTML = `<div class="booking-list-card" onclick="openBookingDetail(${index})"><div class="card-icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="#257262"><path d="M19 4h-1V2h-2v2H8V2H6v2H5c-1.11 0-1.99.9-1.99 2L3 20c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H5V10h14v10zM7 12h5v5H7z"/></svg></div><div class="card-info"><h6>حجز موعد اصدار البطاقة الوطنية</h6><p>${b_time.day} ${b_time.displayDate} | ${b_time.time} ${b_time.period}</p></div></div>`;
        return div;
    }
    function setupQrAndOverlay(card, b, phoneClean, index) {
        const qrDiv = document.getElementById(`qr-${phoneClean}-${index}`);
        if (qrDiv && b.uuid) new QRCode(qrDiv, { text: b.uuid, width: 250, height: 250, colorDark: "#2B2B2B", colorLight: "#FFFFFF", correctLevel: QRCode.CorrectLevel.M });
        const qrBtn = card.querySelector('.qr-btn');
        const overlay = card.querySelector('.qr-overlay');
        qrBtn.addEventListener('click', () => overlay.style.display = 'flex');
        overlay.addEventListener('click', (e) => { if (e.target === overlay) overlay.style.display = 'none'; });
    }
    async function loadLatestBooking() {
        const phone = document.getElementById('query_phone').value;
        if (!phone) { document.getElementById('status').innerHTML = 'الرجاء اختيار رقم جلسة'; return; }
        currentPhone = phone;
        const showAll = document.getElementById('show_all').checked;
        try {
            const resp = await fetch('/api/bookings/' + phone);
            const data = await resp.json();
            if (!data.success) { document.getElementById('status').innerHTML = data.error || 'فشل'; return; }
            allBookings = data.data || [];
            if (allBookings.length === 0) {
                document.getElementById('status').innerHTML = 'لا توجد حجوزات';
                document.getElementById('cards-container').innerHTML = '';
                document.getElementById('listView').style.display = 'none';
                return;
            }
            if (showAll) {
                document.getElementById('listView').style.display = 'block';
                document.getElementById('cards-container').innerHTML = '';
                const container = document.getElementById('bookingsContainer');
                container.innerHTML = '';
                allBookings.forEach((b, i) => { const item = renderListItem(b, i); if (item) container.appendChild(item); });
            } else {
                document.getElementById('listView').style.display = 'none';
                const container = document.getElementById('cards-container');
                container.innerHTML = '';
                const last = allBookings[allBookings.length-1];
                const card = renderCard(last, phone, 0);
                if (card) { container.appendChild(card); setupQrAndOverlay(card, last, phone.replace(/\\+/g,''), 0); }
            }
            document.getElementById('status').innerHTML = '';
        } catch(e) { document.getElementById('status').innerHTML = 'خطأ في الاتصال'; }
    }
    function openBookingDetail(index) {
        const b = allBookings[index];
        const container = document.getElementById('cards-container');
        container.innerHTML = '';
        const card = renderCard(b, currentPhone, index);
        if (card) { container.appendChild(card); setupQrAndOverlay(card, b, currentPhone.replace(/\\+/g,''), index); }
        document.getElementById('listView').style.display = 'none';
    }
</script>
"""
    return render_page(template, {'sessions': sessions}, scripts_str=scripts)

@app.route('/send-otp', methods=['POST'])
def send_otp():
    if 'username' not in session: return redirect(url_for('login'))
    phone = request.form.get('phone', '').strip()
    req_session = create_session_for_user(session['username'])
    try:
        req_session.post(f"{BASE_URL}/v3/api/auth/otp", data={"phone_number": phone}, headers=get_headers(), timeout=5)
        template = """<div class="row justify-content-center"><div class="col-md-5"><div class="card-dashboard p-4 mt-4"><h4 class="text-center mb-3" style="color:#1FAE8A;">\U0001F510 إدخال رمز التحقق</h4><p class="text-center text-muted">الرقم: <span dir="ltr">{{ phone }}</span></p><form action="{{ url_for('verify_otp') }}" method="POST"><input type="hidden" name="phone" value="{{ phone }}"><div class="mb-3"><input type="text" name="otp" class="form-control text-center fs-4 bg-white" required placeholder="******"></div><button type="submit" class="btn btn-gradient w-100">تأكيد</button></form></div></div></div>"""
        return render_page(template, {'phone': phone})
    except Exception as e: flash(f"خطأ: {e}", "error"); return redirect(url_for('dashboard'))

@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    if 'username' not in session: return redirect(url_for('login'))
    phone = request.form.get('phone'); otp = request.form.get('otp')
    req_session = create_session_for_user(session['username'])
    try:
        resp = req_session.post(f"{BASE_URL}/v3/api/auth/login", data={"phone_number": phone, "otp": otp}, headers=get_headers(), timeout=5)
        res = resp.json()
        if "data" in res:
            sessions = load_json(get_user_session_path(), {})
            sessions[phone] = {"token": res["data"]["token"], "payload": {}}
            save_json(get_user_session_path(), sessions)
            flash(f"\u2705 تم حفظ الجلسة بنجاح للرقم {phone}", "success")
        else: flash("\u274C فشل الدخول", "error")
    except Exception as e: flash(f"خطأ: {e}", "error")
    return redirect(url_for('dashboard'))

@app.route('/manage-data', methods=['GET', 'POST'])
def manage_data():
    if 'username' not in session: return redirect(url_for('login'))
    sessions = load_json(get_user_session_path(), {})
    phone = request.args.get('phone', '').strip()
    if request.method == 'POST':
        phone = request.form.get('phone')
        if phone not in sessions: flash("رقم الجلسة غير صالح!", "error"); return redirect(url_for('manage_data'))
        if request.form.get('action') == 'transfer_session_data':
            source_phone = request.form.get('source_phone', '').strip()
            if source_phone not in sessions:
                flash('❌ جلسة المصدر غير صالحة', 'error')
                return redirect(url_for('manage_data', phone=phone))
            if source_phone == phone:
                flash('❌ لا يمكن نقل الجلسة إلى نفسها', 'error')
                return redirect(url_for('manage_data', phone=phone))
            source_payload = sessions[source_phone].get('payload', {}) or {}
            copied = json.loads(json.dumps(source_payload, ensure_ascii=False))
            copied['citizen_phone_number'] = phone
            sessions[phone]['payload'] = copied
            for k, v in sessions[source_phone].items():
                if k not in ('token', 'payload'):
                    sessions[phone][k] = json.loads(json.dumps(v, ensure_ascii=False))
            save_json(get_user_session_path(), sessions)
            flash(f'✅ تم نقل بيانات الجلسة من {source_phone} إلى {phone} مع إبقاء توكن ورقم الهدف', 'success')
            return redirect(url_for('manage_data', phone=phone))
        payload = {
            "citizen_name": request.form.get('citizen_name'), "citizen_name_2": request.form.get('citizen_name_2'),
            "citizen_name_3": request.form.get('citizen_name_3'), "citizen_surname": request.form.get('citizen_surname'),
            "citizen_mother_name": request.form.get('citizen_mother_name'), "citizen_dob": request.form.get('citizen_dob'),
            "citizen_gender": int(request.form.get('citizen_gender') or 0), "citizen_phone_number": phone
        }
        num_fam = min(int(request.form.get('num_fam') or 0), 9)
        family = []
        for i in range(num_fam):
            fam_name = request.form.get(f"fam_name_{i}", '').strip()
            if fam_name:
                family.append({"citizen_name": fam_name, "citizen_name_2": request.form.get(f"fam_name2_{i}", '').strip(),
                               "citizen_name_3": request.form.get(f"fam_name3_{i}", '').strip(), "citizen_surname": request.form.get(f"fam_surname_{i}", '').strip(),
                               "citizen_mother_name": request.form.get(f"fam_mother_{i}", '').strip(), "citizen_dob": request.form.get(f"fam_dob_{i}", '').strip(),
                               "citizen_gender": int(request.form.get(f"fam_gender_{i}") or 0), "relationship": 6})
        sessions[phone]["payload"] = {**payload, "citizen_family": len(family), "family_members": family}
        save_json(get_user_session_path(), sessions)
        flash(f"\u2705 تم حفظ بيانات المواطن مع {len(family)} فرد", "success")
        return redirect(url_for('manage_data', phone=phone))
    payload = {}; family_members = []; current_fam_count = 0
    if phone and phone in sessions:
        payload = sessions[phone].get('payload', {})
        family_members = payload.get('family_members', [])
        current_fam_count = len(family_members)
    template = """<div class="card-dashboard p-4"><h3 class="mb-4"><i class="fa-solid fa-address-card"></i> إدارة بيانات المواطن</h3>
    <div class="mb-4"><label class="form-label fw-bold">اختر رقم الجلسة:</label><select class="form-select" onchange="if(this.value) window.location.href='?phone='+this.value"><option value="">-- اختر رقم الجلسة --</option>{% for p, data in sessions.items() %}<option value="{{ p }}" {% if p == phone %}selected{% endif %}>{{ p }} {{ ('- '+data.payload.citizen_name) if (data.payload and data.payload.citizen_name) else '' }}</option>{% endfor %}</select></div>
    {% if phone %}<div class="card-dashboard p-3 mb-4" style="border:1px dashed #1FAE8A;"><h5 class="mb-3"><i class="fa-solid fa-right-left"></i> نقل بيانات جلسة</h5><p class="text-muted">انسخ بيانات المواطن والعائلة من جلسة أخرى إلى الجلسة المختارة. رقم وتوكن الهدف لا يتغيران.</p><form method="POST" class="row g-2 align-items-end"><input type="hidden" name="phone" value="{{ phone }}"><input type="hidden" name="action" value="transfer_session_data"><div class="col-md-8"><label class="form-label fw-bold">الجلسة المصدر</label><select name="source_phone" class="form-select" required><option value="">-- اختر الجلسة المصدر --</option>{% for p, data in sessions.items() if p != phone %}<option value="{{ p }}">{{ p }} {{ ('- '+data.payload.citizen_name) if (data.payload and data.payload.citizen_name) else '' }}</option>{% endfor %}</select></div><div class="col-md-4"><button type="submit" class="btn btn-gradient w-100" onclick="return confirm('تأكيد نقل بيانات الجلسة إلى الرقم {{ phone }}؟')"><i class="fa-solid fa-copy"></i> نقل البيانات</button></div></form></div><form method="POST" id="citizenForm"><input type="hidden" name="phone" value="{{ phone }}"><h5>\U0001F464 بيانات المواطن الأساسي</h5><div class="row g-3 mb-4">
    <div class="col-md-3"><label class="form-label fw-bold">الاسم الأول *</label><input type="text" name="citizen_name" class="form-control" value="{{ payload.get('citizen_name','') }}" required></div>
    <div class="col-md-3"><label class="form-label fw-bold">اسم الأب *</label><input type="text" name="citizen_name_2" class="form-control" value="{{ payload.get('citizen_name_2','') }}" required></div>
    <div class="col-md-3"><label class="form-label fw-bold">اسم الجد *</label><input type="text" name="citizen_name_3" class="form-control" value="{{ payload.get('citizen_name_3','') }}" required></div>
    <div class="col-md-3"><label class="form-label fw-bold">اللقب *</label><input type="text" name="citizen_surname" class="form-control" value="{{ payload.get('citizen_surname','') }}" required></div>
    <div class="col-md-4"><label class="form-label fw-bold">اسم الأم *</label><input type="text" name="citizen_mother_name" class="form-control" value="{{ payload.get('citizen_mother_name','') }}" required></div>
    <div class="col-md-4"><label class="form-label fw-bold">تاريخ الميلاد *</label><input type="date" name="citizen_dob" class="form-control" value="{{ payload.get('citizen_dob','') }}" required></div>
    <div class="col-md-4"><label class="form-label fw-bold">الجنس</label><select name="citizen_gender" class="form-select"><option value="0" {% if payload.get('citizen_gender')==0 %}selected{% endif %}>ذكر</option><option value="1" {% if payload.get('citizen_gender')==1 %}selected{% endif %}>أنثى</option></select></div></div>
    <h5>\U0001F465 أفراد العائلة <small>(الحد الأقصى 9)</small></h5><div class="mb-3 col-md-4"><label class="form-label fw-bold">عدد أفراد العائلة:</label><select name="num_fam" id="num_fam" class="form-select" onchange="toggleFamilyFields()"><option value="0" {% if current_fam_count==0 %}selected{% endif %}>بدون أفراد</option>{% for n in range(1,10) %}<option value="{{ n }}" {% if current_fam_count==n %}selected{% endif %}>{{ n }} أفراد</option>{% endfor %}</select></div>
    <div id="family_members_container">{% for i in range(9) %}<div class="family-block border p-3 rounded mb-3" id="fam_block_{{ i }}" style="display:{% if i < current_fam_count %}block{% else %}none{% endif %};"><h6>\U0001F4CC الفرد التابع رقم ({{ i+1 }})</h6><div class="row g-3">
    <div class="col-md-3"><label>الاسم الأول</label><input type="text" name="fam_name_{{ i }}" class="form-control" value="{{ family_members[i].get('citizen_name','') if i < current_fam_count else '' }}"></div>
    <div class="col-md-3"><label>اسم الأب</label><input type="text" name="fam_name2_{{ i }}" class="form-control" value="{{ family_members[i].get('citizen_name_2','') if i < current_fam_count else '' }}"></div>
    <div class="col-md-3"><label>اسم الجد</label><input type="text" name="fam_name3_{{ i }}" class="form-control" value="{{ family_members[i].get('citizen_name_3','') if i < current_fam_count else '' }}"></div>
    <div class="col-md-3"><label>اللقب</label><input type="text" name="fam_surname_{{ i }}" class="form-control" value="{{ family_members[i].get('citizen_surname','') if i < current_fam_count else '' }}"></div>
    <div class="col-md-4"><label>اسم الأم</label><input type="text" name="fam_mother_{{ i }}" class="form-control" value="{{ family_members[i].get('citizen_mother_name','') if i < current_fam_count else '' }}"></div>
    <div class="col-md-4"><label>تاريخ الميلاد</label><input type="date" name="fam_dob_{{ i }}" class="form-control" value="{{ family_members[i].get('citizen_dob','') if i < current_fam_count else '' }}"></div>
    <div class="col-md-4"><label>الجنس</label><select name="fam_gender_{{ i }}" class="form-select"><option value="0" {% if i < current_fam_count and family_members[i].get('citizen_gender')==0 %}selected{% endif %}>ذكر</option><option value="1" {% if i < current_fam_count and family_members[i].get('citizen_gender')==1 %}selected{% endif %}>أنثى</option></select></div></div></div>{% endfor %}</div>
    <div class="mt-4 d-flex gap-3"><button type="submit" class="btn btn-gradient px-5"><i class="fa-solid fa-floppy-disk"></i> حفظ البيانات</button></div></form>{% endif %}</div>"""
    scripts = """<script>function toggleFamilyFields(){var num=parseInt(document.getElementById('num_fam').value);for(var i=0;i<9;i++){var block=document.getElementById('fam_block_'+i);if(block){if(i<num){block.style.display='block';}else{block.style.display='none';block.querySelectorAll('input').forEach(inp=>inp.value='');}}}}</script>"""
    return render_page(template, {'sessions':sessions,'phone':phone,'payload':payload,'current_fam_count':current_fam_count,'family_members':family_members}, scripts_str=scripts)

@app.route('/edit-citizen/<phone>', methods=['GET', 'POST'])
def edit_citizen(phone):
    return redirect(url_for('manage_data', phone=phone))

@app.route('/enter-data/<phone>', methods=['GET', 'POST'])
def enter_citizen_data(phone):
    return redirect(url_for('manage_data', phone=phone))

@app.route('/delete/<phone>')
def delete_account(phone):
    if 'username' not in session: return redirect(url_for('login'))
    sessions = load_json(get_user_session_path(), {})
    if phone in sessions: del sessions[phone]; save_json(get_user_session_path(), sessions); flash("\U0001F5D1\uFE0F تم حذف الحساب.","success")
    return redirect(url_for('dashboard'))

@app.route('/upload-sessions', methods=['GET', 'POST'])
def upload_sessions():
    if 'username' not in session: return redirect(url_for('login'))
    def clean_phone(raw):
        s = str(raw).strip().replace(' ', '').replace('+', '')
        if s.startswith('00964'): s = '0' + s[5:]
        elif s.startswith('964'): s = '0' + s[3:]
        return s
    if request.method == 'POST':
        if 'file' not in request.files: flash("\u274C لم يتم اختيار ملف!", "error"); return redirect(request.url)
        file = request.files['file']
        if file.filename == '' or not file.filename.endswith('.json'): flash("\u274C ملف غير صالح", "error"); return redirect(request.url)
        try:
            content = file.read().decode('utf-8')
            new_sessions = json.loads(content)
        except: flash("\u274C فشل قراءة الملف", "error"); return redirect(request.url)
        if not isinstance(new_sessions, dict): flash("\u274C الملف لا يحتوي على قاموس", "error"); return redirect(request.url)
        current_sessions = load_json(get_user_session_path(), {})
        added, skipped = 0, 0
        for raw_phone, data in new_sessions.items():
            if not isinstance(data, dict) or 'token' not in data: continue
            phone = clean_phone(raw_phone)
            if phone in current_sessions: skipped += 1
            else: current_sessions[phone] = {"token": data['token'], "payload": data.get('payload', {})}; added += 1
        save_json(get_user_session_path(), current_sessions)
        flash(f"\u2705 تم إضافة {added} جلسة، وتجاهل {skipped}", "success")
        return redirect(url_for('dashboard'))
    template = """<div class="card-dashboard p-4"><h4 class="mb-4"><i class="fa-solid fa-upload"></i> رفع ملف الجلسات</h4><div class="alert alert-info">اختر ملف JSON يحتوي على الجلسات.</div><form method="POST" enctype="multipart/form-data"><div class="mb-3"><input type="file" name="file" class="form-control" accept=".json" required></div><button type="submit" class="btn btn-gradient">رفع ودمج</button></form></div>"""
    return render_page(template)

@app.route('/support', methods=['GET', 'POST'])
def support_page():
    if 'username' not in session: return redirect(url_for('login'))
    if request.method == 'POST':
        msg = request.form.get('message', '').strip()
        if msg:
            messages = load_json(MESSAGES_PATH, [])
            messages.append({"id": secrets.token_hex(8),"from": session['username'],"message": msg,"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"replies": [],"status": "open"})
            save_json(MESSAGES_PATH, messages)
            flash("\u2705 تم إرسال رسالتك", "success")
        return redirect(url_for('support_page'))
    messages = load_json(MESSAGES_PATH, [])
    my_msgs = [m for m in messages if m.get('from') == session['username']]
    template = """<div class="row"><div class="col-md-8 mx-auto"><div class="card-dashboard p-4"><h4><i class="fa-solid fa-headset"></i> تواصل مع المطور</h4><form method="POST" class="mb-4"><textarea name="message" class="form-control mb-2" rows="3" placeholder="اكتب رسالتك..." required></textarea><button type="submit" class="btn btn-gradient">إرسال</button></form><h5>رسائلك السابقة:</h5>{% for m in my_msgs %}<div class="border rounded p-3 mb-2"><strong>أنت:</strong> {{ m.message }}<br><small class="text-muted">{{ m.time }}</small>{% if m.replies %}{% for r in m.replies %}<div class="bg-light p-2 rounded mt-2"><strong style="color:#1FAE8A;">المطور:</strong> {{ r.message }}<br><small class="text-muted">{{ r.time }}</small></div>{% endfor %}{% endif %}</div>{% else %}<p class="text-muted">لا توجد رسائل</p>{% endfor %}</div></div></div>"""
    return render_page(template, {'my_msgs': my_msgs})

@app.route('/admin/messages', methods=['GET', 'POST'])
def admin_messages():
    if session.get('role') != 'admin': return "غير مصرح", 403
    messages = load_json(MESSAGES_PATH, [])
    if request.method == 'POST':
        msg_id = request.form.get('msg_id'); reply_text = request.form.get('reply', '').strip(); close = request.form.get('close')
        for m in messages:
            if m['id'] == msg_id:
                if reply_text: m['replies'].append({"message": reply_text, "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
                if close: m['status'] = 'closed'
                save_json(MESSAGES_PATH, messages); flash("\u2705 تم", "success"); break
        return redirect(url_for('admin_messages'))
    template = """<div class="card-dashboard p-4"><h4><i class="fa-solid fa-envelope"></i> رسائل المستخدمين</h4>{% for m in messages|reverse %}<div class="border rounded p-3 mb-3"><strong>من:</strong> {{ m.from }} | <small>{{ m.time }}</small> | <span class="badge {{ 'bg-success' if m.status=='closed' else 'bg-warning' }}">{{ m.status }}</span><p class="mt-2">{{ m.message }}</p>{% if m.replies %}{% for r in m.replies %}<div class="bg-info bg-opacity-10 p-2 rounded mb-1"><strong style="color:#1FAE8A;">رد:</strong> {{ r.message }}<br><small>{{ r.time }}</small></div>{% endfor %}{% endif %}<form method="POST" class="mt-2"><input type="hidden" name="msg_id" value="{{ m.id }}"><input type="text" name="reply" class="form-control mb-1" placeholder="رد..."><div class="d-flex gap-2"><button type="submit" class="btn btn-sm btn-gradient">رد</button><button type="submit" name="close" value="1" class="btn btn-sm btn-outline-secondary">إغلاق</button></div></form></div>{% else %}<p class="text-muted">لا توجد</p>{% endfor %}</div>"""
    return render_page(template, {'messages': messages})

@app.route('/admin/announcement', methods=['GET', 'POST'])
def admin_announcement():
    if session.get('role') != 'admin': return "غير مصرح", 403
    ann_data = load_json(ANNOUNCEMENTS_PATH, {"active": None})
    if isinstance(ann_data, list): ann_data = {"active": None}; save_json(ANNOUNCEMENTS_PATH, ann_data)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'send':
            text = request.form.get('announcement_text', '').strip()
            ann_data['active'] = text if text else None; save_json(ANNOUNCEMENTS_PATH, ann_data)
            flash("\u2705 تم", "success")
        elif action == 'delete': ann_data['active'] = None; save_json(ANNOUNCEMENTS_PATH, ann_data); flash("\u2705 حذف", "success")
        return redirect(url_for('admin_announcement'))
    template = """<div class="card-dashboard p-4"><h4><i class="fa-solid fa-bullhorn"></i> الإشعارات</h4><form method="POST"><input type="hidden" name="action" value="send"><textarea name="announcement_text" class="form-control mb-3" rows="3">{% if announcement_active %}{{ announcement_active }}{% endif %}</textarea><button type="submit" class="btn btn-gradient">تحديث</button></form>{% if announcement_active %}<form method="POST" class="mt-2"><input type="hidden" name="action" value="delete"><button type="submit" class="btn btn-danger">حذف</button></form>{% endif %}</div>"""
    return render_page(template, {'announcement_active': ann_data.get('active') if isinstance(ann_data, dict) else None})

@app.route('/proxy-settings', methods=['GET', 'POST'])
def proxy_settings():
    if session.get('role') != 'admin':
        return "غير مصرح", 403
    proxies_db = load_json(PROXIES_DB_PATH, {})
    db = load_json(DB_PATH, {})
    # إظهار الأدمن ضمن قائمة البروكسي حتى يمكن تعيين بروكسي خاص به
    users = ['admin'] + [u for u in db if u != 'admin']
    selected_user = request.values.get('username', '').strip()
    if selected_user not in users:
        selected_user = users[0] if users else ''
    if request.method == 'POST':
        action = request.form.get('action')
        selected_user = request.form.get('username', '').strip()
        if selected_user not in users:
            flash('❌ اختر مستخدماً صحيحاً', 'error')
            return redirect(url_for('proxy_settings'))
        if action == 'save':
            proxy_url = request.form.get('proxy_url', '').strip()
            enabled = request.form.get('enabled') == 'on'
            proxies_db[selected_user] = {'proxy_url': proxy_url, 'enabled': enabled, 'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            save_json(PROXIES_DB_PATH, proxies_db)
            label = 'الأدمن' if selected_user == 'admin' else f'المستخدم {selected_user}'
            flash(f'✅ تم حفظ بروكسي {label}', 'success')
        elif action == 'test':
            proxy_url = request.form.get('proxy_url', '').strip()
            if not proxy_url:
                flash('❌ أدخل الرابط', 'error')
            else:
                try:
                    ts = requests.Session(); ts.proxies.update({'http': proxy_url, 'https': proxy_url})
                    resp = ts.get('http://httpbin.org/ip', timeout=2)
                    flash(f"✅ يعمل! IP: {resp.json().get('origin','')}", 'success')
                except Exception as e:
                    flash(f'❌ فشل: {str(e)}', 'error')
        return redirect(url_for('proxy_settings', username=selected_user))
    current_proxy = proxies_db.get(selected_user, {'proxy_url': '', 'enabled': False})
    template = "<div class='row'><div class='col-md-9 mx-auto'><div class='card-dashboard p-4'><h4><i class='fa-solid fa-shield-halved'></i> إدارة بروكسي المستخدمين</h4><p class='text-muted'>هذه الصفحة للأدمن فقط. يمكنك تعيين بروكسي للأدمن أو لأي مستخدم.</p><form method='GET' class='mb-4'><label class='form-label fw-bold'>👤 المستخدم</label><select name='username' class='form-select' onchange='this.form.submit()'><option value=''>-- اختر المستخدم --</option>{% for u in users %}<option value='{{ u }}' {% if u == selected_user %}selected{% endif %}>{% if u == 'admin' %}👑 الأدمن{% else %}{{ u }}{% if db[u].get('role') == 'assistant' %} - مساعد أدمن{% endif %}{% endif %}</option>{% endfor %}</select></form>{% if selected_user %}<form method='POST'><input type='hidden' name='action' value='save'><input type='hidden' name='username' value='{{ selected_user }}'><label class='form-label fw-bold'>🌐 Proxy</label><input type='text' name='proxy_url' class='form-control mb-3' value='{{ current_proxy.get('proxy_url','') }}' placeholder='http://user:pass@host:port' dir='ltr'><div class='form-check form-switch mb-4'><input class='form-check-input' type='checkbox' name='enabled' id='proxyEnabled' {% if current_proxy.get('enabled') %}checked{% endif %}><label class='form-check-label' for='proxyEnabled'>تفعيل البروكسي لهذا المستخدم</label></div><div class='d-flex gap-2'><button type='submit' class='btn btn-gradient'>حفظ</button><button type='button' class='btn btn-outline-primary' onclick='testProxy()'>اختبار</button></div></form>{% endif %}</div></div></div>"
    scripts = "<script>function testProxy(){var url=document.querySelector('input[name=\"proxy_url\"]').value;if(!url){alert('أدخل الرابط');return;}var f=document.createElement('form');f.method='POST';f.style.display='none';[['action','test'],['proxy_url',url],['username',{{ selected_user|tojson }}]].forEach(function(x){var i=document.createElement('input');i.name=x[0];i.value=x[1];f.appendChild(i);});document.body.appendChild(f);f.submit();}</script>"
    return render_page(template, {'current_proxy': current_proxy, 'users': users, 'selected_user': selected_user, 'db': db}, scripts_str=scripts)

# ========== API Routes ==========
@app.route('/api-get-days/<phone>/<office_id>')
def api_get_days(phone, office_id):
    sessions = load_json(get_user_session_path(), {})
    if phone not in sessions or office_id not in OFFICES: return jsonify({"success":False,"days":[]})
    headers = get_headers(sessions[phone]['token'])
    req_session = create_session_for_user(session['username'])
    try:
        resp = req_session.get(f"{BASE_URL}/booking/api/available_days", params={"office_uuid":OFFICES[office_id]["uuid"]}, headers=headers, timeout=2)
        items = resp.json().get("data",[])
        if isinstance(items,dict): items = items.get("days",[])
        days = [d.get("day") for d in items if isinstance(d,dict) and d.get("available")]
        return jsonify({"success":True,"days":[d for d in days if d]})
    except: return jsonify({"success":False,"days":[]})

@app.route('/api-get-slots/<phone>/<office_id>')
def api_get_slots_route(phone, office_id):
    day = request.args.get('day')
    sessions = load_json(get_user_session_path(), {})
    if phone not in sessions or office_id not in OFFICES or not day: return jsonify({"success":False,"slots":{}})
    headers = get_headers(sessions[phone]['token'])
    req_session = create_session_for_user(session['username'])
    try:
        resp = req_session.get(f"{BASE_URL}/booking/api/slots", params={"office_uuid":OFFICES[office_id]["uuid"],"date":day}, headers=headers, timeout=2)
        items = resp.json().get("data",[])
        if isinstance(items,dict): items = items.get("slots",[])
        slots = [s for s in items if isinstance(s,dict) and s.get("status")=="available" and int(s.get("available_capacity",0)or 0)>0]
        slots_dict = {}
        for idx,s in enumerate(slots,start=1): slots_dict[str(idx)] = {"time":s.get("start_time","")[11:16] if s.get("start_time") else "","cap":s.get("available_capacity",0),"full_time":s.get("start_time")}
        return jsonify({"success":True,"slots":slots_dict})
    except Exception as e: return jsonify({"success":False,"slots":{},"error":str(e)})

@app.route('/api/bookings/<phone>')
def api_bookings(phone):
    if 'username' not in session: return jsonify({"success":False,"error":"Unauthorized"})
    sessions = load_json(get_user_session_path(), {})
    if phone not in sessions: return jsonify({"success":False,"error":"Session not found"})
    token = sessions[phone].get('token')
    if not token: return jsonify({"success":False,"error":"No token"})
    headers = get_headers(token)
    req_session = create_session_for_user(session['username'])
    try:
        resp = req_session.get(f"{BASE_URL}/booking/api/booking/list", headers=headers, timeout=2)
        return jsonify({"success":True,"data":resp.json().get("data",[])})
    except Exception as e: return jsonify({"success":False,"error":str(e)})

@app.route('/api-submit-booking', methods=['POST'])
def api_submit_booking():
    if 'username' not in session: return jsonify({"success":False,"msg":"انتهت صلاحية الجلسة"})
    data = request.json or {}
    phone = data.get('phone')
    office_id = data.get('office_id')
    slot_idx = str(data.get('slot_idx') or "0")
    day = data.get('day')
    full_time = data.get('full_time')
    sessions = load_json(get_user_session_path(), {})
    if phone not in sessions or office_id not in OFFICES: return jsonify({"success":False,"msg":"بيانات خاطئة"})
    vip_list = load_json(VIP_OFFICES_PATH, [])
    office_vip = office_id in vip_list
    if office_vip:
        db = load_json(DB_PATH, {})
        user_whitelist = db.get(session['username'], {}).get('vip_offices_whitelist', [])
        if office_id not in user_whitelist:
            return jsonify({"success":False,"msg":"\u26D4 هذه الدائرة VIP مقفولة. راسل المطور لفتحها."})
    user_data = sessions[phone]
    headers = get_headers(user_data['token'])
    req_session = create_session_for_user(session['username'])
    try:
        if not full_time:
            resp_slots = req_session.get(f"{BASE_URL}/booking/api/slots", params={"office_uuid":OFFICES[office_id]["uuid"],"date":day}, headers=headers, timeout=2)
            items = resp_slots.json().get("data",[])
            if isinstance(items,dict): items = items.get("slots",[])
            valid_slots = [s for s in items if isinstance(s,dict) and s.get("status")=="available" and int(s.get("available_capacity",0)or 0)>0]
            slots_dict = {str(idx):s for idx,s in enumerate(valid_slots,start=1)}
            if slot_idx not in slots_dict: return jsonify({"success":False,"msg":"الوقت المختار غير متاح"})
            chosen_time = slots_dict[slot_idx].get('start_time')
        else: chosen_time = full_time
        payload = user_data.get('payload',{})
        booking_payload = {
            "office_uuid": OFFICES[office_id]["uuid"], "country":"العراق",
            "city": PROVINCES_MAP.get(OFFICES[office_id]["province"],"بغداد"), "office": OFFICES[office_id]["name"],
            "booking_date": chosen_time, "citizen_name": payload.get("citizen_name",""),
            "citizen_name_2": payload.get("citizen_name_2",""), "citizen_name_3": payload.get("citizen_name_3",""),
            "citizen_surname": payload.get("citizen_surname",""), "citizen_phone_number": phone,
            "citizen_dob": payload.get("citizen_dob",""), "citizen_gender": payload.get("citizen_gender","0"),
            "citizen_mother_name": payload.get("citizen_mother_name",""),
            "citizen_family": str(len(payload.get('family_members',[]))+1),
            "family_members": payload.get('family_members',[])
        }
        response = req_session.post(f"{BASE_URL}/booking/api/booking", json=booking_payload, headers=headers, timeout=2)
        res_json = response.json()
        msg = res_json.get("message","تم الرد")
        if response.status_code==200 or any(k in msg for k in ["حديث مثبت","مسبق","نجاح"]):
            db = load_json(DB_PATH,{})
            if session['username'] in db: db[session['username']]["stats"]=db[session['username']].get("stats",0)+1; save_json(DB_PATH,db)
            records = load_json(BOOKING_RECORDS_PATH,[])
            records.insert(0,{"username":session['username'],"phone":phone,"office_name":OFFICES[office_id]["name"],"booking_date":chosen_time,"timestamp":datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            save_json(BOOKING_RECORDS_PATH,records[:1000])
            log_activity(session['username'],"\u2705 حجز ناجح",f"الرقم {phone}")
            return jsonify({"success":True,"msg":f"\u2705 {msg}"})
        else: return jsonify({"success":False,"msg":f"\u274C فشل: {msg}"})
    except Exception as e: return jsonify({"success":False,"msg":str(e)})

# ========== لوحة الإدارة ==========
@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if session.get('role')!='admin': return "غير مصرح",403
    db = load_json(DB_PATH,{})
    config = load_json(CONFIG_PATH,{})
    logs = load_json(LOGS_PATH,[])
    booking_records = load_json(BOOKING_RECORDS_PATH,[])
    messages = load_json(MESSAGES_PATH, [])
    open_msgs_count = len([m for m in messages if m.get('status') == 'open'])
    vip_offices_list = load_json(VIP_OFFICES_PATH, [])
    user_sessions_counts = {}
    for username in db:
        if username!='admin':
            session_file = os.path.join(BASE_DIR,f"sessions_{username}.json")
            sessions_data = load_json(session_file,{})
            user_sessions_counts[username] = len(sessions_data)
    if request.method=='POST':
        action = request.form.get('action')
        if action=='update_token': config["firebase_token"]=request.form.get('firebase_token','').strip(); save_json(CONFIG_PATH,config); flash("\u2705 تم تحديث توكن Firebase!","success")
        elif action=='add_user':
            u=request.form.get('username','').strip(); p=request.form.get('password','').strip()
            if u in db: flash("\u274C المستخدم موجود!","error")
            else:
                role = 'assistant' if request.form.get('role') == 'assistant' else 'user'
                db[u]={"password":p,"role":role,"assistant":role=='assistant',"banned":False,"stats":0,"device_fingerprint":None,"device_token":None,"last_login":None,"vip_offices_whitelist":[]}
                save_json(DB_PATH,db); flash(f"\u2705 تم إنشاء حساب {u}","success")
        elif action=='set_assistant':
            target = request.form.get('username','').strip()
            make_assistant = request.form.get('assistant') == '1'
            if target in db and target != 'admin':
                db[target]['role'] = 'assistant' if make_assistant else 'user'
                db[target]['assistant'] = make_assistant
                save_json(DB_PATH, db)
                flash(('👤 تم رفع المستخدم كمساعد أدمن' if make_assistant else '↩️ تم إرجاع المستخدم كمستخدم عادي'), 'success')
            else:
                flash('❌ المستخدم غير صالح', 'error')
        elif action=='clear_logs': save_json(LOGS_PATH,[]); flash("\U0001F9F9 تم مسح السجل","success")
        elif action=='clear_bookings': save_json(BOOKING_RECORDS_PATH,[]); flash("\U0001F9F9 تم مسح سجل الحجوزات","success")
        elif action=='send_private':
            to_user = request.form.get('to_user','').strip(); text = request.form.get('private_text','').strip()
            if to_user and text and to_user in db:
                pms = load_json(PRIVATE_MESSAGES_PATH, []); pms.append({"id": secrets.token_hex(10),"to_user": to_user,"message": text,"time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),"dismissed": False})
                save_json(PRIVATE_MESSAGES_PATH, pms); flash(f"\u2705 تم إرسال رسالة خاصة إلى {to_user}","success")
            else: flash("\u274C الرجاء اختيار مستخدم صحيح وكتابة النص","error")
        elif action=='bulk_action':
            selected = request.form.getlist('selected_users'); bulk_action = request.form.get('bulk_action')
            if selected and bulk_action:
                if bulk_action == 'ban':
                    for u in selected:
                        if u in db and u != 'admin': db[u]['banned'] = True
                    flash(f"\u2705 تم حظر {len(selected)} مستخدم","success")
                elif bulk_action == 'unban':
                    for u in selected:
                        if u in db: db[u]['banned'] = False
                    flash(f"\u2705 تم فك حظر {len(selected)} مستخدم","success")
                elif bulk_action == 'delete':
                    for u in selected:
                        if u in db and u != 'admin':
                            del db[u]; session_file = os.path.join(BASE_DIR, f"sessions_{u}.json")
                            if os.path.exists(session_file): os.remove(session_file)
                    flash(f"\u2705 تم حذف {len(selected)} مستخدم نهائياً","success")
                save_json(DB_PATH, db)
            else: flash("\u274C اختر مستخدمين وإجراء","error")
        elif action=='update_vip_offices':
            selected_offices = request.form.getlist('vip_offices')
            save_json(VIP_OFFICES_PATH, selected_offices)
            flash(f"\u2705 تم تحديث قائمة المكاتب المميزة ({len(selected_offices)} مكتب)","success")
        return redirect(url_for('admin_panel'))
    provinces_offices = {}
    for key, val in OFFICES.items():
        prov = val['province']
        if prov not in provinces_offices: provinces_offices[prov] = []
        provinces_offices[prov].append((key, val['name']))
    template = """
    <div class="row">
        <div class="col-md-4 mb-4">
            <div class="card-dashboard p-4 mb-4"><h5><i class="fa-solid fa-key text-warning"></i> حماية النظام</h5><form method="POST"><input type="hidden" name="action" value="update_token"><textarea name="firebase_token" class="form-control font-monospace" rows="4">{{ config.get('firebase_token') }}</textarea><button type="submit" class="btn btn-warning w-100 fw-bold">تحديث المفتاح</button></form></div>
            <div class="card-dashboard p-4"><h5><i class="fa-solid fa-user-plus text-primary"></i> إدارة المستخدمين</h5><form method="POST"><input type="hidden" name="action" value="add_user"><select name="role" class="form-select mb-2"><option value="user">مستخدم عادي</option><option value="assistant">مساعد أدمن</option></select><input type="text" name="username" class="form-control mb-2" placeholder="اسم المستخدم" required><input type="password" name="password" class="form-control mb-3" placeholder="كلمة المرور" required><button type="submit" class="btn btn-gradient w-100 mb-3">إنشاء الحساب</button></form><a href="{{ url_for('admin_messages') }}" class="btn btn-outline-warning w-100 mb-2"><i class="fa-solid fa-envelope"></i> رسائل المستخدمين <span class="badge bg-danger">{{ open_msgs_count }}</span></a><a href="{{ url_for('admin_announcement') }}" class="btn btn-outline-info w-100"><i class="fa-solid fa-bullhorn"></i> الإشعارات العامة</a></div>
            <div class="card-dashboard p-4 mt-3"><h5><i class="fa-solid fa-star text-warning"></i> المكاتب المميزة (VIP)</h5><form method="POST"><input type="hidden" name="action" value="update_vip_offices">{% for prov, offices_list in provinces_offices.items() %}<div class="mb-3"><div class="d-flex justify-content-between align-items-center"><strong>{{ PROVINCES_MAP.get(prov, prov) }}</strong><button type="button" class="btn btn-sm btn-outline-secondary" onclick="selectAllProvince('{{ prov }}')">تحديد الكل</button></div>{% for okey, oname in offices_list %}<div class="form-check"><input class="form-check-input vip-checkbox" type="checkbox" name="vip_offices" value="{{ okey }}" {% if okey in vip_offices_list %}checked{% endif %} data-province="{{ prov }}"><label>{{ oname }}</label></div>{% endfor %}</div>{% endfor %}<div class="d-flex gap-2 mb-2"><button type="button" class="btn btn-sm btn-outline-primary" onclick="selectAllVip(true)">تحديد الكل</button><button type="button" class="btn btn-sm btn-outline-danger" onclick="selectAllVip(false)">إلغاء الكل</button></div><button type="submit" class="btn btn-gradient w-100">حفظ القائمة</button></form></div>
            <div class="card-dashboard p-4 mt-3"><h5><i class="fa-solid fa-message"></i> رسالة خاصة لمستخدم</h5><form method="POST"><input type="hidden" name="action" value="send_private"><select name="to_user" class="form-select mb-2" required><option value="">-- اختر المستخدم --</option>{% for u in db %}{% if u != 'admin' %}<option value="{{ u }}">{{ u }}</option>{% endif %}{% endfor %}</select><textarea name="private_text" class="form-control" rows="2" placeholder="نص الرسالة"></textarea><button type="submit" class="btn btn-warning w-100"><i class="fa-solid fa-paper-plane"></i> إرسال</button></form></div>
            </form></div>

    <div class="card-dashboard p-4 mt-3">
        <h5><i class="fa-solid fa-lock"></i> تغيير كلمة مرور الأدمن</h5>
        <form method="POST" action="/admin/change-password">
            <div class="mb-2">
                <input type="password" name="new_password" class="form-control" placeholder="كلمة المرور الجديدة" required>
            </div>
            <button type="submit" class="btn btn-warning w-100">تغيير</button>
        </form>
    </div>

</div>
<div class="col-md-8">
            <div class="card-dashboard p-4 mb-4">
                <div class="d-flex justify-content-between align-items-center mb-3"><h5><i class="fa-solid fa-users-gear"></i> إدارة المستخدمين المتقدمة</h5><button class="btn btn-sm btn-outline-secondary" onclick="toggleAll(this)">تحديد الكل</button></div>
                <form method="POST" id="bulkForm"><input type="hidden" name="action" value="bulk_action"><div class="mb-3 d-flex gap-2"><select name="bulk_action" class="form-select" style="width:200px;"><option value="">-- إجراء جماعي --</option><option value="ban">حظر المحددين</option><option value="unban">فك حظر المحددين</option><option value="delete">حذف المحددين نهائياً</option></select><button type="submit" class="btn btn-danger" onclick="return confirm('تأكيد الإجراء الجماعي؟')">تنفيذ</button></div>
                <div class="table-responsive" style="max-height:400px;overflow-y:auto;"><table class="table table-sm text-center align-middle"><thead class="table-light sticky-top"><tr><th><input type="checkbox" id="selectAll" onchange="toggleAllCheckboxes(this)"></th><th>المستخدم</th><th>آخر دخول</th><th>جلساته</th><th>حجوزات</th><th>مكاتب VIP</th><th>حالة</th><th>إجراءات</th></tr></thead><tbody>{% for u,data in db.items() %}{% if u!='admin' %}<tr><td><input type="checkbox" name="selected_users" value="{{ u }}" class="user-checkbox"></td><td><strong>{{ u }}</strong></td><td><small>{{ data.get('last_login','لا يوجد') }}</small></td><td><span class="badge" style="background:#0ea5e9;color:#fff;">{{ user_sessions_counts.get(u,0) }}</span></td><td><span class="badge" style="background:#10b981;color:#fff;">{{ data.get('stats',0) }}</span></td><td>{% if data.get('vip_offices_whitelist') %}<span class="badge bg-info text-dark">{{ data.vip_offices_whitelist|length }} مكتب</span>{% else %}<span class="badge bg-secondary">0</span>{% endif %}</td><td><span class="badge {{ 'bg-danger' if data.banned else 'bg-success' }} text-white">{{ 'محظور' if data.banned else 'نشط' }}</span></td><td style="white-space:nowrap;"><a href="#" class="btn btn-sm btn-outline-info py-0" onclick="showUserDetails('{{ u }}')"><i class="fa-solid fa-info-circle"></i></a><a href="{{ url_for('admin_delete_user',name=u) }}" class="btn btn-sm btn-outline-danger py-0" onclick="return confirm('حذف نهائي؟')"><i class="fa-solid fa-trash"></i></a><a href="{{ url_for('toggle_ban',name=u) }}" class="btn btn-sm {{ 'btn-outline-success' if data.banned else 'btn-danger' }} py-0">{{ 'فك' if data.banned else 'حظر' }}</a><a href="{{ url_for('admin_reset_device',name=u) }}" class="btn btn-sm btn-outline-warning py-0">\U0001F501</a><button type="button" class="btn btn-sm btn-outline-info py-0" onclick="openVipModal('{{ u }}')"><i class="fa-solid fa-building-columns"></i></button></td></tr>{% endif %}{% endfor %}</tbody></table></div></form>
            </div>
        </div>
    </div>
    <div class="modal fade" id="vipModal" tabindex="-1"><div class="modal-dialog modal-lg"><div class="modal-content"><div class="modal-header"><h5>إدارة المكاتب المميزة للمستخدم</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body" id="vipModalBody">جاري التحميل...</div></div></div></div>
    <div class="modal fade" id="userDetailsModal" tabindex="-1"><div class="modal-dialog modal-lg"><div class="modal-content"><div class="modal-header"><h5>تفاصيل المستخدم</h5><button type="button" class="btn-close" data-bs-dismiss="modal"></button></div><div class="modal-body" id="userDetailsContent">جاري التحميل...</div></div></div></div>
    <div class="card-dashboard p-4 mb-4"><h5><i class="fa-solid fa-user-shield"></i> إدارة مساعد الأدمن</h5><p class="text-muted">رفع المستخدم كمساعد يجعل لوحته مقتصرة على تغيير التوكن فقط.</p><form method="POST" class="row g-2 align-items-end"><input type="hidden" name="action" value="set_assistant"><div class="col-md-6"><label class="form-label">المستخدم</label><select name="username" class="form-select">{% for u, d in db.items() if u != 'admin' %}<option value="{{ u }}">{{ u }}{% if d.get('role') == 'assistant' %} - مساعد حالياً{% endif %}</option>{% endfor %}</select></div><div class="col-md-3"><label class="form-label">الحالة</label><select name="assistant" class="form-select"><option value="1">رفع كمساعد أدمن</option><option value="0">إرجاع كمستخدم</option></select></div><div class="col-md-3"><button class="btn btn-gradient w-100" type="submit">حفظ</button></div></form></div>
    <div class="row mt-4"><div class="col-md-12"><div class="card-dashboard p-4 mb-4"><h5><i class="fa-solid fa-list-check text-success"></i> سجل الحجوزات</h5><form method="POST" class="d-inline"><input type="hidden" name="action" value="clear_bookings"><button type="submit" class="btn btn-sm btn-outline-danger float-start">مسح</button></form><div style="height:250px;overflow-y:auto;"><table class="table table-striped" style="font-size:0.8rem;"><thead><tr><th>التوقيت</th><th>المستخدم</th><th>الجلسة</th><th>الدائرة</th></tr></thead><tbody>{% for r in booking_records[:50] %}<tr><td>{{ r.timestamp }}</td><td>{{ r.username }}</td><td dir="ltr">{{ r.phone }}</td><td>{{ r.office_name }}</td></tr>{% else %}<tr><td colspan="4" class="text-center text-muted">لا توجد حجوزات</td></tr>{% endfor %}</tbody></table></div></div>
    <div class="card-dashboard p-4"><div class="d-flex justify-content-between align-items-center mb-3"><h5><i class="fa-solid fa-eye text-danger"></i> سجل المراقبة</h5><form method="POST"><input type="hidden" name="action" value="clear_logs"><button type="submit" class="btn btn-sm btn-outline-danger">مسح</button></form></div><div style="height:300px;overflow-y:auto;"><table class="table table-striped table-hover" style="font-size:0.9rem;"><thead class="table-light sticky-top"><tr><th>الوقت</th><th>المستخدم</th><th>الحدث</th><th>التفاصيل</th></tr></thead><tbody>{% for log in logs %}<tr class="{% if 'مخالفة' in log.action %}table-danger{% elif 'ناجح' in log.action %}table-success{% endif %}"><td dir="ltr" class="text-end text-muted">{{ log.time }}</td><td><strong>{{ log.user }}</strong></td><td>{{ log.action }}</td><td>{{ log.details }}</td></tr>{% else %}<tr><td colspan="4" class="text-center text-muted">لا توجد أحداث.</td></tr>{% endfor %}</tbody></table></div></div></div></div>
    """
    scripts = """
    <script>
        function toggleAllCheckboxes(source){var cbs=document.querySelectorAll('.user-checkbox');for(var cb of cbs)cb.checked=source.checked;}
        function toggleAll(btn){var cbs=document.querySelectorAll('.user-checkbox');var allChecked=true;for(var cb of cbs)if(!cb.checked)allChecked=false;for(var cb of cbs)cb.checked=!allChecked;document.getElementById('selectAll').checked=!allChecked;}
        function showUserDetails(username){var modal=new bootstrap.Modal(document.getElementById('userDetailsModal'));document.getElementById('userDetailsContent').innerHTML='<div class="text-center"><i class="fa-solid fa-spinner fa-spin"></i> جاري التحميل...</div>';modal.show();fetch('/admin/user-details/'+username).then(r=>r.text()).then(html=>{document.getElementById('userDetailsContent').innerHTML=html;});}
        function selectAllProvince(prov){var cbs=document.querySelectorAll('.vip-checkbox[data-province="'+prov+'"]');var all=true;cbs.forEach(function(cb){if(!cb.checked)all=false;});cbs.forEach(function(cb){cb.checked=!all;});}
        function selectAllVip(check){document.querySelectorAll('.vip-checkbox').forEach(function(cb){cb.checked=check;});}
        function openVipModal(username){var modal=new bootstrap.Modal(document.getElementById('vipModal'));document.getElementById('vipModalBody').innerHTML='<div class="text-center"><i class="fa-solid fa-spinner fa-spin"></i> جاري التحميل...</div>';modal.show();fetch('/admin/user-vip-whitelist/'+username).then(r=>r.text()).then(html=>{document.getElementById('vipModalBody').innerHTML=html;});}
    </script>
    """
    return render_page(template, {'db':db,'config':config,'logs':logs,'booking_records':booking_records,'user_sessions_counts':user_sessions_counts,'open_msgs_count':open_msgs_count,'vip_offices_list':vip_offices_list,'provinces_offices':provinces_offices,'PROVINCES_MAP':PROVINCES_MAP}, scripts_str=scripts)

@app.route('/admin/user-details/<name>')
def admin_user_details(name):
    if session.get('role')!='admin': return "غير مصرح",403
    db = load_json(DB_PATH,{})
    if name not in db: return "غير موجود",404
    user_data = db[name]
    session_file = os.path.join(BASE_DIR, f"sessions_{name}.json")
    sessions_data = load_json(session_file, {})
    proxies_db = load_json(PROXIES_DB_PATH,{})
    proxy_info = proxies_db.get(name,{})
    records = load_json(BOOKING_RECORDS_PATH,[])
    user_bookings = [r for r in records if r.get('username')==name]
    booking_rows = ""
    if user_bookings:
        for b in user_bookings:
            phone = b.get('phone',''); office = b.get('office_name',''); date = b.get('booking_date',''); timestamp = b.get('timestamp','')
            citizen_name = ''
            if phone in sessions_data: payload = sessions_data[phone].get('payload',{}); citizen_name = f"{payload.get('citizen_name','')} {payload.get('citizen_surname','')}".strip()
            booking_rows += f"<tr><td>{phone}</td><td>{citizen_name or 'بدون'}</td><td>{office}</td><td>{date}</td><td>{timestamp}</td></tr>"
    else: booking_rows = '<tr><td colspan="5" class="text-center text-muted">لا توجد حجوزات</td></tr>'
    persistent_sessions = load_persistent_sessions()
    active_sessions = [sid for sid, data in persistent_sessions.items() if data.get('username')==name]
    html = f"""<div><h5><i class="fa-solid fa-user"></i> {name}</h5><table class="table table-bordered"><tr><th>الدور</th><td>{user_data.get('role')}</td></tr><tr><th>محظور</th><td><span class="badge {'bg-danger' if user_data.get('banned') else 'bg-success'}">{'نعم' if user_data.get('banned') else 'لا'}</span></td></tr><tr><th>آخر دخول</th><td>{user_data.get('last_login','غير متوفر')}</td></tr><tr><th>عدد الحجوزات</th><td>{len(user_bookings)}</td></tr><tr><th>الجهاز</th><td style="font-size:11px;">{user_data.get('device_token','غير مرتبط')}</td></tr><tr><th>الجلسات النشطة</th><td>{'نعم ('+str(len(active_sessions))+')' if active_sessions else 'لا'}</td></tr><tr><th>البروكسي</th><td>{'مفعل: '+proxy_info.get('proxy_url','') if proxy_info.get('enabled') else 'غير مفعل'}</td></tr><tr><th>عدد الجلسات</th><td>{len(sessions_data)}</td></tr></table><h6>أرقام الجلسات:</h6><ul>{''.join(f'<li>{phone} - {sessions_data[phone].get("payload",{}).get("citizen_name","بدون اسم")}</li>' for phone in sessions_data)}</ul><h6>الحجوزات:</h6><div style="max-height:300px;overflow-y:auto;"><table class="table table-striped"><thead><tr><th>الجلسة</th><th>المواطن</th><th>الدائرة</th><th>تاريخ الحجز</th><th>وقت التنفيذ</th></tr></thead><tbody>{booking_rows}</tbody></table></div></div>"""
    return html

@app.route('/admin/user-vip-whitelist/<name>')
def admin_user_vip_whitelist(name):
    if session.get('role') != 'admin': return "غير مصرح", 403
    db = load_json(DB_PATH, {})
    if name not in db: return "المستخدم غير موجود", 404
    user_whitelist = db[name].get('vip_offices_whitelist', [])
    vip_offices_list = load_json(VIP_OFFICES_PATH, [])
    provinces_offices = {}
    for okey in vip_offices_list:
        if okey in OFFICES:
            prov = OFFICES[okey]['province']
            if prov not in provinces_offices: provinces_offices[prov] = []
            provinces_offices[prov].append((okey, OFFICES[okey]['name']))
    html = """
    <form id="vipWhitelistForm" onsubmit="submitVipWhitelist(event, '""" + name + """')">
        <div class="mb-2"><strong>المستخدم: """ + name + """</strong></div>
        {% if not vip_offices_list %}<p class="text-muted">لا توجد مكاتب مميزة حالياً. قم بإضافة مكاتب VIP من القائمة أولاً.</p>{% endif %}
        {% for prov, offices in provinces_offices.items() %}
        <div class="mb-3"><div class="d-flex justify-content-between align-items-center"><strong>{{ PROVINCES_MAP.get(prov, prov) }}</strong><button type="button" class="btn btn-sm btn-outline-secondary" onclick="selectAllProvinceModal('{{ prov }}')">تحديد الكل</button></div>
        {% for okey, oname in offices %}<div class="form-check"><input class="form-check-input whitelist-checkbox" type="checkbox" name="offices" value="{{ okey }}" id="wl_{{ okey }}" {% if okey in user_whitelist %}checked{% endif %} data-province="{{ prov }}"><label for="wl_{{ okey }}">{{ oname }}</label></div>{% endfor %}</div>
        {% endfor %}
        <div class="d-flex gap-2 mb-2"><button type="button" class="btn btn-sm btn-outline-primary" onclick="selectAllWhitelist(true)">تحديد الكل</button><button type="button" class="btn btn-sm btn-outline-danger" onclick="selectAllWhitelist(false)">إلغاء الكل</button></div>
        <button type="submit" class="btn btn-gradient">حفظ الصلاحيات</button>
    </form>
    <script>
        function selectAllProvinceModal(prov){
            var cbs = document.querySelectorAll('.whitelist-checkbox[data-province="'+prov+'"]');
            var allChecked = true;
            cbs.forEach(function(cb){ if(!cb.checked) allChecked = false; });
            cbs.forEach(function(cb){ cb.checked = !allChecked; });
        }
        function selectAllWhitelist(check){
            document.querySelectorAll('.whitelist-checkbox').forEach(function(cb){ cb.checked = check; });
        }
        function submitVipWhitelist(event, username){
            event.preventDefault();
            var checkboxes = document.querySelectorAll('.whitelist-checkbox:checked');
            var selected = Array.from(checkboxes).map(cb => cb.value);
            var xhr = new XMLHttpRequest();
            xhr.open('POST', '/admin/update-user-vip-whitelist', true);
            xhr.setRequestHeader('Content-Type', 'application/json');
            xhr.onload = function() {
                if (xhr.status === 200) {
                    var data = JSON.parse(xhr.responseText);
                    if (data.success) {
                        alert('تم حفظ الصلاحيات بنجاح');
                        location.reload();
                    } else {
                        alert('فشل الحفظ: ' + (data.error || 'خطأ غير معروف'));
                    }
                } else {
                    alert('فشل الاتصال بالخادم');
                }
            };
            xhr.onerror = function() {
                alert('خطأ في الشبكة');
            };
            xhr.send(JSON.stringify({username: username, offices: selected}));
        }
    </script>
    """
    return render_template_string(html, user_whitelist=user_whitelist, vip_offices_list=vip_offices_list, provinces_offices=provinces_offices, PROVINCES_MAP=PROVINCES_MAP)

@app.route('/admin/update-user-vip-whitelist', methods=['POST'])
def update_user_vip_whitelist():
    if session.get('role') != 'admin': return jsonify({"success":False,"error":"غير مصرح"}),403
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({"success":False,"error":"بيانات غير صالحة"})
    username = data.get('username')
    offices = data.get('offices',[])
    if not username: return jsonify({"success":False,"error":"اسم المستخدم مطلوب"})
    db = load_json(DB_PATH,{})
    if username not in db: return jsonify({"success":False,"error":"المستخدم غير موجود"})
    db[username]['vip_offices_whitelist'] = offices
    save_json(DB_PATH, db)
    log_activity(session['username'],"تحديث صلاحيات VIP",f"المستخدم {username} - {len(offices)} مكتب")
    return jsonify({"success":True})

@app.route('/admin/delete-user/<name>')
def admin_delete_user(name):
    if session.get('role')!='admin': return "غير مصرح",403
    db = load_json(DB_PATH,{})
    if name in db and name!='admin':
        del db[name]; save_json(DB_PATH,db)
        session_file = os.path.join(BASE_DIR, f"sessions_{name}.json")
        if os.path.exists(session_file): os.remove(session_file)
        flash(f"\u2705 تم حذف المستخدم {name}","success")
    return redirect(url_for('admin_panel'))

@app.route('/admin/toggle-ban/<name>')
def toggle_ban(name):
    if session.get('role')!='admin': return "غير مسموح",403
    db = load_json(DB_PATH,{})
    if name in db and name!="admin": db[name]["banned"]=not db[name]["banned"]; save_json(DB_PATH,db); flash(f"\U0001F504 تم تغيير حالة حساب {name}","info")
    return redirect(url_for('admin_panel'))

@app.route('/admin/toggle-vip/<name>')
def toggle_vip(name):
    # تم تعطيل هذه الصلاحية نهائياً واستبدالها بالقائمة البيضاء
    flash("صلاحية VIP الشاملة لم تعد مدعومة. استخدم القائمة البيضاء بدلاً عنها.", "warning")
    return redirect(url_for('admin_panel'))
@app.route('/admin/change-password', methods=['POST'])
def admin_change_password():
    if session.get('role') != 'admin':
        flash("غير مصرح", "error")
        return redirect(url_for('admin_panel'))
    new_password = request.form.get('new_password', '').strip()
    if not new_password:
        flash("الرجاء إدخال كلمة مرور جديدة", "error")
        return redirect(url_for('admin_panel'))
    db = load_json(DB_PATH, {})
    db['admin']['password'] = new_password
    save_json(DB_PATH, db)
    log_activity(session['username'], "تغيير كلمة المرور", "تم تغيير كلمة مرور الأدمن")
    flash("✅ تم تغيير كلمة المرور بنجاح", "success")
    return redirect(url_for('admin_panel'))
@app.route('/admin/reset-device/<name>')
def admin_reset_device(name):
    if session.get('role')!='admin': return "غير مسموح",403
    db = load_json(DB_PATH,{})
    if name in db and name!="admin": db[name]["device_token"]=None; save_json(DB_PATH,db); flash(f"\U0001F501 تم إعادة تعيين ارتباط الجهاز للحساب {name}","success")
    return redirect(url_for('admin_panel'))

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=2004)
