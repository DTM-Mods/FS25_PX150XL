"""Offline checks of the mod's data: modDesc.xml, px150xlWindrower.xml and .i3d, the fill type XML files, the
images, the docs and the build settings, against docs/specs (MOD, STORE, CFG, VEH, SWATH). Standard library only.
Usage: python tests/test_data.py        exit code 0 = all passed"""
import fnmatch
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
COUNT = [0]


def check(ok, msg):
    COUNT[0] += 1
    if not ok:
        FAILS.append(msg)
        print("FAIL " + msg)


def path(*p):
    return os.path.join(PROJ, *p)


def read(name):
    with open(path(name), encoding="utf-8") as fh:
        return fh.read()


MD = ET.parse(path("modDesc.xml")).getroot()
VEH = ET.parse(path("px150xlWindrower.xml")).getroot()
I3D = ET.parse(path("px150xlWindrower.i3d")).getroot()
SWATHS = ET.parse(path("fillTypes/px150Swaths.xml")).getroot()
HEIGHTS = ET.parse(path("fillTypes/px150SwathHeights.xml")).getroot()
EFFECTS = ET.parse(path("fillTypes/px150PickupEffects.xml")).getroot()
SCENE = I3D.find("Scene")
STORE = VEH.find("storeData")
MAPPINGS = {m.get("id"): m.get("node") for m in VEH.iter("i3dMapping")}
I3D_BY_NAME = {n.get("name"): n for n in SCENE.iter() if n.get("name")}
MATERIALS = {m.get("materialId"): m for m in I3D.iter("Material")}
NODE_TAGS = ("Shape", "TransformGroup", "Light", "Camera", "Dynamic", "AudioSource")


def modignore():
    pats = []
    for line in read(".modignore").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            pats.append(line)
    return pats


IGNORED = modignore()


def shipped(rel):
    """True when the file exists and the build doesn't leave it out (.modignore; a folder pattern ends in '/')."""
    if not os.path.isfile(path(rel)):
        return False
    for p in IGNORED:
        if p.endswith("/") and rel.startswith(p):
            return False
        if fnmatch.fnmatch(rel, p):
            return False
    return True


def dds(rel):
    """(width, height, mipmaps, fourcc, dxgi format or None) of a .dds."""
    with open(path(rel), "rb") as fh:
        head = fh.read(148)
    assert head[:4] == b"DDS ", rel
    h = int.from_bytes(head[12:16], "little")
    w = int.from_bytes(head[16:20], "little")
    mips = int.from_bytes(head[28:32], "little")
    fourcc = head[84:88] if int.from_bytes(head[80:84], "little") & 0x4 else b""
    dxgi = int.from_bytes(head[128:132], "little") if fourcc == b"DX10" else None
    return w, h, mips, fourcc, dxgi


def no_mipmaps(mips):
    return mips <= 1


def en(el):
    return el.find("en").text if el is not None and el.find("en") is not None else ""


def de(el):
    return el.find("de").text if el is not None and el.find("de") is not None else ""


def l10n():
    return {t.get("name"): {c.tag: c.text for c in t} for t in MD.findall("l10n/text")}


def resolve(mapping):
    comp, rest = mapping.split(">")
    node = [c for c in SCENE if c.tag in NODE_TAGS][int(comp)]
    for i in [x for x in rest.split("|") if x != ""]:
        node = [c for c in node if c.tag in NODE_TAGS][int(i)]
    return node


def floats(s):
    return [float(x) for x in s.split()]


# ------------------------------------------------------------------------------------------------------ MOD
def test_moddesc():
    check(en(MD.find("title")) == "PX150 XL Windrower Pro Edition", "MOD-010 the English mod list title")
    check(de(MD.find("title")) == "PX150 XL Schwadschneidwerk Pro Edition", "MOD-010 the German mod list title")
    check(MD.findtext("author") == "DTM Mods, PropaineX", "MOD-010 the author is 'DTM Mods, PropaineX'")
    check(MD.get("descVersion") == "116", "MOD-020 descVersion is 116")
    mp = MD.find("multiplayer")
    check(mp is not None and mp.get("supported") == "true", "MOD-030 multiplayer supported")
    icon = MD.findtext("iconFilename")
    check(icon == "icon_px150xl.dds", "MOD-040 the mod icon is icon_px150xl.dds")
    w, h, mips, fourcc, _ = dds(icon)
    check(shipped(icon) and (w, h, fourcc) == (512, 512, b"DXT1") and no_mipmaps(mips),
          "MOD-040 the icon is 512x512 DXT1 without mipmaps")
    deps = [d.text for d in MD.findall("dependencies/dependency")]
    check(deps == ["pdlc_macDonPack"], "MOD-050 the only dependency is pdlc_macDonPack")
    items = [e.get("xmlFilename") for e in MD.iter("storeItem")]
    check(items == ["px150xlWindrower.xml"], "MOD-060 exactly one store item, px150xlWindrower.xml")
    specs = [s.attrib for s in MD.findall("specializations/specialization")]
    want = [("yieldBonus", "PX150YieldBonus"), ("grainHeaderCrops", "PX150GrainHeaderCrops"),
            ("loweredClearance", "PX150LoweredClearance"), ("shopDisplay", "PX150ShopDisplay")]
    check(specs == [{"name": n, "className": c, "filename": "scripts/%s.lua" % c} for n, c in want],
          "MOD-070 four specializations in order, each from scripts/<class>.lua")
    for _, c in want:
        lua = read("scripts/%s.lua" % c)
        check(re.search(r"^%s\s*=\s*\{\}" % c, lua, re.M) is not None, "MOD-070 scripts/%s.lua defines %s" % (c, c))
    types = MD.findall("vehicleTypes/type")
    check(len(types) == 1 and types[0].get("name") == "px150Windrower" and types[0].get("parent") == "mower"
          and types[0].get("className") == "Vehicle"
          and types[0].get("filename") == "$dataS/scripts/vehicles/Vehicle.lua"
          and [s.get("name") for s in types[0].findall("specialization")]
          == ["grainHeaderCrops", "yieldBonus", "loweredClearance", "shopDisplay"],
          "MOD-080 the vehicle type px150Windrower = mower + the four specializations in order")
    check(VEH.get("type") == "px150Windrower", "MOD-080 the vehicle XML uses the type px150Windrower")
    check(MD.find("fillTypes").get("filename") == "fillTypes/px150Swaths.xml",
          "MOD-090 modDesc loads the fill types from fillTypes/px150Swaths.xml")
    check(MD.find("densityMapHeightTypes").get("filename") == "fillTypes/px150SwathHeights.xml",
          "MOD-090 modDesc loads the heap types from fillTypes/px150SwathHeights.xml")


