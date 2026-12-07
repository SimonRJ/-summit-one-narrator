import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {test} from 'node:test';
import {assemblePrivateFilm, importPrivateFilm, preparePrivateReviewBucket, PRIVATE_REVIEW_BUCKET} from '../postproduction/read_private_film.mjs';

const film = Buffer.from('synthetic private media fixture');
const hash = createHash('sha256').update(film).digest('hex');
const parts = [{part_number:0, part_count:1, bytes:'\\x'+film.toString('hex')}];

function clientFixture({isPublic=false, missing=false, listingError=false, uploadError=false,
    downloadError=false, stored=null, rows=parts, deleteError=false, createRace=false}={}){
  const calls = [];
  let exists = !missing;
  let bytes = stored;
  const client = {
    storage: {
      async listBuckets(){
        calls.push(['list']);
        return listingError ? {error:{statusCode:'401'}} : {data:exists ? [{id:PRIVATE_REVIEW_BUCKET, public:isPublic}] : []};
      },
      async createBucket(id, options){
        calls.push(['create', id, options]);
        exists = true;
        return createRace ? {error:{statusCode:'409'}} : {data:{name:id}};
      },
      async getBucket(id){
        calls.push(['bucket',id]);
        return exists ? {data:{id, public:isPublic}} : {error:{statusCode:'404'}};
      },
      from(bucket){
        return {
          async upload(name, data, options){
            calls.push(['upload',bucket,name,options]);
            if(uploadError || bytes) return {error:{statusCode:'409'}};
            bytes = data;
            return {data:{path:name}};
          },
          async download(name){
            calls.push(['download',bucket,name]);
            return downloadError || !bytes ? {error:{statusCode:'404'}} : {data:new Blob([bytes])};
          }
        };
      }
    },
    from(table){
      const query = {
        select(){ calls.push(['select',table]); return query; },
        eq(){ return query; },
        order(){ return query; },
        async range(first,last){return {data:rows.slice(first,last+1)};},
        delete(){
          calls.push(['delete',table]);
          return {eq(){return {async eq(){return {error:deleteError ? {} : null};}};}};
        }
      };
      return query;
    }
  };
  return {client,calls};
}

test('creates only the dedicated private review bucket with an MP4 limit', async()=>{
  const {client,calls}=clientFixture({missing:true});
  await preparePrivateReviewBucket(client);
  assert.deepEqual(calls.find(c=>c[0]==='create'), ['create',PRIVATE_REVIEW_BUCKET,{
    public:false,allowedMimeTypes:['video/mp4'],fileSizeLimit:50331648
  }]);
  assert.equal(calls.at(-1)[0],'bucket');
});

test('existing private destination and concurrent creation remain usable',async()=>{
  for(const options of [{}, {missing:true,createRace:true}]){
    const {client,calls}=clientFixture(options);
    await preparePrivateReviewBucket(client);
    if(!options.missing) assert.equal(calls.some(c=>c[0]==='create'),false);
  }
});

test('public destination and failed inspection stop before media access',async()=>{
  for(const options of [{isPublic:true}, {listingError:true}]){
    const {client,calls}=clientFixture(options);
    await assert.rejects(()=>preparePrivateReviewBucket(client));
    assert.equal(calls.some(c=>['select','create','upload','delete'].includes(c[0])),false);
  }
  const {client,calls}=clientFixture({isPublic:true});
  await assert.rejects(()=>importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008',hash),/private destination/);
  assert.equal(calls.some(c=>['select','upload','delete'].includes(c[0])),false);
});

test('transfer preserves the edition path, verifies readback, then removes staging',async()=>{
  const {client,calls}=clientFixture();
  await importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008',hash);
  const upload=calls.find(c=>c[0]==='upload');
  assert.equal(upload[2],`K008/${hash}.mp4`);
  assert.equal(upload[3].upsert,false);
  assert.ok(calls.findIndex(c=>c[0]==='download')<calls.findIndex(c=>c[0]==='delete'));
});

test('production destination retains the learner filename',async()=>{
  const {client,calls}=clientFixture();
  await importPrivateFilm(client,'summit-one-protected-video','K008',hash);
  assert.equal(calls.find(c=>c[0]==='upload')[2],'K008.mp4');
});

test('an interrupted successful transfer resumes with or without staged parts',async()=>{
  for(const rows of [parts, []]){
    const {client,calls}=clientFixture({rows,stored:film});
    await importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008',hash);
    assert.ok(calls.some(c=>c[0]==='delete'));
    if(!rows.length) assert.equal(calls.some(c=>c[0]==='upload'),false);
  }
});

test('failed upload, failed readback and different stored edition retain the source',async()=>{
  for(const options of [{uploadError:true}, {downloadError:true}, {stored:Buffer.from('other edition')}]){
    const {client,calls}=clientFixture(options);
    await assert.rejects(()=>importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008',hash));
    assert.equal(calls.some(c=>c[0]==='delete'),false);
  }
});

test('bad source parts never reach storage',async()=>{
  const cases=[
    [], [{...parts[0],part_number:1}], [{...parts[0],part_count:2}],
    [{...parts[0],bytes:'\\x00'}], [{...parts[0],bytes:'not bytes'}]
  ];
  for(const rows of cases) assert.throws(()=>assemblePrivateFilm(rows,hash));
  const {client,calls}=clientFixture({rows:[{...parts[0],part_number:1}]});
  await assert.rejects(()=>importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008',hash));
  assert.equal(calls.some(c=>['upload','delete'].includes(c[0])),false);
});

test('malformed film references fail before contacting storage',async()=>{
  const {client,calls}=clientFixture();
  await assert.rejects(()=>importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'../K008',hash));
  await assert.rejects(()=>importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008','bad'));
  assert.equal(calls.length,0);
});

test('cleanup failure leaves a verified destination for a safe retry',async()=>{
  const {client,calls}=clientFixture({deleteError:true});
  await assert.rejects(()=>importPrivateFilm(client,PRIVATE_REVIEW_BUCKET,'K008',hash),/Removing its staged copy/);
  assert.ok(calls.some(c=>c[0]==='download'));
});

