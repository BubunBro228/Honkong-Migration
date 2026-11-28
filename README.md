# Hong Kong Migration 2015–2024

## Research question

How did Hong Kong’s net migration change between 2015 and 2024, and what might those changes mean for cooperation with Kazakhstan on talent attraction and investment?

The report looks at net migration, population indicators, and opportunities for cooperation with Kazakhstan. The 2026 news analysis provides recent context.

## Data sources

| Source | Period | Data in this repository |
| --- | --- | --- |
| [World Bank WDI — Net migration, indicator SM.POP.NETM](https://data.worldbank.org/indicator/SM.POP.NETM?locations=HK) | 2015–2024 | [Hong Kong migration series](WorldBank_HongKong_clean_2015-2024.csv) |
| [Hong Kong Census and Statistics Department — Population Growth by Component, Table 110-01003](https://www.censtatd.gov.hk/en/web_table.html?id=110-01003) | 2015–2024 | [Hong Kong demographic indicators](CSD_HongKong_clean_2015-2024.csv) |
| [HKSAR Government Press Releases](https://www.info.gov.hk/gia/ISD_public_Calendar_en.html) | April–November 2026 | [Source headlines](data/headlines_raw.csv) and [scored headlines](data/headlines_scored.csv) |

The World Bank series is annual. The report uses the C&SD mid-year series for the comparison across all ten years. The source files preserve the original reporting periods.

## Open the Power BI project

1. In GitHub, choose **Code → Download ZIP** and extract the entire archive.
2. Open [HongKong_Migration_2015-2024_Final.pbip](Power%20BI/HongKong_Migration_2015-2024_Final.pbip) using Power BI Desktop on Windows. Keep the adjacent `.Report` and `.SemanticModel` folders in place.
3. In Power BI, choose **Home → Transform data → Manage Parameters**. Set `DataFolder` to the full path of the extracted repository root, without a trailing backslash. The root is the folder that contains `README.md`, both migration CSVs, and the `data` folder.
4. Choose **Close & Apply** and **Home → Refresh**. The inputs contain 10 World Bank rows, 19 C&SD rows, and 128 scored headlines. The News Sentiment Analysis page should show 128 headlines.

## Report screenshots

- [Hong Kong Migration Trends](screenshots/09_Final_Page_1_Migration_Trends.png)
- [Demographics and Kazakhstan Opportunities](screenshots/11_Final_Page_2_Demographics_Opportunities.png)
- [News Sentiment Analysis](screenshots/18_Final_Page_3_News_Sentiment.png)
- [Model view](screenshots/04_Star_Schema.png) and [Data Validation](screenshots/07_DAX_Validation.png)

## News headline sentiment

We scored 128 unique English-language headlines from the HKSAR Government Press Releases archive with VADER in Google Colab. There were 61 positive, 38 neutral, and 29 negative headlines. Mean compound sentiment was 0.1375. The results describe the wording of the sampled government releases. A single government archive provides a limited view of news coverage.

- [Scored headlines](data/headlines_scored.csv)
- [Python script](python/sentiment_analysis.py) and [dependencies](python/requirements.txt)
- [AI-use log](AI-use-log.md)
