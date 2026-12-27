# 보안 정책

이 저장소는 Devin Meetup Seoul 오프닝 영상, 앰버서더 인사 영상, 행사 사진 슬라이드쇼를 만드는 **로컬 제작 도구**입니다. [SPEC.md](SPEC.md)의 관리자 편집 화면은 공개 서비스가 아닙니다. [README.md](README.md)와 [한국어 매뉴얼](docs/manual_ko.md)의 실행 절차를 따르되, 아래에서는 계획이 아닌 현재 구현을 기준으로 설명합니다.

## 1. 위협 모델

- **보호할 대상:** 행사 사진·인사 영상 원본, 앰버서더 이름·명단, 프로젝트 설정과 자막, 미공개 MP4, API 키입니다. 잘못된 QR 주소나 바뀐 자막이 행사장에서 재생되는 것도 보안 사고로 봅니다.
- **신뢰하지 않는 입력:** 출처가 불분명한 프로젝트 JSON, 이미지·음악·영상 파일, 다운로드 URL입니다. Python/Pillow/OpenCV와 FFmpeg가 미디어를 읽으므로 확장자나 JSON 검사를 통과했다고 안전한 것은 아닙니다. 큰 입력이나 긴 렌더로 CPU·메모리·디스크가 소진될 수도 있습니다.
- **노출 경로:** 로컬 편집기에 접근할 수 있는 다른 프로그램, 네트워크로 노출된 포트, Git·소스 ZIP·공유 폴더에 섞인 원본 또는 결과물입니다. 로컬 OS 계정과 작업 디렉터리를 신뢰하는 구조이며, 다중 사용자 격리는 제공하지 않습니다.

## 2. 보안 경계

- `python -m meetup_video edit --port 8765`는 [편집기](meetup_video/editor.py)를 기본 `http://127.0.0.1:8765/`에 띄웁니다. 방화벽 예외, 포트 포워딩, 터널, 리버스 프록시로 공개하지 말고 작업이 끝나면 종료합니다.
- `GET` 요청에는 로그인도 쓰기 요청에 적용되는 `Host`/`Origin` 검사도 없습니다. `/api/projects`는 프로젝트 목록을, `/api/config`는 선택한 프로젝트의 JSON 전체를 반환합니다. `/api/status`는 렌더 상태와 오류를 반환하며, 오류에 로컬 경로가 포함될 수 있습니다.
- `/files/`에서 `assets/scenes/`, `assets/music/`, `out/`에 해당하는 경로는 파일명 패턴만 제한합니다. 확장자 허용 목록이나 심볼릭 링크 해석 후 경로 검사가 없으므로 파일 격리를 보장하지 않습니다. 반면 행사 사진 썸네일은 `assets/photos/` 바로 아래의 허용 확장자(JPG/JPEG/PNG/WebP) 파일만 제공하며, 심볼릭 링크를 해석한 뒤에도 같은 폴더 바로 아래인지 검사합니다. 설정에 절대 경로로 기록된 외부 사진은 썸네일로 제공하지 않습니다.
- 설정과 미디어는 렌더를 실행한 OS 계정 권한으로 읽고 씁니다. [설정 로더](meetup_video/config.py)는 절대 경로도 처리하므로, 편집기의 파일 제공 경로 제한이 렌더러의 파일 접근까지 제한하지는 않습니다. 검토된 JSON·미디어만 별도의 작업 복사본에서 사용합니다.

## 3. 시크릿 및 환경변수 관리

- `.env.example`에는 예시 값만 둡니다. 실제 키가 필요한 경우에만 저장소 루트의 로컬 `.env` 또는 승인된 프로세스 환경변수에 넣습니다. [CLI](meetup_video/cli.py)의 `.env` 로더는 이미 설정된 환경변수를 덮어쓰지 않습니다.
- `.env`는 Git에서 무시되지만 접근 제어가 적용되는 것은 아닙니다. OS 파일 권한을 제한하고 키를 JSON, 터미널 연출 문구, 스크린샷, 로그, 이슈 또는 ZIP에 넣지 않습니다.
- 키가 유출되면 이력에서 파일을 지우는 것만으로는 부족합니다. 제공자에서 즉시 키를 폐기·교체하고 사용 기록과 노출 범위를 확인한 뒤 관리자에게 비공개로 알립니다.

