import os,json,math,sys,subprocess
import numpy as np
import moderngl
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).parent; OUT=Path('/workspace/scratch/0072663f35e7/output/casa-palma-v16');OUT.mkdir(parents=True,exist_ok=True)
d=json.loads((ROOT/'scene.json').read_text());ctx=moderngl.create_standalone_context(backend='egl');ctx.enable(moderngl.DEPTH_TEST)
prog=ctx.program(vertex_shader='''#version 330
in vec3 position;in vec3 normal;in vec3 color;in float alpha;in float flag;uniform mat4 mvp;out vec3 P;out vec3 N;out vec3 C;out float A;out float F;
void main(){P=position;N=normal;C=color;A=alpha;F=flag;gl_Position=mvp*vec4(position,1.0);}''',fragment_shader='''#version 330
in vec3 P;in vec3 N;in vec3 C;in float A;in float F;out vec4 frag;uniform vec3 eye;
float hash(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,36.11)))*43758.5453);}
void main(){vec3 n=normalize(N);if(!gl_FrontFacing)n=-n;vec3 col=C;
if(F>.5&&F<1.5){float grain=sin(P.x*180.0+sin(P.z*15.0)*1.2)*.026;float seam=step(.987,fract(P.z*5.0));col*=1.0+grain-seam*.12;}
if(F>1.5&&F<3.5)col*=.97+.06*hash(P*200.0);
vec3 light=vec3(.50,.49,.46)+vec3(.28,.26,.22)*max(dot(n,normalize(vec3(-.7,1,.4))),0.0);
for(int i=0;i<7;i++){vec3 lp=vec3(3.1,P.y<2.65?2.35:5.35,1.5+float(i)*1.15);vec3 delta=lp-P;float r=dot(delta,delta);light+=vec3(.55,.43,.29)*max(dot(n,normalize(delta)),0.0)/(1.0+r*.4);}
float fres=pow(1.0-abs(dot(n,normalize(eye-P))),4.0);if(A<.99){col=mix(col,vec3(.72,.83,.81),.35);light=vec3(1.0);}
vec3 rgb=col*light*1.25;rgb=rgb/(rgb+vec3(.55));rgb=pow(rgb,vec3(1.0/2.2));frag=vec4(rgb,A<.99?min(.65,A+fres*.25):A);}''')
vaos=[]
for name in ['opaque','transparent']:
 arr=np.array(d[name],dtype='f4');buf=ctx.buffer(arr.tobytes());vao=ctx.vertex_array(prog,[(buf,'3f 3f 3f 1f 1f','position','normal','color','alpha','flag')]);vaos.append(vao)
def normalize(v):return v/np.linalg.norm(v)
def matrix(eye,target,w,h):
 eye=np.array(eye,dtype=float);f=normalize(np.array(target)-eye);r=normalize(np.cross(f,[0,1,0]));u=np.cross(r,f);view=np.eye(4);view[0,:3]=r;view[1,:3]=u;view[2,:3]=-f;view[:3,3]=-view[:3,:3]@eye
 t=1/math.tan(math.radians(62)/2);p=np.zeros((4,4));p[0,0]=t*h/w;p[1,1]=t;p[2,2]=-(120+.04)/(120-.04);p[2,3]=-2*120*.04/(120-.04);p[3,2]=-1
 return (p@view).astype('f4').T.tobytes()
fbo=None;size=None
def render(eye,target,w,h):
 global fbo,size
 if size!=(w,h):
  if fbo:fbo.release()
  fbo=ctx.simple_framebuffer((w,h),components=3);size=(w,h)
 fbo.use();ctx.viewport=(0,0,w,h);fbo.clear(.72,.76,.75,1,depth=1);prog['mvp'].write(matrix(eye,target,w,h));prog['eye'].value=tuple(eye)
 ctx.disable(moderngl.BLEND);ctx.depth_mask=True;vaos[0].render();ctx.enable(moderngl.BLEND);ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA;ctx.depth_mask=False;vaos[1].render();ctx.depth_mask=True
 return Image.frombytes('RGB',(w,h),fbo.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
if '--preview' in sys.argv:
 render(d['views'][6]['pos'],d['views'][6]['target'],1280,720).save(OUT/'preview.jpg');print(OUT/'preview.jpg');sys.exit()
for v in d['views']:
 render(v['pos'],v['target'],3840,2160).save(OUT/(v['id']+'-4k.jpg'),quality=94);print('RENDER',v['id'],flush=True)
# First actual 3D camera presentation: short dolly movement in each room, edited cuts.
w,h,fps=960,540,12
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/'Casa_Palma_Apresentacao_Estudo_v1_6.mp4')],stdin=subprocess.PIPE)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
for v in d['views']:
 for i in range(fps*4):
  t=i/(fps*4-1);p=np.array(v['pos'],float);target=np.array(v['target'],float);forward=normalize(target-p);p+=forward*(t-.5)*.18
  im=render(p,target,w,h);dr=ImageDraw.Draw(im);dr.rectangle((0,h-53,w,h),fill='#24352e');dr.text((20,h-42),'CASA PALMA  |  '+v['name'],font=font,fill='#f1e8d8');dr.text((20,18),'ESTUDO 3D v1.6 · geometria parcialmente conferida',font=font,fill='#ffffff');ff.stdin.write(im.tobytes())
 print('VIDEO',v['id'],flush=True)
ff.stdin.close();ff.wait();print('DONE',OUT,flush=True)