def test_l10n():
    texts = l10n()
    want = {
        "px150_ryeSwath": {"en": "Rye swath", "de": "Roggenschwad"},
        "px150_triticaleSwath": {"en": "Triticale swath", "de": "Triticaleschwad"},
        "px150_functionWindrower": {"en": "Header for windrower to mow the crops and thresh them later with the "
                                          "combine harvester."},
        "px150_turnOn": {"en": "Turn on header"},
        "px150_turnOff": {"en": "Turn off header"},
        "px150_accessoriesTrim": {"en": "Accessories and trim", "de": "Zubehoer und Zierleisten"},
        "px150_macDonRed": {"en": "MacDon Red", "de": "MacDon Rot"},
        "px150_endCapOrange": {"en": "End cap orange", "de": "Endkappen-Orange"},
    }
    check(texts == want, "MOD-100 modDesc defines exactly the eight texts with their English and German")
    used = set()
    for root in (VEH, SWATHS):
        for el in root.iter():
            for v in list(el.attrib.values()) + [el.text or ""]:
                used.update(re.findall(r"\$l10n_(px150_\w+)", v))
    check(used <= set(texts), "MOD-110 every $l10n_px150_ text the XML uses is defined (%s)"
          % sorted(used - set(texts)))
    check(set(texts) <= used, "MOD-110 every text modDesc defines is used (%s)" % sorted(set(texts) - used))
    check(MD.find("inputBinding") is None and MD.find("actions") is None,
          "MOD-120 no input bindings or actions in modDesc")
    for name in os.listdir(path("scripts")):
        lua = read("scripts/" + name)
        check("addConsoleCommand" not in lua and "registerActionEvent" not in lua and "InputAction" not in lua,
              "MOD-120 %s adds no console commands and no key actions" % name)


def test_description():
    d_en, d_de = en(MD.find("description")), de(MD.find("description"))
    lines_en = d_en.strip().splitlines()[:5]
    lines_de = d_de.strip().splitlines()[:5]
    check([l.split(":")[0] for l in lines_en] == ["Category", "Price", "Required power", "Working width",
                                                  "Working speed"],
          "MOD-200 the English description starts with the vehicle template in order")
    check([l.split(":")[0] for l in lines_de] == ["Shopkategorie", "Preis", "Benötigte Leistung", "Arbeitsbreite",
                                                  "Arbeitsgeschwindigkeit"],
          "MOD-200 the German description starts with the vehicle template in order")
    price = int(STORE.findtext("price"))
    kw = float(VEH.find("powerConsumer").get("neededMaxPtoPower"))
    hp = int(round(kw * 1.36))
    width = STORE.findtext("specs/workingWidth")
    speed = VEH.find("base/speedLimit").get("value")
    check(STORE.findtext("category") == "specialHeaders", "MOD-210 the template category is the store category")
    check(lines_en == ["Category: Special Headers", "Price: ${:,}".format(price),
                       "Required power: %d hp (%d kW)" % (hp, kw), "Working width: %s m" % width,
                       "Working speed: %s kph" % speed],
          "MOD-210 the English template figures match the vehicle data")
    check(lines_de == ["Shopkategorie: Sonderschneidwerke", "Preis: {:,} €".format(price).replace(",", "."),
                       "Benötigte Leistung: %d PS (%d kW)" % (hp, kw), "Arbeitsbreite: %s m" % width.replace(".", ","),
                       "Arbeitsgeschwindigkeit: %s km/h" % speed],
          "MOD-210 the German template figures match the vehicle data")
    check(price == 144500 and kw == 45 and hp == 61 and width == "15.2" and speed == "10",
          "MOD-210 the data behind the template: 144500, 45 kW = 61 hp, 15.2, 10")
    body = d_en.split("Changelog")[0]
    for words in ("15.2 m grain windrower header for the MacDon M1240",
                  "Cuts every crop the map lists for grain headers", "rye and triticale get their own swaths",
                  "Pick up with the MacDon PW8", "Requires the MacDon Pack (DLC)"):
        check(words in body, "MOD-220 the English description says '%s'" % words)
    version = MD.findtext("version")
    for lang, text in (("en", d_en), ("de", d_de)):
        versions = re.findall(r"^Changelog ([\d.]+):", text, re.M)
        check(versions and versions[0] == version, "MOD-230 %s changelog starts with the current version" % lang)
        keys = [tuple(int(x) for x in v.split(".")) for v in versions]
        check(keys == sorted(keys, reverse=True), "MOD-230 %s changelog is newest first" % lang)
        check(text.strip().split("\n\n")[-1].startswith("Changelog"), "MOD-230 %s changelog is at the end" % lang)
    notes = re.findall(r"^## ([\d.]+)", read("PATCH_NOTES.md"), re.M)
    check(notes and notes[0] == version, "MOD-230 PATCH_NOTES.md starts with the current version")
    log_en, log_de = changelog(d_en), changelog(d_de)
    check(len(log_en) >= 30,"MOD-231 the English changelog has its entries (%d)" % len(log_en))
    check(sorted(log_de) == sorted(log_en), "MOD-231 the German changelog has the same versions as the English one "
                                            "(missing: %s)" % sorted(set(log_en) - set(log_de)))
    copied = [v for v in log_en if log_de.get(v) == log_en[v]]
    check(not copied, "MOD-231 no German changelog entry is the English text (%s)" % copied)


