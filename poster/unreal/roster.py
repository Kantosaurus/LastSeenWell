"""Who the MetaHuman loops build: (asset name, engine preset). Assets land at /Game/Characters/<Name>/<Name>
and /Game/MetaHumans/<Name>/BP_<Name>. The loops skip names already in rigged/textured/built.txt.
The poster cast (2026-11-26), then the game's side roles and shared extras (2026-12-08)."""
ROSTER = [("Rhea", "Tuya"), ("Julian", "Mateo"), ("Leo", "Bo"), ("Vance", "Bruce"), ("Kessler", "Etta"), ("Claire", "Celeste"),
          ("Agnes", "Grace"), ("Priya", "Asha"), ("Faizal", "Trey"), ("Wren", "Aera"),
          ("Kelvin", "Kelvin"), ("Walter", "Walter"), ("Lani", "Lani"), ("Sunita", "Sunita"), ("Jorge", "Jorge"), ("Vivian", "Vivian")]
NAMES = [n for n, _ in ROSTER]

if __name__ == "__main__":
    print(len(ROSTER))
