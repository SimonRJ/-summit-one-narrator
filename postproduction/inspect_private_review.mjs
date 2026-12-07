import {createHash} from 'node:crypto';
import {execFileSync, spawnSync} from 'node:child_process';
import {mkdtempSync, readFileSync, writeFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join, resolve, sep} from 'node:path';
import {pathToFileURL} from 'node:url';
import {PRIVATE_REVIEW_BUCKET, requirePrivateBucket} from './read_private_film.mjs';

export function checkMediaStreams(probe){
  const video = probe.streams?.filter(s => s.codec_type === 'video') || [];
  const audio = probe.streams?.filter(s => s.codec_type === 'audio') || [];
  const duration = Number(probe.format?.duration);
  if(video.length !== 1 || audio.length !== 1 || !Number.isFinite(duration) || duration <= 0){
    throw Error('A complete video and audio stream are required.');
  }
  if(video[0].codec_name !== 'h264' || video[0].pix_fmt !== 'yuv420p' || audio[0].codec_name !== 'aac'){
    throw Error('The review edition must use H.264/yuv420p and AAC.');
  }
  if(!Number.isInteger(video[0].width) || !Number.isInteger(video[0].height) || video[0].width < 1280 || video[0].height < 720){
    throw Error('The review edition is below the 720p delivery minimum.');
  }
  const videoDuration = Number(video[0].duration), audioDuration = Number(audio[0].duration);
  if(!Number.isFinite(videoDuration) || !Number.isFinite(audioDuration) || videoDuration <= 0 || audioDuration <= 0 ||
      Math.abs(videoDuration - audioDuration) > 0.5 || Math.abs(duration - videoDuration) > 0.5){
    throw Error('The audio and video durations need review.');
  }
  return {duration_seconds:duration, width:video[0].width, height:video[0].height,
    video_codec:video[0].codec_name, audio_codec:audio[0].codec_name,
    audio_video_duration_delta_seconds:Math.abs(videoDuration-audioDuration)};
}

export function checkAudibleTrack(report){
  const mean = Number(report.match(/mean_volume:\s*(-?(?:\d+(?:\.\d+)?|inf)) dB/)?.[1]);
  const peak = Number(report.match(/max_volume:\s*(-?(?:\d+(?:\.\d+)?|inf)) dB/)?.[1]);
  if(!Number.isFinite(mean) || !Number.isFinite(peak) || mean < -50 || peak < -35){
    throw Error('The review edition has a silent or inaudible audio track.');
  }
  return {mean_volume_db:mean, peak_volume_db:peak};
}

export async function inspectPrivateReview(client, films){
  await requirePrivateBucket(client, PRIVATE_REVIEW_BUCKET);
  if(!Array.isArray(films) || !films.length || films.some(f =>
    !/^(?:A\d{3}|K\d{3}|N[1-4]\.(?:26|27|28|29|30))$/.test(f.id) ||
    !/^[a-f0-9]{64}$/.test(f.sha256))) throw Error('Invalid private review manifest.');
  const parent = resolve(process.env.RUNNER_TEMP || tmpdir());
  const folder = mkdtempSync(join(parent, 'summit-film-review-'));
  // Only numerical technical evidence leaves this temporary directory.
  try{
    const evidence = [];
    for(const {id,sha256} of films){
      const result = await client.storage.from(PRIVATE_REVIEW_BUCKET).download(id+'/'+sha256+'.mp4');
      if(result.error || !result.data) throw Error('Unable to read the private review edition.');
      const bytes = Buffer.from(await result.data.arrayBuffer());
      if(createHash('sha256').update(bytes).digest('hex') !== sha256) throw Error('Review edition identity mismatch.');
      const filename = join(folder,id+'.mp4');
      writeFileSync(filename,bytes,{mode:0o600});
      const run = (command,args) => execFileSync(command,args,{encoding:'utf8',stdio:['ignore','pipe','pipe'],timeout:120000});
      const probe = JSON.parse(run('ffprobe',['-v','error','-show_streams','-show_format','-of','json',filename]));
      const streams = checkMediaStreams(probe);
      run('ffmpeg',['-nostdin','-v','error','-xerror','-err_detect','explode','-i',filename,
        '-map','0:v:0','-map','0:a:0','-f','null','-']);
      const volume = spawnSync('ffmpeg',['-nostdin','-hide_banner','-nostats','-i',filename,'-map','0:a:0',
        '-af','volumedetect','-f','null','-'],{encoding:'utf8',stdio:['ignore','pipe','pipe'],timeout:120000});
      if(volume.error || volume.status !== 0) throw Error('Private audio inspection failed.');
      const levels = checkAudibleTrack(volume.stderr);
      evidence.push({id,sha256,bytes:bytes.length,...streams,...levels,
        complete_decode:true,editorial_status:'pending',learner_publication:false});
    }
    return evidence;
  }finally{
    if(!resolve(folder).startsWith(parent+sep)) throw Error('Unexpected review workspace.');
    rmSync(folder,{recursive:true,force:true});
  }
}

if(process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
  const {createClient}=await import('@supabase/supabase-js');
  const url=process.env.SUPABASE_URL,key=process.env.SUPABASE_SERVICE_ROLE_KEY;
  if(!url||!key) throw Error('Private review credentials are required.');
  const client=createClient(url,key,{auth:{persistSession:false,autoRefreshToken:false}});
  const films=JSON.parse(readFileSync('production/private-film-review.json','utf8'));
  console.log(JSON.stringify(await inspectPrivateReview(client,films),null,2));
}

