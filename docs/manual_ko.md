# 사용자 매뉴얼 (한국어)

## 1. 준비 (최초 1회, Windows PowerShell)
```powershell
winget install Gyan.FFmpeg; winget install Python.Python.3.12
cd D:\01_luda\project\luda-data-ai-lab\devin-meetup-video; pip install -r requirements.txt; copy .env.example .env
```
PowerShell을 새로 열어 `ffmpeg -version`과 `ffprobe -version` 모두 버전이 표시되는지 확인합니다.

## 2. 영상 만들기
| 하고 싶은 것 | 명령 |
|---|---|
| 빠른 미리보기 (960x540, 1~2분) | `python -m meetup_video render --preview --out out\preview.mp4` |
| 최종 영상 (1920x1080, 약 60초) | `python -m meetup_video render --out out\devin-meetup-seoul.mp4` |
| 다른 이름의 설정으로 렌더 | `python -m meetup_video render --config content\closing.json --out out\devin-meetup-seoul-closing.mp4` |
| 특정 순간 한 장 저장 | `python -m meetup_video still --at 12.5 --out out\still.png` |

결과는 `out\` 폴더에 저장됩니다.

## 3. 편집 화면 (추천)
```powershell
cd D:\01_luda\project\luda-data-ai-lab\devin-meetup-video; python -m meetup_video edit --port 8765
```
브라우저에서 http://127.0.0.1:8765/ 를 엽니다.
- 저장 목록(왼쪽): 저장해 둔 설정 이름이 보이고, 누르면 그 설정을 엽니다. **저장**은 지금 연 이름에 덮어쓰고, **+ 새 이름으로 저장**은 이름(글자·숫자·_·-, 40자 이내)을 정해 새로 저장합니다. 예: 기본(`scenes`)은 오프닝용 QR 끔, `closing`은 "QR 표시"를 켠 마무리용. 설정은 `content\<이름>.json`, 최종 렌더 영상은 `out\devin-meetup-seoul-<이름>.mp4`(기본은 `out\devin-meetup-seoul.mp4`)로 따로 저장됩니다. 필요 없는 설정은 `content\` 폴더에서 그 파일을 지우면 목록에서 사라집니다.
- 장면별 자막·터미널 줄·시간·확대·이동·이미지를 고치고 **저장**을 누릅니다. 터미널 줄 칸은 확대·이동 칸 아래에 한 줄 전체 폭으로 있고, 한 줄에 하나씩 씁니다. 잘못된 값(시간 0 등)은 저장되지 않고 오류가 표시됩니다.
- 이미지: 장면 카드의 파일 선택으로 올리면 `assets\scenes\<장면id>.png`로 저장됩니다(기본이 아닌 이름으로 연 설정은 `<이름>_<장면id>.png`라 원본 이미지를 덮어쓰지 않음).
- 엔딩: 제목·날짜·환영 문구를 고칩니다 (오프닝 영상이라 퀴즈 QR은 기본으로 끔. 마무리 때 쓰려면 "QR 표시"를 켜고 퀴즈 주소를 넣으면 QR 코드가 나옵니다).
- 배경음악: "음악 파일"에서 mp3/m4a/wav를 올리면 `assets\music\`에 저장되고 화면에서 바로 들어볼 수 있습니다. 음량(1=원음, 기본 0.8), 시작 페이드(초), 끝 페이드(초, 영상 끝에 맞춰 줄어듦), 곡 시작 위치(초)를 고칩니다. 파일 칸을 비우면 음악 없이 렌더합니다. 곡이 영상보다 짧으면 남은 부분은 무음입니다.
- 음악 저작권: 기본 곡은 A Game(Michael Ramir C.), Mixkit 무료 음악(상업 사용 가능, 출처 표기 불필요, https://mixkit.co/license/#musicFree)입니다. 유명 가요·팝송은 저작권자 허락(행사 공연 사용) 없이 쓰면 안 됩니다.
- **미리보기 렌더**(960x540) / **최종 렌더**(1920x1080)를 누르면 진행률이 표시되고, 끝나면 화면에서 바로 재생됩니다.
- 상단 메뉴의 "매뉴얼" / "Manual"로 이 문서를 엽니다.

## 3-1. 파일로 직접 고치기
`content\scenes.json`을 직접 고쳐도 됩니다.
- `caption_ko` / `caption_en`: 화면 위쪽 자막
- `terminal`: 왼쪽 아래 터미널에 타이핑되는 줄 (`$`로 시작하면 흰색 명령, 나머지는 초록색 결과)
- `duration`: 장면 길이(초)
- `image`: 장면 배경 이미지 경로. 파일이 없으면 장면 이름이 적힌 임시 이미지(mock)로 나옵니다.
- `zoom`: [시작, 끝] 확대 비율, `pan`: 좌우 이동 (-1 왼쪽, 0 없음, 1 오른쪽)
- `ending`: 엔딩 제목·날짜·`welcome`(환영 문구)
- `video.accent`: 강조색 (#RRGGBB)
- `music`: `file`(음악 파일 경로, 빈 값이면 음악 없음), `volume`(0~2), `fade_in`, `fade_out`(초), `start`(곡에서 몇 초부터)

## 4. 로고
엔딩에 `assets\brand\`의 Cognition·Devin 공식 로고(흰색)가 자동으로 들어갑니다. 파일을 같은 이름으로 바꾸면 새 로고가 쓰입니다.

## 5. 이미지 자동 생성 (선택)
`.env`의 `IMAGE_PROVIDER=mock`이 기본입니다. 실제 생성은 이후 단계에서 추가되며, 키는 `.env`의 `OPENAI_API_KEY`에만 넣습니다.

## 6. 실사 장면 · 캐릭터 · 얼굴 흐림
- 장면 `type`이 `video`이면 실제 영상(`video`)을 배경으로 씁니다. 파일이 없으면 `video_url`에서 `assets\footage\`로 자동으로 받습니다(이 폴더는 저장소에 올리지 않음).
- `video_start`: 원본 영상에서 몇 초부터 쓸지.
- `blur_faces: true`: 행인 얼굴을 자동으로 찾아 흐리게 합니다(opencv 필요, `pip install -r requirements.txt`).
- `characters`: 영상 위에 걷는 캐릭터를 올립니다. `sprite`는 `devin`(수달) 또는 `bots`(Alpha·Oscar·Echo·Romeo·Delta), `x`=[시작, 끝] 가로 위치(0~1), `h`=[시작, 끝] 키(화면 높이 비율), `y`=발 위치(0~1), `walk`=false면 흔들림 없음.
- 3D 장면 이미지는 `assets\scenes\<장면id>.jpg`이며, 편집 화면에서 바꿔 올릴 수 있습니다.

## 7. 앰버서더 지구본 인트로와 인사 영상
1. 압축을 풀거나 복제한 프로젝트 폴더에 `assets/footage/`를 만들고, 받은 원본 영상 세 개를 넣습니다. 복사본의 파일명을 아래처럼 바꾸거나 편집 화면의 **원본 영상 경로**에 각 파일의 로컬 경로를 입력하세요. GitHub 소스 ZIP과 Git 복제본에는 이 영상들이 포함되지 않습니다. 기본 **ambassadors** 프로젝트에는 Nader 영상이 필요하지 않습니다.

   | 원본 파일 | 기본 로컬 파일명 |
   |---|---|
   | `Congrats-Seoul-Devin-Meetup-nikkie.mp4` | `ambassador-nikkie.mp4` |
   | `South-Korea-Greeting-ES-subbed.mp4` | `ambassador-colombia.mp4` |
   | `WhatsApp Video 2026-11-16 at 4.24.34 AM.mp4` | `ambassador-abu-dhabi.mp4` |

2. 저장 목록에서 **ambassadors**를 엽니다. **Orbit** 인트로에서 지역을 펼쳐 국가별 인원을 고칩니다. 지역별·전 세계 합계는 즉시 갱신되며, **저장**을 누르면 변경 사항이 반영됩니다. 인트로는 전 세계 합계와 함께 두 개의 지구본에 6개 지역의 핀과 활동 인원을 표시합니다. 지역을 순회할 때는 현재 지역의 핀이 강조되며, 마지막에는 서울로 줌인하면서 한국 앰버서더의 이름이 커집니다. **Asia-Pacific**의 **한국 앰버서더 이름**에 한 줄에 한 명씩 입력합니다(프로젝트 JSON의 `featured_names`). 목록을 비우면 인원수는 그대로 유지되고 서울 장면만 빠집니다. **시간(초)**는 지도 순회 시간(기본 15.44초)입니다. **마지막 정지(초)**(JSON의 `globe.end_hold`)는 첫 인사 영상으로 넘어가기 전 마지막 지도를 유지하는 시간이며, 기본값은 3초입니다. 0을 입력하면 정지 시간을 추가하지 않고 기존 속도로 재생합니다. 기본 인트로는 정지 시간을 포함해 약 18.44초입니다.
   각 지역의 **도시 핀**을 펼치면 도시를 추가·삭제하거나 이름, 국가, 인원, 위도, 경도를 편집할 수 있습니다. 지역을 순회할 때 화면에 보이는 도시 중 인원이 있는 최대 7곳을 금색 핀으로 표시하고, 공간이 있으면 이름과 인원을 붙입니다. 도시는 지도에만 표시되며 도시를 편집해도 국가별·지역별·전 세계 합계는 바뀌지 않습니다. 전 세계 오프닝과 서울 클로징에는 이 도시 핀이 표시되지 않습니다.
3. 영상 카드의 **위로** / **아래로**를 눌러 인사 영상 순서를 바꿉니다. 인트로는 맨 앞에 남습니다. 아부다비 영상 카드에서 **한글 자막**을 펼치면 문구를 수정하거나 자막을 추가·삭제하고, 영상 시작 지점 기준으로 시작·끝 시간(초)을 고칠 수 있습니다. 자막 시간은 순서대로 입력하고 서로 겹치거나 영상 길이를 넘지 않도록 합니다. nikkie와 콜롬비아 영상은 원본 화면에 이미 들어 있는 한국어 자막을 그대로 사용하므로 별도로 수정할 수 없습니다.
   같은 메뉴의 **자막 글자 크기**에서 크기를 조절할 수 있습니다(1080p 기준 픽셀, 아부다비 기본값 36).
4. 편집 화면에서 **미리보기 렌더** 또는 **최종 렌더**를 누릅니다. 필요한 원본 영상이 없으면 렌더를 시작하기 전에 누락된 파일 경로를 모두 표시합니다. 파일을 추가하거나 원본 영상 경로를 수정한 뒤 다시 시도하세요. 명령줄에서 렌더하려면 아래 명령을 실행합니다.

   ```powershell
   python -m meetup_video render --config content/ambassadors.json --out out/ambassador-reel.mp4
   ```

   최종 출력은 1920×1080, 초당 30프레임, 48 kHz 스테레오 AAC입니다. 세로 영상은 좌우 여백을 넣어 잘리지 않으며, 인사 영상의 음량은 일정한 기준으로 맞추고 새 한국어 자막은 화면에 직접 넣습니다.

Nader Dabit의 환영 인사를 넣은 별도 버전은 받은 MP4를 `assets/footage/nader-dabit-welcome.mp4`로 저장한 뒤 **ambassadors-nader**를 열면 됩니다. Nader 영상은 기본으로 맨 마지막에 있으며 순서와 한글 자막을 수정할 수 있습니다. **최종 렌더**는 기존 **ambassadors** 영상을 덮어쓰지 않고 별도 파일을 만듭니다. 명령줄에서는 `python -m meetup_video render --config content/ambassadors-nader.json --out out/ambassador-reel-nader.mp4`를 실행합니다.

Nader의 환영 인사만 따로 렌더하려면 같은 원본 MP4를 사용하고 **nader-welcome**을 엽니다. 인트로 없이 Nader 영상으로 시작하며, 같은 한글 자막을 수정할 수 있습니다. 렌더하면 자막이 영상에 직접 들어가고 기존 앰버서더 프로젝트 두 개는 바뀌지 않습니다. 명령줄에서는 `python -m meetup_video render --config content/nader-welcome.json --out out/nader-welcome.mp4`를 실행합니다.

`content/ambassadors.json`을 직접 고칠 때는 `scenes` 배열의 순서가 재생 순서입니다. `clip` 장면에는 로컬 영상 경로 `video`, 필요시 원본 시작 시간 `video_start`(초), 재생 길이 `duration`을 설정합니다. `subtitles`에는 `{"start": 1.36, "end": 2.5, "text": "안녕하세요"}` 형식으로 자막을 넣습니다. 원본에 한국어 자막이 들어 있으면 `subtitles_baked_in: true`로 설정하고 별도 자막은 넣지 않습니다.

새 `Region / Country / City` TSV로 갱신하려면 `python -m meetup_video.roster path/to/roster.tsv --existing-project content/ambassadors.json`을 실행하세요(갱신할 프로젝트 경로를 지정합니다). 결과의 `globe.regions`만 기존 인트로 장면에 붙여 넣습니다. 인원은 새 TSV에서 집계하고, 일치하는 도시의 표시 이름과 좌표는 저장된 값을 유지합니다. 저장된 도시가 없으면 내장 좌표 목록을 사용합니다. 좌표를 찾을 수 없는 항목은 국가별 인원에 포함되지만 핀은 표시하지 않습니다. JSON에서 도시 이름을 직접 바꿀 때는 갱신 시 같은 도시로 인식할 수 있도록 명단의 원래 이름을 `roster_city`에 남겨 두세요.

## 8. 서울 밋업 사진 슬라이드쇼

PowerShell에서 사진 폴더를 만들고 원본 JPG, PNG, WebP 파일을 하위 폴더 없이 넣습니다. 원본 사진은 Git에 포함되지 않습니다.

```powershell
Set-Location 'D:\01_luda\project\luda-data-ai-lab\devin-meetup-video'
New-Item -ItemType Directory -Force 'assets\photos' | Out-Null
# 아래 명령을 실행하기 전에 assets\photos에 사진을 복사하세요.
python -m meetup_video photos --dir 'assets/photos' --config 'content/meetup-photos.json'
python -m meetup_video edit --port 8765
```

<http://127.0.0.1:8765/>에서 **meetup-photos**를 선택합니다. 썸네일로 사진을 확인하고, 자막과 재생 시간을 수정하거나 위·아래 버튼으로 순서를 바꿀 수 있습니다. 저장한 뒤 **미리보기** 또는 **최종 렌더**를 누릅니다. 원본이 누락되면 편집 화면에 렌더 전에 경로가 표시됩니다.

가져올 때 EXIF 촬영 시간이 있는 사진부터 시간순으로 정렬하고, 촬영 시간이 없는 사진은 그 뒤에 파일 이름순으로 배치합니다. 폴더에 사진을 추가하거나 삭제한 뒤 다시 가져오면 이 기준으로 재정렬하되, 경로가 같은 사진의 편집 내용은 유지합니다. 세로 사진이나 16:9가 아닌 사진은 기본적으로 흐린 배경 위에 원본 전체가 표시됩니다. 가운데를 잘라 화면을 채우려면 **원본 전체 표시**를 끕니다.

영상은 Devin 수달, 공식 로고, 행사 날짜로 시작하고 QR 없는 감사 화면으로 끝납니다. 배경음악은 포함된 **A Game**이며, 최종 해상도는 1920×1080입니다. 편집 화면 없이 렌더하려면 다음 명령을 실행합니다.

```powershell
python -m meetup_video render --config 'content/meetup-photos.json' --out 'out/devin-meetup-seoul-meetup-photos.mp4'
```
