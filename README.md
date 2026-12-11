# GalsenAuto – Final Exam Project, Data Collection

Web scraping, data cleaning and deployment of a Streamlit application on cars for sale in Senegal.

* **Deployed app:** https://galsenauto.streamlit.app/
* **Video:** https://drive.google.com/file/d/11xlAqoJIrVxMBgt_HrYQ6Ekq22jq6lzu/view?usp=sharing

## Data sources

| Source | Url | Pages | Variables |
|---|---|---|---|
| Dakar-Auto | https://dakar-auto.com/senegal/voitures-4?&page=1 | 1 to the last page | brand, model, year, condition, price, mileage, transmission, fuel, owner, image_url, category |
| Gaaraas | https://www.gaaraas.com/fr/users/dakar-auto?page=1 | 1 to 100 | brand, model, year, price, mileage, gearbox, region |

## Content of the repository

| File | Task |
|---|---|
| `1_Scraping_Selenium_Dakar_Auto.ipynb` | Scraping and cleaning of Dakar-Auto with **Selenium only**, storage in the SQL database |
| `2_Scraping_Selenium_Gaaraas.ipynb` | Scraping and cleaning of Gaaraas with **Selenium only**, storage in the SQL database |
| `webscraper/sitemap_*.json` | Sitemaps of the no-code tool **Web Scraper** (Chrome extension) |
| `data/webscraper_*_raw.csv` | Raw (uncleaned) data exported from Web Scraper |
| `data/*_cleaned.csv` | Data cleaned in the notebooks |
| `data/cars_data.db` | **SQLite database**. While scraping with Selenium, each car is inserted (`INSERT` + `commit`) into `dakar_auto_scraped` / `gaaraas_scraped`; the cleaned data is stored in `dakar_auto` / `gaaraas`. The app does the same with the `*_app_scraped` and `*_app` tables |
| `app.py` | **Streamlit application** |
| `forms/XLSForm_Web_App_Evaluation.xlsx` | Evaluation form for **Kobo** (XLSForm) |

## The application

* **Home** – overview of the project, key figures and featured cars (photos scraped on Dakar-Auto).
* **Live scraping** – choose the number of pages in the sidebar and a website; Selenium scrapes the pages, each car
  is inserted into the SQL database while scraping, the data is cleaned and can be downloaded (task 3.3 – scrape).
* **Raw data** – preview and download the uncleaned data collected with Web Scraper (task 3.3 – download).
* **Market dashboard** – filters, key figures, charts, brand ranking and photo gallery of the data cleaned with
  Selenium (task 3.3 – dashboard).
* **Feedback** – links to the Kobo and Google Forms evaluation forms (task 3.3 – forms).

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

On Streamlit Cloud, `packages.txt` installs Chromium so that Selenium can run on the server.
