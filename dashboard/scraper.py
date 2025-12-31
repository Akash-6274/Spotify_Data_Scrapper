from datetime import date
import html
import json
import os
import platform
import random
import socket
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import platform
from faker import Faker
import requests
from bs4 import BeautifulSoup
import json
import re
import shlex
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException,ElementClickInterceptedException
import gspread
from oauth2client.service_account import ServiceAccountCredentials

class Scraper:
    def __init__(self, max_listeners=0, required_emails=0, required_artists=0,
                  spotifybashUrl="", facebookbashUrl=""):
                print(f"required_emails: {self.required_emails}", flush=True)
                print(f"required_artists: {self.required_artists}", flush=True)
                print(f"spotifybashUrl: {self.spotifybashUrl}", flush=True)
                print(f"facebookbashUrl: {self.facebookbashUrl}", flush=True)
                print(f"max_listeners: {self.max_listeners}", flush=True)
                print(f"required_emails: {self.required_emails}", flush=True)


        # self.driver = None
        # self.max_listeners = max_listeners
        # self.required_emails = required_emails
        # self.required_artists = required_artists
        # self.spotifybashUrl = spotifybashUrl
        # self.facebookbashUrl = facebookbashUrl
        # self.quit_requested = False
        # self.log_file_path = os.path.join(os.path.dirname(__file__), 'scraper_log.txt')
        # self.is_paused = False

        # minimum_latest_release_date=2020-------check row 278

    def write_log(self, message):
        with open(self.log_file_path, "a") as f:
            f.write(message + "\n")
        print(message, flush=True)

    def chromedriver(self):
        current_os = platform.system().lower()
        base_path = os.path.join(os.path.dirname(__file__), 'drivers')

        if 'windows' in current_os:
            chromedriver_path = os.path.join(base_path, 'chromedriver.exe')
        elif 'linux' in current_os:
            chromedriver_path = os.path.join(base_path, 'chromedriver_linux')
        elif 'darwin' in current_os:
            chromedriver_path = os.path.join(base_path, 'chromedriver_mac')
        else:
             raise Exception("Unsupported OS: " + os.system)

        options = webdriver.ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--start-maximized')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_argument('--auto-open-devtools-for-tabs')
        options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

        service = Service(executable_path=chromedriver_path)
        self.driver = webdriver.Chrome(service=service, options=options)
        self.driver2 = webdriver.Chrome(service=service, options=options)
        self.write_log("Chrome launched successfully")
        # return self.driver
        return self.driver, self.driver2

    def is_paused_check(self):
        while self.is_paused:
            self.write_log("Paused... waiting to resume")
            time.sleep(1)

    def generate_random_name(locale='en_US'):
        Faker.seed()
        fake_local = Faker(locale)
        full_name = fake_local.first_name()
        return full_name
    def captcha(self, driver):
        while True:
            try:
                if ("Let's do a quick security check" in driver.page_source or
                    "Our systems have detected unusual traffic from your computer network" in driver.page_source or
                    "Enter the characters you see" in driver.page_source or
                    "challenge" in driver.current_url):
                    
                    input("⚠️ Solve the captcha manually in the browser, then press ENTER to continue...")
                    continue
                break
            except Exception:
                break
    def internetconnection(self,driver):
        while(True):
            if "No internet" in driver.page_source:
                self.sleep(3, 5)
                driver.refresh
                continue
            if "This site can’t be reached" in driver.page_source:
                self.sleep(3, 5)
                driver.refresh
                continue
            if "Your connection was interrupted" in driver.page_source:
                self.sleep(3, 5)
                driver.refresh
                continue
            if "This page isn’t working" in driver.page_source:
                self.sleep(3, 5)
                driver.refresh
                continue
            break

    def sleep(self, min, max):
        ranum = 0
        ranum = random.randint(min, max)
        time.sleep(ranum)
    def pause(self):
        self.is_paused = True
        self.write_log("Scraper paused.")

    def resume(self):
        self.is_paused = False
        self.write_log("Scraper resumed.")

    def quit_driver(self):
        self.quit_requested = True  # break the loop
        if self.driver:
         self.driver.quit()
        self.write_log("Chrome is quit")
        self.write_log("Scraper has now stopped. Data has been saved to the sheet.")

    def cssatt(self, css, attrib, element):
        try:
            return element.find_element(By.CSS_SELECTOR, css).get_attribute(attrib)
        except:
            return ""

    def xpatt(self, xp, attrib, element):
        try:
            return element.find_element(By.XPATH, xp).get_attribute(attrib)
        except:
            return ""

    def xptxt(self, xp, element):
        try:
            return element.find_element(By.XPATH, xp).text
        except:
            return ""
    def click_xp(self,xpath):
        try:
            self.driver.find_element(By.XPATH,xpath).click()
        except:
            pass
    def click_css(self, selector):
        try:
            element = self.driver.find_element(By.CSS_SELECTOR, selector)
            element.click()
        except (NoSuchElementException, ElementClickInterceptedException):
            pass 
    def csstxt(self, css, element):
        try:
            return element.find_element(By.CSS_SELECTOR, css).text
        except:
            return ""
    def push_artist_data_to_sheets(self,
        followers, monthly_listeners,latestyear,emails,
        fb, ig,
        city1, city2, city3, city4, city5,
        sheet_name="Spotify Artist Data",
        worksheet_name="Sheet1"
    ):
        """
        Appends artist data to Google Sheets if not already present.
        """

        # Dynamically resolve credentials file path
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        credentials_file = os.path.join(BASE_DIR, "spotify-artist-data-2318db84eece.json")

        # Authenticate
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_file, scope)
        client = gspread.authorize(creds)
        sheet = client.open(sheet_name).worksheet(worksheet_name)

        # Build row
        row = [
            followers,
            monthly_listeners,
            emails,
            latestyear,
            fb,
            ig
        ] + list(city1) + list(city2) + list(city3) + list(city4) + list(city5)

        # Check for duplicates and append
        existing_rows = sheet.get_all_values()

        if row not in existing_rows:
            sheet.append_row(row)
            print("✅ Appended new artist row.")
        else:
            print("⏩ Duplicate row skipped.")
    def extract_social_links(self,json_str):
        data = json.loads(json_str)
        facebook_link = None
        instagram_link = None
        def walk(obj):
            nonlocal facebook_link, instagram_link
            if isinstance(obj, dict):
                for value in obj.values():
                    walk(value)
            elif isinstance(obj, list):
                for item in obj:
                    walk(item)
            elif isinstance(obj, str):
                if not facebook_link and "facebook.com" in obj:
                    facebook_link = obj
                elif not instagram_link and "instagram.com" in obj:
                    instagram_link = obj

        walk(data)
        return facebook_link, instagram_link
    def spotify_artist_page_api(self,artistid):
        curl_input=self.read_curl_from_file('spotify_curl.txt')
        payload, headers = self.parse_curl_to_headers_payload(curl_input)
        url = "https://api-partner.spotify.com/pathfinder/v2/query"

        payload = "{\"variables\":{\"uri\":\"spotify:artist:"+artistid+"\",\"locale\":\"\"},\"operationName\":\"queryArtistOverview\",\"extensions\":{\"persistedQuery\":{\"version\":1,\"sha256Hash\":\"201b66f12b062a4f2bda5e270bfe2286933d99a6bbc5d00b56764fee3343a4a3\"}}}"
        
        response = requests.request("POST", url, headers=headers, data=payload)
        return response
    
    def spotify_search_api(self,searchname):
        curl_input=self.read_curl_from_file('spotify_curl.txt')
        payload, headers = self.parse_curl_to_headers_payload(curl_input)
        url = "https://api-partner.spotify.com/pathfinder/v2/query"
        payload = "{\"variables\":{\"includePreReleases\":false,\"numberOfTopResults\":20,\"searchTerm\":\""+searchname+"\",\"offset\":0,\"limit\":30,\"includeAudiobooks\":true,\"includeAuthors\":false},\"operationName\":\"searchArtists\",\"extensions\":{\"persistedQuery\":{\"version\":1,\"sha256Hash\":\"0e6f9020a66fe15b93b3bb5c7e6484d1d8cb3775963996eaede72bac4d97e909\"}}}"
        
        response = requests.request("POST", url, headers=headers, data=payload)
        return response.text
        # print(response.text)
    def get_city_info(self,city):
        return city.get("city"), city.get("country"), city.get("numberOfListeners")
    def extract_emails(self,html_content):
        email_pattern = r'(?:[a-zA-Z0-9!#$%&\'*+/=?^_`{|}~-]+(?:\.[a-zA-Z0-9!#$%&\'*+/=?^_`{|}~-]+)*|"[^"]*")@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}'

        try:
            emails = re.findall(email_pattern, html_content,re.IGNORECASE)
            return list(set(emails))
        except:
            pass
          # remove duplicates
        return ""
    def extract_emailssoup(self, html_content):
        try:
            # Load and parse HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Extract visible text only
            visible_text = soup.get_text(separator=' ')
            
            # Decode HTML entities
            clean_text = html.unescape(visible_text)

            # Email regex
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            
            # Find and deduplicate emails
            emails = re.findall(email_pattern, clean_text)
            return list(set(emails))
        except Exception as e:
            print(f"Email extraction error: {e}")
            return []
    def parse_curl_to_headers_payload(self,curl_command):
        """
        Parses a raw curl command and returns headers and payload.
        """
        tokens = shlex.split(curl_command)
        headers = {}
        payload = {}

        i = 0
        while i < len(tokens):
            if tokens[i] == '-H' and i + 1 < len(tokens):
                key, value = tokens[i + 1].split(':', 1)
                headers[key.strip()] = value.strip()
                i += 2
            elif tokens[i] == '-b' and i + 1 < len(tokens):
                headers['Cookie'] = tokens[i + 1].strip()
                i += 2
            elif tokens[i] in ['--data', '--data-raw', '--data-binary'] and i + 1 < len(tokens):
                data_parts = tokens[i + 1].split('&')
                for part in data_parts:
                    if '=' in part:
                        k, v = part.split('=', 1)
                        payload[k.strip()] = v.strip()
                i += 2
            else:
                i += 1

        return payload, headers
    def read_curl_from_file(self,filename):
        with open(filename, 'r', encoding='utf-8') as f:
            curl_command = f.read()
        return curl_command
    def facebook_api(self,link):
        curl_input=self.read_curl_from_file('fb_curl.txt')
        payload, headers = self.parse_curl_to_headers_payload(curl_input)
        try:

            response = requests.request("GET", str(link), headers=headers, data=payload)
            if response.status_code == 200:
                return response
            else:
                return None  # or return "", or handle it as per your logic
        except:
            pass


    def automation(self, minimum_latest_release_date=2020):
        random_name = self.generate_random_name()
        searchdata=self.spotify_search_api(random_name)
        data = json.loads(searchdata)
        # Extract all artist URIs
        items = data['data']['searchV2']['artists']['items']
        artist_ids = [item['data']['uri'].split(':')[-1]for item in items]
        for artist_id in artist_ids:
            self.is_paused_check()
            artistdata=self.spotify_artist_page_api(artist_id)
            statsdata=artistdata.text

            #get release data
            minimum_latest_release_date=2020
            releasedata = json.loads(statsdata)
            discography = releasedata["data"]["artistUnion"]["discography"]
            release_dates = []
            # Only check Spotify releases
            for category in ['albums', 'compilations', 'singles']:
                for album_group in discography.get(category, {}).get("items", []):
                    for release in album_group.get("releases", {}).get("items", []):
                        #if release.get("streamingLinks", {}).get("spotify", {}).get("url"):
                        d = release.get("date", {})
                        if d.get("precision") == "DAY":
                            release_dates.append(date(d["year"], d["month"], d["day"]))

            # Safely get the latest year
            if release_dates:
                latest_year = max(release_dates).year
                if latest_year > minimum_latest_release_date:
                    print(f"Latest Spotify release is after {minimum_latest_release_date}: {latest_year}")
                    links_data = artistdata.content.decode(artistdata.encoding or 'utf-8', errors='replace')
                    #get social links
                    data = json.loads(links_data)
                    fb, ig = self.extract_social_links(links_data)
                    if fb  and "facebook" in fb:
                        print("Type:", type(fb))
                        print("FB link passed:", repr(fb))
                        # allhtml=self.facebook_api("https://www.facebook.com/hellonadiareid")
                        fb = fb.replace("https://facebook.com", "https://www.facebook.com")
                        fbreponce=self.facebook_api(fb)
                        ee=fbreponce.content.decode(fbreponce.encoding or 'utf-8', errors='replace')
                        if "@" in ee:
                            print(len(ee))
                        emails=self.extract_emailssoup(ee)
                        emails = ', '.join(emails)
                        if "@" not in emails:
                            print(f"Email not available at {fb}")
                            continue
                    else:
                        continue
                    #get stats data
                    data = json.loads(statsdata)
                    stats = data.get("data", {}).get("artistUnion", {}).get("stats", {})
                    followers = stats.get('followers')
                    monthly_listeners = stats.get('monthlyListeners')
                    # Safely extract top cities
                    top_cities = stats.get('topCities', {}).get('items', [])
                    city1_name, city1_country, city1_listeners = self.get_city_info(top_cities[0]) if len(top_cities) > 0 else (None, None, None)
                    city2_name, city2_country, city2_listeners = self.get_city_info(top_cities[1]) if len(top_cities) > 1 else (None, None, None)
                    city3_name, city3_country, city3_listeners = self.get_city_info(top_cities[2]) if len(top_cities) > 2 else (None, None, None)
                    city4_name, city4_country, city4_listeners = self.get_city_info(top_cities[3]) if len(top_cities) > 3 else (None, None, None)
                    city5_name, city5_country, city5_listeners = self.get_city_info(top_cities[4]) if len(top_cities) > 4 else (None, None, None)

                    city1 = (city1_name, city1_country, city1_listeners)
                    city2 = (city2_name, city2_country, city2_listeners)
                    city3 = (city3_name, city3_country, city3_listeners)
                    city4 = (city4_name, city4_country, city4_listeners)
                    city5 = (city5_name, city5_country, city5_listeners)
                    self.push_artist_data_to_sheets(
                        followers, monthly_listeners,latest_year,emails,
                        fb, ig,
                        city1, city2, city3, city4, city5
                    )
                else:
                    print(f"Latest Spotify release is NOT after {minimum_latest_release_date}: {latest_year}")
            else:
                print("No valid Spotify releases found.")

    def login(self, driver, url, emailselector, pwdselector, btnselector, loginemail, loginpass):
        try:
            driver.get(url)
        except:
            pass

        self.internetconnection(driver)
        self.captcha(driver)
        self.sleep(2, 3)

        try:
            element = driver.find_element(By.CSS_SELECTOR, "div[id='onetrust-close-btn-container'] button")
            if element.is_displayed():
                element.click()
        except NoSuchElementException:
            pass
        except Exception as e:
            print(f"Cookies not accepted: {e}")

        try:
            driver.find_element(By.CSS_SELECTOR, emailselector).clear()
            driver.find_element(By.CSS_SELECTOR, emailselector).send_keys(loginemail)
        except Exception as e:
            print(f"Failed to set email input: {e}")

        try:
            driver.find_element(By.CSS_SELECTOR, pwdselector).clear()
            driver.find_element(By.CSS_SELECTOR, pwdselector).send_keys(loginpass)
            self.sleep(1,2)
        except Exception as e:
            print(f"Failed to set password input: {e}")

        try:
            driver.find_element(By.CSS_SELECTOR, btnselector).click()
            self.sleep(7, 8)
        except Exception as e:
            print(f"Failed to click submit button: {e}")

        self.captcha(driver)

        if "login" in driver.current_url:
            print("Login failed, please check your account login details and make sure its working.")
            return

        while True:
            if ("Geben Sie den Code ein" in driver.page_source or
                "Let's do a quick verification" in driver.page_source or
                "Enter the code you see on your authenticator app" in driver.page_source):
                choice = input("Please enter verification code then press Y: ")
                if choice.lower() != 'y':
                    continue
            break

if __name__ == "__main__":
    scraper = Scraper()
    # scraper.chromedriver()
    scraper.automation()
    

    
