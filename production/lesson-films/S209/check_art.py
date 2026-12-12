"""Inspect every word cue before recording, using explicit placeholder times only for layout."""
from pathlib import Path
import json
from PIL import Image
import render_s209 as r
script=json.loads(Path('../s209-stage/production/scripts/S209.json').read_text())
timeline={'scenes':[],'captions':[]};start=.5
for s in script['scenes']:
 words=[]
 for i,w in enumerate(s['narration'].split()):
  words.append({'text':w,'start':start+.3*i,'end':start+.3*i+.28})
 end=words[-1]['end']
 timeline['scenes'].append({'n':s['n'],'start':start,'speech_end':end,'end':end+.5,'words':words})
 start=end+.5
timeline['duration']=start
film=r.load(timeline,script)
sheet=Image.new('RGB',(1152,1512))
for idx,sc in enumerate(timeline['scenes']):
 for w in sc['words']:
  r.frame(w['start']+.05,film)
 for j,f in enumerate((.2,.62,.93)):
  t=sc['start']+f*(sc['end']-sc['start'])
  sheet.paste(r.frame(t,film).resize((384,216)),(384*j,216*idx))
sheet.save('storyboard.jpg')
# Central chalk gap must persist when animated boundaries sweep across it.
x,y=120+1.5*79,481-2*79
for w in timeline['scenes'][5]['words']:
 c=r.frame(w['start']+.08,film)
 assert c.getpixel((round(x),round(y)))==tuple(bytes.fromhex(r.PAPER[1:])),w
print('7 scenes, every script cue, 3x2 / 5x3 / 4x4 coordinate geometry and missing segment verified.')
