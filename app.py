import base64
import os
import sqlite3

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By

# ---------------------------------------------------------------------------
# Links to the two evaluation forms (paste the links of your own forms here)
# ---------------------------------------------------------------------------
KOBO_FORM_URL = 'https://ee.kobotoolbox.org/x/ekjmWw3n'
GOOGLE_FORM_URL = 'https://docs.google.com/forms/d/e/1FAIpQLSdoNn3ii1spP9HKfSJ3cDkXC9o1H-_ApOv0xHZdqZcIl26nlA/viewform'

# database where the collected data is stored
DATABASE = 'data/cars_data.db'

# colors of the app: red for the brand, a neutral slate for the data, text inks for the text
ACCENT = '#e11d48'
BLUE = '#334155'
BLUE_LIGHT = '#cbd5e1'
INK = '#111827'
INK_SOFT = '#5b6577'
GRID = '#e8edf4'
FONT = 'Plus Jakarta Sans'

st.set_page_config(page_title='GalsenAuto', page_icon='logo.png', layout='wide')

# logo of the app (used in the sidebar and on the home page)
with open('logo.png', 'rb') as file:
    LOGO = base64.b64encode(file.read()).decode()

# ---------------------------------------------------------------------------
# Style of the app
# ---------------------------------------------------------------------------
st.markdown(f'''
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,500,1,0&display=block');

.stApp *:not(span[role="img"]):not([data-testid="stIconMaterial"]):not(code):not(pre):not(.msr) {{
    font-family: '{FONT}', sans-serif !important;
}}
.stApp {{ background: #f6f6f7; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 2.2rem; max-width: 1320px; }}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0b0d12 0%, #161a22 100%);
    border-right: none;
}}
[data-testid="stSidebar"] * {{ color: #e5e7eb; }}
.brand {{ display: flex; align-items: center; gap: .7rem; padding: .3rem 0 1.6rem 0; }}
.brand-logo {{
    width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center;
    background: linear-gradient(135deg, #f43f5e, #be123c); font-weight: 800; font-size: 1.05rem; color: #fff !important;
    box-shadow: 0 6px 18px rgba(225, 29, 72, .45);
}}
.brand-name {{ font-weight: 800; font-size: 1.08rem; color: #fff !important; line-height: 1.1; }}
.brand-sub {{ font-size: .76rem; color: #9aa1ad !important; font-style: italic; }}
.brand-img {{ width: 46px; height: 46px; border-radius: 12px; flex-shrink: 0;
    box-shadow: 0 0 0 1px rgba(255, 255, 255, .14), 0 8px 22px rgba(225, 29, 72, .35); }}
.nav-title {{ font-size: .7rem; letter-spacing: .12em; text-transform: uppercase; color: #8a919c !important;
             margin: .2rem 0 .5rem .2rem; font-weight: 700; }}
[data-testid="stSidebar"] [role="radiogroup"] {{ gap: .25rem; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
    padding: .62rem .8rem; border-radius: 10px; width: 100% !important; transition: background .15s ease;
    margin: 0;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(255, 255, 255, .06); }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {{
    background: rgba(225, 29, 72, .16); box-shadow: inset 3px 0 0 #e11d48;
}}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
[data-testid="stSidebar"] [role="radiogroup"] label span[role="img"] {{ color: #fb7185; margin-right: .35rem; }}
[data-testid="stSidebar"] a {{ color: #fb7185 !important; text-decoration: none; }}
[data-testid="stSidebar"] [role="radiogroup"] label p {{ font-weight: 600; font-size: .93rem; }}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"] {{
    background: rgba(255, 255, 255, .08) !important; border: 1px solid rgba(255, 255, 255, .18) !important;
    border-radius: 10px;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] input {{
    color: #ffffff !important; -webkit-text-fill-color: #ffffff !important; font-weight: 700;
}}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{ color: #b9c8dc !important; font-size: .85rem; }}
.side-card {{
    margin-top: 1.6rem; padding: 1rem; border-radius: 14px; background: rgba(255, 255, 255, .05);
    border: 1px solid rgba(255, 255, 255, .08); font-size: .8rem; line-height: 1.55;
}}
.side-card b {{ color: #fff !important; }}

/* ---------- hero ---------- */
.hero {{
    position: relative; overflow: hidden; border-radius: 22px; padding: 2.1rem 2.4rem; margin-bottom: 1.6rem;
    background: radial-gradient(circle at 85% 20%, rgba(225, 29, 72, .30), transparent 42%),
                linear-gradient(130deg, #0b0d12 0%, #1a1d26 55%, #2b303b 100%);
    box-shadow: 0 18px 40px rgba(17, 24, 39, .18);
}}
.hero:after {{
    content: ''; position: absolute; right: -60px; bottom: -90px; width: 300px; height: 300px; border-radius: 50%;
    border: 46px solid rgba(255, 255, 255, .05);
}}
.hero-logo {{ width: 64px; height: 64px; border-radius: 16px; margin-bottom: .9rem;
    box-shadow: 0 0 0 1px rgba(255, 255, 255, .16), 0 10px 28px rgba(225, 29, 72, .4); }}
.hero-kicker {{ color: #fb7185; font-size: .78rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }}
.hero h1 {{ color: #fff; font-size: 2.15rem; font-weight: 800; margin: .35rem 0 .5rem 0; padding: 0; line-height: 1.15; }}
.hero p {{ color: #cfd3da; font-size: 1rem; max-width: 640px; margin: 0; }}
.chips {{ display: flex; flex-wrap: wrap; gap: .5rem; margin-top: 1.2rem; }}
.chip {{
    background: rgba(255, 255, 255, .1); border: 1px solid rgba(255, 255, 255, .16); color: #eaf2ff;
    padding: .32rem .8rem; border-radius: 999px; font-size: .8rem; font-weight: 600;
}}

.msr {{ font-family: 'Material Symbols Rounded' !important; font-weight: normal; font-style: normal;
        line-height: 1; letter-spacing: normal; text-transform: none; white-space: nowrap; direction: ltr;
        -webkit-font-smoothing: antialiased; font-feature-settings: 'liga'; }}

/* ---------- hero with a photo ---------- */
.hero-content {{ position: relative; z-index: 2; }}
.hero-photo {{
    position: absolute; top: 0; right: 0; bottom: 0; width: 42%; z-index: 1; background-size: cover;
    background-position: center; opacity: .5;
    -webkit-mask-image: linear-gradient(to right, transparent 0%, rgba(0, 0, 0, .35) 30%, #000 70%);
    mask-image: linear-gradient(to right, transparent 0%, rgba(0, 0, 0, .35) 30%, #000 70%);
}}
.hero.home {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 2rem; align-items: center; padding: 2.6rem 2.6rem; }}
.collage {{ position: relative; height: 300px; z-index: 2; }}
.collage img {{
    position: absolute; object-fit: cover; border-radius: 18px; border: 4px solid rgba(255, 255, 255, .9);
    box-shadow: 0 20px 45px rgba(0, 0, 0, .35);
}}
.collage img {{ --r: 0deg; transform: rotate(var(--r)); transition: transform .35s ease, box-shadow .35s ease; }}
.collage img:nth-child(1) {{ --r: -4deg; width: 62%; height: 72%; left: 0; top: 4%;
    animation: slide-in .8s ease-out both, float 6s ease-in-out .8s infinite; }}
.collage img:nth-child(2) {{ --r: 3deg; width: 55%; height: 62%; right: 0; top: 0; z-index: 2;
    animation: slide-in .8s ease-out .15s both, float 7s ease-in-out 1s infinite; }}
.collage img:nth-child(3) {{ --r: -1deg; width: 52%; height: 58%; left: 24%; bottom: 0; z-index: 3;
    animation: slide-in .8s ease-out .3s both, float 6.5s ease-in-out 1.2s infinite; }}
/* the photo under the mouse comes to the front, straight and a bit bigger */
.collage img:hover {{ animation-play-state: paused; transform: rotate(0deg) scale(1.06); z-index: 5;
    box-shadow: 0 26px 60px rgba(225, 29, 72, .35); }}
@keyframes slide-in {{ from {{ opacity: 0; transform: translateY(40px) rotate(var(--r)); }}
                       to {{ opacity: 1; transform: translateY(0) rotate(var(--r)); }} }}
@keyframes float {{ 0%, 100% {{ transform: translateY(0) rotate(var(--r)); }}
                    50% {{ transform: translateY(-10px) rotate(var(--r)); }} }}
.price-pill {{
    position: absolute; z-index: 4; right: 4%; bottom: 8%; background: #fff; color: {INK}; border-radius: 14px;
    padding: .55rem .85rem; box-shadow: 0 12px 30px rgba(0, 0, 0, .3); font-size: .78rem; line-height: 1.35;
}}
.price-pill b {{ color: {ACCENT}; font-size: 1rem; }}
.price-pill {{ animation: pop .6s ease-out .7s both, pulse 2.8s ease-in-out 1.4s infinite; }}
@keyframes pop {{ from {{ opacity: 0; transform: scale(.7); }} to {{ opacity: 1; transform: scale(1); }} }}
@keyframes pulse {{ 0%, 100% {{ box-shadow: 0 12px 30px rgba(0, 0, 0, .3), 0 0 0 0 rgba(225, 29, 72, .45); }}
                    50% {{ box-shadow: 0 12px 30px rgba(0, 0, 0, .3), 0 0 0 10px rgba(225, 29, 72, 0); }} }}
@media (prefers-reduced-motion: reduce) {{ .collage img, .price-pill, .kpis.animated .kpi {{ animation: none !important; }} }}
@media (max-width: 1000px) {{ .hero.home {{ grid-template-columns: 1fr; }} .collage {{ height: 240px; }} }}

/* ---------- steps ---------- */
.steps {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; }}
.step {{
    background: #fff; border: 1px solid #e6ebf2; border-radius: 16px; padding: 1.2rem 1.2rem 1.1rem 1.2rem;
    box-shadow: 0 8px 24px rgba(17, 24, 39, .05); position: relative;
}}
.step .msr {{
    font-size: 1.6rem; color: {ACCENT}; background: #ffe4e8; width: 48px; height: 48px; border-radius: 14px;
    display: grid; place-items: center;
}}
.step-num {{ position: absolute; top: 1rem; right: 1.1rem; color: #c7d3e3; font-weight: 800; font-size: 1.6rem; }}
.step h4 {{ margin: .85rem 0 .25rem 0; padding: 0; color: {INK}; font-weight: 800; font-size: 1rem; }}
.step p {{ margin: 0; color: {INK_SOFT}; font-size: .86rem; line-height: 1.5; }}
@media (max-width: 900px) {{ .steps {{ grid-template-columns: repeat(2, 1fr); }} }}

/* ---------- featured strip ---------- */
.strip {{ display: flex; gap: 1rem; overflow-x: auto; padding: .3rem .1rem 1rem .1rem; scroll-snap-type: x mandatory; }}
.strip .car {{ flex: 0 0 270px; scroll-snap-align: start; }}
.strip::-webkit-scrollbar {{ height: 8px; }}
.strip::-webkit-scrollbar-thumb {{ background: #cfd9e6; border-radius: 8px; }}

/* ---------- cover of the source cards ---------- */
.cover {{
    height: 150px; border-radius: 12px; margin-bottom: .2rem; background-size: cover; background-position: center;
    position: relative; overflow: hidden;
}}
.cover.pattern {{
    background: radial-gradient(circle at 80% 20%, rgba(225, 29, 72, .40), transparent 45%),
                linear-gradient(130deg, #0b0d12, #2b303b);
    display: grid; place-items: center;
}}
.cover.pattern .msr {{ font-size: 4rem; color: rgba(255, 255, 255, .85); }}
.cover-badge {{
    position: absolute; left: .7rem; bottom: .7rem; background: rgba(11, 13, 18, .78); color: #fff;
    font-size: .72rem; font-weight: 700; padding: .25rem .6rem; border-radius: 999px;
}}

/* ---------- section titles ---------- */
.section {{ display: flex; align-items: baseline; justify-content: space-between; margin: 1.6rem 0 .7rem 0; }}
.section h3 {{ font-size: 1.12rem; font-weight: 800; color: {INK}; margin: 0; padding: 0; }}
.section span {{ font-size: .84rem; color: {INK_SOFT}; }}

/* ---------- KPI cards ---------- */
.kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: .4rem 0 .4rem 0; }}
.kpi {{
    background: linear-gradient(140deg, #ffffff 0%, #fff5f7 55%, #ffe9ee 100%); border-radius: 16px;
    padding: 1.1rem 1.25rem; border: 1px solid #fbd9e0; position: relative; overflow: hidden;
    box-shadow: 0 1px 2px rgba(17, 24, 39, .04), 0 8px 24px rgba(225, 29, 72, .06);
    transition: transform .25s ease, box-shadow .25s ease;
}}
.kpi::after {{ content: ''; position: absolute; right: -30px; top: -30px; width: 110px; height: 110px;
    border-radius: 50%; background: radial-gradient(circle, rgba(225, 29, 72, .14), transparent 70%); }}
.kpi:hover {{ transform: translateY(-4px); box-shadow: 0 14px 34px rgba(225, 29, 72, .16); }}
.kpis.animated .kpi {{ animation: rise .7s ease-out both; }}
.kpis.animated .kpi:nth-child(2) {{ animation-delay: .12s; }}
.kpis.animated .kpi:nth-child(3) {{ animation-delay: .24s; }}
.kpis.animated .kpi:nth-child(4) {{ animation-delay: .36s; }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: translateY(0); }} }}
.kpi-label {{ font-size: .78rem; font-weight: 700; color: {INK_SOFT}; text-transform: uppercase; letter-spacing: .07em; }}
.kpi-value {{ font-size: 1.75rem; font-weight: 800; color: {INK}; margin-top: .3rem; line-height: 1.1; }}
.kpi-value small {{ font-size: .95rem; font-weight: 700; color: {INK_SOFT}; }}
.kpi-sub {{ font-size: .8rem; color: {INK_SOFT}; margin-top: .35rem; }}
.kpi-bar {{ height: 4px; border-radius: 4px; background: {GRID}; margin-top: .7rem; overflow: hidden; }}
.kpi-bar div {{ height: 100%; background: {ACCENT}; border-radius: 4px; }}
@media (max-width: 900px) {{ .kpis {{ grid-template-columns: repeat(2, 1fr); }} }}

/* ---------- cards ---------- */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]) {{ border-radius: 16px; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: #fff; border-color: #e6ebf2 !important; border-radius: 16px; }}

/* ---------- gallery ---------- */
.gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 1rem; }}
.car {{
    background: #fff; border-radius: 16px; overflow: hidden; border: 1px solid #e6ebf2;
    box-shadow: 0 8px 24px rgba(17, 24, 39, .05); transition: transform .18s ease, box-shadow .18s ease;
}}
.car:hover {{ transform: translateY(-3px); box-shadow: 0 14px 32px rgba(17, 24, 39, .12); }}
.car-img {{ position: relative; aspect-ratio: 300 / 194; background: #e9eef5; }}
.car-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.car-tag {{
    position: absolute; top: .6rem; left: .6rem; background: rgba(11, 13, 18, .78); color: #fff; font-size: .7rem;
    font-weight: 700; padding: .22rem .55rem; border-radius: 999px;
}}
.car-body {{ padding: .85rem 1rem 1rem 1rem; }}
.car-title {{ font-weight: 800; color: {INK}; font-size: .98rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.car-meta {{ color: {INK_SOFT}; font-size: .8rem; margin-top: .2rem; }}
.car-price {{ color: {ACCENT}; font-weight: 800; font-size: 1.05rem; margin-top: .55rem; }}
.car-owner {{ color: {INK_SOFT}; font-size: .74rem; margin-top: .15rem; }}

/* ---------- forms page ---------- */
.form-card {{ padding: .4rem .2rem .2rem .2rem; }}
.form-icon {{
    width: 52px; height: 52px; border-radius: 14px; display: grid; place-items: center; font-size: 1.5rem;
    background: #ffe4e8; color: {ACCENT}; font-weight: 800;
}}
.form-card h4 {{ margin: .9rem 0 .3rem 0; padding: 0; color: {INK}; font-weight: 800; }}
.form-card p {{ color: {INK_SOFT}; font-size: .9rem; min-height: 3.2rem; }}

/* ---------- widgets ---------- */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {{ border-radius: 10px; font-weight: 700; }}
[data-testid="stTabs"] button p {{ font-weight: 700; font-size: .95rem; }}
.footer {{ text-align: center; color: #8a94a6; font-size: .8rem; margin-top: 2.5rem; }}
</style>
''', unsafe_allow_html=True)


