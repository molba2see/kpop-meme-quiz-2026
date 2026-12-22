"""문제데이터와 음원으로 오프라인 진행 화면·진행자 자료를 생성합니다."""
import json,pathlib,base64,wave,math,struct,subprocess,zipfile
ROOT=pathlib.Path(__file__).resolve().parent
def run(args):subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error',*map(str,args)],check=True)
def make():
 d=json.loads((ROOT/'문제데이터.json').read_text(encoding='utf-8'));media={};verification=[];cue=[]
 wavdir=ROOT/'음원'/'1초';mp3dir=ROOT/'음원'/'1초MP3';wavdir.mkdir(parents=True,exist_ok=True);mp3dir.mkdir(exist_ok=True)
 for q in d['audio']:
  qid=q['id'];wav=wavdir/(qid+'.wav');mp3=mp3dir/(qid+'.mp3');raw=ROOT/'작업원본'/(qid+'.webm')
  if qid=='A08':
   start=q['hookStart']+1.35
   if not wav.exists():run(['-ss',1.35,'-i',ROOT/'음원'/'후렴힌트3초'/(qid+'.mp3'),'-af','aresample=48000,atrim=end_sample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=0.996:d=0.004','-ar',48000,'-ac',2,'-map_metadata',-1,'-c:a','pcm_s16le',wav])
  else:
   start=json.loads(raw.with_suffix('.json').read_text(encoding='utf-8'))['start'] if raw.with_suffix('.json').exists() else q['hardStart']
   if not wav.exists():run(['-i',raw,'-af','volume=0.7,aresample=48000,atrim=end_sample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.004,afade=t=out:st=0.996:d=0.004','-ar',48000,'-ac',2,'-map_metadata',-1,'-c:a','pcm_s16le',wav])
  if not mp3.exists():run(['-i',wav,'-c:a','libmp3lame','-b:a','192k','-map_metadata',-1,mp3])
  q['hardStart']=start
  with wave.open(str(wav)) as w:
   frames=w.getnframes();rate=w.getframerate();samples=struct.unpack('<'+'h'*(frames*w.getnchannels()),w.readframes(frames));rms=math.sqrt(sum(x*x for x in samples)/len(samples));peak=max(map(abs,samples))
  assert frames==48000 and rate==48000,(qid,frames,rate)
  assert rms>50 and peak<32767,(qid,rms,peak)
  verification.append(dict(id=qid,frames=frames,rate=rate,duration=frames/rate,rms=round(rms,1),peak=peak))
  hint=ROOT/'음원'/'후렴힌트3초'/(qid+'.mp3')
  media[qid]={k:'data:audio/mpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for k,p in [('hard',mp3),('hint',hint)]}
  cue.append(dict(id=qid,title=q['title'],artist=q['artist'],url=q['url'],hardStart=start,hardSeconds=1,hookStart=q['hookStart'],hookSeconds=3))
 assert all(len(d[k])==15 for k in ['audio','lyrics','memes'])
 assert len({q['id'] for k in ['audio','lyrics','memes'] for q in d[k]})==45
 (ROOT/'문제데이터.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 (ROOT/'음원'/'출처와_구간.json').write_text(json.dumps(cue,ensure_ascii=False,indent=2),encoding='utf-8')
 (ROOT/'검증결과.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf-8')
 photos={q['id']:'data:image/jpeg;base64,'+base64.b64encode((ROOT/q['image']).read_bytes()).decode() for q in d['memes']}
 assert len(photos)==15
 template=(ROOT/'진행화면_템플릿.html').read_text(encoding='utf-8')
 html=template.replace('__DATA__',json.dumps(d,ensure_ascii=False).replace('</','<\\/')).replace('__MEDIA__',json.dumps(media)).replace('__PHOTOS__',json.dumps(photos))
 (ROOT/'index.html').write_text(html,encoding='utf-8')
 lines=['# 2026 레크레이션 · 5×3 문제판 진행자 자료','','20~22세 / 1초 듣기 15 + 가사 15 + 밈·유행 15 = 총 45문제.','각 종류는 가로 5칸 × 세로 3칸. 왼쪽부터 01~05, 06~10, 11~15.','','## 진행 순서 · 약 35~38분','','- 안내·연습 2분 → 밈 15문제 10분 → 1초 듣기 15문제 11분 → 가사 15문제 9분 → 점수·마무리 3분.','- 문제당 답변 10초. 힌트·정답·번호 선택까지 포함해 평균 40~45초로 진행합니다.','- 밈은 사진 퀴즈 15개입니다. M06은 3개, M15는 5개 이상 말하기(각 30초), M09는 감정·말투 3종 이상 연기하기(20초)입니다. 나머지는 10초이며 팀원 분담을 인정합니다.','- 제목만 맞혀도 정답, 가수는 선택 보너스. 기본 10점 / 힌트 사용 5점. 팀은 5개입니다. 정답을 공개하면 정답 칸에 점수 입력 버튼이 나옵니다. 단위를 1·5·10점 중 고른 뒤 팀별 ± 버튼으로 점수를 조정하세요. 누적 점수는 마지막에 최종 점수 공개 버튼으로 한 번에 볼 수 있으며 팀 설정에서 이름을 바꿀 수 있습니다. 새로고침해도 유지됩니다.','- 정답 공개 시 1초 듣기는 내장 후렴 3초, 가사 문제는 출제한 가사 구간부터 공식 YouTube 영상 15초, 밈 문제는 관련 YouTube 영상을 재생합니다. 다시 듣기·정지 버튼이 있으며 문제판으로 돌아가면 멈춥니다. YouTube 재생에는 인터넷이 필요합니다. 자동 재생이 제한되면 영상의 ▶ 또는 YouTube 열기를 누르세요.','- 동시 정답은 먼저 호명한 팀, 실패 시 다른 팀 한 번. 해설은 한 문장.','- 시간이 밀리면 45문제를 의무적으로 소진하지 말고 남은 번호는 예비로 두세요.','','## 달라진 난이도','','곡 목록은 그대로입니다. 1초 듣기는 타이틀 반복을 피한 프리코러스·벌스·리프 등으로 변경했고, Dynamite는 기존 클립 안에서 시작점을 늦췄습니다. 기존 대표 후렴 3초는 별도 힌트로 유지합니다. 2초·3초 힌트는 기본 1초와 시작점이 다릅니다. 가사는 기존보다 덜 직접적인 짧은 구절로 교체했습니다. 난이도는 상대적인 편집 판단이며 참가자 정답률 실측은 아닙니다.','','## 1초 듣기 · 15문제','','|번호|정답|가수|기본 1초 시작|후렴 힌트 시작|','|---|---|---|---:|---:|']
 for q in d['audio']:lines.append(f"|{q['id']}|{q['title']}|{q['artist']}|{q['hardStart']:.2f}초|{q['hookStart']:.2f}초|")
 for q in d['audio']:lines.extend(['',f"### {q['id']} · {q['title']}",f"- 힌트: {q['hint']}",f"- 출제 메모: {q['cue']}",f"- 원본: {q['url']}"])
 lines.extend(['','## 가사 맞히기 · 15문제','','아래 짧은 인용만 문제 화면에 표시합니다. 힌트를 누르면 가수와 기존의 보조 단서가 공개됩니다. 동일 구절이 다른 노래에도 있다면 진행자가 출처를 확인해 인정할 수 있습니다.'])
 for q in d['lyrics']:
  lines.extend(['',f"### {q['id']}",f"> {q['quote']}",'',f"- 정답: **{q['title']} — {q['artist']}**",f"- 힌트: {q['hint']}",f"- 출처: {q['url']}"])
  if q.get('answerVideo'):
   v=q['answerVideo'];lines.append(f"- 정답 노래: [{v['title']}](https://www.youtube.com/watch?v={v['id']}&t={v['start']}s) · {v['channel']} · 출제 가사 구간 {v['start']}초부터 {v['seconds']}초 재생 (인터넷 필요)")
 lines.extend(['','## 2026 밈·유행 결산 · 15문제','','사용자 제공 사진 15장과 지정 목록으로 전면 교체했습니다. 5번은 곽민경, 13번은 정식 이름 베스퍼로 확인했습니다. 사진은 누르면 크게 볼 수 있습니다. 갸루 말투·연기 미션의 예시는 진행용이며 고정된 원본 대사 목록이 아닙니다.'])
 for q in d['memes']:
  source=f"[{q['sourceTitle']}]({q['url']})" if q.get('url') else q['sourceTitle']
  lines.extend(['',f"### {q['id']} · {q['kind']}",f"![문제 사진]({q['image']})",'',q['question'],'',f"- 정답: **{q['answer']}**",f"- 제한 시간: {q['timeLimit']}초",f"- 힌트: {q['hint']}",f"- 인정 답안: {q['accept']}",f"- 진행 메모: {q['note']}",f"- 출처: {source}"])
  if q.get('examples'):lines.extend(['- 예시: '+' / '.join(q['examples']),'- 예시 메모: '+q.get('answerNote','')])
  if q.get('extraUrl'):lines.append(f"- 교차 확인: {q['extraUrl']}")
  if q.get('media'):lines.append(f"- 영상 참고: {q['media']}")
  if q.get('answerVideo'):
   v=q['answerVideo'];lines.append(f"- 정답 관련 영상: [{v['title']}](https://www.youtube.com/watch?v={v['id']}&t={v['start']}s) · {v['channel']} · {v['label']} · {v['start']}초부터 최대 {v['seconds']}초 (인터넷 필요)")
 (ROOT/'진행자용_문제은행.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 notes=['# 출처와 검증 메모','','확인일: 2026-12-22. 기존 문제 세트의 곡 목록을 유지하고 출제 구간·문제 수·진행 화면을 수정했습니다.','','## 음원','','- 일반 재생이 가능한 공식 배급 음원 14곡과 ROSÉ 공식 MV 1곡을 사용했습니다. 기존 대표 후렴은 3초 힌트로 유지했습니다.','- 새 기본 문제는 제목 반복을 피한 구간에서 1초를 편집했습니다. A08은 기존 클립 내 시작점을 옮겼습니다.','- 원본 위치는 재생·녹음의 지연이 있어 근삿값입니다. 곡별 링크와 두 구간의 위치는 음원/출처와_구간.json에 기록했습니다.','- 기본 WAV는 모두 48kHz, 48,000프레임으로 정확히 1초이며 신호 유무·최대 진폭을 검사했습니다. 결과는 검증결과.json에 있습니다.','- 동기화 가사 타이밍은 [LRCLIB](https://lrclib.net/)를 보조로 사용했습니다. APT.는 MV와 음원판의 도입부 길이가 달라 MV 기준으로 맞췄습니다.','- 가사 문제의 정답 노래는 문제에 제시한 가사가 나오는 구간부터 공식 YouTube 영상을 임베드해 15초 재생합니다. 재생 버튼·자동 재생·YouTube 열기에 동일한 시작 위치를 사용합니다. 동기화 가사(LRCLIB)와 실제 영상의 짧은 재생 구간을 자동 음성인식으로 대조해 도입부 차이를 반영했습니다. 음성인식의 전사 오류가 큰 구간은 동기화 가사와 전후 구절을 함께 대조했습니다. 구절 첫 음절을 자르지 않도록 최대 약 2초의 여유를 두며, YouTube 탐색의 키프레임에 따라 재생이 조금 먼저 시작할 수 있습니다. 공식 채널의 영상 제목·채널은 YouTube oEmbed로 확인했습니다. 재생 구간은 영상 기준 근삿값이며 권리자 설정·지역·브라우저에 따라 재생이 제한될 수 있습니다. 별도 다운로드 음원은 추가하지 않았습니다. - 참가자 대상 인지도·정답률 실험이나 사람의 직접 청취 검수는 하지 않았습니다. 난이도는 구간 선택에 따른 상대 평가입니다.','','## 가사','','제시 구절은 벅스·지니·멜론 및 공식 가사/응원법 페이지의 검색 본문으로 확인했습니다. 일부 원문 서버는 자동 요청에 오류를 반환하여 검색에 노출된 본문으로 대조했습니다. 전체 가사를 수록하지 않고 짧은 구절만 사용했습니다. 곡별 링크는 진행자 자료와 문제데이터.json에 있습니다.','','## 밈 선정','','사용자가 제공한 사진 15장과 지정 답안으로 전면 교체했습니다. 제공 사진은 번호별로 원본 그대로 복사해 HTML에도 내장했습니다. 5번 공개 연애 발표의 답은 곽민경, 7번 브랜드는 불닭(캐릭터 이름 페포), 13번 정식 이름은 베스퍼입니다.','이번 교체본은 사용자 선정 목록을 우선합니다. 발생 연도는 섞여 있으며 깐부치킨 사진의 회동은 2025년, 허경환의 여러 유행어는 더 오래된 방송에서 나왔습니다. 모든 항목이 2026년에 새로 생긴 밈이라는 뜻은 아닙니다.','갸루 말투 3개는 서로 다른 표현을 해당 콘셉트의 말투로 말하는 현장 미션입니다. 가난하게 컸어 3종은 서로 다른 감정·말투 연기로 구성했습니다. 갸루 말투는 사용자가 지정한 6개 표현을 예시로 표시합니다. 연기 문제의 감정·말투 예시는 진행용이며 원작의 고정 정답을 주장하지 않습니다. 허경환 유행어 예시는 방송·보도로 확인한 항목입니다.','','|번호|주제|근거|출처|','|---|---|---|---|']
 for q in d['memes']:
  source=f"[{q['sourceTitle']}]({q['url']})" if q.get('url') else q['sourceTitle']
  notes.append(f"|{q['id']}|{q['title']}|{q['evidence']}|{source}|")
 notes.extend(['','사진은 사용자가 업로드한 자료입니다. 이미지의 인물 이름을 얼굴만으로 판별하지 않고 사용자 설명과 해당 주제의 공개 자료를 사용했습니다. 대사 1번은 사용자 지정 문구 그대로 출제합니다.','외부 참고 영상은 문제를 푸는 데 필수이지 않으며, 모든 참고 영상의 현재 지역별 재생 가능 여부를 확인한 것은 아닙니다.'])
 notes.extend(['','## 가사 정답 재생 위치','','|번호|제시 가사|영상 시작|구절 시작 근삿값|동기화 가사|','|---|---|---:|---:|---|'])
 for q in d['lyrics']:
  v=q['answerVideo'];notes.append(f"|{q['id']}|{q['quote']}|[{v['start']}초](https://www.youtube.com/watch?v={v['id']}&t={v['start']}s)|약 {v['quoteAt']:.2f}초|[LRCLIB {v['lrcId']}](https://lrclib.net/api/get/{v['lrcId']})|")
 notes.extend(['','## 밈 정답 영상','','15문제 모두 정답 공개 후 YouTube 플레이어를 표시합니다. 공식 영상·뉴스·원채널·편집본·챌린지 재현을 구분해 표시했습니다. 갸루 영상은 말투 참고이며 사용자 지정 예시 6개가 모두 나오는 영상이라는 뜻은 아닙니다. oEmbed로 영상 제목과 채널을 확인했습니다. 시작 위치는 근삿값이며 일부 영상은 밈 멘트 이전의 장면부터 시작합니다. 짧은 영상은 설정 시간보다 먼저 끝날 수 있습니다. 지역·권리자·브라우저 설정에 따라 자동 재생이나 임베드가 제한될 때는 YouTube 열기를 사용하세요. 로컬 파일에서는 임베드가 제한될 수 있습니다.',''])
 for q in d['memes']:
  v=q['answerVideo'];notes.append(f"- {q['id']}: [{v['title']}](https://www.youtube.com/watch?v={v['id']}&t={v['start']}s) — {v['channel']} / {v['label']}")
 (ROOT/'출처와_검증메모.md').write_text('\n'.join(notes)+'\n',encoding='utf-8')
 (ROOT/'먼저읽기.txt').write_text('2026 레크레이션 — 5×3 문제판\n\n1. ZIP을 압축 해제합니다.\n2. 진행화면.html을 Chrome 또는 Edge로 엽니다.\n3. 종류를 고른 뒤 01~15 중 원하는 번호를 누릅니다.\n4. 힌트 → 정답 공개 → 완료·문제판으로 순서로 진행합니다.\n\n세 종류 각 15문제, 총 45문제입니다. 모든 음원과 밈 사진 15장이 HTML에 내장되어 있어 인터넷 없이 사용할 수 있습니다. 외부 출처 링크와 가사·밈 문제의 정답 YouTube 재생은 인터넷이 필요합니다.\n\n기본 1초는 난이도를 높인 구간, 2초·3초 힌트는 기존 대표 후렴입니다. 두 음원의 시작점이 다릅니다. 별도 음원 파일은 음원 폴더에 있습니다.\n\n팀은 5개입니다. 정답 공개 후 정답 칸 안에서 1·5·10점 단위를 고르고 팀별 ± 버튼으로 점수를 조정하세요. 누적 점수는 진행 중 숨기고 마지막에 최종 점수 공개 버튼으로 한 번에 봅니다. 팀 설정에서 이름 변경·전체 점수 초기화가 가능합니다. 완료 기록과 팀별 점수는 브라우저에 저장됩니다. 새 행사 전 진행 방법 메뉴에서 초기화하세요. B: 문제판 / H: 힌트 / T: 문제별 타이머 / Space: 정답 / F: 전체 화면. 버튼에 초점이 있으면 Enter·Space는 해당 버튼을 작동합니다.\n\n총 35~38분 기준이며 해설이 길어지면 더 걸립니다. 밈 → 음악 → 가사 순서를 권장합니다. 사진을 누르면 확대됩니다. 밈 6·15번은 30초, 9번은 20초, 나머지는 10초입니다. 진행자용_문제은행.md에 정답·인정 기준·출처가 있습니다.\n',encoding='utf-8')
 print('Built',len(html),'characters;',len(media),'hard clips +',len(media),'chorus hints')
if __name__=='__main__':make()
