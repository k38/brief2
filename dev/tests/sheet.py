import sys
from PIL import Image
fs=sys.argv[2:];out=sys.argv[1]
ims=[Image.open(f).resize((195,380)) for f in fs]
n=len(ims);cols=min(5,n);rows=(n+cols-1)//cols
S=Image.new('RGB',(cols*197,rows*382),'white')
for i,im in enumerate(ims):S.paste(im,((i%cols)*197,(i//cols)*382))
S.save(out)
