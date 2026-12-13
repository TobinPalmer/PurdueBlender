remove_schematic()
def bench(x,y):
 table(x,y,5.8,1.26,frame)
 for dx in [-2.46,2.46]:
  B('Instrument rack',x+dx,y,F+1.35,.085,.1,1.17,steel)
  B('Storage pedestal',x+dx,y,F+.38,.81,1.15,.76,blue)
  for z in [.2,.46,.66]:B('Drawer pull',x+dx,y-.601,F+z,.55,.065,.04,steel)
 B('Service shelf',x,y,F+1.91,5.12,.54,.1,steel)
 B('Work light',x,y,F+1.84,4.95,.2,.04,light)
 for dx in [-1.72,0,1.72]:
  terminal(x+dx,y-.19);chair(x+dx,y-1.08,pi,blue)
  B('Test instrument',x+dx+.58,y-.14,F+1.03,.44,.59,.46,stone)
  B('Readout',x+dx+.58,y-.448,F+1.09,.34,.02,.17,navy)
  for u in [-.1,0,.1]:B('Selector',x+dx+.58+u,y-.46,F+.94,.045,.035,.054,gold)
  for k in range(4):B('Parts box',x+dx-.56+.36*k,y,F+2.09,.31,.39,.25,blue if k else gold)
for j in range(3):
 storey(j,-.82+4.94*j,4.94)
 slab(-11.84,10.48,-48.6,49,tile,(-1.62,1.19,43,47.3) if j else None)
 if j<2:stair(-.23,43,4.94)
 else:ceiling(-11.84,10.48,-48.6,49);rail(-.24,47.36,3)
 for y in range(-46,48,5):panel(0,y)
 for x in [-2.28,1.76]:wall('y',x,-42,48,[(y,1.85) for y in range(-36,48,12)],cream)
 for x in [-7,6.08]:
  for k in range(7):
   y=-42+k*12
   wall('x',y+12,x-4.43,x+4.43,(),blue if k%2 else sage)
   if k==3:
    lounge(x,y+5,blue);gallery(x,y+11.88,2.34);library(x-2,y+11.54)
   elif (k+j)%3==1:seminar(x,y+2,2,4,True);screen(x,y+11.87,3)
   else:
    for b in [3,7.5]:bench(x,y+b);panel(x,y+b,4)
    label('FLEX    /    '+str(100*(j+1)+k),x,y+11.88,F+2.88,.56,white)
    kitchen(x-3,y+11.42,8)
 counter(1,-43.64,4.6,'FLEX LAB');plant(4,-44.31);lounge(-7,-45,blue)
 for y in [-38,-13,13,38]:
  slab(10.48,16.01,y-5.88,y+5.88,tile)
  if j==2:ceiling(10.48,16.01,y-5.88,y+5.88)
  table(13.14,y,3.5);panel(13.14,y,2)
  for x in [12,13,14]:terminal(x,y);chair(x,y-.98,pi,blue)
view((32,-66,6),(0,-40,5),28)
view((-10.8,-41.12,1.09),(-6.85,-36,.54))
view((2.4,-28.88,1.04),(6.6,-20,.76))
view((-10.48,-40.79,5.89),(-7,-32,5.43))
