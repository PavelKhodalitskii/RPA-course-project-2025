import argparse
import os

from dotenv import load_dotenv
import uvicorn


def start():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', help='Path to settings file')
    args = parser.parse_args()
    
    if args.config:
        os.environ["APP_CONFIG_MODULE"] = args.settings

    uvicorn.run("api.main.service:app", host=os.getenv("API_HOST", "localhost"), 
                                    port=int(os.getenv("API_PORT", "5000")), 
                                    reload=True)

if __name__ == "__main__":
    start()