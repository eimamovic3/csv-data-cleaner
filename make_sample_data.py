"""Creates a deliberately messy customer list to demonstrate the cleaner."""

from pathlib import Path

ROWS = [
    "  First Name ;Last Name;E-mail;Phone;City;Signup Date",
    "amra;hodzic;Amra.Hodzic@gmail.com;061 234-567;sarajevo;03.11.2026",
    "  Amra ;Hodžić;amra.hodzic@GMAIL.com ;+387 61 234 567;Sarajevo;2026-11-03",
    "TARIK;begic;tarik.begic@outlook.com;00387 62 111 222; MOSTAR ;11/15/2026",
    "lejla;kovac;lejla.kovac@yahoo;063-555-123;tuzla;15.11.2026",
    ";;;;;",
    "Mirza;Salihović;mirza@firma.ba;(033) 444 555;zenica;Nov 20 2026",
    "mirza;salihovic;mirza@firma.ba;033444555;Zenica;20.11.2026",
    "Ajla;Mehić;ajla.mehic@gmail.com;12345;banja luka;not sure",
    "kenan;Imamović;kenan.i@hotmail.com;+38765987654;bihać;2026-12-01",
    "kenan;Imamović;kenan.i@hotmail.com;+38765987654;bihać;2026-12-01",
    "Selma;Džafić;;061 999 000;Sarajevo;  05.12.2026  ",
]

out = Path("sample_data")
out.mkdir(exist_ok=True)
(out / "customers_messy.csv").write_text("\n".join(ROWS) + "\n", encoding="cp1250")
print("Created sample_data/customers_messy.csv")
