import json, os, re, datetime, anthropic

today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
PROMPT = f"""Create today's puzzle ({today}) for a daily chemistry game for European Baccalaureate (EB) students.
Follow the official EB Chemistry syllabus (S4-S7): atomic structure, periodic table, bonding, organic chemistry,
biochemistry, kinetics, equilibrium, acids/bases, redox, thermochemistry. Use only facts you are certain are correct.
Make exactly 10 'Name a/an ...' questions, level 1 (broad, everyday, e.g. 'type of macromolecule') rising to
level 10 (fundamental/niche, e.g. 'subatomic particle', 'quantum number'). Vary the topics.
Each question has 4-8 correct answers; 'p' is points 1-10: 1 = very common answer, 10 = rare answer.
'n' lists accepted spellings/synonyms in lowercase. 'info' is a one-sentence explanation.
Return ONLY JSON: {{"date":"{today}","questions":[{{"level":1,"topic":"","q":"","answers":[{{"n":[""],"p":1}}],"info":""}}]}}"""

client = anthropic.Anthropic()
for attempt in range(3):
    r = client.messages.create(model="claude-sonnet-5-5", max_tokens=6000,
                               messages=[{"role": "user", "content": PROMPT}])
    txt = re.sub(r"^```(json)?|```$", "", r.content[0].text.strip()).strip()
    try:
        d = json.loads(txt)
        assert len(d["questions"]) == 10
        for q in d["questions"]:
            assert q["q"] and len(q["answers"]) >= 3 and all(a["n"] for a in q["answers"])
        break
    except Exception as e:
        print("retry", e)
else:
    raise SystemExit("generation failed")

for name in (f"puzzles/{today}.json", "puzzles/latest.json"):
    json.dump(d, open(name, "w"), ensure_ascii=False, indent=1)
