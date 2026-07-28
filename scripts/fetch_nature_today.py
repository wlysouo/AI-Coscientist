import requests

urls = [
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=FIRST_PDATE:2026-07-25%20AND%20(JOURNAL:%22Nature%22%20OR%20JOURNAL:%22Nature%20Communications%22%20OR%20JOURNAL:%22Nature%20Medicine%22%20OR%20JOURNAL:%22Nature%20Genetics%22%20OR%20JOURNAL:%22Nature%20Biotechnology%22%20OR%20JOURNAL:%22Nature%20Neuroscience%22%20OR%20JOURNAL:%22Nature%20Microbiology%22%20OR%20JOURNAL:%22npj%20Genomic%20Medicine%22%20OR%20JOURNAL:%22Nature%20Biomedical%20Engineering%22%20OR%20JOURNAL:%22Scientific%20Reports%22%20OR%20JOURNAL:%22Blood%20Cancer%20Journal%22)&resultType=core&pageSize=50&format=json",
    "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=FIRST_PDATE:2026-07-25%20AND%20(SRC:MED%20OR%20SRC:PMC)%20AND%20(TITLE:%22RNA%22%20OR%20TITLE:brain%20OR%20TITLE:cancer%20OR%20TITLE:immune%20OR%20TITLE:atherosclerosis%20OR%20TITLE:dementia)&resultType=core&pageSize=50&format=json",
]

for url in urls:
    r = requests.get(url, timeout=60)
    print("STATUS", r.status_code)
    data = r.json()
    hits = data.get("resultList", {}).get("result", [])
    print("HITS", len(hits), "TOTAL", data.get("hitCount"))
    for h in hits:
        print("---")
        print(h.get("journalTitle"), "|", h.get("firstPublicationDate"))
        print(h.get("title"))
        print(h.get("doi"))
        abs_text = h.get("abstractText") or ""
        print(abs_text[:300])
    print("====")
