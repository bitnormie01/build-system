# derived from RJ1107/ai-product-demo-video@a9146b3 (MIT);
# patched for build-system — see references/vendor/real-demo-video/UPSTREAM.md
"""Compose real browser footage, measured narration and sentence captions. Standard library only."""
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path


def run(args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def find_ffmpeg(explicit=None):
    # Order: explicit flag, DEMO_FFMPEG, PATH, then the binary bundled with the optional imageio-ffmpeg package.
    found=explicit or os.environ.get('DEMO_FFMPEG') or shutil.which('ffmpeg')
    if not found:
        try:
            import imageio_ffmpeg
            found=imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            found=None
    if not found:
        raise SystemExit('FFmpeg is required. Install a build with H.264, AAC and the subtitles filter, set DEMO_FFMPEG, or pass --ffmpeg PATH.')
    return found


def stamp(seconds, ass=False):
    if ass:
        ticks=round(seconds*100)
        return f'{ticks//360000}:{ticks//6000%60:02}:{ticks//100%60:02}.{ticks%100:02}'
    ticks=round(seconds*1000)
    return f'{ticks//3600000:02}:{ticks//60000%60:02}:{ticks//1000%60:02},{ticks%1000:03}'


def escape_ass(text):
    return str(text).replace('\\','\\\\').replace('{',r'\{').replace('}',r'\}').replace('\n',r'\N')


ASS_HEADER='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{styles}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''

# 'framed' shrinks the footage slightly so the scene title and captions sit in the margins and never cover the product.
# 'full' keeps the footage edge to edge and draws both on top of it.
LAYOUTS={
    'framed':{'box':(1600,900,160,64),'styles':'''Style: Caption,Arial,31,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,160,160,28,1
Style: Title,Arial,23,&H00C4B4A4,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,7,160,160,20,1'''},
    'full':{'box':(1920,1080,0,0),'styles':'''Style: Caption,Arial,32,&H00FFFFFF,&H00FFFFFF,&H001B1824,&H001B1824,0,0,0,0,100,100,0,0,3,2,0,2,115,115,45,1
Style: Title,Arial,25,&H00FFFFFF,&H00FFFFFF,&H001B1824,&H001B1824,0,0,0,0,100,100,0,0,3,2,0,7,38,38,28,1'''},
}


def main():
    if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(errors='backslashreplace')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',default='.')
    parser.add_argument('--ffmpeg',default=None)
    parser.add_argument('--silent-preview',action='store_true')
    # build-system speed pass: an optional moving proof, 960x540 ultrafast, captions on, narrated when
    # build/speech.json exists (silent captions otherwise). Writes exports/proof-540p.mp4 only.
    parser.add_argument('--proof',action='store_true')
    args=parser.parse_args()
    started=time.time()
    root=Path(args.project).resolve();build=root/'build';out=root/'exports';out.mkdir(exist_ok=True)
    ffmpeg=find_ffmpeg(args.ffmpeg)
    plan=json.loads((root/'plan.json').read_text(encoding='utf-8'))
    layout=LAYOUTS.get(plan.get('layout','framed'))
    if not layout:
        raise SystemExit('plan.json layout must be "framed" or "full".')
    background=str(plan.get('background','0B0D12')).lstrip('#')
    if len(background)!=6 or any(c not in '0123456789abcdefABCDEF' for c in background):
        raise SystemExit('plan.json background must be a six-digit hex colour such as "0B0D12".')
    width,height,left,top=layout['box'];header=ASS_HEADER.replace('{styles}',layout['styles'])
    # The proof renders at half size; libass scales the 1920x1080 PlayRes captions to the frame.
    scale=.5 if args.proof else 1
    width,height,left,top=(round(v*scale) for v in (width,height,left,top));canvas=(round(1920*scale),round(1080*scale))
    encode=['-preset','ultrafast','-crf','28'] if args.proof else ['-preset','medium','-crf','20']
    parts_dir=build/'parts'/('proof' if args.proof else 'preview' if args.silent_preview else '');parts_dir.mkdir(parents=True,exist_ok=True)
    recording=json.loads((build/'recording.json').read_text(encoding='utf-8'))
    if not recording.get('complete'):
        raise SystemExit('Recording is incomplete. Fix the scenario and record again.')
    if recording.get('pageErrors'):
        raise SystemExit('Browser errors were recorded. Resolve them or document and clear the reviewed errors before composing.')
    raw=Path(recording['raw']);raw=raw if raw.is_absolute() else root/raw
    silent=args.silent_preview or (args.proof and not (build/'speech.json').is_file())
    rehearsal=args.silent_preview or args.proof
    speech={'clips':[]} if silent else json.loads((build/'speech.json').read_text(encoding='utf-8'))
    total=0;captions=[];report=[];parts=[];reused=0
    for number,scene in enumerate(plan['scenes']):
        take=next((s for s in recording['scenes'] if s['id']==scene['id']),None)
        # build-system port: a scene with "clip" (a native-window capture from gfxcapture/ddagrab) is cut from that file.
        native=scene.get('clip')
        rehearsal_gap=None
        if native:
            native=Path(native) if Path(native).is_absolute() else root/native
            if not native.is_file():
                # build-system: a preview (--silent-preview or --proof) can run before native/wallet clips exist; show a placeholder.
                if not rehearsal:raise SystemExit(f'Missing native clip for {scene["id"]}: {native}')
                rehearsal_gap={'id':scene['id'],'rehearsal':True};native=None
            else:
                probe=subprocess.run([str(ffmpeg),'-hide_banner','-i',str(native)],capture_output=True,text=True,encoding='utf-8',errors='replace').stderr
                h,m,sec=probe.split('Duration: ')[1].split(',')[0].split(':')
                take={'id':scene['id'],'start':.15,'duration':int(h)*3600+int(m)*60+float(sec)-.15,'take':1,'clip':True}
        # build-system port: a BLOCKED scene becomes a silent placeholder card. Its narration is not played,
        # because it would describe something the footage does not show.
        blocked=rehearsal_gap or next((b for b in recording.get('blocked',[]) if b['id']==scene['id']),None)
        if not take and not blocked:raise SystemExit(f'Missing recorded scene: {scene["id"]}')
        pcm=bytearray(b'\0'*int(.4*48000)*2);local_captions=[]
        if blocked:
            local_captions=[(.4,max(1,float(scene.get('minSeconds',4))-.3),'Captured in the recording session, not in this preview.' if rehearsal_gap else 'This step could not be recorded and is not shown.')]
        elif not silent:
            for index,text in enumerate(scene.get('sentences',[])):
                clip=next((c for c in speech['clips'] if c['sceneId']==scene['id'] and c['index']==index),None)
                if not clip or clip['text']!=text:raise SystemExit(f'Narration changed for {scene["id"]}; regenerate or re-import audio.')
                audio=root/clip['file'];wav=build/f'audio-{number}-{index}.wav'
                run([str(ffmpeg),'-hide_banner','-loglevel','error','-y','-i',str(audio),'-ar','48000','-ac','1','-c:a','pcm_s16le',str(wav)])
                with wave.open(str(wav),'rb') as reader:
                    frames=reader.readframes(reader.getnframes());duration=len(frames)/2/48000
                start=len(pcm)/2/48000;local_captions.append((start,start+duration,text));pcm.extend(frames);pcm.extend(b'\0'*int(.25*48000)*2)
        else:
            text=' '.join(scene.get('sentences',[]))
            if text:local_captions=[(.4,max(1,float(take['duration'])-.3),text)]
        duration=max(0 if blocked else float(take['duration']),float(scene.get('minSeconds',4)),len(pcm)/2/48000+.3)
        duration=math.ceil(duration*30)/30
        pcm.extend(b'\0'*max(0,int(duration*48000)*2-len(pcm)))
        audio=build/f'scene-{number}.wav'
        with wave.open(str(audio),'wb') as writer:writer.setnchannels(1);writer.setsampwidth(2);writer.setframerate(48000);writer.writeframes(pcm)
        title=scene.get('title',scene['id'])+(' · NOT IN PREVIEW' if rehearsal_gap else ' · BLOCKED' if blocked else ' · SILENT PREVIEW' if args.silent_preview else ' · PROOF' if args.proof else '')
        events=[f'Dialogue: 0,0:00:00.00,{stamp(duration,True)},Title,,0,0,0,,{escape_ass(title)}']
        for start,end,text in local_captions:
            events.append(f'Dialogue: 1,{stamp(start,True)},{stamp(end,True)},Caption,,0,0,0,,{escape_ass(text)}')
            if not blocked:captions.append((total+start,total+end,text))
        ass=build/f'scene-{number}.ass';ass.write_text(header+'\n'.join(events)+'\n',encoding='utf-8')
        # A small lead-in protects against browser recorder initialization jitter.
        start=0 if blocked else max(0,float(take['start'])-.15)
        source=['-f','lavfi','-i',f'color=c=0x{background}:s={width}x{height}:r=30:d={duration:.3f}'] if blocked else ['-ss',f'{start:.4f}','-t',str(take['duration']),'-i',str(native if native else raw)]
        frame=f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x{background}"
        if (width,height)!=canvas:
            frame+=f",pad={canvas[0]}:{canvas[1]}:{left}:{top}:color=0x{background},drawbox=x={left-1}:y={top-1}:w={width+2}:h={height+2}:color=white@0.14:t=1"
        video_filter=f"{frame},setsar=1,tpad=stop_mode=clone:stop_duration={duration:.3f},subtitles=scene-{number}.ass"
        # build-system speed pass: cache each scene part under a hash of everything that shapes it (cut times,
        # the source file's size and mtime, the narration audio, the caption/title text and the encode
        # settings), so a rerun re-encodes only the scenes that changed.
        if blocked:
            origin={'color':background,'size':[width,height]}
        else:
            stat=Path(native if native else raw).stat();origin={'file':str(native if native else raw),'size':stat.st_size,'mtime':stat.st_mtime_ns,'start':round(start,4),'length':take['duration']}
        key=hashlib.sha256(json.dumps({'origin':origin,'duration':duration,'audio':hashlib.sha256(pcm).hexdigest(),'ass':header+'\n'.join(events),'filter':video_filter,'encode':encode},sort_keys=True).encode('utf-8')).hexdigest()[:16]
        part=parts_dir/f"{scene['id']}-{key}.mp4"
        for stale in parts_dir.glob(f"{scene['id']}-*.mp4"):
            if stale!=part and len(stale.stem.removesuffix('.partial'))==len(scene['id'])+17:stale.unlink()
        if part.is_file():
            reused+=1
        else:
            temp=part.with_name(part.stem+'.partial.mp4')
            run([str(ffmpeg),'-hide_banner','-loglevel','error','-y',*source,'-i',str(audio),'-vf',video_filter,'-t',f'{duration:.4f}','-r','30','-c:v','libx264',*encode,'-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar','48000','-movflags','+faststart',str(temp)],cwd=build)
            os.replace(temp,part)
        parts.append(part);report.append({'id':scene['id'],'outputStart':total,'duration':duration,'captionCount':len(local_captions),'take':None if blocked else take.get('take',1),'blocked':bool(blocked)});total+=duration
    concat=build/'concat.txt';concat.write_text(''.join(f"file '{part.relative_to(build).as_posix()}'\n" for part in parts),encoding='utf-8')
    final=out/('proof-540p.mp4' if args.proof else 'preview-silent-1080p.mp4' if args.silent_preview else 'demo-1080p.mp4')
    run([str(ffmpeg),'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(final)])
    if args.proof:
        print(f'Exported {final} ({total:.2f}s, {reused}/{len(parts)} scene parts reused) in {time.time()-started:.1f}s. A proof, not the deliverable.')
        return
    srt='\n\n'.join(f'{i+1}\n{stamp(start)} --> {stamp(end)}\n{text}' for i,(start,end,text) in enumerate(captions))+'\n'
    (out/'captions.en.srt').write_text(srt,encoding='utf-8')
    (out/'narration.en.txt').write_text(' '.join(text for _,_,text in captions)+'\n',encoding='utf-8')
    # build-system: which Kokoro model voiced the clips. voice_kokoro_onnx.py writes voice-model.json and a
    # manifest; report it only if every clip in speech.json is that model's own .wav for the same text, so a
    # stale file from an earlier Kokoro run is never credited for edge-tts, ElevenLabs or a recorded voice.
    voice_model=None
    model_file,manifest_file=build/'voice'/'voice-model.json',build/'voice'/'manifest.json'
    if not silent and model_file.is_file() and manifest_file.is_file() and speech.get('clips'):
        candidate=json.loads(model_file.read_text(encoding='utf-8'));manifest=json.loads(manifest_file.read_text(encoding='utf-8'))
        def kokoro_clip(clip):
            entry=manifest.get(f"{clip['sceneId']}-{clip['index']}",{})
            return clip['file'].endswith('.wav') and entry.get('text')==clip['text'] and entry.get('model')==candidate.get('file')
        if all(kokoro_clip(clip) for clip in speech['clips']):voice_model=candidate
    (out/'recording-report.json').write_text(json.dumps({'output':final.name,'resolution':[1920,1080],'layout':plan.get('layout','framed'),'duration':total,'narration':speech.get('source','silent preview'),'voiceModel':voice_model,'disclosures':plan.get('disclosures',[]),'scenes':report,'blocked':recording.get('blocked',[]),'failedTakes':recording.get('failedTakes',[]),'reviewRequired':'Watch output, check product claims and verify media streams before delivery.'},indent=2)+'\n',encoding='utf-8')
    print(f'Exported {final} ({total:.2f}s, {reused}/{len(parts)} scene parts reused) in {time.time()-started:.1f}s. Review before delivery.')


if __name__=='__main__':main()
