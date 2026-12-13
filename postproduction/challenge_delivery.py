"""Review exports stay private. Learner delivery requires an exact, separately approved digest."""
import base64, hashlib, json, os, re, sys, tempfile, time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from animate_challenge import produce

ROOT='https://dyidjdagwdvsczudkryt.supabase.co'
REVIEW='summit-one-challenge-review'
LIVE='summit-one-protected-video'
def sha(data):return hashlib.sha256(data).hexdigest()
def call(route,payload=None,media=False,missing=False):
    assert route.startswith(('/rest/v1/','/storage/v1/'))
    secret=os.environ['SUPABASE_SERVICE_ROLE_KEY']
    headers={'apikey':secret,'Authorization':'Bearer '+secret}
    if payload is not None:
        if isinstance(payload,bytes):
            headers['Content-Type']='video/mp4'
            headers['x-upsert']='false'
        else:
            headers['Content-Type']='application/json'
            payload=json.dumps(payload).encode()
    for attempt in range(4):
        try:
            with urlopen(Request(ROOT+route,data=payload,headers=headers),timeout=75) as res:
                raw=res.read()
                return raw if media else json.loads(raw) if raw else None
        except HTTPError as e:
            if missing and e.code in (400,404):
                err=json.loads(e.read())
                if str(err.get('statusCode'))=='404' or err.get('error') in ('NoSuchKey','not_found'):return None
            if e.code<500 or attempt==3:raise RuntimeError('Private service rejected request '+str(e.code)) from None
        except OSError:
            if attempt==3:raise RuntimeError('Private transfer failed') from None
        time.sleep(2**attempt)

def put(bucket,path,data):
    endpoint='/storage/v1/object/'+bucket+'/'+path
    prior=call(endpoint,media=True,missing=True)
    if prior is None:
        call(endpoint,data)
        prior=call(endpoint,media=True)
    assert sha(prior)==sha(data), 'A different edition already exists'

def render(item):
    key=item['film_id']
    edition=item['edition']
    proof='/rest/v1/protected_animation_proofs'
    rows=call(proof+'?select=sha&film_id=eq.'+key+'&edition=eq.'+edition)
    if rows:
        for row in rows:
            assert sha(call('/storage/v1/object/'+REVIEW+'/'+key+'/'+row['sha']+'.mp4',media=True))==row['sha']
        return
    takes=[]
    for n in range(1,len(item['frames'])+1):
        rec,=call('/rest/v1/rpc/studio_animation_scene',{'p_film':key,'p_scene':n})
        audio=base64.b64decode(rec['recording'])
        assert sha(audio)==rec['digest']
        takes.append((rec['speech'],audio,rec['seconds']))
    with tempfile.TemporaryDirectory() as d:
        data,preview,duration=produce(item['frames'],takes,Path(d))
    digest=sha(data)
    put(REVIEW,key+'/'+digest+'.mp4',data)
    call(proof,{'film_id':key,'edition':edition,'sha':digest,'duration':duration,'preview':'\\x'+preview.hex()})

def publish(item):
    key=item['film_id']
    digest=item['approved_export']
    assert re.fullmatch('[0-9a-f]{64}',digest)
    row,=call('/rest/v1/protected_animation_proofs?select=sha&film_id=eq.'+key+'&edition=eq.'+item['edition']+'&sha=eq.'+digest)
    data=call('/storage/v1/object/'+REVIEW+'/'+key+'/'+digest+'.mp4',media=True)
    assert sha(data)==row['sha']==digest
    put(LIVE,key+'.mp4',data)

def main():
    for bucket in [REVIEW,LIVE]:
        obj=call('/storage/v1/bucket/'+bucket)
        assert obj['id']==bucket and obj['public'] is False
    rows=call('/rest/v1/protected_animation_boards?order=film_id')
    mode=json.loads((Path(__file__).resolve().parents[1]/'production/challenge-batch.json').read_text())['action']
    assert mode in ('review','publish')
    shard=int(os.environ['SHARD'])
    failures=0
    for index,item in enumerate(rows):
        if index%6!=shard:continue
        assert re.fullmatch(r'(K\d{3}|N[1-4]\.(26|27|28|29|30))',item['film_id'])
        try:
            if mode=='review':
                render(item)
            elif item['approved_export']:
                publish(item)
            else:continue
            print('Verified private export',index+1,flush=True)
        except Exception as exc:
            # Never print a request, content, key, script, signed URL or response body.
            import traceback
            print('Private processing failed at position',index+1,type(exc).__name__,
                  [f.lineno for f in traceback.extract_tb(exc.__traceback__)],flush=True)
            failures+=1
    assert not failures,'Incomplete delivery'

if __name__=='__main__':main()