# ===========================================================================
# Scraping with Selenium (same code as in the notebooks)
# ===========================================================================
def launch_browser():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1920,1080')
    # on Streamlit Cloud, chromium is installed with packages.txt
    if os.path.exists('/usr/bin/chromium'):
        options.binary_location = '/usr/bin/chromium'
        return webdriver.Chrome(service=Service('/usr/bin/chromedriver'), options=options)
    return webdriver.Chrome(options=options)


def scrape_dakar_auto(nb_pages, progress_bar):
    # create the table in the database before scraping
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''DROP TABLE IF EXISTS dakar_auto_app_scraped''')
    c.execute('''CREATE TABLE dakar_auto_app_scraped(title, condition, category, price, mileage, transmission, fuel, owner, image_url)''')
    driver = launch_browser()
    for index_page in range(1, nb_pages + 1):
        url = f'https://dakar-auto.com/senegal/voitures-4?&page={index_page}'
        try:
            driver.get(url)
        except:
            continue
        containers = driver.find_elements(By.CSS_SELECTOR, 'div.listing-card')
        for container in containers:
            try:
                title = container.find_element(By.CSS_SELECTOR, 'h2.listing-card__header__title').text
                condition = container.find_element(By.CSS_SELECTOR, 'small.badge').text
                category = container.find_element(By.CSS_SELECTOR, 'h4.listing-card__header__category').text
                price = container.find_element(By.CSS_SELECTOR, 'h3.listing-card__header__price').text
                attributes = container.find_elements(By.CSS_SELECTOR, 'li.listing-card__attribute')
                mileage = attributes[1].text
                transmission = attributes[-2].text
                fuel = attributes[-1].text
                owner = container.find_element(By.CSS_SELECTOR, 'p.time-author').text
                image_url = container.find_element(By.CSS_SELECTOR, 'img').get_attribute('src')
                # add the data to the table and commit the query
                c.execute('''INSERT INTO dakar_auto_app_scraped VALUES(?,?,?,?,?,?,?,?,?)''',
                          (title, condition, category, price, mileage, transmission, fuel, owner, image_url))
                conn.commit()
            except:
                pass
        progress_bar.progress(index_page / nb_pages, text=f'Page {index_page}/{nb_pages}')
    driver.quit()
    # import the table with read_sql_query
    df = pd.read_sql_query('''SELECT * FROM dakar_auto_app_scraped''', conn)
    conn.close()
    return df


def clean_dakar_auto(df):
    # Check the existence of duplicated values and remove the duplicated cars
    df = df.drop_duplicates().reset_index(drop=True)
    # clean the data of all the cars
    data = []
    for i in range(len(df)):
        try:
            # the title looks like 'Hyundai Tucson 2013' (brand + model + year)
            title = df['title'][i]
            condition = df['condition'][i]
            # some long titles are cut by the website with '...': the year is then missing
            if title.endswith('...'):
                words = title.replace('...', '').split()
                brand = words[0]
                model = " ".join(words[1:])
                year = None
            else:
                words = title.split()
                brand = words[0]
                model = " ".join(words[1:-1])
                # a year before 1950 or after 2026 is not a real year (e.g. 0 or 20072008)
                year = pd.to_numeric(words[-1], errors='coerce')
                if year < 1950 or year > 2026:
                    year = None
            # price: remove 'F CFA' and the spaces, then convert into a number
            price = pd.to_numeric("".join(df['price'][i].replace('F CFA', '').split()), errors='coerce')
            if price < 300000 or price > 500000000:
                price = None
            # mileage: remove 'km' and the spaces (when it is missing, attributes[1] is the transmission -> NaN)
            mileage = pd.to_numeric("".join(df['mileage'][i].replace('km', '').split()), errors='coerce')
            if (mileage < 100 and condition != 'Neuf') or mileage > 1000000:
                mileage = None
            dic = {
                'brand': brand,
                'model': model,
                'year': year,
                'condition': condition,
                'price': price,
                'mileage': mileage,
                'transmission': df['transmission'][i].strip(),
                'fuel': df['fuel'][i].strip(),
                'owner': df['owner'][i].replace('Par ', '').strip(),
                'image_url': df['image_url'][i],
                'category': df['category'][i].replace(condition, '').strip()
            }
            data.append(dic)
        except:
            pass
    df_clean = pd.DataFrame(data)
    # replace the missing values with the median, then convert into integers
    for col in ['year', 'price', 'mileage']:
        df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        df_clean[col] = df_clean[col].astype(int)
    return df_clean


def scrape_gaaraas(nb_pages, progress_bar):
    # create the table in the database before scraping
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''DROP TABLE IF EXISTS gaaraas_app_scraped''')
    c.execute('''CREATE TABLE gaaraas_app_scraped(title, price, mileage, gearbox, region)''')
    driver = launch_browser()
    for index_page in range(1, nb_pages + 1):
        url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}'
        try:
            driver.get(url)
        except:
            continue
        containers = driver.find_elements(By.CSS_SELECTOR, 'a.common-ad-card')
        for container in containers:
            try:
                title = container.find_element(By.CSS_SELECTOR, 'h4').text
                price = container.find_element(By.CSS_SELECTOR, 'span.price').text
                mileage = container.find_element(By.CSS_SELECTOR, 'div.ad-vehicle-mileage div.value').text
                gearbox = container.find_element(By.CSS_SELECTOR, 'div.transmission span').text
                region = container.find_element(By.CSS_SELECTOR, 'div.location').text
                # add the data to the table and commit the query
                c.execute('''INSERT INTO gaaraas_app_scraped VALUES(?,?,?,?,?)''', (title, price, mileage, gearbox, region))
                conn.commit()
            except:
                pass
        progress_bar.progress(index_page / nb_pages, text=f'Page {index_page}/{nb_pages}')
    driver.quit()
    # import the table with read_sql_query
    df = pd.read_sql_query('''SELECT * FROM gaaraas_app_scraped''', conn)
    conn.close()
    return df