def changelog(text):
    """{version: entry text} of a description's changelog."""
    parts = re.split(r"^Changelog ([\d.]+):\n", text, flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def test_no_modder_names():
    texts = [en(MD.find("description")), de(MD.find("description")), en(MD.find("title")), de(MD.find("title"))]
    texts += [v for t in l10n().values() for v in t.values()]
    texts += [el.text or "" for el in VEH.iter() if el.tag != "annotation"]
    texts += [v for el in VEH.iter() for k, v in el.attrib.items() if k in ("name", "title")]
    texts += [v for el in SWATHS.iter() for k, v in el.attrib.items() if k == "title"]
    for name in ("PropaineX", "Propainex", "Fennell"):
        check(not any(name in t for t in texts), "MOD-240 no '%s' in the descriptions or the game texts" % name)
    check("PropaineX" in MD.findtext("author"), "MOD-240 the author field names the modder")


def test_docs():
    readme = read("README.md")
    check("15.2 m working width, 2.45 t" in readme, "MOD-300 README states 15.2 m and 2.45 t")
    check(STORE.findtext("specs/workingWidth") == "15.2", "MOD-300 README's 15.2 m is the store working width")
    check(float(VEH.find("base/components/component").get("mass")) / 1000 == 2.45, "MOD-300 README's 2.45 t is the mass")
    check("25% more yield on alfalfa, clover and field grass" in readme, "MOD-300 README states 25% on alfalfa, "
                                                                          "clover and field grass")
    yb = read("scripts/PX150YieldBonus.lua")
    check(re.search(r"^PX150YieldBonus\.FACTOR = 1\.25$", yb, re.M) is not None
          and "FRUITS = {ALFALFA=true, CLOVER=true, FIELDGRASS=true}" in yb,
          "MOD-300 README's 25% is the script's factor 1.25 on ALFALFA, CLOVER, FIELDGRASS")
    joint = VEH.find("attachable/inputAttacherJoints/inputAttacherJoint")
    check("(0.30 m)" in readme and joint.find("distanceToGround").get("lower") == "0.30",
          "MOD-300 README's lowered 0.30 m is the joint's lower distance")
    cfg = VEH.find("designColorConfigurations")
    red = cfg.find("designColorConfiguration[@color='MACDON_RED']")
    check("Shop color option ($250)" in readme and cfg.get("price") == "250"
          and all(c.get("price") == "250" for c in cfg.findall("designColorConfiguration")),
          "MOD-300 README's $250 is the color option's price")
    check("Default MacDon Red" in readme and red is not None and red.get("isDefault") == "true",
          "MOD-300 README's default MacDon Red is the default color")
    no_straw = "10% more on every other crop whose combine leaves no straw on the map"
    check(no_straw in readme, "MOD-301 the README feature list gives crops that leave no straw 10%")
    check("a **10% bonus on every other crop whose combine leaves no straw on the map**" in readme,
          "MOD-301 the README developer notes give crops that leave no straw 10%")
    bonus = [re.findall(r"(\d+)%", readme[readme.rfind("\n", 0, m.start()):m.start()])[-1:]
             for m in re.finditer("leaves no straw", readme)]
    check(len(bonus) == 2 and all(b == ["10"] for b in bonus),
          "MOD-301 every README line on crops that leave no straw gives them 10%% (%s)" % bonus)
    check("the first time the windrower is at 1 km/h or less from 0.75 s after attaching" in readme
          and "the first time the windrower is at 1 km/h or less from 750 ms after attaching" in readme,
          "MOD-302 README describes when the ground fit runs, in the feature list and the developer notes")
    check(re.search(r"attach it standing still|stationary attachment", readme) is None,
          "MOD-302 README doesn't say the header has to be attached standing still")
    lc = read("scripts/PX150LoweredClearance.lua")
    check("if data.elapsed<750 or data.carrier:getLastSpeed()>1 then return end" in lc,
          "MOD-302 README's 0.75 s and 1 km/h are the script's fit condition")
    current = re.findall(r"Current version: \*\*([\d.]+)\*\*", readme)
    check(current == [MD.findtext("version")], "MOD-303 README's current version is modDesc's (%s)" % current)
    notes = read("PATCH_NOTES.md").split("\n## 2.9.1.0\n")[1].split("\n## ")[0]
    check("lowered to 10%" in notes and "stay at 25%" in notes, "MOD-310 the 2.9.1.0 patch notes say 10% and 25%")
    check(re.search(r"^PX150YieldBonus\.NO_SWATH_FACTOR = 1\.10$", yb, re.M) is not None,
          "MOD-310 the patch notes' 10% is the script's NO_SWATH_FACTOR 1.10")


def test_modhub():
    hub = read("modhub/README.md")
    m = re.search(r"^\| Version \| `(\d+)` `(\d+)` `(\d+)` `(\d+)` \|$", hub, re.M)
    check(m is not None and ".".join(m.groups()) == MD.findtext("version"),
          "MOD-320 modhub/README.md gives modDesc's version")
    notes = hub.split("## Before uploading")[1]
    check("sold under MacDon" in notes and STORE.findtext("brand") == "MACDON",
          "MOD-320 the upload notes give the store brand MacDon")
    check("PropaineX rear brand" in notes and I3D_BY_NAME.get("PropaineX rear brand") is not None,
          "MOD-320 the upload notes name the PropaineX lettering still on the model")
    check("The build already leaves them out (`.modignore`)" in notes and not shipped("headerHD50F.xml"),
          "MOD-320 the upload notes say the build leaves out the HD50F copies")
    texts = l10n()
    check("no French at all" in notes and "English only" in notes
          and set(texts["px150_turnOn"]) == {"en"} and set(texts["px150_functionWindrower"]) == {"en"},
          "MOD-320 the upload notes name the missing French and the English-only texts")
    check("German description and changelog are complete" in notes and "out of date" not in notes,
          "MOD-320 the upload notes no longer call the German changelog out of date")


def test_zip():
    build = read(".github/workflows/build.yml")
    check(re.search(r"^\s*zip-name:", build, re.M) is None, "MOD-400 build.yml sets no zip-name")
    check("Download `FS25_PX150XL.zip`" in read("README.md"), "MOD-400 README names FS25_PX150XL.zip")
    left_out = ["headerHD50F.xml", "headerHD50F.i3d", "headerHD50F.i3d.shapes", "store_headerHD50F.dds",
                "beltXArray.dds", "brand_propainex.dds"]
    left_out += [f for f in os.listdir(PROJ) if f.startswith("headerHD50F") and f.endswith(".dds")]
    for root, _, files in os.walk(path("textures", "johnDeere")):
        left_out += [os.path.relpath(os.path.join(root, f), PROJ).replace(os.sep, "/") for f in files]
    check(len(left_out) > 15, "MOD-410 the HD50F working copy is in the repository (%d files)" % len(left_out))
    for f in left_out:
        check(os.path.isfile(path(f)) and not shipped(f), "MOD-410 %s is left out of the zip" % f)
    i3d_files = [f.get("filename") for f in I3D.iter("File")]
    jd = [f for f in i3d_files if "johnDeere" in f]
    check(jd and all(f.startswith("$data/vehicles/johnDeere/") for f in jd),
          "MOD-410 the i3d loads every John Deere texture from $data/vehicles/johnDeere/")
    effects = [e.get("textureFilename") for e in VEH.iter("motionPathEffect")]
    check(effects == ["$data/vehicles/johnDeere/headerHD50F/beltXArray.dds"],
          "MOD-410 the belt effect texture comes from $data, not the mod's copy")


def test_files_shipped():
    named = []
    named += [f.get("filename") for f in I3D.iter("File")]
    named.append(I3D.find("Shapes").get("externalShapesFile"))
    named.append(VEH.findtext("base/filename"))
    named.append(os.path.splitext(STORE.findtext("image"))[0] + ".dds")
    named.append(MD.findtext("iconFilename"))
    named += [s.get("filename") for s in MD.iter("specialization") if s.get("filename")]
    named += [MD.find("fillTypes").get("filename"), MD.find("densityMapHeightTypes").get("filename")]
    named.append("fillTypes/px150PickupEffects.xml")
    for root in (VEH, SWATHS, EFFECTS):
        for el in root.iter():
            for k, v in el.attrib.items():
                if k in ("filename", "file", "hud", "textureFilename") or (
                        el.tag == "textures" and k in ("diffuse", "distance", "normal", "height", "displacement")):
                    named.append(v)
    named += [s.get("xmlFilename") for s in MD.iter("storeItem")]
    own = sorted({n for n in named if n and not n.startswith("$")})
    check(own == sorted(["px150xlWindrower.i3d", "px150xlWindrower.i3d.shapes", "px150xlWindrower.xml",
                         "store_px150xl.dds", "icon_px150xl.dds", "scripts/PX150YieldBonus.lua",
                         "scripts/PX150GrainHeaderCrops.lua", "scripts/PX150LoweredClearance.lua",
                         "scripts/PX150ShopDisplay.lua", "fillTypes/px150Swaths.xml",
                         "fillTypes/px150SwathHeights.xml", "fillTypes/px150PickupEffects.xml",
                         "textures/ryeSwath_diffuse.dds", "textures/ryeSwathDistance_diffuse.dds",
                         "textures/triticaleSwath_diffuse.dds", "textures/triticaleSwathDistance_diffuse.dds"]),
          "MOD-420 the mod's own files named by modDesc, the XML files and the i3d (%s)" % own)
    for f in own:
        check(shipped(f), "MOD-420 %s is shipped" % f)
    check('"fillTypes/px150PickupEffects.xml"' in read("scripts/PX150GrainHeaderCrops.lua"),
          "MOD-420 the pickup effect file is the one the script loads")


# ------------------------------------------------------------------------------------------------------ STORE
def test_store():
    check(STORE.findtext("name") == "PX150XL Windrower", "STORE-010 the shop name")
    check(STORE.findtext("brand") == "MACDON", "STORE-010 the brand is MACDON")
    check(STORE.findtext("category") == "specialHeaders", "STORE-010 the category is specialHeaders")
    check([f.text for f in STORE.findall("functions/function")] == ["$l10n_px150_functionWindrower"],
          "STORE-020 the function line is $l10n_px150_functionWindrower")
    check(VEH.findtext("base/typeDesc") == "$l10n_typeDesc_mower", "STORE-020 the type name is the game's mower")
    check(STORE.findtext("price") == "144500", "STORE-030 the price is 144500")
    check(STORE.findtext("lifetime") == "600", "STORE-030 the lifetime is 600")
    check(STORE.findtext("specs/workingWidth") == "15.2", "STORE-040 the working width is 15.2 m")
    check(STORE.findtext("specs/fruitTypeCategories") == "grainHeader", "STORE-040 the crops of grainHeader")
    check(STORE.findtext("image") == "store_px150xl.png", "STORE-050 the XML names store_px150xl.png")
    check(not os.path.isfile(path("store_px150xl.png")), "STORE-050 no .png next to the .dds")
    w, h, mips, fourcc, _ = dds("store_px150xl.dds")
    check(shipped("store_px150xl.dds") and (w, h, fourcc) == (512, 512, b"DXT5") and no_mipmaps(mips),
          "STORE-050 store_px150xl.dds is shipped, 512x512 DXT5 without mipmaps")
    check(STORE.findtext("rotation") == "0", "STORE-060 shop rotation 0")
    check(STORE.findtext("shopTranslationOffset") == "0 0.49 0", "STORE-060 shop translation offset 0 0.49 0")
    check(STORE.findtext("shopRotationOffset") == "-3.658 0 0", "STORE-060 shop rotation offset -3.658 0 0")
    check(STORE.findtext("shopIgnoreLastComponentPositions") == "true",
          "STORE-060 the shop ignores the last component positions")


# ------------------------------------------------------------------------------------------------------ CFG
def test_configs():
    cfgs = VEH.findall("designColorConfigurations")
    check(len(cfgs) == 1 and [c.tag for c in VEH if c.tag.endswith("Configurations")] == ["designColorConfigurations"],
          "CFG-010 one shop configuration: the design color configuration")
    cfg = cfgs[0]
    check(cfg.get("title") == "$l10n_px150_accessoriesTrim", "CFG-010 titled Accessories and trim")
    check(cfg.get("useDefaultColors") == "true", "CFG-010 with the game's full default palette")
    check(cfg.get("price") == "250", "CFG-010 every palette color costs 250")
    check(cfg.get("defaultColorMaterialTemplateName") == "calibratedPaint", "CFG-010 palette in calibratedPaint")
    items = [c.attrib for c in cfg.findall("designColorConfiguration")]
    check(items == [
        {"name": "$l10n_px150_macDonRed", "color": "MACDON_RED", "materialTemplateName": "calibratedPaint",
         "isDefault": "true", "price": "250"},
        {"name": "$l10n_px150_endCapOrange", "color": "0.8 0.16 0.018", "materialTemplateName": "calibratedPaint",
         "price": "250"}], "CFG-020 MacDon Red (default) and End cap orange, 250 each, calibratedPaint")
    mats = [m.attrib for m in cfg.findall("material")]
    check(mats == [{"materialSlotName": "px150_endCapSticker", "materialTemplateUseColorOnly": "true"}],
          "CFG-030 the color goes only to the slot px150_endCapSticker, color only")
    by_mat = {}
    for n in SCENE.iter("Shape"):
        for mid in set((n.get("materialIds") or "").split(",")) - {""}:
            by_mat.setdefault(MATERIALS[mid].get("name"), []).append(n.get("name"))
    painted = sorted(by_mat.get("PX150XL_endCapSticker_mat", []))
    bracket = ["hitchPlate0", "hitchPlate1"] + ["mount%s%s" % (p, s) for p in ("Arm", "Cap", "Cheek0", "Cheek1",
                                                                          "Floor", "Post", "Weld")
                                                    for s in ("Left", "Right")]
    check(painted == sorted(["PX150XL_endCapSticker_left", "PX150XL_endCapSticker_right",
                             "PX150XL_square_steel_crossbar"] + bracket),
          "CFG-100 the stickers, the crossbar and the bracket share PX150XL_endCapSticker_mat (%s)" % painted)
    check(len(painted) == 19, "CFG-100 19 painted shapes")
    steel = sorted(by_mat.get("PX150XL_fixed_steel_pins", []))
    check(steel == sorted(["hitchPin", "hitchPinHead", "mountBoltLeft", "mountBoltRight", "mountKeeperLeft",
                           "mountKeeperRight"]), "CFG-110 pins, bolts and keeper clips are steel (%s)" % steel)
    steel_mat = [m for m in MATERIALS.values() if m.get("name") == "PX150XL_fixed_steel_pins"][0]
    check(steel_mat.find("CustomParameter[@name='colorScale']").get("value") == "0.55 0.55 0.56",
          "CFG-110 the steel color is 0.55 0.55 0.56")
    check(sorted(by_mat.get("PX150XL_lettering_white", [])) == ["PX150XL left model", "PX150XL right model",
                                                               "PropaineX rear brand"],
          "CFG-110 the model lettering on both sides and the rear brand lettering use PX150XL_lettering_white")


# ------------------------------------------------------------------------------------------------------ VEH
def test_body():
    base = VEH.find("base")
    check(base.find("mapHotspot").get("type") == "CUTTER", "VEH-010 map hotspot CUTTER")
    so = base.find("schemaOverlay")
    check(so.get("name") == "COMBINE_HEADER" and so.get("attacherJointPosition") == "0 0",
          "VEH-010 schema overlay COMBINE_HEADER at 0 0")
    check(VEH.get("type") == "px150Windrower" and base.findtext("filename") == "px150xlWindrower.i3d",
          "VEH-010 type px150Windrower from px150xlWindrower.i3d")
    check(base.find("speedLimit").get("value") == "10", "VEH-020 speed limit 10 km/h")
    comps = base.findall("components/component")
    check(len(comps) == 1 and comps[0].get("mass") == "2450" and comps[0].get("centerOfMass") == "0 0.2 -0.2"
          and comps[0].get("solverIterationCount") == "10",
          "VEH-030 one component of 2450 kg, center of mass 0 0.2 -0.2, solver iterations 10")
    roots = [c for c in SCENE if c.tag in NODE_TAGS]
    check(len(roots) == 1 and roots[0].get("name") == "headerHD50F_main_component1"
          and roots[0].get("dynamic") == "true" and roots[0].get("compound") == "true",
          "VEH-030 the i3d has one compound dynamic component headerHD50F_main_component1")
    size = base.find("size").attrib
    check(size == {"width": "16.1", "length": "3.25", "height": "2.35", "lengthOffset": "-0.1"},
          "VEH-040 size 16.1 x 3.25 x 2.35, length offset -0.1")
    pc = VEH.find("powerConsumer").attrib
    check(pc == {"ptoRpm": "470", "neededMaxPtoPower": "45"}, "VEH-050 power consumer 45 kW at 470 rpm")
    cols = [c for c in I3D_BY_NAME["collisions"] if c.tag == "Shape"]
    names = [c.get("name") for c in cols]
    check(names[:3] == ["colPart01", "colPart02", "colPart03"], "VEH-060 three body collision parts")
    check(sorted(names[3:]) == sorted("colMount%s%s" % (p, s) for p in ("Arm", "Cap", "Cheek0", "Cheek1", "Floor",
                                                                       "Post") for s in ("Left", "Right")),
          "VEH-060 the 12 mounting bracket collisions")
    check(len(cols) == 15 and all(c.get("collisionFilterGroup") == "0x10004"
                                  and c.get("collisionFilterMask") == "0xfe3ffb83" for c in cols + roots),
          "VEH-060 15 collisions with the component's filter group 0x10004 and mask 0xfe3ffb83")


def test_hitch():
    joints = VEH.findall("attachable/inputAttacherJoints/inputAttacherJoint")
    check(len(joints) == 1, "VEH-100 one input attacher joint")
    j = joints[0]
    check(j.get("jointType") == "cutter" and j.get("node") == "attacherJointM1240",
          "VEH-100 joint type cutter at attacherJointM1240")
    sub = j.find("subType")
    check(sub is not None and sub.get("name") == "m1240" and sub.get("showWarning") == "false",
          "VEH-100 subtype m1240 without warning")
    check(j.get("topReferenceNode") == "topReferenceM1240" and j.get("bottomArmLeftNode") == "bottomArmLeftM1240"
          and j.get("bottomArmRightNode") == "bottomArmRightM1240", "VEH-100 own top reference and bottom arm nodes")
    d = j.find("distanceToGround")
    check(d.get("lower") == "0.30" and d.get("upper") == "2.2", "VEH-110 lowered 0.30 m, raised 2.2 m")
    check(j.get("lowerRotationOffset") == "10" and j.get("upperRotationOffset") == "5",
          "VEH-110 rotation offsets 10 lowered, 5 raised")
    check(j.get("lowerRotLimitScale") == "0 0 0", "VEH-110 no lowered rotation limit")
    grn = VEH.findall("groundReferenceNodes/groundReferenceNode")
    check(len(grn) == 1 and grn[0].attrib == {"node": "cutGroundReference", "threshold": "0.6"},
          "VEH-120 one ground reference node cutGroundReference, threshold 0.6")
    wa = VEH.find("workAreas/workArea")
    check(wa.find("groundReferenceNode").get("index") == "1", "VEH-120 the mower work area uses ground reference 1")


def test_lights():
    lights = VEH.find("lights")
    shared = [(s.get("linkNode"), s.get("filename")) for s in lights.findall("sharedLight")]
    base = "$data/shared/assets/lights/"
    check(shared == [("hd50FLight_left01", base + "johnDeere/hd50FLight_left.xml"),
                     ("hd50FLight_left02", base + "johnDeere/hd50FLight_left.xml"),
                     ("hd50FLight_right01", base + "johnDeere/hd50FLight_right.xml"),
                     ("hd50FLight_right02", base + "johnDeere/hd50FLight_right.xml"),
                     ("plateNumberLight02_01", base + "lizard/plateNumberLight02.xml"),
                     ("plateNumberLight02_02", base + "lizard/plateNumberLight02.xml")],
          "VEH-150 four HD50F shared lights and two plate number lights")
    real = lights.findall("realLights/high/light")
    check([r.get("node") for r in real] == ["licensePlateLightHigh"], "VEH-150 the license plate real light (high)")
    check(I3D_BY_NAME["licensePlateLightHigh"].tag == "Light", "VEH-150 licensePlateLightHigh is a light in the i3d")
    comp = lights.findall("staticLightCompounds/staticLightCompound/node")
    check([(c.get("node"), c.get("intensity")) for c in comp] == [("headerHD50FLights", "0.5")],
          "VEH-150 static light compound headerHD50FLights at 0.5")
    types = [el.get("lightTypes") for el in lights.iter() if el.get("lightTypes") is not None]
    check(len(types) == 8 and set(types) == {"0"}, "VEH-150 every light is light type 0")


def test_work_areas():
    was = VEH.findall("workAreas/workArea")
    check(len(was) == 2, "VEH-200 two work areas")
    m = was[0]
    check(m.get("type") == "mower" and m.get("functionName") == "processMowerArea"
          and m.get("disableBackwards") == "true", "VEH-200 mower area with processMowerArea, not backwards")
    check(m.find("area").attrib == {"startNode": "workAreaStart", "widthNode": "workAreaWidth",
                                    "heightNode": "workAreaHeight"}, "VEH-200 mower area nodes")
    check(m.find("onlyActiveWhenLowered").get("value") == "true", "VEH-200 works only lowered")
    ta = m.find("testAreas")
    check(ta.get("autoGenerate") == "true" and ta.get("numAreas") == "16", "VEH-200 16 automatic test areas")
    mw = m.find("mower")
    check(mw.get("dropWindrow") == "true" and mw.get("dropAreaIndex") == "2", "VEH-210 drops the windrow in area 2")
    a = was[1]
    check(a.get("type") == "auxiliary" and a.find("area").attrib == {
        "startNode": "swathDropStart", "widthNode": "swathDropWidth", "heightNode": "swathDropHeight"},
          "VEH-210 the second area is the auxiliary swath drop area")
    mower = VEH.find("mower")
    check(mower.get("fruitTypeConverter") == "COMBINE_MOWER", "VEH-220 the mower uses COMBINE_MOWER")
    extras = [x.attrib for x in mower.findall("fruitExtraObjects/fruitExtraObject")]
    check(extras == [{"isDefault": "true", "node": "grainExtension"},
                     {"fruitType": "canola", "node": "canolaExtension"}],
          "VEH-230 grain extension by default, canola extension for canola")
    effects = mower.findall("cutterEffects/effectNode")
    check([e.get("effectClass") for e in effects] == ["CutterMotionPathEffect", "ParticleEffect"]
          and effects[0].find("motionPathEffect").get("textureFilename")
          == "$data/vehicles/johnDeere/headerHD50F/beltXArray.dds" and effects[1].get("particleType") == "SMOKE",
          "VEH-240 the belt motion path effect and smoke")
    check(mower.find("sounds/cut").get("template") == "cropCutting", "VEH-240 the cropCutting sound")


def test_reel():
    tools = {t.get("node"): t for t in VEH.findall("cylindered/movingTools/movingTool")}
    arm = tools["reelArm"]
    c = arm.find("controls")
    r = arm.find("rotation")
    check(c.get("axis") == "AXIS_CUTTER_REEL2" and c.get("invertAxis") == "true", "VEH-300 reel height axis")
    check((r.get("rotMin"), r.get("rotMax"), r.get("startRot")) == ("-30", "0", "-25"),
          "VEH-300 reel arm -30 to 0 degrees, start -25")
    mv = tools["reelArmMove"]
    c = mv.find("controls")
    t = mv.find("translation")
    check(c.get("axis") == "AXIS_CUTTER_REEL" and c.get("invertAxis") == "true", "VEH-300 reel position axis")
    check((t.get("transMin"), t.get("transMax"), t.get("startTrans")) == ("-0.372", "0", "-0.2"),
          "VEH-300 reel moves -0.372 to 0, start -0.2")
    anim = {a.get("node"): a for a in VEH.findall("mower/animationNodes/animationNode")}
    check(anim["reel"].get("rotSpeed") == "250" and anim["reelPart"].get("rotSpeed") == "250",
          "VEH-310 the reel turns at 250")
    check(anim["beltCenter"].get("scrollSpeed") == "1.296" and anim["beltMain"].get("scrollSpeed") == "1.080",
          "VEH-310 belts scroll 1.296 and 1.080")
    ta = VEH.find("turnOnVehicle/turnedOnAnimation")
    check(ta.get("name") == "knifeAnimation" and ta.get("speedScale") == "8", "VEH-320 knifeAnimation at speed 8")
    ka = VEH.find("animations/animation[@name='knifeAnimation']")
    check(ka.get("looping") == "true", "VEH-320 the knife animation loops")
    knives = [p for p in ka.findall("part") if p.get("node") == "knifesMove"]
    check([(p.get("startTrans"), p.get("endTrans")) for p in knives] == [("-0.030 0 0", "0.030 0 0"),
                                                                         ("0.030 0 0", "-0.030 0 0")],
          "VEH-320 the knives move 0.030 m to each side")
    canola = [(p.get("node"), p.get("startTime"), p.get("endTime"), p.get("startTrans"), p.get("endTrans"))
              for p in ka.findall("part") if p.get("node").startswith("canolaKnifes")]
    check(canola == [("canolaKnifesLeft01", "0.0", "0.5", "0 0 0", "0 0 -0.085"),
                     ("canolaKnifesLeft01", "0.5", "1.0", "0 0 -0.085", "0 0 0"),
                     ("canolaKnifesLeft02", "0.0", "0.5", "0 0 0", "0 0 0.085"),
                     ("canolaKnifesLeft02", "0.5", "1.0", "0 0 0.085", "0 0 0"),
                     ("canolaKnifesRight01", "0.0", "0.5", "0 0 0", "0 0 -0.085"),
                     ("canolaKnifesRight01", "0.5", "1.0", "0 0 -0.058", "0 0 0"),
                     ("canolaKnifesRight02", "0.0", "0.5", "0 0 0", "0 0 0.085"),
                     ("canolaKnifesRight02", "0.5", "1.0", "0 0 0.058", "0 0 0")],
          "VEH-320 the canola knife parts are the base game HD50F's (right return parts list 0.058 m)")
    check(len(ka.findall("part")) == len(knives) + len(canola), "VEH-320 the knife animation moves only the knives")
    check(ka.get("isKeyframe") == "true", "VEH-320 the knife animation is a keyframe animation")
    keys = keyframe_translations(ka)
    for node, out in (("canolaKnifesLeft01", -0.085), ("canolaKnifesLeft02", 0.085),
                      ("canolaKnifesRight01", -0.085), ("canolaKnifesRight02", 0.085)):
        check(keys[node] == [(0, 0.0), (500, out), (1000, 0.0)],
              "VEH-320 %s moves 0.085 m out and back with no jump (keys %s)" % (node, keys[node]))


def keyframe_translations(animation):
    """The z translation keys the game builds per node for an isKeyframe animation, as
    AnimatedVehicle:loadStaticAnimationPart does: a part's start key is only added when the node's curve is empty
    (maxTime 0) or doesn't already end at that time; its end key the same way."""
    curves = {}
    for p in animation.findall("part"):
        curve = curves.setdefault(p.get("node"), [])
        for t, v in ((p.get("startTime"), p.get("startTrans")), (p.get("endTime"), p.get("endTrans"))):
            if t is None:
                continue
            ms = int(round(float(t) * 1000))
            max_time = curve[-1][0] if curve else 0
            if max_time == 0 or max_time != ms:
                curve.append((ms, round(float(v.split()[2]), 4)))
    return curves


def test_reel_linkage():
    tools = {t.get("node"): t for t in VEH.findall("cylindered/movingTools/movingTool")}
    deps = {n: [d.get("node") for d in t.findall("dependentPart")] for n, t in tools.items()}
    check(deps == {"reelArm": ["reelArmHydraulic01", "reelArmHydraulic02"], "reelArmMove": ["reelArmMovePart01"],
                   "reelPart": ["spikes%02dPart" % i for i in range(1, 7)]},
          "VEH-330 the reel arm carries its cylinders, the slide its linkage, the reel its six tine bars")
    parts = {p.get("node"): p for p in VEH.findall("cylindered/movingParts/movingPart")}
    for i in (1, 2):
        p = parts.get("reelArmHydraulic%02d" % i)
        check(p is not None and p.get("referencePoint") == p.get("referenceFrame") == "reelArmHydraulic%02dRef" % i
              and [t.get("node") for t in p.findall("translatingPart")] == ["reelArmHydraulic%02dPunch" % i],
              "VEH-330 hydraulic cylinder %d follows the reel arm and extends its piston" % i)
    for i in range(1, 7):
        bar, tine = parts.get("spikes%02dPart" % i), parts.get("spikes%02d" % i)
        check(bar is not None and bar.get("referencePoint") == "spikes%02dRef" % i
              and bar.get("localReferencePoint") == "spikes%02d" % i
              and bar.get("referenceFrame") == "spikes%02dPartRefFrame" % i
              and [d.get("node") for d in bar.findall("dependentPart")] == ["spikes%02d" % i],
              "VEH-330 tine bar %d turns with the reel and carries its tines" % i)
        check(tine is not None and tine.get("referencePoint") == "spikes%02dRef" % i
              and tine.get("referenceFrame") == "spikes%02dRefFrame" % i,
              "VEH-330 tines %d stay aimed at their reference point" % i)
    m1, m2 = parts.get("reelArmMovePart01"), parts.get("reelArmMovePart02")
    check(m1 is not None and m2 is not None and m1.get("referencePoint") == m2.get("referencePoint") == "reelArmMovePart02Ref"
          and [d.get("node") for d in m1.findall("dependentPart")] == ["reelArmMovePart02"],
          "VEH-330 the reel position slide carries reelArmMovePart01 and 02")
    check(len(parts) == 16, "VEH-330 16 moving parts in all (%d)" % len(parts))


def test_turn_on_ai_wear():
    t = VEH.find("turnOnVehicle")
    check(t.get("turnedOnByAttacherVehicle") == "false" and t.get("toggleButton") == "IMPLEMENT_EXTRA",
          "VEH-400 turned on by itself with IMPLEMENT_EXTRA")
    check(t.get("turnOnText") == "$l10n_px150_turnOn" and t.get("turnOffText") == "$l10n_px150_turnOff",
          "VEH-400 the turn on and off texts")
    check(t.get("aiRequiresTurnOn") == "true", "VEH-400 the AI turns it on")
    ai = VEH.find("ai")
    check(ai.find("areaMarkers").attrib == {"leftNode": "aiMarkerLeft", "rightNode": "aiMarkerRight",
                                            "backNode": "aiMarkerBack"}, "VEH-500 AI area markers")
    check(ai.find("collisionTrigger").get("useSize") == "true" and ai.find("agentAttachment").get("useSize") == "true",
          "VEH-500 collision trigger and agent attachment from the size")
    w = VEH.find("wearable").attrib
    check(w == {"wearDuration": "480", "workMultiplier": "5", "fieldMultiplier": "2"}, "VEH-600 wear 480, x5, x2")
    wa = VEH.find("washable").attrib
    check(wa == {"dirtDuration": "90", "washDuration": "1", "workMultiplier": "4", "fieldMultiplier": "2"},
          "VEH-600 dirt 90, x4, x2, wash 1")
    b = VEH.find("foliageBending/bendingNode").attrib
    check(b == {"minX": "-8.0", "maxX": "8.0", "minZ": "-1.2", "maxZ": "0.35", "yOffset": "0.2"},
          "VEH-610 foliage bending box")


def test_integrity():
    node_attrs = ("node", "linkNode", "startNode", "widthNode", "heightNode", "leftNode", "rightNode", "backNode",
                  "referencePoint", "referenceFrame", "localReferencePoint", "topReferenceNode",
                  "bottomArmLeftNode", "bottomArmRightNode", "effectNode")
    used = set()
    for el in VEH.iter():
        if el.tag in ("i3dMapping",):
            continue
        for k in node_attrs:
            v = el.get(k)
            if v and el.tag not in ("effectMesh",):
                used.add(v)
        if el.tag == "actionSound" and el.get("nodes"):
            used.update(el.get("nodes").split())
    missing = sorted(u for u in used if u not in MAPPINGS)
    check(not missing, "VEH-700 every node name the vehicle XML uses has an i3d mapping (missing %s)" % missing)
    check(len(MAPPINGS) == 109, "VEH-710 109 i3d mappings (%d)" % len(MAPPINGS))
    for mid, node in MAPPINGS.items():
        try:
            n = resolve(node)
            name = n.get("name")
        except (IndexError, ValueError):
            name = None
        check(name == mid, "VEH-710 i3d mapping %s (%s) points to the node %s" % (mid, node, mid))


# ------------------------------------------------------------------------------------------------------ SWATH
def test_swaths():
    fts = SWATHS.findall("fillTypes/fillType")
    check([f.get("name") for f in fts] == ["PX150_RYE_SWATH", "PX150_TRITICALE_SWATH"],
          "SWATH-010 two fill types PX150_RYE_SWATH and PX150_TRITICALE_SWATH")
    titles = {"PX150_RYE_SWATH": "$l10n_px150_ryeSwath", "PX150_TRITICALE_SWATH": "$l10n_px150_triticaleSwath"}
    tex = {"PX150_RYE_SWATH": "rye", "PX150_TRITICALE_SWATH": "triticale"}
    for f in fts:
        n = f.get("name")
        check(f.get("title") == titles[n], "SWATH-010 %s title" % n)
        check(f.get("showOnPriceTable") == "false" and f.get("unitShort") == "$l10n_unit_literShort",
              "SWATH-010 %s in liters, not on the price table" % n)
        check(f.find("physics").attrib == {"massPerLiter": "0.84", "maxPhysicalSurfaceAngle": "50"},
              "SWATH-020 %s weighs 0.84 per liter, surface angle 50" % n)
        check(f.find("economy").get("pricePerLiter") == "0.041", "SWATH-020 %s worth 0.041 per liter" % n)
        check(f.find("image").get("hud") == "$dataS/menu/hud/fillTypes/hud_fill_wheatCut.png",
              "SWATH-030 %s uses the wheat swath HUD icon" % n)
        t = f.find("textures").attrib
        check(t.get("diffuse") == "textures/%sSwath_diffuse.dds" % tex[n]
              and t.get("distance") == "textures/%sSwathDistance_diffuse.dds" % tex[n],
              "SWATH-030 %s has its own color textures" % n)
        check(t.get("normal") == "$data/fillPlanes/wheatCut_normal.png"
              and t.get("height") == "$data/fillPlanes/wheatCut_height.png"
              and t.get("displacement") == "$data/fillPlanes/wheatCut_displacement.png",
              "SWATH-030 %s uses the wheat swath normal, height and displacement maps" % n)
        check((t.get("displacementMaxHeight"), t.get("firmness"), t.get("viscosity")) == ("0.2", "0.3", "0.5"),
              "SWATH-030 %s displacement 0.2, firmness 0.3, viscosity 0.5" % n)
    for crop in ("rye", "triticale"):
        check(dds("textures/%sSwath_diffuse.dds" % crop)[:5] == (1024, 1024, 9, b"DX10", 98),
              "SWATH-040 %sSwath_diffuse.dds is 1024x1024 BC7 with 9 mipmaps" % crop)
        check(dds("textures/%sSwathDistance_diffuse.dds" % crop)[:5] == (256, 256, 7, b"DX10", 98),
              "SWATH-040 %sSwathDistance_diffuse.dds is 256x256 BC7 with 7 mipmaps" % crop)
    hts = HEIGHTS.findall("densityMapHeightTypes/densityMapHeightType")
    check([h.get("fillTypeName") for h in hts] == ["PX150_RYE_SWATH", "PX150_TRITICALE_SWATH"],
          "SWATH-050 heap types for both swaths")
    for h in hts:
        check({k: v for k, v in h.attrib.items() if k != "fillTypeName"}
              == {"maxSurfaceAngle": "35", "fillToGroundScale": "6.0", "allowsSmoothing": "false"},
              "SWATH-050 %s heap angle 35, scale 6.0, no smoothing" % h.get("fillTypeName"))
        check(h.find("collision").attrib == {"scale": "0.35", "baseOffset": "0.10", "minOffset": "0.10",
                                             "maxOffset": "1.20"}, "SWATH-050 %s heap collision" % h.get("fillTypeName"))
    effs = EFFECTS.findall("motionPathEffect")
    check([(e.get("effectClass"), e.get("effectType"), e.get("filename")) for e in effs]
          == [("TypedMotionPathEffect", "PICKUPIN", "$data/effects/pickup/pickupIN.i3d"),
              ("TypedMotionPathEffect", "PICKUPOUT", "$data/effects/pickup/pickupOUT.i3d")],
          "SWATH-060 the base game's pickup in and out effects")
    for e, speed, meshes in zip(effs, ("1.4", "0.65"), (12, 1)):
        td = e.find("typeDefinition")
        check(td.get("fillTypes") == "PX150_RYE_SWATH PX150_TRITICALE_SWATH" and td.get("speedScale") == speed,
              "SWATH-060 %s for exactly the two swaths at speed scale %s" % (e.get("effectType"), speed))
        check(len(e.findall("effectMeshes/effectMesh")) == meshes, "SWATH-060 %s has %d meshes"
              % (e.get("effectType"), meshes))
        mats = e.findall("effectMaterials/effectMaterial")
        check(len(mats) == 1 and mats[0].get("fillTypes") == "PX150_RYE_SWATH PX150_TRITICALE_SWATH"
              and mats[0].get("node") == "0|1|0",
              "SWATH-060 %s straw material for both swaths" % e.get("effectType"))


def main():
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
    print("test_data: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
