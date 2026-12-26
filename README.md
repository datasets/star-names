In 2016 two in three official star names came from Arabic. Now it is one in three: 233 of the 694 names adopted by the International Astronomical Union (IAU) by 17 December 2026. The IAU has added 223 names since 2024, most of them from other traditions.

## What stands out

- **Chinese now leads the new names.** Since 2024 the list has gained 66 Chinese names and 26 Arabic ones. Latin added 18, Sumerian 16, English 15, Sanskrit 14 and ancient Egyptian 11, its first.
- **2026 was the busiest year since 2016.** The IAU adopted 164 names, against 40 in 2025 and none in 2021.
- **The public chose 147 of the names.** In three NameExoWorlds contests, countries named stars that have planets, in about 90 languages. Most of these stars are too faint for the naked eye.
- **The brightest star with no official name is Gamma Velorum**, in the southern constellation Vela. At magnitude 1.8 it is among the 40 brightest stars in the sky.

Taurus has the most named stars, 34. Seven of the 88 constellations have none: Caelum, Horologium, Hydrus, Musca, Pictor, Pyxis and Telescopium.

## Data

- `data/names.csv`: one row per name, with constellation, catalogue numbers, position, brightness, language, who chose it and the date adopted.
- `data/names-by-year.csv` and `data/names-by-language.csv`: the counts behind the charts.
- `data/corrections.csv`: every value we changed or filled in, with what the source printed.

Brightness is given as magnitude, where lower numbers are brighter. Positions are in degrees for the year 2000 (J2000).

For distance and colour, and for stars without names, see the [HYG catalogue of 120,000 stars](https://datahub.io/commons/hyg-star-database).

## Caveats

- **Some positions in the source are wrong, and we repaired them.** For 18 stars, Mizar and Mira among them, the printed position is off by anything from 0.3 to 135 degrees. We used the group's other tables instead, and filled 21 blank positions, most of them to two decimals only.
- **The date is when the IAU adopted the name, not its age.** Many names are centuries old.
- **Six dates in the list are wrong, and we corrected them** from the group's own bulletins and 2022 edition: Copernicus, Tonatiuh, Markab, Yed Prior, Aljanah and Jishui. For Mazaalai we keep the list's 24 February 2020; the group's 2022 edition says 1 March.
- **The brightness band is mostly ours.** The list states it for only 8 names. We filled in 667 from the group's other tables, nearly all of them V, visible light.
- **Language is the list's own label, tidied.** `language_as_published` has the original. A name with two languages counts under both, and 11 names have no stated language.
- **In a double star, a name usually belongs to one of the pair.** Izar and Pulcherrima are the two stars of Epsilon Boötis.

## Source and licence

[IAU Catalog of Star Names](https://exopla.net/star-names/modern-iau-star-names/), kept by the IAU Working Group on Star Names, retrieved 26 December 2026. The group says star names "belong to the public domain"; its texts are normally CC BY, and the [IAU's licensing policy](https://www.iau.org/Iau/Iau/Copyright.aspx) is CC BY 4.0. This dataset is CC BY 4.0. Credit the IAU Working Group on Star Names. The stories behind the names are at the source, not copied here.

## Upkeep

Updated monthly. The naming group meets around the middle of each month, and a job rebuilds the files on the 24th, checks them and publishes any new names. The figures above are as of 17 December 2026.
