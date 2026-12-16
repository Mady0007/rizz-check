"""Profile picture from the Rizz.com favicon. pip install cairosvg pillow"""
import cairosvg, io
from PIL import Image
svg='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff3d7f"/><stop offset="1" stop-color="#ff8a3d"/></linearGradient></defs><path d="M12 6h40a8 8 0 0 1 8 8v26a8 8 0 0 1-8 8H28l-12 10v-10h-4a8 8 0 0 1-8-8V14a8 8 0 0 1 8-8z" fill="url(#g)"/><path d="M32 39s-11-6.5-11-13.5A5.5 5.5 0 0 1 32 23a5.5 5.5 0 0 1 11 2.5C43 32.5 32 39 32 39z" fill="#fff"/></svg>'''
icon=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=680,output_height=680))).convert('RGBA')
canvas=Image.new('RGB',(1080,1080),(14,11,18)); canvas.paste(icon,(200,205),icon); canvas.save('logo.png')