def clean_gaaraas(df):
    # Check the existence of duplicated values and remove the duplicated cars
    df = df.drop_duplicates().reset_index(drop=True)
    # clean the data of all the cars
    data = []
    for i in range(len(df)):
        try:
            # the title looks like '2004 Mercedes‒Benz 190' (year + brand + model)
            words = df['title'][i].replace('‒', '-').split()
            # price: remove the spaces, then convert into a number
            price = pd.to_numeric("".join(df['price'][i].split()), errors='coerce')
            if price < 300000:
                price = None
            # mileage: remove 'KM' and the spaces, then convert into a number
            mileage = pd.to_numeric("".join(df['mileage'][i].upper().replace('KM', '').split()), errors='coerce')
            if mileage < 100:
                mileage = None
            dic = {
                'brand': words[1],
                'model': " ".join(words[2:]),
                'year': pd.to_numeric(words[0], errors='coerce'),
                'price': price,
                'mileage': mileage,
                'gearbox': df['gearbox'][i].strip(),
                'region': df['region'][i].strip()
            }
            data.append(dic)
        except:
            pass
    df_clean = pd.DataFrame(data)
    # replace the missing values with the median, then convert into integers
    for col in ['year', 'price', 'mileage']:
        df_clean[col] = df_clean[col].fillna(df_clean[col].median())
        df_clean[col] = df_clean[col].astype(int)
    return df_clean


