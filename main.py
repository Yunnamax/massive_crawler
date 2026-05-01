import argparse
import asyncio
import os
import pandas as pd
from dotenv import load_dotenv
from crawler.engine import NineGagCrawler

load_dotenv()

async def start():
    parser = argparse.ArgumentParser(description="9Gag Minimal Crawler for Massive Task")
    parser.add_argument('--format', choices=['json', 'csv'], default='csv', help="Output format")
    parser.add_argument('--proxy', action='store_true', help="Use Massive Proxy")
    args = parser.parse_args()

    proxy_info = None
    if args.proxy:
        proxy_info = {
            "host": os.getenv("MASSIVE_HOST"),
            "port": os.getenv("MASSIVE_PORT"),
            "username": os.getenv("MASSIVE_USER"),
            "password": os.getenv("MASSIVE_KEY")
        }

    crawler = NineGagCrawler(target_count=100, proxy_config=proxy_info)
    results = await crawler.run()

    os.makedirs('data', exist_ok=True)
    
    df = pd.DataFrame(results)
    output_file = f"data/results.{args.format}"
    
    if args.format == 'json':
        df.to_json(output_file, orient='records', indent=4, force_ascii=False)
    else:
        df.to_csv(output_file, index=False)
        
    print(f"Success! 100 posts saved to {output_file}")

if __name__ == "__main__":
    asyncio.run(start())