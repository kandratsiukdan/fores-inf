# Renders a 20-second vertical 1080x1920 video of the Infinite Rain Forest scene.
# Requires: Python 3, playwright (pip install playwright && playwright install chromium) and ffmpeg.
# Run from this folder:  python3 render_video.py stills   - only 5 preview frames (still_*.jpg)
#                        python3 render_video.py full     - the full video rain_forest_9x16.mp4 with sound
import asyncio, base64, sys, time, subprocess, os, pathlib
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).resolve().parent
MODE = sys.argv[1] if len(sys.argv) > 1 else 'stills'
FPS, DUR, WARM = 30, 20.0, 3.0
W, H = 1080, 1920
# Starting scene settings (same keys the site stores)
INIT = {'preset':'custom','precip':.3,'snow':0,'wind':.25,'cloud':.92,'fog':.32,'thunder':False,'freq':.5,'time':18.7,
        'cine':True,'lens':True,'grain':True,'grade':'cold','dof':False,'bars':False,'q':'mid','frame':'full','snd':False,
        'splash':True,'auto':False,'dayCycle':False,'speed':1.1,'wdir':70,'vol':.85}
# Timeline: (video second, action)
EV = [(3.0,  "Object.assign(api.S,{precip:.8,wind:.6,fog:.28})"),
      (6.4,  "api.strike(true)"),
      (8.0,  "Object.assign(api.S,{precip:1,wind:.85})"),
      (10.2, "api.strike(true)"),
      (11.4, "api.strike(false)"),
      (13.9, "api.strike(true)"),
      (15.6, "Object.assign(api.S,{precip:.35,wind:.3,fog:.6})")]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--ignore-gpu-blocklist','--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width':W,'height':H}, device_scale_factor=1)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto((HERE/'film.html').as_uri())
        await pg.evaluate("s=>localStorage.setItem('rainforest-3d-v1',JSON.stringify(s))", INIT)
        await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>{document.body.classList.add('bare');window.api=__api;Object.assign(api.C,{precip:.3,wind:.25,cloud:.92,fog:.32,storm:0,lens:.3,wet:1})}")
        await pg.evaluate(f"()=>{{window.__NR=true;for(let i=0;i<{int(WARM*FPS)};i++)api.step(1/{FPS});window.__NR=false}}")
        t0 = await pg.evaluate("api.states[api.states.length-1].t")
        n = int(DUR*FPS); ev = list(EV); stills = {int(x*FPS) for x in (0.2, 6.5, 10.3, 14.0, 18.0)}
        ff = None
        if MODE == 'full':
            ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-',
                '-vf',f'format=yuv420p,fade=t=in:st=0:d=0.6,fade=t=out:st={DUR-1}:d=1','-c:v','libx264','-preset','medium','-crf','26',
                '-pix_fmt','yuv420p','-r',str(FPS),str(HERE/'video_tmp.mp4')], stdin=subprocess.PIPE)
        st = time.time()
        for i in range(n):
            tv = i/FPS
            while ev and ev[0][0] <= tv: await pg.evaluate("()=>{"+ev.pop(0)[1]+"}")
            if MODE != 'full' and i not in stills:
                await pg.evaluate(f"()=>{{window.__NR=true;api.step(1/{FPS});window.__NR=false}}"); continue
            jpg = base64.b64decode(await pg.evaluate(f"()=>{{api.step(1/{FPS});return api.grab()}}"))
            if ff: ff.stdin.write(jpg)
            if i in stills: (HERE/f'still_{i:03d}.jpg').write_bytes(jpg)
            if i % 60 == 0: print('frame', i, 'of', n, round(time.time()-st), 's', flush=True)
        if ff:
            ff.stdin.close(); ff.wait()
            res = await pg.evaluate(f"api.audio({t0},{DUR})")
            (HERE/'audio_tmp.wav').write_bytes(base64.b64decode(res['b64']))
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(HERE/'video_tmp.mp4'),'-i',str(HERE/'audio_tmp.wav'),'-map','0:v','-map','1:a','-c:v','copy',
                '-af',f'volume=-1.5dB,alimiter=limit=0.89:level=false,afade=t=in:st=0:d=0.6,afade=t=out:st={DUR-1}:d=1','-c:a','aac','-b:a','192k',
                '-shortest','-movflags','+faststart',str(HERE/'rain_forest_9x16.mp4')], check=True)
            os.remove(HERE/'video_tmp.mp4'); os.remove(HERE/'audio_tmp.wav')
            print('Done: rain_forest_9x16.mp4')
        if errs: print('Page errors:', errs[:5])
        await b.close()

asyncio.run(main())
