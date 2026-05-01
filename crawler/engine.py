import asyncio
from playwright.async_api import async_playwright
from crawler.models import GagPost

class NineGagCrawler:
    def __init__(self, target_count=100, proxy_config=None):
        self.target_count = target_count
        self.proxy = proxy_config
        self.posts = []
        self.seen_ids = set()

    async def run(self):
        async with async_playwright() as p:
            # Proxy configuration for Massive
            browser_args = []
            proxy_settings = None
            
            if self.proxy:
                proxy_settings = {
                    "server": f"http://{self.proxy['host']}:{self.proxy['port']}",
                    "username": self.proxy['username'],
                    "password": self.proxy['password']
                }

            browser = await p.chromium.launch(headless=False, proxy=proxy_settings)
            context = await browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", proxy=proxy_settings)
            page = await context.new_page()
            
            print("Opening 9Gag...")
            try:
                await page.goto("https://9gag.com/", wait_until="load", timeout=60000)
            except Exception as e:
                print(f" Navigation warning: {e}. Trying to proceed anyway...")
            await asyncio.sleep(5)
            while len(self.posts) < self.target_count:
                articles = await page.query_selector_all('article')
                
                for article in articles:
                    if len(self.posts) >= self.target_count:
                        break
                        
                    # 1. ID ('jsid-post-XXXXX')
                    raw_id = await article.get_attribute('id')
                    if not raw_id or raw_id in self.seen_ids:
                        continue
                    
                    
                    clean_id = raw_id.replace('jsid-post-', '')
                    
                    title_el = await article.query_selector('h2')
                    title = await title_el.inner_text() if title_el else "No Title"
                    
                    comments_el = await article.query_selector('.comment')
                    comments_text = await comments_el.inner_text() if comments_el else "0"
                    
                    
                    post = GagPost(
                        post_id=clean_id,
                        title=title.strip(),
                        url=f"https://9gag.com/gag/{clean_id}",
                        comments=comments_text
                    )
                    
                    self.posts.append(post)
                    self.seen_ids.add(raw_id)
                
                print(f"Progress: {len(self.posts)}/{self.target_count}")
                
                await page.mouse.wheel(0, 3000)
                await asyncio.sleep(2) 

            await browser.close()
            return [p.to_dict() for p in self.posts]