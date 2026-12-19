from render import *
out=Image.new('RGB',(960,180*6))
index=0
for f,shots in timeline.items():
 for shot in shots:
  im=scene(shot,(shot['end']-shot['start'])//2)
  out.paste(im.resize((320,180)),((index%3)*320,(index//3)*180));index+=1
out.save(P/'staging.jpg')
