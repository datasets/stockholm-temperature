People have measured the temperature at Stockholm's old observatory since 1756, and the seven warmest years have all come since 2014. The last 30 years averaged 7.4°C, against 5.6°C in the record's first hundred. That is with the warmth of the growing city taken out. This dataset gives the average temperature for every month and year.

Updated monthly from the Swedish weather service, SMHI. The latest month is November 2026.

## What stands out

- **2020 was the warmest year by far**, at 9.0°C. Next came 2025, at 8.4°C. Before 2014 no year had reached 8°C.
- **Winters have warmed most.** December to February is now 2.3°C warmer on average than in 1757–1856. Summer is up by about 1°C.
- **Cool years have almost gone.** Only one year since 1988, 2010, was cooler than the average of the first hundred.
- **The coldest year was 1867**, at 3.2°C. The coldest month was January 1814, at −14.3°C, and the warmest July 2018, at 21.5°C.

## Data

- `data/yearly.csv`: one row per year, with the average, the average of the past 30 years and the four seasons. Start here.
- `data/monthly.csv`: one row per month since January 1756.
- `data/seasons.csv`: each season's average in 1757–1856 and in the latest 30 years.

There are two versions of the temperature:

- `temperature_adjusted` is best for comparing across centuries. It takes out the warmth of the city and corrects the early summers.
- `temperature_measured` is what the thermometer at the site showed. It has been about 0.8°C higher than the adjusted figure since the 1960s.

## Caveats

- **The adjustment is an estimate.** Anders Moberg of Stockholm University worked it out in the late 1990s by comparing the site with stations around it, and says it needs more study.
- **Early summers are the least certain.** Old thermometers were probably warmed by the sun, so Moberg lowers May to August before 1859 by 0.3 to 0.7°C. He calls this an "ad hoc judgement". Without it, summers would have warmed by less than half as much.
- **We carry the record on from 2021.** Moberg's version ends in 2020. From then on we use SMHI's figures for the same site and take off the same amount for the city as he did, month by month. For 2013 to 2020 the two sources agree to within 0.1°C.
- **Some early days were filled in.** Parts of 1756 and 1763 come from Uppsala, and 1819–1825 is corrected for a faulty thermometer.
- **One place, not all of Sweden.**

For another long record, see [England's temperature since 1659](https://datahub.io/core/central-england-temperature).

## Source and licence

To 2020: Anders Moberg (2021), [Stockholm Historical Weather Observations: Monthly mean air temperatures since 1756](https://doi.org/10.17043/stockholm-historical-monthly-temperature-3), version 3, Bolin Centre Database. From 2021: SMHI, [monthly mean temperature](https://www.smhi.se/data/hitta-data-for-en-plats/ladda-ner-vaderobservationer), station 98230. Retrieved 23 December 2026. The files as downloaded are in [`archive/`](https://github.com/datasets/stockholm-temperature/tree/main/archive).

Licence: Moberg's record is under the [Open Data Commons Attribution License](https://opendatacommons.org/licenses/by/1-0/) (ODC-By). SMHI's [terms](https://www.smhi.se/data/om-smhis-data/villkor-for-anvandning) put its open data under Creative Commons Attribution 4.0. Please credit both. DataHub joined the two, applied the city adjustment from 2021 and worked out the averages.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/stockholm-temperature/blob/main/.github/workflows/update.yml) downloads SMHI's figures on the 6th of each month. The build stops if a month is missing or the two sources no longer agree for 2013 to 2020. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