## 4. 로컬·목업과 라이브 모드

- 환경변수 `IMAGE_PROVIDER`가 프로젝트 JSON의 `image_provider`보다 우선합니다. 개발·테스트는 `IMAGE_PROVIDER=mock`을 사용합니다. [렌더러](meetup_video/render.py)는 장면 이미지가 있으면 그 파일을 쓰고, 이미지가 없으면 목업 그라데이션을 `out/cache/`에 생성합니다.
- `openai`를 고르면 장면 이미지가 이미 있어도 렌더러 초기화 시 [OpenAI 제공자](meetup_video/providers.py)가 `OPENAI_API_KEY`가 비어 있거나 예시 값인지 확인합니다. 실제 이미지 생성은 구현되어 있지 않아 생성이 필요할 때 오류가 나며 API를 호출하지 않습니다. [DEVIN.md](DEVIN.md)의 Pexels 단계도 계획으로, 현재 `PEXELS_API_KEY`를 읽거나 Pexels API를 호출하는 코드는 없습니다.
- 목업은 **이미지 생성**에만 적용되며 오프라인 모드가 아닙니다. 목업에서도 `type: video` 장면에 로컬 원본이 없고 `video_url`이 지정되어 있으면 해당 URL에서 내려받습니다. 오프라인 검증에는 로컬 테스트용 미디어나 이미 확보한 원본만 참조하는 설정을 사용합니다. `clip` 인사 영상은 로컬 원본이 필요합니다.

## 5. 인증 및 권한

- 작업 폴더의 OS 권한은 디스크에 있는 파일에 대한 직접 접근만 제한하며 편집기에 대한 HTTP 접근은 막지 않습니다. 편집기에는 사용자 계정, 로그인 세션, 역할별 권한, TLS가 없습니다. 실행 중인 편집기는 HTTP 요청자가 승인된 편집자인지 구분하지 않으며, 읽기 요청에 대해 편집기 프로세스 자체의 OS 권한으로 설정과 파일을 읽어 응답합니다. 작업 폴더의 OS 권한은 필요한 계정에만 부여하고, 편집기는 루프백에서만 열며 관리자 권한으로 실행하지 않습니다.
- 설정 저장(`PUT /api/config`), 렌더 요청(`POST /api/render`), 이미지·음악 업로드(`POST /api/upload/…`, `POST /api/upload-music/…`)는 `Host`의 호스트 부분이 `127.0.0.1` 또는 `localhost`이고, `Origin`이 없거나 `http://<Host>`와 일치할 때 허용됩니다. 이는 사용자 인증이 아닙니다.
- 프로젝트 이름과 설정 형식을 검사합니다. 쓰기 시 업로드 확장자(이미지: JPG/JPEG/PNG/WebP, 음악: MP3/M4A/WAV)는 제한하지만 파일 내용은 검증하지 않으며, 같은 대상 파일을 덮어쓸 수 있습니다. 원본은 따로 보관하고 편집에는 복사본을 사용합니다.

## 6. 데이터 저장 및 마스킹

