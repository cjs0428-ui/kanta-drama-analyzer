from PIL import Image,ImageDraw,ImageFont
B='/root/.fonts/Pretendard-Bold.otf'
# badge
ft=ImageFont.truetype(B,31); t='기본계약'; b=ft.getbbox(t)
w=(b[2]-b[0])+48; h=62
im=Image.new('RGBA',(w*4,h*4),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rounded_rectangle((0,0,w*4-1,h*4-1),radius=h*2,fill=(230,35,42,255))
im=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(im)
d.text(((w-(b[2]-b[0]))/2-b[0],(h-(b[3]-b[1]))/2-b[1]-1),t,font=ft,fill=(255,255,255,255))
im.save('badge.png'); print('badge',im.size)
# AI label
ft=ImageFont.truetype(B,48); t='AI 제작 영상'; b=ft.getbbox(t)
w=(b[2]-b[0])+48; h=(b[3]-b[1])+30
im=Image.new('RGBA',(w*4,h*4),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rounded_rectangle((0,0,w*4-1,h*4-1),radius=40,fill=(0,0,0,165))
im=im.resize((w,h),Image.LANCZOS); d=ImageDraw.Draw(im)
d.text(((w-(b[2]-b[0]))/2-b[0],(h-(b[3]-b[1]))/2-b[1]),t,font=ft,fill=(255,255,255,255))
im.save('ailabel.png'); print('ai',im.size)
