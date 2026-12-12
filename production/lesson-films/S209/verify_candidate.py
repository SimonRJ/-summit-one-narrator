"""Check the encoded S209 edition against its exact source drawings, audio and grid model."""
import argparse, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

from grid_geometry import audit
import render_s209 as render


def pcm(path):
    ruled=['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(ruled),np.float32)


def verify(source,output):
    timeline=json.loads((source/'timeline.json').read_text())
    script=json.loads((source/'script.json').read_text())
    guide=json.loads((output/'S209-guide.json').read_text())
    film=render.load(timeline,script);movie=output/'S209.mp4'
    digest=hashlib.sha256(movie.read_bytes()).hexdigest()
    assert digest==guide['sha256']
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))
    video=next(s for s in probe['streams'] if s['codec_type']=='video')
    audio=next(s for s in probe['streams'] if s['codec_type']=='audio')
    assert video['codec_name']=='h264' and (video['width'],video['height'])==(1920,1080)
    assert video['avg_frame_rate']=='30/1' and int(video['nb_frames'])==math.ceil(timeline['duration']*30)
    assert abs(float(video['duration'])-float(audio['duration']))<.12
    # Select the exact frame at every whole second. Both the full picture and
    # caption band are compared to reference artwork composed at that same time.
    cmd=['ffmpeg','-v','error','-xerror','-i',str(movie),'-an','-vf',
         "select='not(mod(n,30))',scale=320:180:flags=area",'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-']
    proc=subprocess.Popen(cmd,stdout=subprocess.PIPE);errors=[];caperr=[];i=0
    while payload:=proc.stdout.read(320*180*3):
        decoded=np.frombuffer(payload,np.uint8).reshape(180,320,3)
        ref=np.asarray(render.frame(i,film).resize((320,180),Image.Resampling.BOX),np.int16)
        delta=np.abs(ref-decoded);errors.append(delta.mean());caperr.append(delta[152:].mean());i+=1
    assert proc.wait()==0 and max(errors)<3 and max(caperr)<4
    assert i==math.ceil(int(video['nb_frames'])/30)
    original,encoded=pcm(source/'narration.flac'),pcm(movie)
    correlations=[]
    for sc in timeline['scenes']:
        begin=round(sc['start']*16000);end=min(round(sc['speech_end']*16000),len(original),len(encoded))
        correlations.append(float(np.corrcoef(original[begin:end],encoded[begin:end])[0,1]))
    assert min(correlations)>.98
    assert (source/'captions.vtt').read_bytes()==(output/'S209.vtt').read_bytes()
    rows=audit()
    counts=[sum(side is None for s,side in rows.items() if s[2]==k) for k in range(1,5)]
    assert counts==[14,5,4,1]
    qa={'lesson':'S209','movie_sha256':digest,'dimensions':[1920,1080],'duration':float(video['duration']),
        'full_frame_decode':int(video['nb_frames']),'reference_frames':i,
        'max_mean_rgb_error':round(float(max(errors)),3),'max_mean_caption_error':round(float(max(caperr)),3),
        'audio_reference':timeline['narration_reference'],'source_audio_correlation_by_chapter':[round(a,6) for a in correlations],
        'speech_recognition_by_chapter':[{'chapter':r['n'],'match_percent':r['match_percent'],'recognised':r['recognized_speech']} for r in timeline['scenes']],
        'unchanged_caption_cues':len(timeline['captions']),'model':{'all_square_boundaries':30,'sides':120,
            'unit_edge_occurrences':200,'removed_edge':[[1,2],[2,2]],'intact_by_size':counts,'total':sum(counts)},
        'review_status':'Encoded picture, sound alignment and geometry checks; separate final speech and learner-route review required.'}
    (output/'S209-qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False)+'\n')
    print('Compared',i,'decoded samples. Maximum RGB error',qa['max_mean_rgb_error'],'minimum sound correlation',min(correlations))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('recording',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();verify(args.recording,args.output)
