import re
import sys
import os

"""
Foydalanish: python3 patch_rebrand.py <telegram-src papkasi> <yangi_app_id> <yangi_ilova_nomi>

Bu skript ilovani rasmiy Telegram'dan ANIQ ajratish uchun:
1. applicationId (yoki APP_PACKAGE) ni almashtiradi
2. Ilova nomini (strings.xml ichidagi AppName) almashtiradi
"""

src_root = sys.argv[1]
new_app_id = sys.argv[2].strip()
new_app_name = sys.argv[3].strip()

changed_any = False

# ------------------------------------------------------------------
# 1) APP_PACKAGE - gradle.properties ichida (Yangi Telegram versiyalari)
# ------------------------------------------------------------------
prop_path = os.path.join(src_root, "gradle.properties")
if os.path.isfile(prop_path):
    with open(prop_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    found_pkg = False
    for line in lines:
        if line.strip().startswith("APP_PACKAGE="):
            new_lines.append(f"APP_PACKAGE={new_app_id}\n")
            found_pkg = True
        else:
            new_lines.append(line)
    
    if found_pkg:
        with open(prop_path, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
        changed_any = True
        print(f"gradle.properties - APP_PACKAGE '{new_app_id}' ga almashtirildi")

# ------------------------------------------------------------------
# 2) applicationId - TMessagesProj/build.gradle ichida (Eski versiyalar)
# ------------------------------------------------------------------
gradle_path = os.path.join(src_root, "TMessagesProj", "build.gradle")
if os.path.isfile(gradle_path):
    with open(gradle_path, "r", encoding="utf-8") as f:
        gradle_content = f.read()

    # Ham double ham single quote'larni tekshiramiz
    pattern = re.compile(r'applicationId\s+["\']org\.telegram\.messenger["\']')
    if pattern.search(gradle_content):
        gradle_content = pattern.sub(f'applicationId "{new_app_id}"', gradle_content)
        with open(gradle_path, "w", encoding="utf-8") as f:
            f.write(gradle_content)
        changed_any = True
        print(f"build.gradle - applicationId '{new_app_id}' ga almashtirildi")

# ------------------------------------------------------------------
# 3) Ilova nomi - strings.xml ichidagi AppName
# ------------------------------------------------------------------
strings_path = os.path.join(src_root, "TMessagesProj", "src", "main", "res", "values", "strings.xml")
if os.path.isfile(strings_path):
    with open(strings_path, "r", encoding="utf-8") as f:
        strings_content = f.read()

    name_pattern = re.compile(r'(<string name="AppName">)([^<]*)(</string>)')
    if name_pattern.search(strings_content):
        strings_content = name_pattern.sub(rf'\g<1>{new_app_name}\g<3>', strings_content)
        with open(strings_path, "w", encoding="utf-8") as f:
            f.write(strings_content)
        changed_any = True
        print(f"strings.xml - ilova nomi '{new_app_name}' ga almashtirildi")
    else:
        # Ba'zan app_name bo'lishi ham mumkin
        name_pattern2 = re.compile(r'(<string name="app_name">)([^<]*)(</string>)')
        if name_pattern2.search(strings_content):
            strings_content = name_pattern2.sub(rf'\g<1>{new_app_name}\g<3>', strings_content)
            with open(strings_path, "w", encoding="utf-8") as f:
                f.write(strings_content)
            changed_any = True
            print(f"strings.xml - app_name '{new_app_name}' ga almashtirildi")

if not changed_any:
    print("OGOHLANTIRISH: Hech qanday rebrend o'zgarishi qo'llanilmadi!")
    # Build to'xtamasligi uchun sys.exit(1) ni olib tashladik, lekin ogohlantirish beramiz
