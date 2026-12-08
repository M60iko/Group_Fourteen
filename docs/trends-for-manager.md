# Trends and seasonality: three findings for production planning

*Team Cinnamon · for the operations manager · based on sales from July 2013 to July 2018*

## 1. Summer is high season, but confectionery peaks in February

![Shape of the year per product group](../1_DatasetCharacteristics/figures/rebecca_ts_all_groups_year_sma_panels.png)

Croissants sell about three times as much per day in August as in December, rolls about twice as much, and bread and cakes also peak in late July and August. Confectionery is the exception: its peak is in mid-February (possibly carnival pastries) and its low is in June.

**For planning:** set the base amount for each group by the time of year, and raise croissants and rolls from July on. Do not carry the summer level of confectionery over from February.

## 2. The weekday matters more than anything else in a normal week

![Bread by weekday, summer and winter](../1_DatasetCharacteristics/figures/rebecca_ts_bread_weekday.png)

Bread sells about 40 % less on Sundays than on an average day and about 20 % more on Saturdays; Monday and Thursday are also strong. Sunday is the weakest bread day in summer and winter alike; the Saturday peak is strongest in summer. Rolls behave differently: Sunday is their best day.

**For planning:** plan each group by weekday. This is what "same weekday last week" already does; it works on normal weeks, but it fails on the days before public holidays (Maundy Thursday, Easter Saturday, 23/24 December, New Year's Eve), when bread sells up to three times a normal day, and again one week later, when the rule repeats the holiday amount.

## 3. Seasonal bread doubles in late November

![Seasonal bread per week before Christmas](../1_DatasetCharacteristics/figures/rebecca_ts_seasonal_profile.png)

In its first three weeks (until mid-November) seasonal bread sells about 40 – 45 per day. Around the Sunday before Advent it almost doubles to 80 – 95 per day and stays there until Christmas, then falls back. Every season brings a similar total (about 3,700 – 4,100). It does not seem to take sales away from normal bread; it comes on top.

**For planning:** start seasonal bread with small amounts, double them in the last week of November, and reduce after Christmas. Single days in the same week still vary a lot (about 35 – 125), so keep some flexibility.
