import os
from dotenv import load_dotenv
load_dotenv()
OPENAI_MODEL=os.getenv('OPENAI_MODEL','gpt-4o-mini')
ANTHROPIC_MODEL=os.getenv('ANTHROPIC_MODEL','claude-3-5-haiku-latest')
MAX_INPUT_TOKENS=int(os.getenv('MAX_INPUT_TOKENS','6000'))
INPUT_PRICE_PER_1M=float(os.getenv('INPUT_PRICE_PER_1M','0.15'))
OUTPUT_PRICE_PER_1M=float(os.getenv('OUTPUT_PRICE_PER_1M','0.60'))
