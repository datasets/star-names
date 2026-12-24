# Provenance

All files retrieved 23 December 2026 with the User-Agent `DataHub (+https://datahub.io)`. The three web pages are kept on disk but not committed, because they carry long notes on each name that this dataset does not republish. `IAU-CSN.txt` is committed: the build uses it to check positions.

| File | URL | sha256 |
|---|---|---|
| modern-iau-star-names.html | https://exopla.net/star-names/modern-iau-star-names/ | aee9ede680a7944dae90d43679028844a7a19127da16607ecbf043059b675562 |
| naked-eye-catalog.html | https://exopla.net/star-names/database/naked-eye-catalog/ | 6033abd74c095af5d0681d8808eeb876297686fcaeb0a6da92b64fca8b8072d6 |
| wgsn-faints.html | https://exopla.net/star-names/database/wgsn-faints/ | 0c49b4d3e5053b59fe3b7d3394a23c3c0bb32fe18fe91f5008e73ef8d1a535d9 |
| IAU-CSN.txt | https://www.pas.rochester.edu/~emamajek/WGSN/IAU-CSN.txt | 84fac0c90f1b19abc491c2793469e0caa7b003ad1bc93a790ca41147010d0eb0 |

## Terms

- exopla.net, IAU Catalog of Star Names, "CSN Usage (Credits)": "IAU-star names are free to use and not subject to copyright or intellectual property licensing; they are scientific standards [...], belong to the public domain and are not owned by anybody (neither the IAU nor WGSN)." For texts and images of the group's documentation: "you would have to respect a Creative Commons license (CC BY normally, with a few exceptions that are CC0)".
- iau.org, Public Licensing Policy, https://www.iau.org/Iau/Iau/Copyright.aspx: "The images, videos and web texts on iau.org are released under the Creative Commons Attribution 4.0 International license".
- `IAU-CSN.txt` header: "All IAU-produced products (Images, Videos, Texts) are released under Creative Commons Attribution (i.e. free to use in all perpetuity, world-wide, as long as the source is mentioned)."
- robots.txt: exopla.net allows all but one unrelated page; www.pas.rochester.edu has no restrictions.

## Six dates corrected

The live list prints the wrong adoption date for Copernicus, Tonatiuh, Markab, Yed Prior, Aljanah and Jishui. The dates used are those in the group's 2022 edition (`IAU-CSN.txt`) and in WGSN Bulletins 1 and 2 (https://www.pas.rochester.edu/~emamajek/WGSN/). The build stops if any other date differs between the list and the 2022 edition, except Mazaalai.

## One value from elsewhere

The position of Matza (HIP 65426) is from the Hipparcos Catalogue (ESA 1997): the list leaves it blank and the group's faint-star table prints a wrong right ascension.
