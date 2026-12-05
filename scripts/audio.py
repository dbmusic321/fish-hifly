"""通过标准输入接收文案或飞影临时上传参数。"""
import argparse, json, os, subprocess, sys, tempfile, uuid
from pathlib import Path
from urllib import request, error
ROOT = Path(os.environ.get("FISH_HIFLY_HOME", Path.home()/".fish-hifly")).expanduser().resolve()


def post(endpoint, model, payload):
    sys.path.insert(0,str(ROOT/".lib"))
    import msgpack
    key = os.environ.get('FISH_AUDIO_API_KEY') or subprocess.check_output([
        'security', 'find-generic-password', '-s', 'fish-hifly',
        '-a', 'api', '-w'
    ]).decode().strip()
    req = request.Request('https://api.fish.audio/v1/' + endpoint,
                          msgpack.packb(payload, use_bin_type=True),
                          {'Authorization': 'Bearer ' + key, 'model': model,
                           'Content-Type': 'application/msgpack'})
    try:
        with request.urlopen(req, timeout=180) as response:
            data = response.read()
            if endpoint == 'tts' and response.headers.get_content_type() == 'application/json':
                raise ValueError('合成返回了异常数据，请检查音频和文案。')
            return data
    except error.HTTPError as exc:
        raise ValueError(f'Fish Audio HTTP {exc.code}') from None




def check(path):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError('音频不存在或为空')
    subprocess.run(['afinfo',str(path)],check=True,stdout=subprocess.DEVNULL)

def reference():
    sample = ROOT/'reference.wav'
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp)/'ref.wav'
        subprocess.run(['afconvert','-f','WAVE','-d','LEI16@24000','-c','1',str(sample),str(wav)],check=True)
        data = wav.read_bytes()
    words = (ROOT/'reference.txt').read_text().strip()
    if not words:
        raise ValueError('缺少参考音频逐字稿')
    return dict(audio=data,text=words)

def synth(script):
    if not script.strip():
        raise ValueError('文案为空')
    sound = post('tts','s3-pro-free',dict(text=script.strip(),format='mp3',references=[reference()]))
    folder = ROOT/'生成音频'
    folder.mkdir(parents=True,exist_ok=True)
    dest = folder/('口播-'+uuid.uuid4().hex+'.mp3')
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        p = Path(tmp)/'out.mp3'
        p.write_bytes(sound)
        check(p)
        p.rename(dest)
    return dest

def upload(path, params):
    check(path)
    url, mime, fid = (params[k] for k in ('upload_url','content_type','file_id'))
    if not url.startswith('https://') or not fid or not mime:
        raise ValueError('上传参数无效')
    with path.open('rb') as stream:
        req = request.Request(url,data=stream,method='PUT',headers={'Content-Type':mime,'Content-Length':str(path.stat().st_size)})
        with request.urlopen(req,timeout=300) as response:
            if not 200 <= response.status < 300:
                raise ValueError('上传未成功')
    return fid

if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=['check','tts','upload'])
    parser.add_argument('audio',nargs='?',type=Path)
    a = parser.parse_args()
    try:
        if a.action == 'tts':
            print(synth(sys.stdin.read()))
        elif a.action == 'upload':
            if not a.audio:
                parser.error('请指定音频')
            print(upload(a.audio,json.load(sys.stdin)))
        elif a.audio:
            check(a.audio)
            print('本地音频可读')
        else:
            reference()
            print('参考音频可转换，逐字稿非空。请自行核对内容。')
    except error.HTTPError as exc:
        sys.exit(f'上传失败 HTTP {exc.code}')
    except Exception as exc:
        sys.exit(type(exc).__name__ if a.action == 'upload' else str(exc))