- 기본 설정은 `content/scenes.json`, 이름을 붙인 설정은 `content/<이름>.json`에 저장됩니다. 이미지·음악 업로드는 Git 추적이 가능한 `assets/scenes/`, `assets/music/`에 기록됩니다. `.gitignore`가 제외하는 `assets/footage/`(인사·실사 원본), `assets/photos/`(행사 사진), `out/`(미리보기·최종 MP4·캐시)도 직접 묶는 ZIP이나 공유 폴더에 자동으로 제외되지는 않습니다.
- `photos` 명령은 원본을 복사하지 않고 EXIF 촬영 시각 또는 파일명으로 정렬한 뒤 기본값인 `content/meetup-photos.json`에 경로를 기록합니다. 저장소 밖 원본은 썸네일로 제공되지 않아도 JSON에 절대 경로로 남을 수 있습니다. 썸네일로 제공하는 사진은 원본 파일 그대로이므로, 공유용 이미지에서는 EXIF 등 메타데이터를 제거합니다.
- Git으로 추적되는 `content/ambassadors*.json`에는 앰버서더 표시 이름(`featured_names`), 국가·도시별 인원 집계, 인사 영상 파일명과 자막이 이미 들어 있습니다. [로스터 변환](meetup_video/roster.py)에 기존 프로젝트를 넘기면 새 집계에 남아 있는 국가의 `featured_names`가 유지됩니다. JSON, 소스 ZIP, 최종 영상마다 이름·집계·파일명·자막·로컬 경로·식별 정보 중 실제로 남는 항목을 확인하고, 승인받은 정보만 승인된 대상에게 공개합니다.
- [DEVIN.md](DEVIN.md)의 행인 얼굴 흐림은 `type: video`에 `blur_faces: true`를 지정할 때만 OpenCV와 로컬 `assets/models/yunet.onnx`로 렌더 프레임에 적용됩니다. 원본은 바뀌지 않으며, 감지 누락이 가능하고 `clip` 인사 영상이나 `photo`에는 적용되지 않습니다. 세로 사진의 흐린 배경은 얼굴 마스킹이 아닙니다. 배포 전 결과 영상을 재생해 얼굴·명찰·화면·차량 번호·음성 등 식별 정보가 남으면 별도로 가리거나 장면을 제외합니다.

## 7. 외부 연동

- 기본 `content/scenes.json`의 실사 다운로드는 `assets.mixkit.co`를 사용합니다. 원본이 없을 때 렌더러는 `video_url`에서 내려받아 설정의 `video` 경로에 저장합니다. 코드에는 URL 스킴·호스트 허용 목록, 저장 경로 격리, 파일 무결성 검증이 없습니다. 승인된 HTTPS 출처만 쓰고 URL에 토큰을 넣지 않는 것은 운영 지침입니다. 렌더 전에 URL, 저장 경로, 사용 권한을 확인합니다.
- [지도](assets/ambassador-land.README.md)와 [도시 좌표](assets/ambassador-cities.README.md)는 각각 Natural Earth와 GeoNames 기반의 저장소 내 자산입니다. 지구본 렌더 시 두 서비스에 접속하지 않습니다. 명단을 갱신할 때는 원본 TSV 대신 공개 승인을 받은 집계와 표시 이름만 반영합니다.
- 엔딩 QR은 `show_qr`가 켜지고 `qr_url`이 있을 때 로컬에서 그려집니다. 기본 오프닝은 QR을 끕니다. 마무리용으로 켤 때만 행사에서 승인한 목적지인지 실제 출력으로 확인합니다.

## 8. 배포 및 릴리즈 보호

- **자동화 및 강제 설정:** 저장소에는 배포 설정이나 GitHub Actions 워크플로(`.github/workflows/`)가 없고, 확인된 PR 검사는 Devin Review뿐입니다. 검사 결과가 표시된다고 해서 GitHub에서 필수 검사나 브랜치 보호로 강제한다는 뜻은 아닙니다.
- **담당자가 지키는 절차:** [DEVIN.md](DEVIN.md)의 단계별 PR 원칙에 따라 변경을 작게 나눕니다. `main`에 직접 푸시하지 말고 PR에서 관리자 검토와 검사 결과를 확인한 뒤 반영합니다. 결과물은 권한 있는 담당자가 검토 후 수동으로 전달합니다.
- GitHub의 소스 ZIP과 Git 복제본에는 [README.md](README.md)의 인사 영상 원본이 없습니다. 수동으로 ZIP을 만들 때도 `.env`, 원본 사진·영상, 명단, 캐시, 임시 렌더가 들어가지 않았는지 파일 목록을 확인합니다. 재생용 MP4는 최종 승인본만 전달하고, 브랜드 자산과 음악·실사 영상의 사용 권한을 확인합니다.

