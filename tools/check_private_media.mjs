import assert from 'node:assert/strict';
import {test} from 'node:test';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {checkMediaStreams, checkAudibleTrack, inspectPrivateReview} from '../postproduction/inspect_private_review.mjs';

const probe = () => ({format:{duration:'61.2'},streams:[
  {codec_type:'video',codec_name:'h264',pix_fmt:'yuv420p',width:1280,height:720,duration:'61.2'},
  {codec_type:'audio',codec_name:'aac',duration:'61.19'}
]});

test('accepts complete delivery streams and audible recording measurements',()=>{
  assert.equal(checkMediaStreams(probe()).height,720);
  assert.deepEqual(checkAudibleTrack('mean_volume: -23.4 dB\nmax_volume: -4.1 dB'),
    {mean_volume_db:-23.4,peak_volume_db:-4.1});
});

const hasFfmpeg=spawnSync('ffmpeg',['-version'],{stdio:'ignore'}).status===0;
test('decodes a real audible MP4 and rejects a real silent MP4', {skip:!hasFfmpeg&&!process.env.CI}, async()=>{
  assert.ok(hasFfmpeg,'The CI image must provide ffmpeg.');
  for(const silent of [false,true]){
    const render=spawnSync('ffmpeg',['-nostdin','-v','error','-f','lavfi','-i','color=c=blue:s=1280x720:r=30',
      '-f','lavfi','-i',silent?'anullsrc=r=48000:cl=mono':'sine=frequency=440:sample_rate=48000',
      '-t','1','-c:v','libx264','-preset','ultrafast','-pix_fmt','yuv420p','-c:a','aac',
      '-movflags','frag_keyframe+empty_moov','-f','mp4','pipe:1'],{stdio:['ignore','pipe','pipe'],timeout:60000});
    assert.equal(render.status,0,'Synthetic MP4 generation must succeed.');
    const bytes=render.stdout;
    const sha256=createHash('sha256').update(bytes).digest('hex');
    const client={storage:{getBucket:async id=>({data:{id,public:false}}),
      from:()=>({download:async()=>({data:new Blob([bytes])})})}};
    const inspect=()=>inspectPrivateReview(client,[{id:'K008',sha256}]);
    if(silent) await assert.rejects(inspect,/silent or inaudible/);
    else{
      const [result]=await inspect();
      assert.equal(result.complete_decode,true);
      assert.equal(result.editorial_status,'pending');
      assert.equal(result.learner_publication,false);
    }
  }
});

test('rejects missing audio, undersized images, invalid durations and unsupported delivery',()=>{
  const mutations=[
    p=>p.streams.pop(), p=>p.streams[0].width=640, p=>delete p.streams[0].height,
    p=>p.streams[1].duration='12', p=>p.format.duration='N/A',
    p=>p.streams[0].pix_fmt='yuv444p', p=>p.streams[1].codec_name='mp3'
  ];
  for(const mutate of mutations){const p=probe();mutate(p);assert.throws(()=>checkMediaStreams(p));}
});

test('rejects silence, near silence and absent measurements',()=>{
  for(const report of ['', 'mean_volume: -inf dB\nmax_volume: -inf dB',
    'mean_volume: -91.0 dB\nmax_volume: -91.0 dB',
    'mean_volume: -55.0 dB\nmax_volume: -10.0 dB',
    'mean_volume: -40.0 dB\nmax_volume: -38.0 dB']){
    assert.throws(()=>checkAudibleTrack(report),/silent or inaudible/);
  }
});

test('private audit does not download from a public bucket',async()=>{
  let downloads=0;
  const client={storage:{getBucket:async id=>({data:{id,public:true}}),
    from(){downloads++;throw Error('must not download');}}};
  await assert.rejects(()=>inspectPrivateReview(client,[]),/private destination/);
  assert.equal(downloads,0);
});

