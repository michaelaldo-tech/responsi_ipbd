from selenium import webdriver
from selenium.webdriver.common.by import By
import json
import datetime
import time

def scrape_wired():
    print("=== MEMULAI PROSES SCRAPING MULTI-KATEGORI WIRED.COM ===")
    
    driver = webdriver.Chrome() 
    
    # Daftar kategori yang mau di-scrape berurutan
    target_urls = [
        "https://www.wired.com/category/security/",
        "https://www.wired.com/category/business/"
    ]
    
    articles_data = []
    
    # Looping untuk setiap URL
    for url in target_urls:
        # Kalau data udah mencapai 50, nggak perlu lanjut ke URL berikutnya
        if len(articles_data) >= 50:
            break
            
        print(f"\n[+] Membuka halaman target: {url}")
        driver.get(url)
        time.sleep(3) # Tunggu loading awal
        
        print("[+] Melakukan scrolling bertahap...")
        for i in range(15): 
            driver.execute_script("window.scrollBy(0, 1000);")
            time.sleep(2)
            
        print("[+] Mengumpulkan elemen artikel...")
        articles = driver.find_elements(By.CSS_SELECTOR, "div[class*='SummaryItemWrapper']") 
        print(f"[+] Ditemukan {len(articles)} elemen di halaman ini.")
        
        # Ekstraksi data di halaman saat ini
        for article in articles:
            # Stop ekstraksi kalau udah genap 50 artikel secara keseluruhan
            if len(articles_data) >= 50:
                break
                
            try:
                title = article.find_element(By.CSS_SELECTOR, "h3").text
                link = article.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                
                try:
                    description = article.find_element(By.CSS_SELECTOR, "div[class*='SummaryItemDek']").text
                except:
                    description = None
                    
                try:
                    author = article.find_element(By.CSS_SELECTOR, "span[class*='BylineName']").text
                    if not author:
                        author = "By Unknown"
                except:
                    author = "By Unknown"

                scraped_at = datetime.datetime.now().isoformat()
                
                # Hindari data duplikat (kalau misalnya ada artikel yang sama di kedua kategori)
                if not any(d['url'] == link for d in articles_data):
                    articles_data.append({
                        "title": title,
                        "url": link,
                        "description": description,
                        "author": author, 
                        "scraped_at": scraped_at
                    })
                    print(f"[{len(articles_data)}/50] Sukses ekstrak: {title[:50]}...")
            except Exception as e:
                continue

    print("\n=== PROSES SCRAPING SELESAI ===")
    driver.quit()

    output_data = {
        "session_id": f"wired_session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "timestamp": datetime.datetime.now().isoformat(),
        "articles_count": len(articles_data),
        "articles": articles_data
    }

    with open("scraped_wired.json", "w") as f:
        json.dump(output_data, f, indent=4)
        print(f"[+] Data berhasil disimpan ke 'scraped_data.json' dengan total {len(articles_data)} artikel.")

if __name__ == "__main__":
    scrape_wired()