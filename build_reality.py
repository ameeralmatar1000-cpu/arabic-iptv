"""Build reality.m3u: free iptv-org channels (all countries) whose name or
category matches the words in reality_keywords.txt, grouped by country A-Z."""
from build_arabic import fetch, parse, attr, title, set_group

ALL_URL = "https://iptv-org.github.io/iptv/index.country.m3u"
CAT_URL = "https://iptv-org.github.io/iptv/index.category.m3u"
KEYWORDS_FILE = "reality_keywords.txt"
OUT = "reality.m3u"


def load_keywords():
    with open(KEYWORDS_FILE, encoding="utf-8") as f:
        return [l.strip().lower() for l in f if l.strip() and not l.startswith("#")]


def main():
    words = load_keywords()

    # Streams whose iptv-org category itself mentions a keyword (e.g. "Reality")
    cat_urls = set()
    for extinf, _, url in parse(fetch(CAT_URL)):
        if any(w in attr(extinf, "group-title").lower() for w in words):
            cat_urls.add(url)

    entries, seen = [], set()
    for extinf, extra, url in parse(fetch(ALL_URL)):
        name = title(extinf)
        if url in cat_urls or any(w in name.lower() for w in words):
            for country in (attr(extinf, "group-title") or "Undefined").split(";"):
                country = country.strip() or "Undefined"
                if (country, url) in seen:
                    continue
                seen.add((country, url))
                entries.append((country, name, set_group(extinf, country), extra, url))

    entries.sort(key=lambda e: (e[0] == "Undefined", e[0].lower(), e[1].lower()))
    out = ["#EXTM3U"]
    for _, _, extinf, extra, url in entries:
        out += [extinf, *extra, url]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"Reality: wrote {len(entries)} entries in {len({e[0] for e in entries})} countries")


if __name__ == "__main__":
    main()