# ===========================================================================
# Database (SQLite)
# ===========================================================================
def save_to_database(df, table):
    conn = sqlite3.connect(DATABASE)
    df.to_sql(table, conn, if_exists='replace', index=False)
    conn.close()


@st.cache_data(ttl=600, show_spinner=False)
def read_from_database(table):
    conn = sqlite3.connect(DATABASE)
    try:
        df = pd.read_sql_query(f'SELECT * FROM {table}', conn)
    except Exception:
        df = pd.DataFrame()
    conn.close()
    return df


# Function to load (display) the data
def load_(dataframe, title, key):
    if st.button(title, key=key, icon=':material/table_view:'):
        st.write('Data dimension: ' + str(dataframe.shape[0]) + ' rows and ' + str(dataframe.shape[1]) + ' columns.')
        st.dataframe(dataframe, hide_index=True, width='stretch')


# ===========================================================================
# Small components (HTML)
# ===========================================================================
def fmt(number, unit=''):
    """12345678 -> '12 345 678' (French style)."""
    if pd.isna(number):
        return '–'
    return f'{number:,.0f}'.replace(',', ' ') + (f' {unit}' if unit else '')


def short_money(number):
    """12345678 -> '12.3 M'."""
    if pd.isna(number):
        return '–'
    if number >= 1_000_000:
        return f'{number / 1_000_000:.1f} M'.replace('.0 M', ' M')
    return fmt(number)


def hero(kicker, title, text, chips=(), photo=None):
    chips_html = ''.join(f'<span class="chip">{c}</span>' for c in chips)
    photo_html = f'<div class="hero-photo" style="background-image:url({photo})"></div>' if photo else ''
    st.markdown(f'''
    <div class="hero">{photo_html}
        <div class="hero-content">
        <div class="hero-kicker">{kicker}</div>
        <h1>{title}</h1>
        <p>{text}</p>
        <div class="chips">{chips_html}</div>
        </div>
    </div>''', unsafe_allow_html=True)


# ===========================================================================
# Photos of the cars (scraped with Selenium on Dakar-Auto)
# ===========================================================================
def full_size(url):
    """The listing gives a 300x194 thumbnail: removing the suffix gives the full size photo."""
    return str(url).replace('_300x194', '')


@st.cache_data(ttl=3600, show_spinner=False)
def featured_cars(n=12):
    df = read_from_database('dakar_auto')
    if df.empty or 'image_url' not in df.columns:
        return []
    cars = df.dropna(subset=['image_url', 'price', 'year'])
    cars = cars[cars['image_url'].str.startswith('http') & (cars['year'] >= 2014)]
    cars = cars.drop_duplicates('image_url')
    if cars.empty:
        return []
    return cars.sample(min(n, len(cars)), random_state=11).to_dict('records')


def photo(index):
    cars = featured_cars()
    return full_size(cars[index % len(cars)]['image_url']) if cars else None


