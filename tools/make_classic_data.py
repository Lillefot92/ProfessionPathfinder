"""Builds tools/data/classic_trainer_recipes.txt and classic_spell_quests.txt
from the cmangos classic-db dump (https://github.com/cmangos/classic-db,
Full_DB/ClassicDB_1_12_1_*.sql.gz) and wago.tools SpellEffect.csv.

Usage: make_classic_data.py ClassicDB.sql.gz SpellEffect.csv

Trainers teach recipes through a "teaching" spell; SpellEffect rows with
Effect 36 (LEARN_SPELL) give the recipe it teaches. Facts only (spell and
quest numbers) are kept."""
import csv, gzip, re, sys

dump, effects = sys.argv[1], sys.argv[2]
LINES = {129, 164, 165, 171, 185, 186, 197, 202, 333, 356, 182, 393}
teach = {}
for r in csv.DictReader(open(effects, encoding="utf-8")):
    if r.get("Effect") == "36": teach[int(r["SpellID"])] = int(r["EffectTriggerSpell"] or 0)

def rows(values):
    i, n = 0, len(values)
    while i < n:
        if values[i] != "(":
            i += 1; continue
        i += 1; row, cur, inq = [], "", False
        while i < n:
            c = values[i]
            if inq:
                if c == "\\": cur += values[i + 1]; i += 2; continue
                if c == "'": inq = False
                else: cur += c
                i += 1; continue
            if c == "'": inq = True
            elif c == ",": row.append(cur); cur = ""
            elif c == ")": row.append(cur); i += 1; break
            else: cur += c
            i += 1
        yield row

trainer, quests, cols, inside = {}, {}, [], False
trainer_npcs, templates, tcols, tinside, trows = {}, {}, [], False, []
with gzip.open(dump, "rt", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("INSERT INTO `npc_trainer"):
            for m in re.finditer(r"\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)", line):
                e, sp, _, rs, _, _ = map(int, m.groups())
                if rs in LINES and teach.get(sp):
                    trainer.setdefault(teach[sp], set()).add(rs)
                    trows.append((line.startswith("INSERT INTO `npc_trainer_template`"), e, teach[sp]))
        if line.startswith("CREATE TABLE `creature_template`"): tinside = True; continue
        if tinside:
            m = re.match(r"\s+`(\w+)`", line)
            if m: tcols.append(m.group(1))
            if line.startswith(")"): tinside = False
        if line.startswith("INSERT INTO `creature_template`"):
            tix = {c: i for i, c in enumerate(tcols)}
            for row in rows(line[line.index("VALUES") + 6:]):
                t = int(row[tix["TrainerTemplateId"]] or 0)
                if t: templates.setdefault(t, []).append(int(row[tix["Entry"]]))
        if line.startswith("CREATE TABLE `quest_template`"): inside = True; continue
        if inside:
            m = re.match(r"\s+`(\w+)`", line)
            if m: cols.append(m.group(1))
            if line.startswith(")"): inside = False
        if line.startswith("INSERT INTO `quest_template`"):
            ix = {c: i for i, c in enumerate(cols)}
            for row in rows(line[line.index("VALUES") + 6:]):
                for col in ("RewSpell", "RewSpellCast"):
                    s = int(row[ix[col]] or 0)
                    if s: quests.setdefault(teach.get(s, s), set()).add(int(row[ix["entry"]]))

for is_tmpl, e, rec in trows:
    for n in (templates.get(e, []) if is_tmpl else [e]):
        trainer_npcs.setdefault(rec, set()).add(n)
with open("tools/data/classic_trainer_recipes.txt", "w") as f:
    f.write("# Recipe spells profession trainers teach in the original game (1.12), from the\n# cmangos classic-db npc_trainer tables (teaching spells mapped to recipes via\n# SpellEffect LEARN_SPELL). Built by tools/make_classic_data.py.\n# One per line: spell skill-lines | NPCs that teach it\n")
    for k in sorted(trainer): f.write("%d %s | %s\n" % (k, ",".join(map(str, sorted(trainer[k]))), " ".join(map(str, sorted(trainer_npcs.get(k, ()))))))
with open("tools/data/classic_spell_quests.txt", "w") as f:
    f.write("# Quests that teach a recipe directly (no plans item), from the cmangos classic-db\n# quest_template RewSpell/RewSpellCast. Built by tools/make_classic_data.py. spell quest quest ...\n")
    for k in sorted(quests): f.write("%d %s\n" % (k, " ".join(map(str, sorted(quests[k])))))
print("trainer recipes:", len(trainer), "quest-taught spells:", len(quests))
