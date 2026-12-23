# Figure 9 with the interface text translated to English; layout, icons and photo are untouched pixels of the original figure.
from PIL import Image,ImageDraw,ImageFont
im=Image.open('image8.png').convert('RGB');d=ImageDraw.Draw(im);S=1840/1300
F=lambda b,s:ImageFont.truetype(f"/usr/share/fonts/{'liberation/LiberationSans-Bold.ttf' if b else 'liberation/LiberationSans-Regular.ttf'}",s)
def line(y0,y1,txt,font,col,x0=110,x1=548,cy=None):
    X0,X1,Y0,Y1=[int(v*S) for v in(x0,x1,y0,y1)];bg=im.getpixel((X0,Y0));d.rectangle([X0,Y0,X1,Y1],fill=bg)
    n=len(txt)
    for i,t in enumerate(txt):
        y=Y0+(Y1-Y0)*(i+.5)/n;d.text(((X0+X1)/2,y),t,font=font,fill=col,anchor='mm')
line(240,266,["No sushi image loaded yet"],F(1,24),(15,23,42))
line(272,342,["Upload a sushi plate photo below or choose a sample in the","Dashboard tab to start YOLOv8n inference and B0/B1/B2","calorie estimation."],F(0,21),(100,116,139))
line(553,573,["Choose or drag a sushi image here"],F(0,18),(30,41,59))
line(575,592,["JPG, PNG, or WebP (maximum 10 MB)"],F(0,15),(100,116,139))
im.save('fig9_en.png')
