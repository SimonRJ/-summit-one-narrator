"""Keep short source excerpts inside the same private production boundary as the chapter pictures."""
import sys,os,json,re,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from history_studio import access,BUCKET,WORK,digest
TABLE='/rest/v1/protected_history_listening'
def main():
    os.umask(0o077)
    windows=json.loads((Path(__file__).resolve().parents[1]/'production/listen.json').read_text())
    assert access('/storage/v1/bucket/'+BUCKET)['public'] is False
    for k,start,ms in windows:
        assert re.fullmatch(r'A\d{3}',k) and 0<=start<59000 and 200<=ms<=12000
        current,=access('/rest/v1/rpc/read_history_cut?select=edition',{'code':k})
        rec,=access('/rest/v1/protected_history_renders?select=film,edition,sha&film=eq.'+k+'&edition=eq.'+current['edition'])
        s=rec['sha']
        if access(TABLE+'?select=sha&sha=eq.'+s+'&start_ms=eq.'+str(start)):continue
        path=WORK/(s+'.mp4')
        data=access('/storage/v1/object/'+BUCKET+'/'+k+'/'+s+'.mp4',raw=True)
        assert digest(data)==s
        path.write_bytes(data)
        clip=subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-ss',str(start/1000),
            '-t',str(ms/1000),'-vn','-ac','1','-ar','12000','-f','s16le','pipe:1'],env={'PATH':os.environ['PATH']},
            capture_output=True,check=True).stdout
        assert 2400<=len(clip)<=288000
        access(TABLE,dict(rec,start_ms=start,sample='\\x'+clip.hex()))
        path.unlink()
        print('Verified source clip',k,flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:
        import traceback
        print('Failed',type(e).__name__,[t.lineno for t in traceback.extract_tb(e.__traceback__) if t.filename==__file__])
        sys.exit(1)