def car_card(car, big_photo=False):
    year = '' if pd.isna(car['year']) else f"{int(car['year'])} · "
    mileage = 'mileage unknown' if pd.isna(car['mileage']) else fmt(car['mileage'], 'km')
    image = full_size(car['image_url']) if big_photo else car['image_url']
    return f'''<div class="car"><div class="car-img"><img src="{image}" loading="lazy" alt="{car['brand']} {car['model']}">
    <span class="car-tag">{car['condition']}</span></div><div class="car-body">
    <div class="car-title">{car['brand']} {car['model']}</div>
    <div class="car-meta">{year}{mileage} · {car['transmission']} · {car['fuel']}</div>
    <div class="car-price">{fmt(car['price'], 'F CFA')}</div>
    <div class="car-owner">{car['category']} · by {car['owner']}</div></div></div>'''


def section(title, note=''):
    st.markdown(f'<div class="section"><h3>{title}</h3><span>{note}</span></div>', unsafe_allow_html=True)


def kpi_cards(cards, animated=False):
    """cards: list of (label, value, sub, share between 0 and 1 or None)."""
    html = ''
    for label, value, sub, share in cards:
        bar = f'<div class="kpi-bar"><div style="width:{share * 100:.0f}%"></div></div>' if share is not None else ''
        sub = f'<div class="kpi-sub">{sub}</div>' if sub else ''
        html += f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>' \
                f'{sub}{bar}</div>'
    st.markdown(f'<div class="kpis{" animated" if animated else ""}">{html}</div>', unsafe_allow_html=True)
    if animated:
        count_up()


def count_up():
    """JavaScript: the numbers of the animated key figures count from 0 to their value."""
    components.html('''<script>
    const doc = window.parent.document;
    function run(tries) {
        const values = doc.querySelectorAll('.kpis.animated .kpi-value');
        if (!values.length) { if (tries < 30) setTimeout(() => run(tries + 1), 100); return; }
        values.forEach(el => {
            const node = el.firstChild;
            if (!node || node.nodeType !== 3 || el.dataset.counted) return;
            el.dataset.counted = '1';
            const text = node.textContent;
            const match = text.match(/[0-9][0-9\\s\\u202f\\u00a0.,]*/);
            if (!match) return;
            const raw = match[0].trim();
            const sep = (raw.match(/[\\s\\u202f\\u00a0]/) || [' '])[0];
            const decimals = raw.includes('.') ? raw.split('.')[1].length : 0;
            const target = parseFloat(raw.replace(/[^0-9.]/g, ''));
            const start = performance.now(), duration = 1400;
            function frame(now) {
                const t = Math.min((now - start) / duration, 1), eased = 1 - Math.pow(1 - t, 3);
                let v = (target * eased).toFixed(decimals);
                let [int, dec] = v.split('.');
                int = int.replace(/\\B(?=(\\d{3})+(?!\\d))/g, sep);
                node.textContent = text.replace(match[0].trim(), dec ? int + '.' + dec : int);
                if (t < 1) requestAnimationFrame(frame);
            }
            requestAnimationFrame(frame);
        });
    }
    run(0);
    </script>''', height=0)


# ===========================================================================
# Charts (one blue series, recessive grid, tooltip on hover)
# ===========================================================================
def style(chart, height=300):
    return chart.properties(height=height).configure(font=FONT, background='transparent').configure_view(
        strokeWidth=0).configure_axis(
        labelColor=INK_SOFT, titleColor=INK_SOFT, labelFontSize=11.5, titleFontSize=11.5, titleFontWeight=600,
        gridColor=GRID, domain=False, tickColor=GRID, labelPadding=6, titlePadding=10).configure_title(
        fontSize=14, fontWeight=800, color=INK, anchor='start', offset=14)


def show(chart, height=300):
    st.altair_chart(style(chart, height), width='stretch')


def bar_chart(data, category, value, title, value_title, value_format=',.0f'):
    # big values (prices) are shortened (5.3M), small values (numbers of cars) are written in full (7,841)
    number_format = '~s' if data[value].max() >= 1e5 else ',d'
    chart = alt.Chart(data, title=title).mark_bar(color=BLUE, cornerRadiusEnd=4, height={'band': 0.68}).encode(
        x=alt.X(f'{value}:Q', title=value_title, axis=alt.Axis(format=number_format, tickCount=5),
                scale=alt.Scale(domain=[0, float(data[value].max()) * 1.5], nice=False)),
        y=alt.Y(f'{category}:N', sort='-x', title=None, axis=alt.Axis(labelOverlap=False, labelLimit=150, grid=False)),
        tooltip=[alt.Tooltip(f'{category}:N', title=category.capitalize()),
                 alt.Tooltip(f'{value}:Q', title=value_title, format=value_format)],
    )
    labels = alt.Chart(data).mark_text(align='left', dx=6, color=INK_SOFT, fontSize=11, font=FONT).encode(
        x=f'{value}:Q', y=alt.Y(f'{category}:N', sort='-x'),
        text=alt.Text(f'{value}:Q', format=number_format))
    show(chart + labels, height=alt.Step(28))