## 9. 보안 검증 절차

Windows PowerShell에서 `<저장소 경로>`를 실제 저장소 경로로 바꿉니다. 확인은 개인 원본 대신 테스트 픽스처를 사용하며, 패키징이나 릴리즈를 실행할 필요는 없습니다.

1. **Git 제외 규칙과 변경 내용 확인:** `check-ignore` 출력에 네 경로가 모두 나와야 합니다. `ls-files`에는 해당 경로에 이미 추적 중인 파일이 없어야 합니다. 스테이징한 JSON과 장면·음악 파일도 별도로 검토합니다.

   ```powershell
   Set-Location '<저장소 경로>'; git check-ignore -- .env assets/footage/ assets/photos/ out/; git ls-files -- .env assets/footage/ assets/photos/ out/; git diff --cached --name-status; git diff --cached -- content/
   ```

2. **로컬 회귀 테스트:** Python 3.12와 신뢰할 수 있는 배포처에서 받은 `ffmpeg`·`ffprobe`가 필요합니다. 기존 테스트는 타 출처 쓰기 거부, 설정·업로드 검증, 원본 누락 시 렌더 중단, 얼굴 흐림이 켜진 영상의 렌더 경로를 확인합니다.

   ```powershell
   python -m pip install -r requirements.txt; Get-Command ffmpeg, ffprobe; $env:IMAGE_PROVIDER = 'mock'; python -m pytest -q
   ```

3. **루프백 확인:** 첫 번째 PowerShell에서 `$env:IMAGE_PROVIDER = 'mock'; python -m meetup_video edit --port 8765`를 실행합니다. 두 번째 창에서 아래처럼 리스너 주소가 `127.0.0.1`인지 확인하고, 작업 후 첫 번째 창에서 Ctrl+C로 종료합니다.

   ```powershell
   Get-NetTCPConnection -State Listen -LocalPort 8765 | Select-Object LocalAddress, LocalPort; (Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:8765/api/status').StatusCode
   ```

4. **공개본 검토:** 승인된 원본만 넣은 작업 복사본에서 미리보기와 최종 MP4를 확인합니다. 화면뿐 아니라 음성·자막·이름·QR도 확인합니다. 마스킹이 불충분하거나 목적지가 잘못되면 배포를 중단하고 수정 후 다시 확인합니다.

## 10. 취약점 제보 절차

1. 취약점은 저장소 관리자에게 비공개로 제보합니다. GitHub의 **Security → Report a vulnerability**가 활성화되어 있으면 이를 이용하고, 아니면 관리자의 업무 이메일이나 조직의 비공개 1:1 메시지로 전달합니다. 연락처를 모르면 조직 관리자에게 담당자 연결만 요청하고, 담당자가 확인된 뒤 세부 내용을 전달합니다. 공개 이슈·PR·댓글은 제보에 사용하지 않습니다.
2. 영향받는 커밋, OS와 Python/FFmpeg 버전, `edit`/`render` 등 영향받는 기능, 예상 동작과 실제 동작, 비밀·개인정보를 가린 최소 로그를 적습니다. 실제 API 키, 원본 사진·영상, 명단 대신 합성 파일을 사용합니다. 공용 환경이나 다른 사용자 데이터로 검증하지 않습니다.
3. 관리자와 비공개로 영향 범위, 수정 검증, 공개 시점을 조율합니다. 시크릿이나 미공개 자료의 노출이 진행 중이면 그 사실을 먼저 알리고 키 폐기 또는 공유 중단이 필요한지 확인합니다.