def price_by_year_chart(df):
    prices = df.dropna(subset=['year', 'price']).groupby('year')['price']
    data = prices.median().reset_index(name='median')
    data['q1'] = prices.quantile(.25).values
    data['q3'] = prices.quantile(.75).values
    data['count'] = prices.size().values
    # years with too few cars are removed (a few listings would make the line jump)
    data = data[data['count'] >= min(30, max(3, len(df) // 200))]
    data['year'] = data['year'].astype(int)
    base = alt.Chart(data, title='Median price by year of the car').encode(
        x=alt.X('year:Q', title=None, axis=alt.Axis(format='d', tickCount=10, grid=False)))
    band = base.mark_area(color=BLUE_LIGHT, opacity=.55).encode(
        y=alt.Y('q1:Q', title='Price (F CFA)', axis=alt.Axis(format='~s')), y2='q3:Q')
    line = base.mark_line(color=BLUE, strokeWidth=2.5).encode(y='median:Q')
    hover = alt.selection_point(fields=['year'], nearest=True, on='pointerover', empty=False)
    points = base.mark_point(color=BLUE, filled=True, size=80, stroke='white', strokeWidth=2).encode(
        y='median:Q', opacity=alt.condition(hover, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip('year:Q', title='Year', format='d'),
                 alt.Tooltip('median:Q', title='Median price', format=',.0f'),
                 alt.Tooltip('q1:Q', title='25 % of the cars under', format=',.0f'),
                 alt.Tooltip('q3:Q', title='75 % of the cars under', format=',.0f'),
                 alt.Tooltip('count:Q', title='Number of cars')]).add_params(hover)
    rule = base.mark_rule(color='#9aa7b8', strokeDash=[3, 3]).encode(
        opacity=alt.condition(hover, alt.value(.8), alt.value(0))).transform_filter(hover)
    show(band + line + rule + points, height=330)
    st.caption('Line: median price · Light band: the middle 50 % of the cars (from the 1st to the 3rd quartile).')


def histogram(df, column, title, x_title, nb_bins=30):
    values = df[column].dropna()
    values = values[values <= values.quantile(0.99)]  # remove the extreme values
    chart = alt.Chart(pd.DataFrame({column: values}), title=title).mark_bar(
        color=BLUE, cornerRadiusTopLeft=3, cornerRadiusTopRight=3, binSpacing=2).encode(
        x=alt.X(f'{column}:Q', bin=alt.Bin(maxbins=nb_bins), title=x_title, axis=alt.Axis(format='~s', grid=False)),
        y=alt.Y('count():Q', title='Number of cars', axis=alt.Axis(tickCount=4)),
        tooltip=[alt.Tooltip(f'{column}:Q', bin=alt.Bin(maxbins=nb_bins), title=x_title, format=',.0f'),
                 alt.Tooltip('count():Q', title='Number of cars')])
    show(chart, height=260)


def scatter_chart(df):
    data = df.dropna(subset=['price', 'mileage'])
    data = data[(data['price'] <= data['price'].quantile(.99)) & (data['mileage'] <= data['mileage'].quantile(.99))]
    if len(data) > 3000:
        data = data.sample(3000, random_state=1)
    chart = alt.Chart(data[['brand', 'model', 'year', 'price', 'mileage']], title='Price vs mileage').mark_circle(
        color=BLUE, size=34, opacity=.45, stroke='white', strokeWidth=.6).encode(
        x=alt.X('mileage:Q', title='Mileage (km)', axis=alt.Axis(format='~s')),
        y=alt.Y('price:Q', title='Price (F CFA)', axis=alt.Axis(format='~s')),
        tooltip=['brand', 'model', alt.Tooltip('year:Q', format='d'), alt.Tooltip('price:Q', format=',.0f'),
                 alt.Tooltip('mileage:Q', format=',.0f')])
    show(chart.interactive(), height=330)


def count_by(df, column, top=10):
    counts = df[column].dropna().value_counts().head(top).reset_index()
    counts.columns = [column, 'count']
    return counts


def median_by(df, column, top=10):
    top_values = df[column].value_counts().head(top).index
    data = df[df[column].isin(top_values)].groupby(column)['price'].median().reset_index()
    return data


# ===========================================================================
# Pages
# ===========================================================================
def page_dashboard():
    hero('Dashboard', 'The Senegalese used car market at a glance',
         'Explore the listings scraped and cleaned with Selenium: prices, brands, years and mileage. '
         'Use the filters to focus on a brand, a period or a budget.',
         ['Live filters', 'Interactive charts', 'Photo gallery', 'CSV export'], photo=photo(3))

    c1, c2 = st.columns([1, 3])
    source = c1.segmented_control('Source', ['Dakar-Auto', 'Gaaraas'], default='Dakar-Auto',
                                  label_visibility='collapsed') or 'Dakar-Auto'
    df = read_from_database('dakar_auto' if source == 'Dakar-Auto' else 'gaaraas')
    if df.empty:
        st.info('The data of this source is not available in the database yet.', icon=':material/hourglass_top:')
        return
    c2.markdown(f"<div style='text-align:right;color:{INK_SOFT};padding-top:.45rem;font-size:.88rem'>"
                f"{fmt(len(df))} cars in the table <b>{'dakar_auto' if source == 'Dakar-Auto' else 'gaaraas'}</b>"
                f"</div>", unsafe_allow_html=True)

    # ---------------- filters (one row)
    with st.container(border=True):
        f1, f2, f3 = st.columns([1.3, 1, 1])
        brands = df['brand'].value_counts().index.tolist()
        selected_brands = f1.multiselect('Brand', brands, placeholder='All brands')
        years = df['year'].dropna()
        y_min, y_max = int(years.min()), int(years.max())
        selected_years = f2.slider('Year', y_min, y_max, (max(y_min, 1995), y_max))
        prices = df['price'].dropna()
        p_max = round(prices.quantile(.99) / 1e6 + .5, 1) if len(prices) else 1.0
        budget = f3.slider('Maximum price (million F CFA)', 0.0, float(p_max), float(p_max), step=0.5,
                           format='%.1f M') * 1e6

    data = df.copy()
    if selected_brands:
        data = data[data['brand'].isin(selected_brands)]
    data = data[data['year'].between(*selected_years) | data['year'].isna()]
    data = data[(data['price'] <= budget) | data['price'].isna()]
    if data.empty:
        st.warning('No car matches these filters.', icon=':material/search_off:')
        return

    # ---------------- key figures
    share_auto = None
    if source == 'Dakar-Auto':
        last_card = ('Automatic', f"{(data['transmission'] == 'Automatique').mean() * 100:.0f} <small>%</small>",
                     'of the cars have an automatic gearbox', (data['transmission'] == 'Automatique').mean())
    else:
        last_card = ('Automatic', f"{(data['gearbox'] == 'Automatique').mean() * 100:.0f} <small>%</small>",
                     'of the cars have an automatic gearbox', (data['gearbox'] == 'Automatique').mean())
    kpi_cards([
        ('Cars', fmt(len(data)), f'{len(data) / len(df) * 100:.0f} % of the listings', len(data) / len(df)),
        ('Median price', f"{short_money(data['price'].median())} <small>F CFA</small>",
         f"Mean: {short_money(data['price'].mean())} F CFA", None),
        ('Median mileage', f"{fmt(data['mileage'].median())} <small>km</small>",
         f"Median year: {int(data['year'].median()) if data['year'].notna().any() else '–'}", None),
        last_card,
    ])

    tabs = st.tabs([':material/insights: Overview', ':material/payments: Prices',
                    ':material/leaderboard: Brands'] +
                   ([':material/photo_library: Gallery'] if source == 'Dakar-Auto' else []) +
                   [':material/table_rows: Data'])

    # ---------------- overview
    with tabs[0]:
        c1, c2 = st.columns([1, 1.25], gap='large')
        with c1:
            with st.container(border=True):
                bar_chart(count_by(data, 'brand'), 'brand', 'count', 'Top 10 brands', 'Number of cars', ',d')
        with c2:
            with st.container(border=True):
                price_by_year_chart(data)
        cols = st.columns(3 if source == 'Dakar-Auto' else 2, gap='large')
        if source == 'Dakar-Auto':
            parts = [('category', 'Cars by category'), ('fuel', 'Cars by fuel type'),
                     ('transmission', 'Cars by transmission')]
        else:
            parts = [('gearbox', 'Cars by gearbox type'), ('region', 'Cars by region of sale')]
        for col, (column, title) in zip(cols, parts):
            with col:
                with st.container(border=True):
                    bar_chart(count_by(data, column, 8), column, 'count', title, 'Number of cars', ',d')

    # ---------------- prices
    with tabs[1]:
        c1, c2 = st.columns(2, gap='large')
        with c1:
            with st.container(border=True):
                histogram(data, 'price', 'Distribution of the prices', 'Price (F CFA)')
        with c2:
            with st.container(border=True):
                histogram(data, 'mileage', 'Distribution of the mileage', 'Mileage (km)')
        c3, c4 = st.columns([1.25, 1], gap='large')
        with c3:
            with st.container(border=True):
                scatter_chart(data)
                st.caption('Each dot is a car (3 000 cars at most). Zoom with the mouse wheel.')
        with c4:
            with st.container(border=True):
                column = 'fuel' if source == 'Dakar-Auto' else 'gearbox'
                bar_chart(median_by(data, column, 8), column, 'price',
                          f"Median price by {'fuel type' if column == 'fuel' else 'gearbox type'}",
                          'Median price (F CFA)')
        st.caption('The 1 % most extreme prices and mileages are not shown in the charts.')

    # ---------------- brands
    with tabs[2]:
        ranking = data.groupby('brand').agg(cars=('brand', 'size'), median_price=('price', 'median'),
                                            median_year=('year', 'median'),
                                            median_mileage=('mileage', 'median')).reset_index()
        ranking = ranking.sort_values('cars', ascending=False).reset_index(drop=True)
        c1, c2 = st.columns([1.9, 1], gap='large')
        with c1:
            section('Brand ranking', f'{len(ranking)} brands')
            st.dataframe(ranking, hide_index=True, width='stretch', height=460, column_config={
                'brand': st.column_config.TextColumn('Brand'),
                'cars': st.column_config.ProgressColumn('Number of cars', format='%d', min_value=0,
                                                        max_value=int(ranking['cars'].max())),
                'median_price': st.column_config.NumberColumn('Median price (F CFA)', format='localized'),
                'median_year': st.column_config.NumberColumn('Median year', format='%d'),
                'median_mileage': st.column_config.NumberColumn('Median mileage (km)', format='localized'),
            })
        with c2:
            with st.container(border=True):
                bar_chart(median_by(data, 'brand'), 'brand', 'price', 'Median price of the 10 most listed brands',
                          'Median price (F CFA)')

    # ---------------- gallery (Dakar-Auto has the images)
    if source == 'Dakar-Auto':
        with tabs[3]:
            g1, g2 = st.columns([2.2, 1])
            order = g1.segmented_control('Sort by', ['Lowest price', 'Highest price', 'Most recent', 'Lowest mileage'],
                                         default='Lowest price') or 'Lowest price'
            sort = {'Lowest price': ('price', True), 'Highest price': ('price', False),
                    'Most recent': ('year', False), 'Lowest mileage': ('mileage', True)}[order]
            cars = data.dropna(subset=['price']).sort_values(sort[0], ascending=sort[1], na_position='last')
            nb_pages = max(1, (len(cars) - 1) // 24 + 1)
            page = g2.number_input(f'Page (out of {nb_pages})', 1, nb_pages, 1)
            cards = ''
            for _, car in cars.iloc[(page - 1) * 24: page * 24].iterrows():
                cards += car_card(car)
            st.markdown(f'<div class="gallery">{cards}</div>', unsafe_allow_html=True)

    # ---------------- data
    with tabs[-1]:
        section('Cleaned data', f'{fmt(len(data))} rows · {data.shape[1]} columns')
        config = {'price': st.column_config.NumberColumn('price', format='localized'),
                  'mileage': st.column_config.NumberColumn('mileage', format='localized'),
                  'year': st.column_config.NumberColumn('year', format='%d')}
        if 'image_url' in data.columns:
            config['image_url'] = st.column_config.ImageColumn('image')
        st.dataframe(data, hide_index=True, width='stretch', height=520, column_config=config)
        st.download_button('Download these data (CSV)', data.to_csv(index=False).encode('utf-8'),
                           file_name=f"{source.lower().replace('-', '_')}_cleaned.csv", mime='text/csv',
                           icon=':material/download:')


def page_home():
    cars = featured_cars()
    da, ga = read_from_database('dakar_auto'), read_from_database('gaaraas')
    # works even if a source is not in the database yet
    frames = [d[['brand', 'price']] for d in (da, ga) if {'brand', 'price'} <= set(d.columns)]
    both = pd.concat(frames) if frames else pd.DataFrame({'brand': [], 'price': []})

    # hero with a collage of real photos
    collage = ''
    if len(cars) >= 3:
        imgs = ''.join(f'<img src="{full_size(c["image_url"])}" alt="{c["brand"]} {c["model"]}">' for c in cars[:3])
        top = cars[2]
        collage = (f'<div class="collage">{imgs}<div class="price-pill">{top["brand"]} {top["model"]} · '
                   f'{int(top["year"])}<br><b>{fmt(top["price"], "F CFA")}</b></div></div>')
    st.markdown(f'''
    <div class="hero home">
        <div class="hero-content">
            <h1>Find the right price for your next car in Senegal</h1>
            <p>Thousands of listings from Dakar-Auto and Gaaraas, gathered in one place. Compare prices by brand,
            year and mileage, and explore the market in a few clicks.</p>
            <div class="chips"><span class="chip">{fmt(len(da) + len(ga))} cars</span>
            <span class="chip">{fmt(both['brand'].nunique())} brands</span><span class="chip">2 websites</span>
            <span class="chip">Live scraping</span></div>
        </div>
        {collage}
    </div>''', unsafe_allow_html=True)

    # key figures
    kpi_cards([
        ('Cars collected', fmt(len(da) + len(ga)), '', None),
        ('Brands', fmt(both['brand'].nunique()), '', None),
        ('Median price', f"{short_money(both['price'].median())} <small>F CFA</small>", '', None),
        ('Pages scraped', fmt(2780 + 100), '', None),
    ], animated=True)

    # featured cars
    if cars:
        section('Featured cars', 'A random selection of recent listings · scroll to see more')
        st.markdown('<div class="strip">' + ''.join(car_card(car, big_photo=True) for car in cars[3:]) + '</div>',
                    unsafe_allow_html=True)



def page_scraper(nb_pages):
    hero('Live scraping', 'Collect fresh listings in real time',
         'Choose the number of pages in the sidebar, then pick a website. Selenium drives a headless Chrome browser '
         'through every page, each car is saved to the SQL database as it is found, then the data is cleaned.',
         ['20 cars per page', 'Saved to SQL', 'Automatic cleaning', 'CSV export'], photo=photo(4))

    # one button per source
    sources = [('Dakar-Auto', 'D', 'Cars for sale in Senegal · 11 variables · up to 2 780 pages', 2780),
               ('Gaaraas', 'G', 'Dakar car listings · 7 variables · up to 100 pages', 100)]
    covers = {'Dakar-Auto': photo(7), 'Gaaraas': None}
    clicked = None
    cols = st.columns(2, gap='large')
    for col, (source, letter, text, max_pages) in zip(cols, sources):
        with col:
            with st.container(border=True):
                pages = min(nb_pages, max_pages)
                cover = covers[source]
                if cover:
                    st.markdown(f'<div class="cover" style="background-image:url({cover})">'
                                f'<span class="cover-badge">{source}</span></div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="cover pattern"><span class="msr">directions_car</span>'
                                f'<span class="cover-badge">{source}</span></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="form-card"><h4>{source}</h4>'
                            f'<p>{text}<br>{pages} page(s) selected · about {pages * 20} cars</p></div>',
                            unsafe_allow_html=True)
                if st.button(f'Scrape {source}', key=f'scrape_{source}', type='primary',
                             icon=':material/play_arrow:', width='stretch'):
                    clicked = (source, pages)

    if clicked:
        source, pages = clicked
        progress_bar = st.progress(0, text='Launching the browser...')
        if source == 'Dakar-Auto':
            df_raw = scrape_dakar_auto(pages, progress_bar)
            df_clean = clean_dakar_auto(df_raw) if not df_raw.empty else df_raw
            table = 'dakar_auto_app'
        else:
            df_raw = scrape_gaaraas(pages, progress_bar)
            df_clean = clean_gaaraas(df_raw) if not df_raw.empty else df_raw
            table = 'gaaraas_app'
        progress_bar.empty()

        if df_clean.empty:
            st.warning('No data was found on these pages.', icon=':material/search_off:')
        else:
            save_to_database(df_clean, table)
            st.toast(f'{len(df_clean)} cars stored in the database', icon=':material/check_circle:')
            kpi_cards([
                ('Pages scraped', fmt(pages), source, None),
                ('Cars scraped', fmt(len(df_raw)), f'table {table}_scraped', None),
                ('Cars after cleaning', fmt(len(df_clean)), f'table {table}', len(df_clean) / len(df_raw)),
                ('Median price', f"{short_money(df_clean['price'].median())} <small>F CFA</small>",
                 'of the cars scraped', None),
            ])
            section('Results', f'{source}')
            st.write('Data dimension: ' + str(df_clean.shape[0]) + ' rows and ' + str(df_clean.shape[1]) + ' columns.')
            st.dataframe(df_clean, hide_index=True, width='stretch')
            st.download_button('Download data as CSV', df_clean.to_csv(index=False).encode('utf-8'),
                               file_name=f'{table}.csv', mime='text/csv', type='primary', icon=':material/download:')


def page_download():
    hero('Raw data', 'Raw listings, straight from the websites',
         'These files were scraped with the no-code Chrome extension Web Scraper, without any cleaning. '
         'Preview them and download them as CSV files.',
         ['No-code collection', 'Uncleaned', 'CSV download'], photo=photo(5))
    files = {'Dakar-Auto': 'data/webscraper_dakar_auto_raw.csv', 'Gaaraas': 'data/webscraper_gaaraas_raw.csv'}
    cols = st.columns(2, gap='large')
    for i, (col, (source, path)) in enumerate(zip(cols, files.items())):
        with col:
            with st.container(border=True):
                st.markdown(f'<div class="form-card"><div class="form-icon">{source[0]}</div>'
                            f'<h4>{source}</h4></div>', unsafe_allow_html=True)
                if os.path.exists(path):
                    df_raw = pd.read_csv(path)
                    size = os.path.getsize(path)
                    size = f'{size / 1e6:.1f} MB' if size > 1e6 else f'{size / 1e3:.0f} KB'
                    st.markdown(f'**{fmt(df_raw.shape[0])}** rows · **{df_raw.shape[1]}** columns · {size}')
                    st.download_button(f'Download {source} raw data', df_raw.to_csv(index=False).encode('utf-8'),
                                       file_name=os.path.basename(path), mime='text/csv', key=f'dl{i}',
                                       type='primary', icon=':material/download:', width='stretch')
                    load_(df_raw, f'Preview {source} raw data', str(i))
                else:
                    st.info(f'The file {path} is not available yet.', icon=':material/hourglass_top:')


def page_evaluate():
    hero('Feedback', 'Give your feedback',
         'Your opinion helps us improve the app. The form takes about 5 to 10 minutes. '
         'Choose the platform you prefer: both forms contain the same questions.',
         ['6 sections', '5 to 10 minutes', 'Anonymous if you wish'], photo=photo(6))
    c1, c2 = st.columns(2, gap='large')
    forms = [(c1, 'K', 'Kobo Toolbox', 'Built from an XLSForm, with conditional questions, a 0–10 rating constraint '
                                       'and an automatic satisfaction level.', KOBO_FORM_URL),
             (c2, 'G', 'Google Forms', 'The same questionnaire on Google Forms, with sections that adapt to your '
                                       'answers.', GOOGLE_FORM_URL)]
    for col, letter, name, text, url in forms:
        with col:
            with st.container(border=True):
                st.markdown(f'<div class="form-card"><div class="form-icon">{letter}</div><h4>{name}</h4>'
                            f'<p>{text}</p></div>', unsafe_allow_html=True)
                st.link_button(f'Open the {name} form', url, type='primary', icon=':material/open_in_new:',
                               width='stretch')


# ===========================================================================
# Sidebar (menu)
# ===========================================================================
with st.sidebar:
    st.markdown(f'<div class="brand"><img class="brand-img" src="data:image/png;base64,{LOGO}" alt="GalsenAuto">'
                '<div><div class="brand-name">GalsenAuto</div>'
                '<div class="brand-sub">Senegal\'s car market, decoded</div></div></div>',
                unsafe_allow_html=True)
    st.markdown('<div class="nav-title">Scraping settings</div>', unsafe_allow_html=True)
    nb_pages = st.selectbox('Pages to scrape', list(range(1, 2781)), index=1)
    st.markdown('<div class="nav-title" style="margin-top:1.2rem">Menu</div>', unsafe_allow_html=True)
    option = st.radio('Menu', [':material/home: Home',
                               ':material/travel_explore: Live scraping',
                               ':material/download: Raw data',
                               ':material/dashboard: Market dashboard',
                               ':material/rate_review: Feedback'], label_visibility='collapsed')
    st.markdown('<div class="side-card"><b>Sources</b><br>'
                '<a href="https://dakar-auto.com/senegal/voitures-4" target="_blank">Dakar-Auto</a> · '
                '<a href="https://www.gaaraas.com/fr/users/dakar-auto" target="_blank">Gaaraas</a><br><br>'
                '<b>Built with</b><br>Selenium · pandas · SQLite · Altair · Streamlit</div>', unsafe_allow_html=True)

if 'Home' in option:
    page_home()
elif 'dashboard' in option:
    page_dashboard()
elif 'scraping' in option:
    page_scraper(nb_pages)
elif 'Raw data' in option:
    page_download()
else:
    page_evaluate()

st.markdown('<div class="footer">GalsenAuto · Final exam project · Data Collection 2026</div>',
            unsafe_allow_html=True)
